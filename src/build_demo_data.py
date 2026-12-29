"""Build deterministic, explicitly synthetic aggregate demo records."""

from pathlib import Path
import csv
import random
from datetime import date

STATES = [
    "Abia", "Adamawa", "Akwa Ibom", "Anambra", "Bauchi", "Bayelsa", "Benue", "Borno",
    "Cross River", "Delta", "Ebonyi", "Edo", "Ekiti", "Enugu", "Federal Capital Territory",
    "Gombe", "Imo", "Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Kogi", "Kwara",
    "Lagos", "Nasarawa", "Niger", "Ogun", "Ondo", "Osun", "Oyo", "Plateau", "Rivers",
    "Sokoto", "Taraba", "Yobe", "Zamfara",
]
REGIONS = {
    "North Central": ["Federal Capital Territory", "Benue", "Kogi", "Kwara", "Nasarawa", "Niger", "Plateau"],
    "North East": ["Adamawa", "Bauchi", "Borno", "Gombe", "Taraba", "Yobe"],
    "North West": ["Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Sokoto", "Zamfara"],
    "South East": ["Abia", "Anambra", "Ebonyi", "Enugu", "Imo"],
    "South South": ["Akwa Ibom", "Bayelsa", "Cross River", "Delta", "Edo", "Rivers"],
    "South West": ["Ekiti", "Lagos", "Ogun", "Ondo", "Osun", "Oyo"],
}
REGION_BY_STATE = {state: region for region, states in REGIONS.items() for state in states}


def split_total(total: int, weights: list[float]) -> list[int]:
    raw = [total * weight / sum(weights) for weight in weights]
    result = [int(value) for value in raw]
    for index in range(total - sum(result)):
        result[index] += 1
    return result


def build(output: Path) -> None:
    rng = random.Random(271828)
    age_groups = ["18–34", "35–49", "50–64", "65+"]
    sexes = ["Male", "Female"]
    records = []
    state_weights = [rng.uniform(.6, 1.5) for _ in STATES]
    age_weights = [.32, .30, .24, .14]
    sex_weights = [.49, .51]
    months = [date(year, month, 1) for year in (2024, 2025, 2026) for month in range(1, 13)]
    for month in months:
        year_total = {2024: 1_800_000, 2025: 2_300_000, 2026: 2_800_000}[month.year]
        # A gentle within-year ramp preserves the annual total while making the line trend visible.
        month_weights = [index + 4 for index in range(1, 13)]
        month_targets = split_total(year_total, month_weights)
        month_target = month_targets[month.month - 1]
        state_counts = split_total(month_target, state_weights)
        for state, state_count in zip(STATES, state_counts):
            cell_weights = [a * s for a in age_weights for s in sex_weights]
            cell_counts = split_total(state_count, cell_weights)
            for index, screened in enumerate(cell_counts):
                age, sex = age_groups[index // 2], sexes[index % 2]
                age_effect = {"18–34": -.055, "35–49": -.02, "50–64": .05, "65+": .10}[age]
                sex_effect = .012 if sex == "Male" else -.012
                elevated_rate = max(.20, min(.65, .39 + age_effect + sex_effect + rng.gauss(0, .005)))
                diagnosed_rate = max(.65, min(.95, .81 + rng.gauss(0, .008)))
                treated_rate = max(.65, min(.95, .81 + rng.gauss(0, .01)))
                control_rate = max(.70, min(.97, .86 + rng.gauss(0, .008)))
                elevated = int(round(screened * elevated_rate))
                diagnosed = int(round(elevated * diagnosed_rate))
                treated = int(round(diagnosed * treated_rate))
                controlled = int(round(treated * control_rate))
                records.append({
                    "Month": month.isoformat(), "State": state,
                    "Region": REGION_BY_STATE[state], "Age Group": age, "Sex": sex,
                    "Screened": int(screened), "Elevated BP": elevated,
                    "Diagnosed": diagnosed, "On Treatment": treated,
                    "BP Controlled": controlled,
                    "High BMI": int(round(screened * max(.40, min(.65, .52 + rng.gauss(0, .015))))),
                    "Smoking": int(round(screened * max(.12, min(.36, .24 + rng.gauss(0, .009))))),
                    "Physical Inactivity": int(round(screened * max(.48, min(.78, .66 + rng.gauss(0, .015))))),
                    "Diabetes": int(round(screened * max(.15, min(.42, .28 + rng.gauss(0, .012))))),
                    "Follow-up within 3 Months": int(round(treated * max(.55, min(.90, .72 + rng.gauss(0, .01))))),
                    "Treatment Adherent": int(round(treated * max(.45, min(.85, .64 + rng.gauss(0, .01))))),
                })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    build(Path(__file__).parents[1] / "data" / "hypertension_care_cleaned.csv")
