# GenAI Humanitarian Needs Assessment & Aid Allocation Evidence Synthesizer

An AI-powered disaster relief decision-support platform that collects household-level emergency requests (via **text or voice**), aggregates community needs by region, retrieves international humanitarian standards using **RAG**, prioritizes affected regions transparently, and optimizes limited resource allocation across multiple relief organizations using **Google OR-Tools**.

It provides role-based experiences for:
- **Beneficiaries (Affected Households):** Submit emergency needs via a 3-step wizard (location, incident/needs icon cards, household size + voice/text), receive a tracking ID, and view regional aid coverage.
- **Aid Organizations / Administrators:** View aggregated regional needs, compare districts on a priority heatmap, review OR-Tools allocations and explanations, manage provider inventories, and approve/flag/reject dispatches.

---

## Why "Evidence Synthesizer"?

During disasters, decision-makers are overwhelmed by disconnected sources of truth:
- **Unstructured field signals** (voice transcripts, SMS/text requests from affected families)
- **Structured operational data** (household counts, NGO/government inventories, budgets, distribution centres)
- **Humanitarian policy documents** (*Sphere Handbook 2018*, *NDMA Flood Guidelines*)
- **Mathematical constraints** (scarcity, regional fairness, and budget caps)

Instead of relying on guesswork or a single black-box LLM prompt, this system **synthesizes all four evidence streams** into one auditable, citation-backed allocation plan—showing *what* each region receives, *which* organization supplies it, and *why* (backed by exact `[source, page]` guideline citations and transparent priority math).

---

## How It Works (Sequential Multi-Agent Workflow)

The platform orchestrates specialized agents sequentially via a **LangGraph `StateGraph`** (`src/agent_graph.py`), where each stage passes validated state to the next:

```text
[Household Text / Voice]
        │
        ▼
1. Individual Needs Assessment Agent (intake_and_aggregate)
        │  Extracts & validates household needs via Ollama / rules (Pydantic)
        ▼
2. Regional Needs Aggregation Agent (intake_and_aggregate)
        │  Deduplicates & groups needs by village, district, and state
        ▼
3. Evidence & Guideline Retrieval Agent (rag_assessment)
        │  Retrieves Sphere & NDMA standards from FAISS RAG
        ▼
4. Regional Prioritization & Scoring Agent (prioritize_regions)
        │  Computes transparent 0–100 priority scores per region
        ▼
5. Multi-Org Optimization & Explanation Agent (multi_org_optimize → explain_and_report)
        │  Solves Google OR-Tools LP + generates citation-backed explanations
        ▼
[Human Coordinator Review & Approval]
```

### Stage-by-Stage Agent Tasks

1. **Individual Needs Assessment Agent (`src/individual_needs_agent.py` + `src/voice_input.py`)**
   - Accepts natural-language text or voice input (transcribed locally via `faster-whisper` or browser `SpeechRecognition` in English, Telugu, or Hindi).
   - Extracts location, household size, vulnerable members, required resources (`water`, `food`, `medical`, `shelter`), and urgency using a local LLM (**Ollama**) or a conservative rule-based fallback without inventing missing facts.
   - Validates every record with **Pydantic** (`IndividualNeedRecord`).

2. **Regional Needs Aggregation Agent (`src/regional_aggregation_agent.py` + `src/intake.py`)**
   - Merges new household requests with existing records, deduplicates by `request_id`, and aggregates household counts, population, vulnerable members, and resource quantities by **village, district, and state**.
   - Preserves original `request_ids` for end-to-end traceability.

3. **Evidence & Guideline Retrieval Agent — RAG (`src/rag_engine.py`)**
   - Queries the persisted local **FAISS** cosine-similarity vector store (`2,657` chunks embedded with `sentence-transformers/all-MiniLM-L6-v2`) built from the *Sphere Handbook 2018* and *NDMA Flood Management Guidelines*.
   - Grounds demand calculations in humanitarian standards (e.g., `15 L` water/person/day, `1` daily food ration/person, IEHK medical kits per `1,000` people).

4. **Regional Prioritization & Scoring (`src/intake.py`)**
   - Computes an auditable `0–100` priority score per region:
     - **Urgency** (up to `45` pts)
     - **Vulnerability** (up to `25` pts)
     - **Critical Request Density** (up to `20` pts)
     - **Population Scale** (up to `10` pts)

5. **Constrained Optimization & Explanation (`src/optimizer.py` + `src/agent_graph.py`)**
   - **Optimization (`multi_org_optimize`):** Uses **Google OR-Tools (`GLOP`)** to allocate water, food, medical, and shelter supplies from NGOs, government agencies, and distribution centres under inventory, organization budget, and equity-floor constraints.
   - **Explanation (`explain_and_report`):** Synthesizes per-region allocation explanations with exact `[source, page]` RAG citations and an executive decision brief for human coordinator approval.

