"""Utility script to consolidate scattered CSVs into the three master datasets."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd


def categorize_files(csv_files: List[Path]) -> Dict[str, List[Path]]:
    """Bucket CSV paths into enrolment/demographic/biometric lists via keywords."""

    buckets: Dict[str, List[Path]] = {
        "enrolment": [],
        "demographic": [],
        "biometric": [],
    }
    for file in csv_files:
        name_upper = file.name.upper()
        if "ENROL" in name_upper:
            buckets["enrolment"].append(file)
        elif "BIOMETRIC" in name_upper:
            buckets["biometric"].append(file)
        elif "DEMOGRAPH" in name_upper:
            buckets["demographic"].append(file)
        elif "UPDATE" in name_upper and "BIOMETRIC" not in name_upper:
            buckets["demographic"].append(file)
    return buckets


def load_and_concat(files: List[Path]) -> pd.DataFrame:
    """Load and concatenate CSV files into a single dataframe."""

    frames = []
    for file in files:
        frames.append(pd.read_csv(file))
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def main(data_dir: Path = Path("data")) -> None:
    """Entry point to consolidate CSV fragments into standard files."""

    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory {data_dir} does not exist.")

    csv_files = list(data_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found inside {data_dir}.")

    buckets = categorize_files(csv_files)

    outputs = {
        "enrolment": data_dir / "enrolment_data.csv",
        "demographic": data_dir / "demographic_update.csv",
        "biometric": data_dir / "biometric_update.csv",
    }

    for bucket_name, files in buckets.items():
        df = load_and_concat(files)
        if df.empty:
            print(f"Warning: No files detected for {bucket_name}; output will be empty.")
        df.to_csv(outputs[bucket_name], index=False)
        print(f"Wrote {outputs[bucket_name]} using {len(files)} input files.")


if __name__ == "__main__":
    main()
