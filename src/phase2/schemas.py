"""Pydantic schemas for Phase 2 API."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator, model_validator


class RecommendationRequest(BaseModel):
    location: str = Field(..., min_length=2, description="City or location name.")
    budget: str | None = Field(default=None, description="One of: low, medium, high.")
    max_budget: float | None = Field(default=None, ge=1, description="Optional numeric budget cap.")
    cuisine: list[str] = Field(default_factory=list, description="Preferred cuisines.")
    min_rating: float | None = Field(default=None, ge=0, le=5, description="Minimum rating expected.")
    additional_preferences: str | None = Field(default=None, description="Free-text extra preferences.")

    @field_validator("location")
    @classmethod
    def validate_location(cls, value: str) -> str:
        normalized = " ".join(value.split()).strip()
        if not normalized:
            raise ValueError("location cannot be empty.")
        return normalized

    @field_validator("cuisine")
    @classmethod
    def validate_cuisine(cls, value: list[str]) -> list[str]:
        cleaned = [" ".join(item.split()).strip() for item in value if item and item.strip()]
        if len(cleaned) != len(set(c.lower() for c in cleaned)):
            raise ValueError("cuisine contains duplicates.")
        return cleaned

    @field_validator("budget")
    @classmethod
    def validate_budget(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        aliases = {"cheap": "low", "affordable": "low", "moderate": "medium", "expensive": "high", "premium": "high"}
        normalized = aliases.get(normalized, normalized)
        if normalized not in {"low", "medium", "high"}:
            raise ValueError("budget must be one of: low, medium, high.")
        return normalized

    @model_validator(mode="after")
    def validate_budget_presence(self) -> "RecommendationRequest":
        if self.budget is None and self.max_budget is None:
            raise ValueError("Either budget or max_budget must be provided.")
        return self


class UserPreference(BaseModel):
    location: str
    budget: str
    max_budget: float | None = None
    cuisine: list[str]
    min_rating: float
    additional_preferences: str


class RecommendationContractResponse(BaseModel):
    preference: UserPreference
    normalization_notes: list[str]
    validation_status: str = "valid"
