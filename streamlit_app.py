"""Streamlit entrypoint for the Zomato AI recommender (Streamlit Community Cloud or self-hosted).

Set secrets in the Streamlit Cloud UI or `.streamlit/secrets.toml` (local, not committed):
- `GEMINI_API_KEY` — Google Gemini API key
- `ZOMATO_SQLITE_PATH` — optional absolute path to `zomato_phase1.db` if not at `data/zomato_phase1.db`
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

os.chdir(REPO_ROOT)

import streamlit as st


def _hydrate_env_from_streamlit_secrets() -> None:
    try:
        secrets = st.secrets
    except (RuntimeError, FileNotFoundError):
        return
    for key in ("GEMINI_API_KEY", "ZOMATO_SQLITE_PATH"):
        if key in secrets:
            os.environ[key] = str(secrets[key])


from phase2.api import _load_bangalore_localities
from phase2.normalize import to_user_preference
from phase2.schemas import RecommendationRequest
from paths import default_sqlite_db_path
from phase3.llm_config import load_gemini_api_key
from phase3.retrieval import retrieve_candidates
from phase4.engine import generate_llm_recommendations

_CUISINES = [
    "Any cuisine",
    "North Indian",
    "Chinese",
    "Italian",
    "Mughlai",
    "South Indian",
    "Fast Food",
    "Biryani",
    "Street Food",
    "Cafe",
    "Desserts",
]

_RATING_OPTIONS = [3.5, 3.8, 4.0, 4.2, 4.5]


def _query_param(key: str) -> str | None:
    """Read a single value from the URL query string (e.g. opened from the Vercel site)."""
    try:
        qp = st.query_params
    except Exception:
        return None
    if key not in qp:
        return None
    raw = qp[key]
    if isinstance(raw, list):
        text = raw[0] if raw else ""
    else:
        text = str(raw)
    text = text.strip()
    return text or None


def _locality_index(localities: list[str], preferred: str | None) -> int:
    if preferred and preferred in localities:
        return localities.index(preferred)
    return 0


def _cuisine_index(preferred: str | None) -> int:
    if preferred:
        for i, label in enumerate(_CUISINES):
            if label.lower() == preferred.strip().lower():
                return i
    return 0


def _budget_default() -> int:
    raw = _query_param("max_budget")
    if not raw:
        return 1000
    try:
        return max(100, int(float(raw)))
    except ValueError:
        return 1000


def _rating_default() -> float:
    raw = _query_param("min_rating")
    if not raw:
        return 3.8
    try:
        v = float(raw)
    except ValueError:
        return 3.8
    return min(_RATING_OPTIONS, key=lambda r: abs(r - v))


def main() -> None:
    st.set_page_config(page_title="Zomato AI Recommender", layout="centered")
    _hydrate_env_from_streamlit_secrets()
    st.title("Zomato AI Recommender")

    db_path = default_sqlite_db_path()
    if not db_path.exists():
        st.warning(
            f"Database not found at `{db_path}`. Run Phase 1 to build `data/zomato_phase1.db`, "
            "or set the `ZOMATO_SQLITE_PATH` environment variable / Streamlit secret to your SQLite file."
        )

    localities = _load_bangalore_localities()
    loc_idx = _locality_index(localities, _query_param("location"))
    cuisine_idx = _cuisine_index(_query_param("cuisine"))
    prefs_default = _query_param("prefs") or ""
    query_default = _query_param("query") or ""

    with st.form("recommendations"):
        st.subheader("Your preferences")
        location = st.selectbox("Locality", options=localities, index=min(loc_idx, len(localities) - 1))
        cuisine_display = st.selectbox("Cuisine", options=_CUISINES, index=min(cuisine_idx, len(_CUISINES) - 1))
        max_budget = st.number_input("Budget (max INR for two)", min_value=100, value=_budget_default(), step=50)
        min_rating = st.select_slider("Minimum rating", options=_RATING_OPTIONS, value=_rating_default())
        prefs = st.text_input("Specific cravings", placeholder="e.g. Biryani, butter chicken", value=prefs_default)
        query = st.text_input("What are you craving?", placeholder="Tell us what sounds good...", value=query_default)
        submitted = st.form_submit_button("Get recommendations", type="primary")

    if not submitted:
        return

    cuisine_list: list[str] = []
    if cuisine_display and cuisine_display != "Any cuisine":
        cuisine_list = [cuisine_display]

    additional = (prefs or query or "").strip() or None

    try:
        request = RecommendationRequest(
            location=location,
            max_budget=float(max_budget),
            cuisine=cuisine_list,
            min_rating=float(min_rating),
            additional_preferences=additional,
        )
    except Exception as exc:
        st.error(f"Invalid input: {exc}")
        return

    with st.spinner("Retrieving candidates and generating recommendations..."):
        preference, normalization_notes = to_user_preference(request)
        candidates, fallback_trace = retrieve_candidates(preference)
        llm_used, llm_model, fallback_reason, summary, recommendations = generate_llm_recommendations(
            preference=preference,
            candidates=candidates,
            gemini_api_key=load_gemini_api_key(),
        )

    st.subheader("Summary")
    st.write(summary or "—")

    st.subheader("Top picks")
    if not recommendations:
        st.info("No recommendations returned. Try relaxing budget or cuisine filters.")
    else:
        for idx, rec in enumerate(recommendations, start=1):
            with st.container():
                st.markdown(f"**{idx}. {rec.restaurant_name}**")
                cost = rec.estimated_cost if rec.estimated_cost is not None else "NA"
                st.caption(f"Rating {rec.rating} · Cost {cost} · {rec.cuisine}")
                st.write(rec.explanation)
                st.divider()

    with st.expander("Diagnostics"):
        st.write(f"**LLM used:** {llm_used} · **Model:** {llm_model}")
        if fallback_reason:
            st.write(f"**Fallback reason:** {fallback_reason}")
        st.write(f"**Candidates:** {len(candidates)}")
        st.json({"normalization_notes": normalization_notes, "fallback_trace": fallback_trace})


main()
