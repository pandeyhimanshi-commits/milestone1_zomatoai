# 5-Phase Architecture for the Zomato AI Recommender

This document translates the requirements in `docs/problemstatement.md` into a practical, phase-wise architecture for implementation.

## Phase 1: Data Foundation (Ingestion + Modeling)

### Goal
Build a clean, queryable restaurant data layer from the Hugging Face dataset.

### Core Components
- **Ingestion service** to pull dataset from `ManikaSaini/zomato-restaurant-recommendation`.
- **Data preprocessing pipeline** to:
  - Normalize city/location names
  - Standardize cuisine tags (split multi-cuisine fields)
  - Normalize budget/cost ranges
  - Convert ratings to numeric and handle missing values
- **Storage layer**:
  - Primary: `PostgreSQL` for filtering/sorting
  - Optional: `OpenSearch/Elasticsearch` for fuzzy location/cuisine matching

### Suggested Data Model
- `restaurants(id, name, city, area, cuisines[], avg_cost_for_two, rating, votes, attributes_json, source_updated_at)`
- `restaurant_features(restaurant_id, family_friendly, quick_service, veg_friendly, ...)`
- `etl_runs(run_id, status, row_count, started_at, ended_at)`

### Deliverables
- Cleaned and normalized restaurant master table
- Data quality report (duplicates, nulls, outliers)
- Scheduled refresh workflow (daily/weekly)

---

## Phase 2: Preference Capture + API Contract

### Goal
Define and validate user input in a stable contract for downstream ranking.

### Core Components
- **Frontend input module** collecting:
  - Location
  - Budget (`low`, `medium`, `high`, optional numeric max)
  - Cuisine(s)
  - Minimum rating
  - Additional preferences (e.g., family-friendly, quick service)
- **Validation + normalization layer**:
  - Schema validation (`Pydantic`/`Zod`)
  - Canonicalization (`Bangalore` vs `Bengaluru`)
  - Preference expansion (`cheap` -> low budget)

### API Contract (Example)
`POST /recommendations`

```json
{
  "location": "Bangalore",
  "budget": "medium",
  "cuisine": ["Italian"],
  "min_rating": 4.0,
  "additional_preferences": "family-friendly with quick service"
}
```

### Deliverables
- Standard `UserPreference` object
- Validated/canonicalized input payload
- User-friendly error handling for invalid input

---

## Phase 3: Retrieval + Candidate Generation (Non-LLM Layer)

### Goal
Reduce full dataset to high-quality candidates before LLM reasoning.

### Core Components
- **Rule/filter engine**:
  - Hard filters: location, minimum rating, budget band
  - Soft filters: cuisine similarity, additional preference matches
- **Baseline scoring module**:
  - `score = w1*cuisine_match + w2*rating + w3*budget_fit + w4*preference_fit`
- **Candidate selector**:
  - Select top `N` (typically 20-50) restaurants for LLM step
- **Fallback strategy**:
  - If too few matches, gradually relax constraints in a fixed order
- **LLM integration preparation (Gemini)**:
  - Use Google Gemini as the target LLM provider for downstream ranking/explanations
  - Load API credentials from a `.env` file (for example, `GEMINI_API_KEY`)
  - Keep `.env` out of version control and expose only non-secret config in code

### Why This Matters
- Reduces token usage and LLM cost
- Improves response latency
- Increases recommendation reliability by grounding model inputs

### Deliverables
- Ranked candidate set with structured metadata
- Filter-relaxation trace for explainability/debugging

---

## Phase 4: LLM Recommendation Engine (Ranking + Explanation)

### Goal
Use an LLM to produce personalized, human-like recommendations with reasons.

### Core Components
- **Prompt builder**:
  - User preferences summary
  - Candidate restaurant data
  - Strict instructions to avoid hallucinations
  - Output schema definition
- **LLM orchestration service**:
  - Retry/timeout handling
  - Token limits
  - Controlled output format (JSON schema)
- **Post-processing + validation**:
  - Parse and validate JSON
  - Ensure all suggested restaurants exist in candidate input
  - Attach confidence and reasoning tags

### Output Schema (Recommended)
- `restaurant_name`
- `cuisine`
- `rating`
- `estimated_cost`
- `explanation`

### Deliverables
- Top `K` recommendation list (e.g., 5-10)
- Explanation per recommendation
- Optional summary paragraph for user readability

### Implementation Order Note
- Implement **backend first** in Phase 4 (prompting, Gemini orchestration, parsing, API response contract).
- Implement **frontend later** in Phase 5 (UI cards, summaries, feedback capture, and user experience polish).

---

## Phase 5: Presentation, Monitoring, and Continuous Improvement

### Goal
Deliver user-friendly output and continuously improve recommendation quality.

### Core Components
- **UI results layer**:
  - Cards showing name, cuisine, rating, cost, and AI explanation
  - Fit indicators (budget fit, rating fit, cuisine fit)
- **Feedback capture**:
  - Like/dislike, save, click-through actions
  - Session-linked feedback storage for learning loops
- **Observability**:
  - Stage-wise latency (retrieval vs LLM)
  - LLM token and cost tracking
  - No-result and fallback rates
  - Acceptance/conversion metrics
- **Evaluation framework**:
  - Offline metrics: precision@k, diversity, coverage
  - Online A/B tests: prompt and ranking strategy iterations

### Deliverables
- Production-grade recommendations API + UI display
- Monitoring dashboard and alerting basics
- Iterative quality and cost optimization process

---

## End-to-End Runtime Flow

1. User submits preferences.
2. API validates and normalizes input.
3. Retrieval engine filters and scores candidates.
4. LLM ranks candidates and generates explanations.
5. UI renders top recommendations.
6. User feedback is logged for future tuning.

---

## Suggested Initial Tech Stack

- **Backend**: Python + `FastAPI`
- **Data processing**: `pandas` + scheduled jobs (`Prefect`/`Airflow` optional)
- **Database**: `PostgreSQL`
- **LLM orchestration**: provider SDK wrapped behind a recommendation service
- **Frontend**: React / Next.js
- **Monitoring**: basic cloud logging first, then Prometheus + Grafana

---

## Deployment

### Overview
- **Backend** is deployed on **Streamlit** (Streamlit Community Cloud or a self-hosted Streamlit server), exposing the recommendation workflow as a Streamlit app and any callable surfaces the app needs (for example, internal API helpers invoked from the same process).
- **Frontend** is deployed on **Vercel**, hosting the Next.js/React UI with production builds, preview deployments, and edge-friendly static assets.

### Backend (Streamlit)
- Package the Python app with a clear entrypoint (for example, `streamlit run app.py`) and pinned dependencies.
- Configure **secrets** in the Streamlit deployment UI (or equivalent) for `GEMINI_API_KEY`, database URLs, and other credentials—never commit secrets to the repo.
- If the frontend calls the backend over HTTP, expose a **stable base URL** after deploy and document CORS or allowed origins if you add separate HTTP endpoints later.

### Frontend (Vercel)
- Connect the Git repository to Vercel and set the project root to the frontend app directory if the monorepo layout requires it.
- Define **environment variables** in Vercel (for example, public API base URL or feature flags) so the UI can reach the Streamlit-deployed backend where applicable.
- Use Vercel **preview deployments** for branches/PRs; promote the production deployment from the main branch when ready.

### Cross-cutting
- Keep **environment parity** between local `.env` and hosted secrets so behavior matches staging and production.
- Monitor Streamlit app restarts, cold starts, and LLM latency; use Vercel analytics or logging for frontend errors and Core Web Vitals as needed.
