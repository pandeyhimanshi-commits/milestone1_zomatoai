"""Run Phase 4 LLM ranking smoke test."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from phase4.main import main  # noqa: E402


if __name__ == "__main__":
    main()
