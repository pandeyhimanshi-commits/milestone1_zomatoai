"""Phase 4 executable entrypoint for LLM ranking smoke test."""

from phase2.schemas import UserPreference
from phase3.llm_config import load_gemini_api_key
from phase3.retrieval import retrieve_candidates
from phase4.engine import generate_llm_recommendations

def main() -> None:
    preference = UserPreference(
        location="Banashankari",
        budget="medium",
        max_budget=1200,
        cuisine=["Italian", "Chinese"],
        min_rating=3.8,
        additional_preferences="family friendly quick service",
    )
    candidates, fallback_trace = retrieve_candidates(preference)
    llm_used, llm_model, fallback_reason, summary, recommendations = generate_llm_recommendations(
        preference=preference,
        candidates=candidates,
        gemini_api_key=load_gemini_api_key(),
    )
    print("Fallback trace:", fallback_trace)
    print("LLM used:", llm_used)
    print("Model:", llm_model)
    print("Fallback reason:", fallback_reason)
    print("Summary:", summary)
    print("Recommendations count:", len(recommendations))
    if recommendations:
        print("Top recommendation:", recommendations[0].model_dump())


if __name__ == "__main__":
    main()
