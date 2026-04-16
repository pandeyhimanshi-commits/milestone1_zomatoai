"""Dataset ingestion helpers for Phase 1."""

from __future__ import annotations

from typing import Any

import pandas as pd
from datasets import DatasetDict, load_dataset


def load_zomato_dataset(dataset_name: str) -> pd.DataFrame:
    """Load dataset from Hugging Face and return the first available split."""
    loaded: Any = load_dataset(dataset_name)
    if isinstance(loaded, DatasetDict):
        if "train" in loaded:
            dataset = loaded["train"]
        else:
            first_split_name = next(iter(loaded.keys()))
            dataset = loaded[first_split_name]
    else:
        dataset = loaded

    return dataset.to_pandas()
