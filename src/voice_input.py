"""Free local voice-to-text transcription helper (no paid APIs)."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional, Tuple


def transcribe_audio_bytes(audio_bytes: bytes, suffix: str = ".wav") -> Tuple[str, Optional[str]]:
    """
    Attempt local offline transcription using faster-whisper or SpeechRecognition.
    Returns (transcript_text, warning_message_or_None).
    """
    if not audio_bytes:
        return "", "No audio data received."

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(audio_bytes)
        tmp_path = Path(tmp.name)

    try:
        try:
            from faster_whisper import WhisperModel  # type: ignore

            model = WhisperModel("tiny", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(str(tmp_path))
            text = " ".join(seg.text.strip() for seg in segments).strip()
            if text:
                return text, None
        except ImportError:
            pass
        except Exception as exc:
            return "", f"Local Whisper transcription failed: {exc}"

        try:
            import speech_recognition as sr  # type: ignore

            recognizer = sr.Recognizer()
            with sr.AudioFile(str(tmp_path)) as source:
                audio_data = recognizer.record(source)
            text = recognizer.recognize_sphinx(audio_data)
            return text.strip(), None
        except ImportError:
            return (
                "",
                "Audio recorded! Install `faster-whisper` (free local model) for automatic offline transcription, or type/edit the transcript below.",
            )
        except Exception as exc:
            return "", f"Offline speech recognition could not transcribe audio: {exc}"
    finally:
        tmp_path.unlink(missing_ok=True)
