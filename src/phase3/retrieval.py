"""Retrieval and candidate generation engine for Phase 3."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from paths import default_sqlite_db_path
from phase2.schemas import UserPreference
from phase3.schemas import RecommendationCandidate


@dataclass(frozen=True)
class RetrievalConfig:
    sqlite_db_path: Path = field(default_factory=default_sqlite_db_path)
    target_candidates: int = 20
    max_candidates: int = 50
    weights: tuple[float, float, float, float] = (0.35, 0.35, 0.2, 0.1)


def _load_restaurants(db_path: Path) -> pd.DataFrame:
    with sqlite3.connect(db_path) as connection:
        restaurants = pd.read_sql_query("SELECT * FROM restaurants", connection)
        features = pd.read_sql_query("SELECT * FROM restaurant_features", connection)

    merged = restaurants.merge(features, left_on="id", right_on="restaurant_id", how="left")
    for column in ["family_friendly", "quick_service", "veg_friendly"]:
        if column not in merged:
            merged[column] = False
        merged[column] = merged[column].fillna(False).astype(bool)
    return merged


def _cuisine_tokens(cuisines: str) -> set[str]:
    if not cuisines:
        return set()
    return {token.strip().lower() for token in cuisines.split(",") if token.strip()}


def _preference_keywords(text: str) -> set[str]:
    return {token for token in re.split(r"[^a-zA-Z]+", text.lower()) if token}


def _compute_scores(df: pd.DataFrame, preference: UserPreference, weights: tuple[float, float, float, float]) -> pd.DataFrame:
    requested_cuisines = {item.lower() for item in preference.cuisine}
    pref_tokens = _preference_keywords(preference.additional_preferences)

    def cuisine_match(cuisines: str) -> float:
        if not requested_cuisines:
            return 1.0
        available = _cuisine_tokens(cuisines)
        if not available:
            return 0.0
        return len(requested_cuisines & available) / len(requested_cuisines)

    def preference_fit(row: pd.Series) -> float:
        score = 0.0
        if "family" in pref_tokens and row.get("family_friendly", False):
            score += 0.5
        if ("quick" in pref_tokens or "fast" in pref_tokens) and row.get("quick_service", False):
            score += 0.3
        if "veg" in pref_tokens and row.get("veg_friendly", False):
            score += 0.2
        return min(score, 1.0) if pref_tokens else 1.0

    df = df.copy()
    df["cuisine_match"] = df["cuisines"].fillna("").map(cuisine_match)
    if preference.max_budget is not None:
        # Exact-budget mode: closer/lower cost gets higher fit, over-budget gets 0.
        numeric_cost = df["avg_cost_for_two"]
        within_budget = numeric_cost.notna() & (numeric_cost <= preference.max_budget)
        closeness = ((preference.max_budget - numeric_cost.clip(upper=preference.max_budget)) / preference.max_budget).fillna(0)
        df["budget_fit"] = (within_budget.astype(float) * (0.5 + 0.5 * closeness)).clip(lower=0, upper=1)
    else:
        df["budget_fit"] = (df["budget_band"].str.lower() == preference.budget.lower()).astype(float)
    df["preference_fit"] = df.apply(preference_fit, axis=1)
    df["rating_norm"] = (df["rating"].fillna(0).clip(lower=0, upper=5)) / 5.0

    w1, w2, w3, w4 = weights
    df["baseline_score"] = (
        (w1 * df["cuisine_match"]) + (w2 * df["rating_norm"]) + (w3 * df["budget_fit"]) + (w4 * df["preference_fit"])
    )
    return df


def _apply_hard_filters(df: pd.DataFrame, preference: UserPreference, enforce_budget: bool, min_rating: float) -> pd.DataFrame:
    location = preference.location.lower().strip()
    city_series = df["city"].fillna("").str.lower()
    area_series = df["area"].fillna("").str.lower()

    exact_mask = (city_series == location) | (area_series == location)
    contains_mask = city_series.str.contains(location, regex=False) | area_series.str.contains(location, regex=False)
    location_mask = exact_mask if exact_mask.any() else contains_mask

    filtered = df[location_mask]
    filtered = filtered[filtered["rating"] >= min_rating]
    if enforce_budget:
        if preference.max_budget is not None:
            filtered = filtered[filtered["avg_cost_for_two"].notna() & (filtered["avg_cost_for_two"] <= preference.max_budget)]
        else:
            filtered = filtered[filtered["budget_band"].str.lower() == preference.budget.lower()]
    return filtered


def _apply_global_fallback(df: pd.DataFrame, preference: UserPreference) -> pd.DataFrame:
    fallback = df[df["rating"] >= max(0.0, preference.min_rating - 1.0)]
    return fallback


def _to_candidates(df: pd.DataFrame, max_candidates: int) -> list[RecommendationCandidate]:
    ranked_df = df.sort_values(["baseline_score", "rating", "votes"], ascending=[False, False, False])
    result: list[RecommendationCandidate] = []
    seen_keys: set[tuple[str, str, str]] = set()

    for row in ranked_df.to_dict(orient="records"):
        dedupe_key = (
            str(row.get("name", "")).strip().lower(),
            str(row.get("area", "")).strip().lower(),
            str(row.get("city", "")).strip().lower(),
        )
        if dedupe_key in seen_keys:
            continue
        seen_keys.add(dedupe_key)

        result.append(
            RecommendationCandidate(
                id=int(row["id"]),
                name=str(row["name"]),
                city=str(row["city"]),
                area=str(row.get("area", "")),
                cuisines=[item.strip() for item in str(row.get("cuisines", "")).split(",") if item.strip()],
                avg_cost_for_two=float(row["avg_cost_for_two"]) if pd.notna(row["avg_cost_for_two"]) else None,
                budget_band=str(row.get("budget_band", "")),
                rating=float(row["rating"]),
                votes=int(row.get("votes", 0)),
                cuisine_match=float(row["cuisine_match"]),
                budget_fit=float(row["budget_fit"]),
                preference_fit=float(row["preference_fit"]),
                baseline_score=float(row["baseline_score"]),
            )
        )
        if len(result) >= max_candidates:
            break
    return result


def retrieve_candidates(
    preference: UserPreference,
    config: RetrievalConfig | None = None,
) -> tuple[list[RecommendationCandidate], list[str]]:
    cfg = config or RetrievalConfig()
    all_rows = _load_restaurants(cfg.sqlite_db_path)
    scored = _compute_scores(all_rows, preference, cfg.weights)

    fallback_trace: list[str] = []
    attempts = [
        ("strict filters", True, preference.min_rating),
        ("relax rating by 0.3", True, max(0.0, preference.min_rating - 0.3)),
        ("ignore budget hard filter", False, max(0.0, preference.min_rating - 0.3)),
        ("relax rating by 0.8 and ignore budget", False, max(0.0, preference.min_rating - 0.8)),
    ]

    selected = pd.DataFrame()
    for label, enforce_budget, min_rating in attempts:
        candidate_df = _apply_hard_filters(scored, preference, enforce_budget=enforce_budget, min_rating=min_rating)
        fallback_trace.append(f"{label}: {len(candidate_df)} candidates")
        selected = candidate_df
        if len(candidate_df) >= cfg.target_candidates:
            break

    if len(selected) == 0:
        selected = _apply_global_fallback(scored, preference)
        fallback_trace.append(f"global fallback (ignore location): {len(selected)} candidates")

    candidates = _to_candidates(selected, cfg.max_candidates)
    return candidates, fallback_trace
