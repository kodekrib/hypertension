"""Weighted summary calculations for hypertension care and control."""

import pandas as pd

MEASURES = ["Screened", "Elevated BP", "Diagnosed", "On Treatment", "BP Controlled"]


def summarize(data: pd.DataFrame) -> dict[str, int | float]:
    return {name: int(data[name].sum()) for name in MEASURES}


def rate(numerator: float, denominator: float) -> float:
    return numerator / denominator * 100 if denominator else 0.0


def risk_summary(data: pd.DataFrame) -> dict[str, float]:
    screened = data["Screened"].sum()
    return {
        "High BMI": rate(data["High BMI"].sum(), screened),
        "Smoking": rate(data["Smoking"].sum(), screened),
        "Physical Inactivity": rate(data["Physical Inactivity"].sum(), screened),
        "Diabetes": rate(data["Diabetes"].sum(), screened),
    }
