# Hypertension Care & Control Dashboard — Corporate Briefing Story

## Briefing purpose

This briefing introduces the **Hypertension Care & Control Dashboard — Nigeria**, a Streamlit demonstration built to show how a health programme could monitor screening, diagnosis, treatment, blood pressure control, risk factors, and follow-up in one view. It is a dashboard walkthrough and data-readiness conversation. It is not a report of Nigerian hypertension prevalence or programme performance.

## Audience and ask

The intended audience is health programme leadership, monitoring and evaluation teams, data owners, and implementation partners. The requested next step is to nominate a data owner and agree on a small, validated source dataset and definitions before replacing the synthetic demonstration data.

## Opening

“This dashboard is designed to make the hypertension care pathway visible from screening through control. The current version uses synthetic data so that we can review the layout, measures, and operating questions without implying that the figures represent patients or official Nigerian statistics. Today we will focus on how the dashboard is structured, what its demonstration figures show, and what data decisions are needed before operational use.”

## Dashboard walkthrough

The overview follows the supplied visual template. Five headline cards summarize screened adults, elevated readings, diagnosed cases, people on treatment, and people controlled. The first chart presents a care cascade; the remaining panels show screening trend, state-level distribution, age and sex mix, risk-factor estimates, and follow-up indicators. Filters cover year, state, age group, and sex. A light/night appearance switch is available in the sidebar.

The Nigeria map uses bundled state boundaries. Its color is a **relative screened-volume index**, normalized to the highest state count in the current selection. It is not a population screening rate: the demo data does not include eligible-population denominators.

## Demonstration findings — 2026 synthetic cohort

The generated 2026 cohort contains **2.80 million screened records**. Its care cascade is:

| Stage | Synthetic count | Share of screened | Conversion from prior stage |
|---|---:|---:|---:|
| Screened | 2,800,000 | 100.0% | — |
| Elevated BP | 1,097,922 | 39.2% | 39.2% of screened |
| Diagnosed | 889,175 | 31.8% | 81.0% of elevated readings |
| On treatment | 720,066 | 25.7% | 81.0% of diagnosed |
| BP controlled | 619,206 | 22.1% | 86.0% of people on treatment |

Two views are useful for programme design: 1.10 million synthetic records have an elevated reading, while 619,206 are controlled in the model. The stages also make the modeled losses visible: about 209,000 elevated-reading records are not diagnosed, about 169,000 diagnosed records are not on treatment, and about 101,000 treatment records are not controlled.

Synthetic annual screened totals rise from **1.80M (2024)** to **2.30M (2025)** and **2.80M (2026)**. These are seeded inputs in a demonstration dataset, not evidence of real-world growth.

The generated risk-factor fields show high BMI at **52%**, smoking at **24%**, physical inactivity at **66%**, and diabetes at **28%** of screened records. These categories can overlap. The dataset has no person-level linkage, so it cannot estimate the share with “at least one” risk factor or associations between factors and outcomes.

Follow-up within three months is **72%** of the modeled treated count and treatment adherence is **64%**. The dashboard compares these values with illustrative targets of 80% and 70%, respectively. BP control is **86% among treated records**, compared with the displayed 50% target; it is **22.1% of all screened records**. Keeping these denominators explicit prevents the two control measures from being confused.

## What the demonstration suggests for dashboard design

1. **Keep cascade denominators explicit.** Show both counts and conversion rates so teams can identify where data or service follow-through needs review.
2. **Pair totals with denominators.** State screening rates require an eligible population denominator; state counts alone can mainly reflect population size or the synthetic allocation rule.
3. **Treat follow-up as an operational measure.** Agree on a follow-up window, define its eligible group, and establish a reliable source before setting performance expectations.
4. **Make thresholds configurable.** The 50%, 70%, and 80% values in this prototype are illustrative display targets, not endorsed clinical or national standards.

## Data and interpretation safeguards

- All records are deterministic, synthetic aggregates created by `src/build_demo_data.py`; they are not actual patient records, facility submissions, survey results, or official Nigerian statistics.
- Values are generated to demonstrate the screenshot’s cascade and dashboard interactions. State allocations are randomized weights, so state rankings have no policy or epidemiological meaning.
- The age/sex and risk-factor fields are aggregate distributions. They do not support individual-level comparisons, causal conclusions, or risk prediction.
- This dashboard is not for clinical decision-making. It contains no clinical guidance.
- Before operational use, validate definitions, source coverage, reporting periods, denominator methods, missingness, deduplication, privacy controls, and governance with the responsible data owners.

## Closing and next step

“The prototype shows the experience and the questions a care cascade can support. Its numbers are deliberately synthetic. The next step is to agree on data ownership, approved definitions, and the first validated extract. Once those are confirmed, we can replace the demonstration values and review the resulting dashboard with programme teams.”

## Slide-by-slide speaking cues

1. **Title:** Set the purpose and state clearly that the presentation is a synthetic demonstration.
2. **Executive snapshot:** Introduce the five measures and explain that the 2026 values are generated for the prototype.
3. **Care cascade:** Walk through stage counts and conversions; emphasize denominator clarity.
4. **Trend:** Show the 2024–2026 modeled totals and label them as seeded demonstration inputs.
5. **Risk factors and follow-up:** Present the generated fields and the illustrative targets; note overlapping factors and denominators.
6. **Geographic view:** Explain that the map is a normalized count index, not a rate, and state rankings are synthetic.
7. **Operational implications:** Turn the view into data and programme questions, not conclusions about actual services.
8. **Decision and safeguards:** Ask for a data owner, definitions, and a validated extract before operational interpretation.
