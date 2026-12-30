"""FAISS + SentenceTransformers RAG engine for humanitarian and flood guidelines."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import numpy as np

from src.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    EMBEDDING_MODEL_NAME,
    RAG_DATASETS_DIR,
    TOP_K_RAG,
    VECTOR_STORE_DIR,
)
from src.models import GuidelineChunk


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Split text into overlapping character windows aligned to whitespace."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: List[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            space_idx = cleaned.rfind(" ", start + chunk_size // 2, end)
            if space_idx != -1:
                end = space_idx
        segment = cleaned[start:end].strip()
        if len(segment) >= 80:
            chunks.append(segment)
        if end >= len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return chunks


class HumanitarianRAGEngine:
    """Builds, persists, and queries a FAISS index over humanitarian PDFs."""

    def __init__(
        self,
        pdf_dir: Path = RAG_DATASETS_DIR,
        index_dir: Path = VECTOR_STORE_DIR,
        model_name: str = EMBEDDING_MODEL_NAME,
    ) -> None:
        self.pdf_dir = Path(pdf_dir)
        self.index_dir = Path(index_dir)
        self.model_name = model_name
        self._embedder: Optional[SentenceTransformer] = None
        self._index: Any = None
        self._metadata: List[Dict[str, object]] = []

    @property
    def embedder(self):
        if self._embedder is None:
            from sentence_transformers import SentenceTransformer

            self._embedder = SentenceTransformer(self.model_name)
        return self._embedder

    @property
    def index_path(self) -> Path:
        return self.index_dir / "guidelines.faiss"

    @property
    def meta_path(self) -> Path:
        return self.index_dir / "chunks.json"

    def is_index_ready(self) -> bool:
        return self.index_path.exists() and self.meta_path.exists()

    def build_index(self, max_pages_per_pdf: Optional[int] = None) -> int:
        """Extract PDFs, embed chunks, and persist FAISS index + metadata."""
        from pypdf import PdfReader

        pdf_files = sorted(self.pdf_dir.glob("*.pdf"))
        if not pdf_files:
            raise FileNotFoundError(f"No PDF files found in {self.pdf_dir}")

        records: List[Dict[str, object]] = []
        for pdf_path in pdf_files:
            reader = PdfReader(str(pdf_path))
            pages = reader.pages[:max_pages_per_pdf] if max_pages_per_pdf else reader.pages
            for page_num, page in enumerate(pages, start=1):
                raw_text = page.extract_text() or ""
                for chunk in _chunk_text(raw_text):
                    records.append(
                        {
                            "source": pdf_path.name,
                            "page": page_num,
                            "content": chunk,
                        }
                    )

        if not records:
            raise ValueError("No text chunks could be extracted from the PDFs.")

        texts = [str(r["content"]) for r in records]
        embeddings = self.embedder.encode(
            texts, batch_size=64, show_progress_bar=False, normalize_embeddings=True
        )
        emb_matrix = np.asarray(embeddings, dtype=np.float32)

        import faiss

        dim = emb_matrix.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(emb_matrix)

        self.index_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(self.index_path))
        self.meta_path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

        self._index = index
        self._metadata = records
        return len(records)

    def load_index(self) -> int:
        """Load persisted FAISS index and chunk metadata from disk."""
        if os.getenv("LOW_MEMORY_RAG", "false").lower() == "true":
            if not self._metadata and self.meta_path.exists():
                self._metadata = json.loads(self.meta_path.read_text(encoding="utf-8"))
            self._index = True
            return len(self._metadata)
        if not self.is_index_ready():
            return self.build_index()
        import faiss

        self._index = faiss.read_index(str(self.index_path))
        self._metadata = json.loads(self.meta_path.read_text(encoding="utf-8"))
        return len(self._metadata)

    def retrieve(self, query: str, k: int = TOP_K_RAG) -> List[GuidelineChunk]:
        """Retrieve top-k relevant guideline chunks (FAISS vector search with low-memory fallback)."""
        if os.getenv("LOW_MEMORY_RAG", "false").lower() == "true":
            if not self._metadata and self.meta_path.exists():
                self._metadata = json.loads(self.meta_path.read_text(encoding="utf-8"))
            terms = [t for t in query.lower().split() if len(t) > 2]
            scored = []
            for item in self._metadata:
                txt = str(item.get("content", "")).lower()
                hits = sum(txt.count(t) for t in terms)
                if hits > 0:
                    scored.append((hits / max(len(terms), 1), item))
            scored.sort(key=lambda x: x[0], reverse=True)
            return [
                GuidelineChunk(
                    source=str(item["source"]),
                    page=int(item["page"]),
                    score=round(min(0.99, float(sc)), 4),
                    content=str(item["content"]),
                )
                for sc, item in scored[:k]
            ]

        if self._index is None or not self._metadata:
            self.load_index()

        assert self._index is not None
        q_emb = self.embedder.encode([query], normalize_embeddings=True)
        q_vec = np.asarray(q_emb, dtype=np.float32)

        top_k = min(k, len(self._metadata))
        scores, indices = self._index.search(q_vec, top_k)

        results: List[GuidelineChunk] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._metadata):
                continue
            item = self._metadata[idx]
            results.append(
                GuidelineChunk(
                    source=str(item["source"]),
                    page=int(item["page"]),
                    score=round(float(score), 4),
                    content=str(item["content"]),
                )
            )
        return results
