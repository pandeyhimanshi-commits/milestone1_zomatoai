"""Schemas for Phase 3 retrieval and candidate generation."""

from __future__ import annotations

from pydantic import BaseModel

from phase2.schemas import UserPreference


class RecommendationCandidate(BaseModel):
    id: int
    name: str
    city: str
    area: str
    cuisines: list[str]
    avg_cost_for_two: float | None
    budget_band: str
    rating: float
    votes: int
    cuisine_match: float
    budget_fit: float
    preference_fit: float
    baseline_score: float


class Phase3RecommendationResponse(BaseModel):
    preference: UserPreference
    normalization_notes: list[str]
    fallback_trace: list[str]
    candidate_count: int
    candidates: list[RecommendationCandidate]
