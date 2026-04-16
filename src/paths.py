"""Repository-relative paths for data artifacts."""

from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    """Project root (parent of `src/`)."""
    return Path(__file__).resolve().parent.parent


def default_sqlite_db_path() -> Path:
    """SQLite DB for Phase 3 retrieval; override with env `ZOMATO_SQLITE_PATH`."""
    override = os.getenv("ZOMATO_SQLITE_PATH")
    if override:
        return Path(override)
    return repo_root() / "data" / "zomato_phase1.db"
