"""Load and validate the dashboard's cleaned, synthetic hypertension data."""

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "Month", "State", "Region", "Age Group", "Sex", "Screened",
    "Elevated BP", "Diagnosed", "On Treatment", "BP Controlled",
    "High BMI", "Smoking", "Physical Inactivity", "Diabetes",
    "Follow-up within 3 Months", "Treatment Adherent",
}


def load_data(file_path: str | Path) -> pd.DataFrame:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Hypertension dataset not found: {path}")
    data = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError("Dataset is missing required columns: " + ", ".join(sorted(missing)))
    if data.empty:
        raise ValueError("Hypertension dataset contains no records.")
    data["Month"] = pd.to_datetime(data["Month"], errors="coerce")
    if data["Month"].isna().any():
        raise ValueError("Month contains a missing or invalid date.")
    count_columns = sorted(REQUIRED_COLUMNS - {"Month", "State", "Region", "Age Group", "Sex"})
    for column in count_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[count_columns].isna().any().any() or (data[count_columns] < 0).any().any():
        raise ValueError("Count measures must contain valid non-negative numbers.")
    if (data["BP Controlled"] > data["On Treatment"]).any():
        raise ValueError("Controlled counts cannot exceed treated counts.")
    if (data["On Treatment"] > data["Diagnosed"]).any():
        raise ValueError("Treatment counts cannot exceed diagnosed counts.")
    if (data["Diagnosed"] > data["Elevated BP"]).any() or (data["Elevated BP"] > data["Screened"]).any():
        raise ValueError("Care cascade counts must be non-increasing.")
    return data
