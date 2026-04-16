# Phase 4 - LLM Recommendation Engine

Status: implemented (backend).

Use this phase folder for:
- Prompt building
- LLM orchestration
- Output parsing and validation

## Implemented
- Gemini (`gemini-2.5-flash`) backend ranking over Phase 3 candidates
- Explanation generation for top recommendations
- Strict candidate grounding (only IDs from candidate list are accepted)
- Safe fallback to baseline-ranked candidates if LLM fails

## Files
- `engine.py`: prompt generation, Gemini call, parsing, fallback
- `schemas.py`: Phase 4 response schema
- `main.py`: smoke test runner