---

## Tech Stack & Tools

| Layer | Technologies |
| :--- | :--- |
| **Language & Data** | Python 3.10+ (tested on 3.14), Pandas, NumPy, Pydantic |
| **Agentic Orchestration** | LangChain, LangGraph (`StateGraph`) |
| **LLMs (Free / Local-First)** | Ollama (local, e.g., `llama3.2`), Groq API, Google Gemini API, deterministic fallback |
| **RAG & Embeddings** | `sentence-transformers/all-MiniLM-L6-v2`, FAISS (`faiss-cpu`), `pypdf` |
| **Voice Transcription** | `faster-whisper` (local/offline), Browser Web Speech API (`en-IN`, `te-IN`, `hi-IN`) |
| **Optimization** | Google OR-Tools (`pywraplp` GLOP linear solver) |
| **Backend API** | FastAPI, Uvicorn |
| **Frontend UI** | React 19, Vite 6, CSS (responsive, WCAG-aware) |
| **Alt. Analytics UI** | Streamlit, Plotly (`app.py`) |
| **Testing** | Pytest, FastAPI `TestClient` |

---

## Project Structure

```text
Disaster aid allocation/
├── src/
│   ├── api.py                        # FastAPI backend (REST + RBAC + audio upload)
│   ├── agent_graph.py                # LangGraph 4-node & 5-node workflows
│   ├── config.py                     # Paths, Sphere standards, LLM settings
│   ├── data_loader.py                # Real & synthetic CSV loading + FK validation
│   ├── generate_synthetic_data.py    # Phase 1 synthetic dataset generator
│   ├── individual_needs_agent.py     # Agent 1: Household extraction (Ollama + fallback)
│   ├── intake.py                     # Request parsing, aggregation & priority scoring
│   ├── models.py                     # Pydantic schemas & record models
│   ├── optimizer.py                  # Google OR-Tools single & multi-org LP solvers
│   ├── rag_engine.py                 # FAISS + SentenceTransformers RAG engine
│   ├── regional_aggregation_agent.py # Agent 2: Deduplicated regional aggregation
│   └── voice_input.py                # Local offline audio transcription helper
├── frontend/                         # React + Vite web portal (with hero-bg.jpg)
├── tests/
│   └── test_pipeline.py              # 14 unit, validation, RAG & API tests
├── RAG datasets/                     # Humanitarian PDF guidelines
├── Real Human datasets/              # Real-world flood & disaster message CSVs
├── Synthetic datasets/               # 7 generated flood-scenario CSV datasets
├── vector_store/faiss_index/         # Persisted FAISS index + chunks.json
├── app.py                            # Optional Streamlit + Plotly dashboard
├── requirements.txt                  # Python dependencies
└── .env.example                      # Environment variable template
```

---

## Datasets

### 1. RAG Humanitarian Guideline PDFs (`RAG datasets/`)
- `Sphere-Handbook-2018-EN.pdf` — **1,414 chunks** (minimum humanitarian standards for water, food, health, shelter).
- `management_urban_flooding.pdf` — **678 chunks** (urban flood management and drainage guidelines).
- `flood.pdf` — **565 chunks** (flood disaster management guidelines).
- *Total indexed in `vector_store/faiss_index/`:* **2,657 chunks**.

### 2. Real-World Datasets (`Real Human datasets/`)
- `India_Flood_Inventory_v3.csv` — Historical flood events across Indian states/districts with duration, fatalities, injuries, displacement, and coordinates.
- `disaster_response_training.csv`, `disaster_response_validation.csv`, `disaster_response_test.csv` — Multi-label emergency field messages (`water`, `food`, `medical_help`, `shelter`, `floods`, etc.).

### 3. Synthetic Flood-Scenario Datasets (`Synthetic datasets/`)
Generated via `src/generate_synthetic_data.py` to stay schema-compatible with the real-world datasets:
1. `individual_needs.csv` — **500 rows**: Household requests, size, vulnerable members, resource needs, urgency, status, and text messages.
2. `regional_needs.csv` — **20 rows**: Aggregated demands by state, district, and village with `priority_rank` and `request_ids` traceability.
3. `resource_inventory.csv` — **80 rows**: Stock quantities, units, unit costs (INR), and expiry days by centre, organization, and resource.
4. `organization_resources.csv` — **6 rows**: Simulated NGOs/government agencies, operational states, supplies, and personnel.
5. `transport_logistics.csv` — **40 rows**: Vehicles, carrying capacities (`kg`), cost per km (INR), range, and flood-terrain capability.
6. `budget_constraints.csv` — **6 rows**: Organization-wise budgets and sector spending caps.
7. `distribution_centres.csv` — **10 rows**: Warehouses and relief hubs with storage capacity and operational status.

