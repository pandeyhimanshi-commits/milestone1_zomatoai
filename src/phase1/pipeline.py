"""Orchestration for Phase 1 data foundation pipeline."""

from __future__ import annotations

from phase1.config import DEFAULT_CONFIG, Phase1Config
from phase1.ingest import load_zomato_dataset
from phase1.preprocess import generate_quality_report, preprocess_restaurants
from phase1.storage import write_csv, write_json, write_sqlite_tables


def run_phase1_pipeline(config: Phase1Config = DEFAULT_CONFIG) -> None:
    raw_df = load_zomato_dataset(config.dataset_name)
    write_csv(raw_df, config.raw_csv)

    cleaned_df, features_df = preprocess_restaurants(raw_df)
    quality_report = generate_quality_report(raw_df, cleaned_df)

    write_csv(cleaned_df, config.cleaned_csv)
    write_csv(features_df, config.features_csv)
    write_json(quality_report, config.quality_report_json)
    write_sqlite_tables(
        db_path=config.sqlite_db_path,
        restaurants_df=cleaned_df,
        features_df=features_df,
        etl_status="success",
        row_count=len(cleaned_df),
    )
