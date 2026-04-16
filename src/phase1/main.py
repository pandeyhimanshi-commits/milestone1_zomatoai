"""Phase 1 executable entrypoint."""

from phase1.pipeline import run_phase1_pipeline


def main() -> None:
    run_phase1_pipeline()
    print("Phase 1 pipeline completed successfully.")


if __name__ == "__main__":
    main()
