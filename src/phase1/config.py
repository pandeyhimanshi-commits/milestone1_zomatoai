"""Configuration values for Phase 1 ingestion and preprocessing."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Phase1Config:
    dataset_name: str = "ManikaSaini/zomato-restaurant-recommendation"
    data_dir: Path = Path("data")
    raw_csv: Path = Path("data/raw/restaurants_raw.csv")
    cleaned_csv: Path = Path("data/processed/restaurants_cleaned.csv")
    features_csv: Path = Path("data/processed/restaurant_features.csv")
    quality_report_json: Path = Path("data/reports/data_quality_report.json")
    sqlite_db_path: Path = Path("data/zomato_phase1.db")


DEFAULT_CONFIG = Phase1Config()
