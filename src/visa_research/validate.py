"""Validation checks for the canonical aggregate-observation table."""
from pathlib import Path
import pandas as pd
from .ingest import REQUIRED_FIELDS, PROCESSED

def validate(path: Path | None = None) -> list[str]:
    path = path or next(PROCESSED.glob("*.parquet"), None)
    if path is None or not path.exists():
        return ["No processed parquet dataset found."]
    df = pd.read_parquet(path)
    errors = []
    missing_cols = sorted(set(REQUIRED_FIELDS) - set(df.columns))
    if missing_cols:
        errors.append(f"Missing columns: {missing_cols}")
        return errors
    if df.empty:
        errors.append("Dataset has zero rows.")
    if df["value"].isna().any():
        errors.append("Some values are missing or non-numeric.")
    if (df["value"].dropna() < 0).any():
        errors.append("Negative values found; inspect source definitions.")
    if df["measure"].isna().any():
        errors.append("Measure labels must not be null.")
    valid_measures = {
        "applications_lodged", "decisions", "grants", "refusals",
        "grant_rate", "refusal_rate"
    }
    unexpected = sorted(set(df["measure"].dropna().astype(str)) - valid_measures)
    if unexpected:
        errors.append(f"Unrecognised measure labels: {unexpected}")
    if df.duplicated(
        ["period_start", "period_end", "citizenship", "application_location",
         "visa_subclass", "education_sector", "measure", "source_table"]
    ).any():
        errors.append("Potential duplicate observations found for the canonical grain.")
    return errors
