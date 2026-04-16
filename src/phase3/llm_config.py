"""Phase 3 preparation for Gemini configuration."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def load_gemini_api_key() -> str | None:
    """Load Gemini API key from .env for upcoming LLM phases.

    Search order:
    1) Existing environment variable
    2) Project root `.env`
    3) `src/.env` fallback
    """
    existing = os.getenv("GEMINI_API_KEY")
    if existing:
        return existing

    project_root = Path(__file__).resolve().parents[2]
    dotenv_candidates = [project_root / ".env", project_root / "src" / ".env"]
    for dotenv_path in dotenv_candidates:
        if dotenv_path.exists():
            load_dotenv(dotenv_path=dotenv_path, override=False)
            value = os.getenv("GEMINI_API_KEY")
            if value:
                return value
    return None
