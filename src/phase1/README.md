# Phase 1 - Data Foundation

Purpose: ingestion, preprocessing, feature generation, and storage outputs.

## Debug Scope
- `ingest.py`: dataset loading issues
- `preprocess.py`: schema/cleaning logic issues
- `storage.py`: CSV/SQLite write issues
- `pipeline.py`: orchestration flow issues
- `main.py`: phase runner

## Run In Isolation
From project root:

```bash
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path('src').resolve())); from phase1.main import main; main()"
```
