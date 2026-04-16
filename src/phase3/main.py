"""Phase 3 executable entrypoint for retrieval smoke test."""

from phase2.schemas import UserPreference
from phase3.retrieval import retrieve_candidates
from phase3.llm_config import load_gemini_api_key

def main() -> None:
    gemini_key_present = bool(load_gemini_api_key())
    print(f"GEMINI_API_KEY loaded from .env: {gemini_key_present}")

    sample_preference = UserPreference(
        location="Bangalore",
        budget="medium",
        max_budget=1200,
        cuisine=["Italian", "Chinese"],
        min_rating=4.0,
        additional_preferences="family friendly quick service",
    )
    candidates, fallback_trace = retrieve_candidates(sample_preference)
    print("Fallback trace:", fallback_trace)
    print("Retrieved candidates:", len(candidates))
    if candidates:
        print("Top candidate:", candidates[0].model_dump())


if __name__ == "__main__":
    main()
