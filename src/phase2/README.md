# Phase 2 - Preference Capture and API Contract

Purpose: validate user request payloads, normalize preferences, and expose API contract.

## Debug Scope
- `schemas.py`: validation failures and schema constraints
- `normalize.py`: canonicalization/defaulting issues
- `api.py`: route wiring and response contract
- `main.py`: API runner

## Run In Isolation
From project root:

```bash
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path('src').resolve())); from phase2.main import main; main()"
```
