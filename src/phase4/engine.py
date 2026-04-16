"""LLM ranking and explanation engine for Phase 4."""

from __future__ import annotations

import json
import time
from typing import Any

import requests

from phase2.schemas import UserPreference
from phase3.schemas import RecommendationCandidate
from phase4.schemas import LlmRecommendationItem

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
LLM_CANDIDATE_LIMIT = 12


def _candidate_payload(candidates: list[RecommendationCandidate], limit: int = 20) -> list[dict[str, Any]]:
    payload: list[dict[str, Any]] = []
    for candidate in candidates[:limit]:
        payload.append(
            {
                "id": candidate.id,
                "name": candidate.name,
                "city": candidate.city,
                "area": candidate.area,
                "cuisines": candidate.cuisines,
                "rating": candidate.rating,
                "avg_cost_for_two": candidate.avg_cost_for_two,
                "baseline_score": round(candidate.baseline_score, 4),
            }
        )
    return payload


def _build_prompt(preference: UserPreference, candidates: list[RecommendationCandidate]) -> str:
    data = {
        "user_preference": preference.model_dump(),
        "candidates": _candidate_payload(candidates, limit=LLM_CANDIDATE_LIMIT),
        "instructions": {
            "task": "Rank best restaurant candidates for the user and explain why.",
            "must_use_only_given_candidates": True,
            "output_format": {
                "summary": "short paragraph",
                "recommendations": [
                    {
                        "restaurant_id": "int",
                        "restaurant_name": "string",
                        "cuisine": "string",
                        "rating": "number",
                        "estimated_cost": "number or null",
                        "explanation": "string",
                    }
                ],
            },
            "constraints": [
                "Return valid JSON only, no markdown.",
                "Do not include restaurants not present in candidates.",
                "Return at most 5 recommendations.",
            ],
        },
    }
    return json.dumps(data, ensure_ascii=True)


def _safe_fallback(candidates: list[RecommendationCandidate]) -> tuple[str, list[LlmRecommendationItem]]:
    top = candidates[:5]
    items: list[LlmRecommendationItem] = []
    for row in top:
        items.append(
            LlmRecommendationItem(
                restaurant_id=row.id,
                restaurant_name=row.name,
                cuisine=", ".join(row.cuisines[:2]) if row.cuisines else "Mixed",
                rating=row.rating,
                estimated_cost=row.avg_cost_for_two,
                explanation=(
                    "Selected from top baseline-ranked candidates based on cuisine match, "
                    "rating, and budget fit."
                ),
            )
        )
    return "LLM unavailable, returning baseline-ranked recommendations.", _dedupe_llm_items(items)


def _dedupe_llm_items(items: list[LlmRecommendationItem], limit: int = 5) -> list[LlmRecommendationItem]:
    unique: list[LlmRecommendationItem] = []
    seen_ids: set[int] = set()
    seen_names: set[str] = set()
    for item in items:
        normalized_name = item.restaurant_name.strip().lower()
        if item.restaurant_id in seen_ids or normalized_name in seen_names:
            continue
        seen_ids.add(item.restaurant_id)
        seen_names.add(normalized_name)
        unique.append(item)
        if len(unique) >= limit:
            break
    return unique


def _parse_gemini_response(raw: dict[str, Any], candidate_ids: set[int]) -> tuple[str, list[LlmRecommendationItem]]:
    candidates = raw.get("candidates") or []
    if not candidates:
        raise ValueError("Gemini response missing candidates.")
    parts = ((candidates[0].get("content") or {}).get("parts") or [])
    if not parts:
        raise ValueError("Gemini response missing parts.")
    text = str(parts[0].get("text", "")).strip()
    if not text:
        raise ValueError("Gemini returned empty response text.")

    parsed = json.loads(text)
    summary = str(parsed.get("summary", "")).strip() or "Top recommendations generated."
    recs = parsed.get("recommendations", [])
    if not isinstance(recs, list):
        raise ValueError("Gemini recommendations payload is invalid.")

    items: list[LlmRecommendationItem] = []
    for rec in recs[:5]:
        rid = int(rec["restaurant_id"])
        if rid not in candidate_ids:
            continue
        items.append(
            LlmRecommendationItem(
                restaurant_id=rid,
                restaurant_name=str(rec.get("restaurant_name", "")),
                cuisine=str(rec.get("cuisine", "")),
                rating=float(rec.get("rating", 0)),
                estimated_cost=(float(rec["estimated_cost"]) if rec.get("estimated_cost") is not None else None),
                explanation=str(rec.get("explanation", "")),
            )
        )

    deduped = _dedupe_llm_items(items)
    return summary, deduped


def generate_llm_recommendations(
    preference: UserPreference,
    candidates: list[RecommendationCandidate],
    gemini_api_key: str | None,
) -> tuple[bool, str, str | None, str, list[LlmRecommendationItem]]:
    """Return LLM-backed recommendations, with safe fallback behavior."""
    if not candidates:
        return False, GEMINI_MODEL, "no_candidates", "No candidates available for LLM ranking.", []

    if not gemini_api_key:
        summary, items = _safe_fallback(candidates)
        return False, GEMINI_MODEL, "missing_api_key", summary, items

    prompt = _build_prompt(preference, candidates)
    url = GEMINI_URL.format(model=GEMINI_MODEL, key=gemini_api_key)
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    try:
        last_status: int | None = None
        for attempt in range(5):
            response = requests.post(url, json=payload, timeout=30)
            last_status = response.status_code
            if response.status_code == 200:
                summary, items = _parse_gemini_response(response.json(), {item.id for item in candidates})
                if not items:
                    fallback_summary, fallback_items = _safe_fallback(candidates)
                    merged_summary = f"{summary} {fallback_summary}"
                    return True, GEMINI_MODEL, "empty_llm_recommendations", merged_summary, fallback_items
                return True, GEMINI_MODEL, None, summary, items
            if response.status_code not in {429, 500, 502, 503, 504}:
                break
            time.sleep(2**attempt)

        summary, items = _safe_fallback(candidates)
        suffix = f" Gemini status={last_status}." if last_status is not None else ""
        reason = f"gemini_status_{last_status}" if last_status is not None else "gemini_unknown_error"
        return False, GEMINI_MODEL, reason, f"{summary}{suffix}", items
    except Exception:
        summary, items = _safe_fallback(candidates)
        return False, GEMINI_MODEL, "request_exception", summary, items
