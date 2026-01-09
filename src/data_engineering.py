"""Data engineering pipeline for Aadhaar Pulse project."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd


# We centralize constants so downstream scripts reuse the same column canon.
STATE_DISTRICT_COLS: Tuple[str, str] = ("State", "District")
LEGACY_MAPPINGS: Dict[str, str] = {
    # We normalize legacy state spellings to modern canonical forms.
    "ORISSA": "ODISHA",
    "PONDICHERRY": "PUDUCHERRY",
}


def clean_location_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize state and district names to uppercase, stripped, and remapped."""

    # We copy to avoid mutating caller dataframes and to keep lineage explicit.
    df = df.copy()
    for col in STATE_DISTRICT_COLS:
        # We uppercase/strip to manage whitespace/spelling mismatches rigorously.
        df[col] = (
            df[col]
            .astype(str)
            .str.upper()
            .str.strip()
        )
        # We apply legacy mappings to maintain cross-dataset consistency.
        df[col] = df[col].replace(LEGACY_MAPPINGS)
    return df


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Trim whitespace and align key column names (state/district/update_type/count)."""

    df = df.copy()
    df.columns = [col.strip() for col in df.columns]
    rename_map: Dict[str, str] = {}
    for col in df.columns:
        lower = col.lower()
        if lower == "state":
            rename_map[col] = "State"
        elif lower == "district":
            rename_map[col] = "District"
        elif lower == "update_type":
            rename_map[col] = "Update_Type"
        elif lower == "count":
            rename_map[col] = "Count"
    return df.rename(columns=rename_map)


def load_csv(relative_path: str) -> pd.DataFrame:
    """Load a CSV using relative paths to satisfy anonymization constraints."""

    # We resolve paths via Path to avoid hardcoding user-specific directories.
    csv_path = Path(relative_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Expected dataset at {csv_path}.")
    return pd.read_csv(csv_path)


def aggregate_by_location(df: pd.DataFrame, value_column: str) -> pd.DataFrame:
    """Group by State/District and sum counts for uniform granularity."""

    # We enforce numeric dtype to avoid silent string concatenations.
    df[value_column] = pd.to_numeric(df[value_column], errors="coerce").fillna(0)
    grouped = (
        df.groupby(list(STATE_DISTRICT_COLS), as_index=False)[value_column]
        .sum()
    )
    return grouped


def sum_candidate_columns(df: pd.DataFrame, candidates: List[str]) -> pd.Series:
    """Sum every candidate column that exists, coercing to numeric."""

    if df.empty:
        return pd.Series(dtype="float64")
    values = pd.Series(0, index=df.index, dtype="float64")
    found = False
    for col in candidates:
        if col in df.columns:
            values = values.add(pd.to_numeric(df[col], errors="coerce").fillna(0), fill_value=0)
            found = True
    if not found:
        return pd.Series(0, index=df.index, dtype="float64")
    return values


def prepare_enrolment_frames(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Derive total enrolments and youth population aggregates from raw enrolment extracts."""

    df = normalize_columns(df)
    df = clean_location_names(df)
    age_columns = [col for col in df.columns if col.lower().startswith("age_")]
    if not age_columns:
        raise ValueError("Enrolment data must include age-specific columns (e.g., age_5_17).")

    for col in age_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["Total_Enrolment"] = df[age_columns].sum(axis=1)
    youth_column = "age_5_17" if "age_5_17" in df.columns else age_columns[0]
    df["Enrolment_Youth_Pop"] = df[youth_column]

    totals = aggregate_by_location(df[list(STATE_DISTRICT_COLS) + ["Total_Enrolment"]], "Total_Enrolment")
    youth = aggregate_by_location(df[list(STATE_DISTRICT_COLS) + ["Enrolment_Youth_Pop"]], "Enrolment_Youth_Pop")
    return totals, youth


