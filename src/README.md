# Source Layout by Phase

Each phase is isolated in its own package so bugs can be traced and fixed independently.

- `phase1/` - data ingestion and preprocessing
- `phase2/` - input contract and API validation
- `phase3/` - retrieval and candidate generation
- `phase4/` - LLM ranking and explanations (backend implemented)
- `phase5/` - presentation and monitoring (placeholder)

Each phase contains:
- `main.py` entrypoint
- module files for that phase
- local `README.md` with debug scope
