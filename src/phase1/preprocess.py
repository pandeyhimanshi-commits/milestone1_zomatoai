"""Preprocessing and feature engineering for Phase 1."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Iterable

import pandas as pd


def _normalized_column_map(columns: Iterable[str]) -> dict[str, str]:
    return {re.sub(r"[^a-z0-9]+", "", col.lower()): col for col in columns}


def _pick_column(columns: Iterable[str], candidates: list[str], required: bool = False) -> str | None:
    normalized = _normalized_column_map(columns)
    for candidate in candidates:
        key = re.sub(r"[^a-z0-9]+", "", candidate.lower())
        if key in normalized:
            return normalized[key]
    if required:
        raise ValueError(f"Missing required column. Tried: {candidates}")
    return None


def _to_float(value: object) -> float | None:
    if pd.isna(value):
        return None
    match = re.search(r"\d+(?:\.\d+)?", str(value))
    if not match:
        return None
    try:
        return float(match.group(0))
    except ValueError:
        return None


def _normalize_budget(cost_for_two: float | None) -> str:
    if cost_for_two is None:
        return "unknown"
    if cost_for_two <= 800:
        return "low"
    if cost_for_two <= 1800:
        return "medium"
    return "high"


def _normalize_text(value: object) -> str:
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().split())


def _extract_cuisine_list(value: object) -> list[str]:
    text = _normalize_text(value)
    if not text:
        return []
    parts = [item.strip().title() for item in text.split(",") if item.strip()]
    return sorted(set(parts))


def preprocess_restaurants(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return cleaned restaurants table and derived restaurant features table."""
    name_col = _pick_column(raw_df.columns, ["restaurant_name", "name"], required=True)
    city_col = _pick_column(raw_df.columns, ["city", "listed_in(city)", "location", "locality"], required=True)
    area_col = _pick_column(raw_df.columns, ["area", "locality", "suburb", "location"])
    cuisine_col = _pick_column(raw_df.columns, ["cuisines", "cuisine"], required=True)
    cost_col = _pick_column(
        raw_df.columns,
        ["average_cost_for_two", "cost_for_two", "price_for_two", "approx_cost(for two people)"],
        required=True,
    )
    rating_col = _pick_column(raw_df.columns, ["aggregate_rating", "rating", "rate"], required=True)
    votes_col = _pick_column(raw_df.columns, ["votes", "rating_votes"])
    attrs_col = _pick_column(raw_df.columns, ["highlights", "features", "additional_preferences"])

    df = raw_df.copy()
    df["name"] = df[name_col].map(_normalize_text)
    df["city"] = df[city_col].map(_normalize_text).str.title()
    df["area"] = df[area_col].map(_normalize_text).str.title() if area_col else ""
    df["cuisines"] = df[cuisine_col].map(_extract_cuisine_list)
    df["avg_cost_for_two"] = df[cost_col].map(_to_float)
    df["rating"] = df[rating_col].map(_to_float)
    df["votes"] = df[votes_col].map(_to_float).fillna(0).astype(int) if votes_col else 0
    df["attributes_raw"] = df[attrs_col].map(_normalize_text) if attrs_col else ""

    df = df[(df["name"] != "") & (df["city"] != "")]
    df = df.drop_duplicates(subset=["name", "city", "area", "avg_cost_for_two", "rating"])
    df = df[df["rating"].notna()]

    cleaned = pd.DataFrame(
        {
            "id": range(1, len(df) + 1),
            "name": df["name"].values,
            "city": df["city"].values,
            "area": df["area"].values,
            "cuisines": df["cuisines"].map(lambda x: ",".join(x)).values,
            "avg_cost_for_two": df["avg_cost_for_two"].values,
            "budget_band": df["avg_cost_for_two"].map(_normalize_budget).values,
            "rating": df["rating"].values,
            "votes": df["votes"].values,
            "attributes_json": df["attributes_raw"].values,
            "source_updated_at": datetime.now(timezone.utc).isoformat(),
        }
    )

    features = pd.DataFrame(
        {
            "restaurant_id": cleaned["id"],
            "family_friendly": cleaned["attributes_json"].str.contains("family", case=False, na=False),
            "quick_service": cleaned["attributes_json"].str.contains("quick|fast", case=False, na=False),
            "veg_friendly": cleaned["attributes_json"].str.contains("veg", case=False, na=False),
        }
    )

    return cleaned, features


def generate_quality_report(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> dict[str, object]:
    """Produce a compact quality report for ETL visibility."""
    return {
        "raw_row_count": int(len(raw_df)),
        "cleaned_row_count": int(len(cleaned_df)),
        "dropped_rows": int(len(raw_df) - len(cleaned_df)),
        "null_rating_count": int(cleaned_df["rating"].isna().sum()),
        "null_cost_count": int(cleaned_df["avg_cost_for_two"].isna().sum()),
        "distinct_cities": int(cleaned_df["city"].nunique()),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