def prepare_demographic_frames(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Produce address and mobile update aggregates from demographic extracts."""

    df = normalize_columns(df)
    df = clean_location_names(df)

    if {"Update_Type", "Count"}.issubset(df.columns):
        df_migration = df[df["Update_Type"].str.upper() == "ADDRESS"].copy()
        df_migration = aggregate_by_location(df_migration, "Count").rename(columns={"Count": "Address_Updates"})

        df_digital = df[df["Update_Type"].str.upper() == "MOBILE"].copy()
        df_digital = aggregate_by_location(df_digital, "Count").rename(columns={"Count": "Mobile_Updates"})
        return df_migration, df_digital

    df = df.copy()
    df["Address_Updates"] = sum_candidate_columns(df, [
        "address_updates",
        "address_update",
        "address",
        "demo_age_5_17",
    ])
    df["Mobile_Updates"] = sum_candidate_columns(df, [
        "mobile_updates",
        "mobile_update",
        "mobile",
        "demo_age_17_",
        "demo_age_18_",
    ])

    df_migration = aggregate_by_location(df[list(STATE_DISTRICT_COLS) + ["Address_Updates"]], "Address_Updates")
    df_digital = aggregate_by_location(df[list(STATE_DISTRICT_COLS) + ["Mobile_Updates"]], "Mobile_Updates")
    return df_migration, df_digital


def prepare_biometric_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate biometric updates with emphasis on youth cohorts."""

    df = normalize_columns(df)
    df = clean_location_names(df)

    if {"Update_Type", "Count"}.issubset(df.columns):
        df = aggregate_by_location(df, "Count").rename(columns={"Count": "Biometric_Updates"})
        return df

    df = df.copy()
    df["Biometric_Updates"] = sum_candidate_columns(df, [
        "bio_age_5_17",
        "biometric_updates",
        "biometric",
    ])
    return aggregate_by_location(df[list(STATE_DISTRICT_COLS) + ["Biometric_Updates"]], "Biometric_Updates")


def compute_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Safely compute percentage ratio with zero-handling."""

    safe_denominator = denominator.where(denominator != 0, pd.NA)
    ratio = numerator.div(safe_denominator)
    return (ratio * 100).fillna(0)


def engineer_master_dataframe(data_dir: Path = Path("data")) -> pd.DataFrame:
    """Load, clean, merge, and feature-engineer the three pillar datasets."""

    # We load raw CSVs to kick off the standardized ETL workflow.
    enrolment = load_csv(data_dir / "enrolment_data.csv")
    demographic = load_csv(data_dir / "demographic_update.csv")
    biometric = load_csv(data_dir / "biometric_update.csv")

    # We reshape/aggregate each dataset according to the raw schema on disk.
    df_enrolment_total, df_youth_pop = prepare_enrolment_frames(enrolment)
    df_migration, df_digital = prepare_demographic_frames(demographic)
    df_biometric = prepare_biometric_frame(biometric)

    # We build the master outer-joined frame to retain every district signal.
    master_df = (
        df_enrolment_total
        .merge(df_youth_pop, on=list(STATE_DISTRICT_COLS), how="outer")
        .merge(df_migration, on=list(STATE_DISTRICT_COLS), how="outer")
        .merge(df_digital, on=list(STATE_DISTRICT_COLS), how="outer")
        .merge(df_biometric, on=list(STATE_DISTRICT_COLS), how="outer")
    )

    # We impute NaNs with zeros to preserve additive properties for ratios.
    master_df = master_df.fillna(0)

    # We engineer the three ratio-based KPIs underpinning the pillars.
    master_df["Migration_Intensity"] = compute_ratio(
        master_df.get("Address_Updates", pd.Series(0, index=master_df.index)),
        master_df["Total_Enrolment"],
    )
    master_df["Digital_Penetration"] = compute_ratio(
        master_df.get("Mobile_Updates", pd.Series(0, index=master_df.index)),
        master_df["Total_Enrolment"],
    )
    master_df["Biometric_Lag"] = compute_ratio(
        master_df.get("Biometric_Updates", pd.Series(0, index=master_df.index)),
        master_df["Enrolment_Youth_Pop"],
    )

    return master_df


if __name__ == "__main__":
    # We provide a CLI-friendly hook to persist engineered datasets for reuse.
    master = engineer_master_dataframe()
    output_path = Path("artifacts/master_df.parquet")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    master.to_parquet(output_path, index=False)
