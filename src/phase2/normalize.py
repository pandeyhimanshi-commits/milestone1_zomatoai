"""Normalization helpers for user preferences."""

from __future__ import annotations

from phase2.schemas import RecommendationRequest, UserPreference

CITY_CANONICAL_MAP = {
    "bengaluru": "Bangalore",
    "bangalore": "Bangalore",
    "new delhi": "Delhi",
    "delhi ncr": "Delhi",
    "mumbai city": "Mumbai",
}


def _normalize_location(location: str) -> tuple[str, str | None]:
    key = location.strip().lower()
    if key in CITY_CANONICAL_MAP:
        canonical = CITY_CANONICAL_MAP[key]
        if canonical != location:
            return canonical, f"location canonicalized: '{location}' -> '{canonical}'"
        return canonical, None
    return location.title(), None


def _derive_budget(max_budget: float | None) -> str:
    if max_budget is None:
        return "medium"
    if max_budget <= 800:
        return "low"
    if max_budget <= 1800:
        return "medium"
    return "high"


def to_user_preference(request: RecommendationRequest) -> tuple[UserPreference, list[str]]:
    notes: list[str] = []
    location, location_note = _normalize_location(request.location)
    if location_note:
        notes.append(location_note)

    budget = request.budget if request.budget is not None else _derive_budget(request.max_budget)
    if request.budget is None:
        notes.append(f"budget inferred from max_budget={request.max_budget}: {budget}")

    cuisine = [item.title() for item in request.cuisine]
    min_rating = request.min_rating if request.min_rating is not None else 0.0
    if request.min_rating is None:
        notes.append("min_rating defaulted to 0.0")

    additional_preferences = (request.additional_preferences or "").strip()
    if not additional_preferences:
        additional_preferences = "none"
        notes.append("additional_preferences defaulted to 'none'")

    preference = UserPreference(
        location=location,
        budget=budget,
        max_budget=request.max_budget,
        cuisine=cuisine,
        min_rating=min_rating,
        additional_preferences=additional_preferences,
    )
    return preference, notes
