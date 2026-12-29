# Hypertension Care and Control Dashboard

A Streamlit, pandas, and Plotly dashboard modeled on the `sales-bi-dashboard` project structure and the supplied Nigeria hypertension dashboard screenshot.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The committed `data/hypertension_care_cleaned.csv` is a deterministic synthetic aggregate dataset covering monthly periods from January 2024 through December 2026. It contains 37 states/FCT, six geopolitical regions, four age groups, and both sexes. Counts follow the care cascade: screened → elevated BP → diagnosed → on treatment → controlled. The dataset is illustrative and is not official Nigerian health data or patient-level data.

To regenerate it, run `python src/build_demo_data.py`. The builder uses only the Python standard library; the dashboard dependencies are listed in `requirements.txt`.

## Corporate briefing

The briefing narrative is in `powerpoint/story.md`. Rebuild the editable 8-slide PowerPoint from the current CSV with:

```bash
python powerpoint/build_presentation.py
```

The presentation is written to `powerpoint/hypertension-care-and-control-briefing.pptx` and includes the synthetic-data and interpretation safeguards.

## Dashboard

- Care cascade, monthly screening, state ranking, age and sex distribution, risk-factor prevalence, and follow-up monitoring
- Filters for year, state, age group, and sex
- KPI totals and year-over-year comparison when a prior-year selection is available
- Screenshot-inspired dark navy shell, five colored KPI cards, tapered care cascade, two-row chart layout, and light/night appearance toggle
- Offline choropleth built from the bundled Nigeria state-boundary GeoJSON; the map color is a relative screened-volume index, not a population screening rate
- Filtered CSV download in the About view
- Synthetic-data disclaimer shown on the dashboard

The bundled Nigeria state geometry is adapted from [sdwfrost's Nigeria states GeoJSON gist](https://gist.github.com/sdwfrost/6c0ccf457e30963292522dc57ed1fe7a), which credits the public Carto `nigeria_states` table.

## Dataset fields

`Month`, `State`, `Region`, `Age Group`, `Sex`, `Screened`, `Elevated BP`, `Diagnosed`, `On Treatment`, `BP Controlled`, `High BMI`, `Smoking`, `Physical Inactivity`, `Diabetes`, `Follow-up within 3 Months`, and `Treatment Adherent`.

# hypertension