---

## Requirements & Setup

### Prerequisites
- **Python 3.10+** (virtual environment `.venv` recommended)
- **Node.js 18+** and **npm** (for the React + Vite frontend)
- *(Optional)* **Ollama** running locally (`http://localhost:11434`) with a model such as `llama3.2` for local LLM extraction
- *(Optional)* Free API key for **Groq** (`GROQ_API_KEY`) or **Google Gemini** (`GEMINI_API_KEY`) in `.env` — without any key, the app uses its deterministic fallback mode cleanly

### 1. Environment Configuration
```powershell
copy .env.example .env
# Edit .env to set LLM_PROVIDER (groq/gemini) and your API key if desired
```

### 2. Install Python Dependencies
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install fastapi faster-whisper
```

### 3. Build the FAISS RAG Index *(already pre-built; only needed if PDFs change)*
```powershell
.\.venv\Scripts\python.exe -c "from src.rag_engine import HumanitarianRAGEngine; print('Indexed chunks:', HumanitarianRAGEngine().build_index())"
```

### 4. Regenerate Synthetic Datasets *(optional)*
```powershell
.\.venv\Scripts\python.exe src\generate_synthetic_data.py
```

---

## How to Run & Use the Application

### Option A: React + Vite Portal + FastAPI Backend (Recommended)

**Terminal 1 — Start the FastAPI Backend (`http://localhost:8000`):**
```powershell
.\.venv\Scripts\uvicorn.exe src.api:app --reload --port 8000
```

**Terminal 2 — Start the React + Vite Frontend (`http://localhost:5173`):**
```powershell
cd frontend
npm install
npm run dev
```

Open **`http://localhost:5173`**:
1. **Sign In:** Choose **Beneficiary** or **Aid Organization / Administrator** (quick demo buttons included).
2. **Beneficiary Flow:**
   - Use the **3-step wizard** (*Location & Map* → *Incident & Needs icon cards + Severity* → *Household Size stepper + Text/Voice input*).
   - Submit to get a **Tracking ID** and 4-stage status timeline, then view regional needs and aid coverage.
3. **Aid Organization Flow:**
   - Inspect the **District Priority Heatmap**, filter chips (*Critical*, *High*, *Low Coverage*), count-up KPIs, and per-region coverage bars.
   - Review OR-Tools allocations and click **Approve / Flag / Reject**.
   - View and update provider inventories under **Inventory & Providers**.

### Option B: Streamlit + Plotly Dashboard
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

### Running Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Key FastAPI Endpoints
- `GET /health` — Service & RAG index readiness check.
- `GET /api/v1/organizations` — List all relief providers and available supplies.
- `POST /api/v1/auth/login` — Role-based login (`beneficiary` or `aid_org`).
- `POST /api/v1/needs/text` — Submit a natural-language household request.
- `POST /api/v1/needs/audio` — Upload `.wav`/`.mp3`/`.m4a`/`.ogg` for local transcription & assessment.
- `POST /api/v1/needs/upload-csv` — Upload and validate a household requests CSV.
- `POST /api/v1/workflow/run` — Execute the full 5-node LangGraph workflow.
- `PATCH /api/v1/organizations/{org_id}/inventory` — Update inventory *(Aid Org only, `X-User-Role: aid_org`)*.
- `POST /api/v1/allocations/approve` — Approve/flag/reject a regional allocation *(Aid Org only)*.

---

## Limitations & Known Notes

- **Synthetic Data for Logistics/Inventory:** `Synthetic datasets/` are simulated for demonstration and testing; they do not represent live government/NGO inventories.
- **In-Memory Auth & Admin Updates:** Role-based login, inventory overrides, and approval decisions in `src/api.py` are stored in memory and reset when the backend restarts (no persistent database yet).
- **Offline Voice Transcription:** The first time `faster-whisper` runs, it downloads and caches the `tiny` model (~75 MB). Real-time microphone transcripts also use the browser's Web Speech API, which works best in Chrome/Edge.
- **Offline HuggingFace Check:** When offline, `SentenceTransformer` may take a few seconds checking the local cache unless `HF_HUB_OFFLINE=1` is set.
- **Decision-Support Only:** Allocations and priority scores are recommendations designed to assist human coordinators—they require human review and approval before real-world dispatch.
