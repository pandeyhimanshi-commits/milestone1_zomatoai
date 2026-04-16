# Zomato AI - Phase 1 to Phase 4 (Backend)

Repository: [milestone1_zomatoai](https://github.com/pandeyhimanshi-commits/milestone1_zomatoai)

This repository currently implements **Phase 1 to Phase 4 backend** from `docs/archecture.md`:
- Dataset ingestion from Hugging Face
- Preprocessing and normalization
- Feature extraction
- Data quality report generation
- Storage in CSV + SQLite tables
- Preference capture API contract (`POST /recommendations`)
- Input validation, canonicalization, and defaulting
- Retrieval + candidate generation with fallback trace
- Baseline scoring for pre-LLM ranking
- Gemini LLM ranking and explanation generation

## Setup

```bash
pip install -r requirements.txt
```

## Run Phase 1 Pipeline

```bash
python scripts/run_phase1.py
```

## Run Phase 2 API

```bash
python scripts/run_api.py
```

Open API docs:
- `http://127.0.0.1:8000/docs`
- Basic UI for end-to-end testing: `http://127.0.0.1:8000/`

## Run Phase 3 Retrieval Smoke Test

```bash
python scripts/run_phase3.py
```

## Run Phase 4 LLM Smoke Test

```bash
python scripts/run_phase4.py
```

## Streamlit app

```bash
streamlit run streamlit_app.py
```

## Frontend (Next.js)

See `frontend/README.md`.

```bash
cd frontend && npm install && npm run dev
```

### Deploy on Vercel

1. Import the repo and set the project **Root Directory** to `frontend`.
2. Add **Environment variables** (Production):
   - `NEXT_PUBLIC_STREAMLIT_APP_URL` = your Streamlit URL (e.g. `https://milestone1zomatoai-….streamlit.app`) — no trailing slash.
   - Optionally `BACKEND_URL` = FastAPI base URL **only** if you run the Python API somewhere; do **not** point this at `streamlit.app`.
3. Deploy. The landing form opens Streamlit in a new tab with prefilled query parameters; the Streamlit app reads them for defaults.

Copy `frontend/.env.example` as a checklist for local vs hosted vars.

## Phase-wise Source Organization

- `src/phase1`: implemented
- `src/phase2`: implemented
- `src/phase3`: implemented
- `src/phase4`: implemented (backend)
- `src/phase5`: placeholder scaffold

Each phase has its own `main.py` and local `README.md` so failures can be isolated quickly.

## Outputs

- `data/raw/restaurants_raw.csv` (not in Git: file is large; run Phase 1 to download from Hugging Face)
- `data/processed/restaurants_cleaned.csv`
- `data/processed/restaurant_features.csv`
- `data/reports/data_quality_report.json`
- `data/zomato_phase1.db`

## SQLite Tables

- `restaurants`
- `restaurant_features`
- `etl_runs`
