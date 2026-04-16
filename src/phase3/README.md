# Phase 3 - Retrieval and Candidate Generation

Purpose: produce a ranked candidate list before LLM reasoning.

## Implemented
- Rule-based hard filtering (location, minimum rating, budget band)
- Soft scoring for cuisine match and preference fit
- Baseline scoring formula:
  - `score = w1*cuisine_match + w2*rating_norm + w3*budget_fit + w4*preference_fit`
- Fallback strategy with trace:
  - strict filters
  - relax rating
  - ignore budget hard filter
  - relax rating further
- Gemini preparation:
  - loads `GEMINI_API_KEY` from `.env`

## Files
- `retrieval.py`: retrieval/scoring/fallback engine
- `schemas.py`: candidate and response schemas
- `llm_config.py`: `.env` Gemini key loader
- `main.py`: smoke test entrypoint
