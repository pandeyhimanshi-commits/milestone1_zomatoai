"""Schemas for Phase 4 LLM ranking output."""

from __future__ import annotations

from pydantic import BaseModel

from phase2.schemas import UserPreference
from phase3.schemas import RecommendationCandidate


class LlmRecommendationItem(BaseModel):
    restaurant_id: int
    restaurant_name: str
    cuisine: str
    rating: float
    estimated_cost: float | None
    explanation: str


class Phase4RecommendationResponse(BaseModel):
    preference: UserPreference
    normalization_notes: list[str]
    fallback_trace: list[str]
    candidate_count: int
    candidates: list[RecommendationCandidate]
    llm_model: str
    llm_used: bool
    fallback_reason: str | None = None
    llm_summary: str
    recommendations: list[LlmRecommendationItem]
