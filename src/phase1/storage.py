"""Persistence helpers for Phase 1 ETL outputs."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd


def ensure_output_dirs(paths: list[Path]) -> None:
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def write_json(data: dict[str, object], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def write_sqlite_tables(
    db_path: Path,
    restaurants_df: pd.DataFrame,
    features_df: pd.DataFrame,
    etl_status: str,
    row_count: int,
) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        restaurants_df.to_sql("restaurants", connection, if_exists="replace", index=False)
        features_df.to_sql("restaurant_features", connection, if_exists="replace", index=False)
        _upsert_etl_run(connection, etl_status, row_count)


def _upsert_etl_run(connection: sqlite3.Connection, status: str, row_count: int) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS etl_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            status TEXT NOT NULL,
            row_count INTEGER NOT NULL,
            started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            ended_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        """
        INSERT INTO etl_runs (status, row_count, started_at, ended_at)
        VALUES (?, ?, datetime('now'), datetime('now'))
        """,
        (status, row_count),
    )
    connection.commit()
