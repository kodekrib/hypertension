"""Hypertension care and control dashboard for Nigeria."""

from pathlib import Path

import pandas as pd
import streamlit as st

from src import analytics, charts, data_loader

st.set_page_config(page_title="Hypertension Care & Control | Nigeria", page_icon="💙", layout="wide")
night_mode = st.sidebar.toggle("Night mode", value=False, key="night_mode")
page_bg = "#101a29" if night_mode else "#f4f7fb"
card_bg = "#19283a" if night_mode else "#ffffff"
text_color = "#e8eef7" if night_mode else "#142b4c"
muted_color = "#b8c7d9" if night_mode else "#68798c"
border_color = "#33445b" if night_mode else "#dbe5f1"
kpi_text = "#f3f6fb" if night_mode else "#142b4c"
kpi_delta = "#73ddb0" if night_mode else "#087849"
st.markdown(f"""
<style>
  :root {{ color-scheme: {'dark' if night_mode else 'light'}; }}
  .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{ background:{page_bg} !important; color:{text_color} !important; }}
  [data-testid="stHeader"] {{ background:{page_bg} !important; }}
  [data-testid="stToolbar"] {{ color:{text_color} !important; }}
  [data-testid="stHeader"] button, [data-testid="stToolbar"] button {{ color:{text_color} !important; }}
  [data-testid="stSidebar"] {{ background:linear-gradient(180deg,#0c2547,#123d70) !important; }}
  [data-testid="stSidebar"] * {{ color:#f7fbff; }}
  [data-testid="stSidebar"] [data-baseweb="select"] > div {{ background:#17385f !important; color:#f7fbff !important; border-color:#42638b !important; }}
  [data-testid="stSidebar"] [data-baseweb="select"] span {{ color:#f7fbff !important; }}
  [data-testid="stSidebar"] [role="radiogroup"] label {{ color:#f7fbff !important; }}
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
  [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
  [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ color:#f7fbff !important; }}
  .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label,
  .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"] {{ color:{text_color} !important; }}
  .stApp [data-testid="stCaptionContainer"] {{ color:{muted_color} !important; }}
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
  [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
  [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ color:#f7fbff !important; }}
  [data-baseweb="popover"] [role="option"] {{ background:{card_bg} !important; color:{text_color} !important; }}
  [data-baseweb="popover"] [role="option"]:hover {{ background:{page_bg} !important; }}
  .hero {{ background:#0c2547; color:#fff; padding:16px 24px 12px; border-radius:12px; margin-bottom:12px; }}
  .hero h1 {{ color:#fff !important; font-size:clamp(1.5rem,2.4vw,2.2rem); margin:0; }}
  .hero p {{ color:#dceaff !important; margin:2px 0 0; font-style:italic; }}
  [data-testid="stVerticalBlockBorderWrapper"] {{ background:{card_bg} !important; border:1px solid {border_color} !important; border-radius:12px; }}
  [data-testid="stVerticalBlockBorderWrapper"] h3 {{ color:{text_color} !important; }}
  [data-testid="stVerticalBlockBorderWrapper"] small {{ color:{muted_color} !important; }}
  .kpi {{ height:112px; border:1px solid {border_color}; border-radius:12px; padding:12px 14px; box-shadow:0 1px 4px #15314d0b; display:flex; flex-direction:column; justify-content:center; }}
  .kpi-top {{ display:flex; align-items:center; gap:10px; line-height:1.1; }}
  .kpi-icon {{ font-size:32px; }}
  .kpi-value {{ font-size:clamp(1.5rem,2vw,2rem); font-weight:750; color:{kpi_text} !important; }}
  .kpi-label {{ font-size:14px; font-weight:650; color:{kpi_text} !important; margin:4px 0; }}
  .kpi-delta {{ font-size:12px; font-weight:650; color:{kpi_delta} !important; }}
  .follow-table {{ border-collapse:collapse; width:100%; font-size:12px; background:{card_bg}; color:{text_color}; }}
  .follow-table th {{ background:#0c2547; color:#fff !important; padding:10px 7px; text-align:left; }}
  .follow-table td {{ padding:10px 7px; border:1px solid {border_color}; color:{text_color} !important; }}
  .status-pill {{ display:inline-block; border-radius:14px; font-weight:700; padding:5px 8px; white-space:nowrap; }}
  .disclaimer {{ background:{'#203b60' if night_mode else '#dceaff'}; padding:10px 16px; border-radius:8px; color:{'#dceaff' if night_mode else '#12386d'} !important; margin-top:12px; }}
  [data-testid="stHorizontalBlock"] {{ gap:1rem !important; align-items:stretch; }}
  [data-testid="stColumn"] {{ min-width:0 !important; }}
  [data-testid="stVerticalBlock"] {{ gap:1rem; }}
  [data-testid="stPlotlyChart"] {{ width:100%; min-width:0; overflow:hidden; }}
  [data-testid="stDataFrame"] {{ border:1px solid {border_color}; border-radius:8px; overflow:hidden; }}
  [data-testid="stAlert"] {{ background:{card_bg} !important; color:{text_color} !important; border-color:{border_color} !important; }}
  [data-testid="stAlert"] p {{ color:{text_color} !important; }}
  .stButton button, [data-testid="stDownloadButton"] button {{ background:{'#203b60' if night_mode else '#fff'}; color:{text_color} !important; border:1px solid {border_color}; }}
  .stButton button:hover, [data-testid="stDownloadButton"] button:hover {{ border-color:#4aa3ff; color:{text_color} !important; }}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def get_data(path: str) -> pd.DataFrame:
    return data_loader.load_data(path)


data_path = Path(__file__).parent / "data" / "hypertension_care_cleaned.csv"
try:
    data = get_data(str(data_path))
except (FileNotFoundError, ValueError, OSError) as error:
    st.error(f"Could not load hypertension data: {error}")
    st.stop()

with st.sidebar:
    st.image(Path(__file__).parent / "assets" / "Kodekrib.jpg", width=178, caption=None)
    st.divider()
    page = st.radio("Dashboard view", ["Overview", "Screening Trends", "By State", "Risk Factors", "Patients Follow-up", "About"], label_visibility="collapsed")
    st.divider()
    years = sorted(data["Month"].dt.year.unique().tolist())
    selected_years = st.multiselect("Year", years, default=[max(years)])
    states = ["All states", *sorted(data["State"].unique())]
    state = st.selectbox("State / region", states)
    age_groups = ["All ages", *data["Age Group"].drop_duplicates().tolist()]
    age = st.selectbox("Age group", age_groups)
    sex = st.selectbox("Sex", ["All", "Male", "Female"])
    st.caption("Synthetic demo data · 2024–2026")

filtered = data.loc[data["Month"].dt.year.isin(selected_years)].copy()
if state != "All states":
    filtered = filtered.loc[filtered["State"].eq(state)]
if age != "All ages":
    filtered = filtered.loc[filtered["Age Group"].eq(age)]
if sex != "All":
    filtered = filtered.loc[filtered["Sex"].eq(sex)]
if filtered.empty:
    st.info("No records match these filters. Choose another year or group.")
    st.stop()

st.markdown("<div class='hero'><h1>〰️ &nbsp; Hypertension Care &amp; Control Dashboard — Nigeria</h1><p>Screening. Diagnosis. Treatment. Better Control.</p></div>", unsafe_allow_html=True)
st.caption(f"{filtered['Month'].min():%b %Y} – {filtered['Month'].max():%b %Y} · Filtered view: {state} · {age} · {sex}")
kpis = analytics.summarize(filtered)
prior_year = [y for y in selected_years if y < max(selected_years)] if selected_years else []
comparison = data.loc[data["Month"].dt.year.isin(prior_year)] if prior_year else pd.DataFrame()
prior = analytics.summarize(comparison) if not comparison.empty else None

metric_specs = [
    ("👥", "Adults Screened", "Screened", "#e6f0ff"),
    ("🩸", "Elevated BP Readings", "Elevated BP", "#ffebef"),
    ("🩺", "Diagnosed", "Diagnosed", "#e2faf6"),
    ("💊", "On Treatment", "On Treatment", "#f0eaff"),
    ("✅", "BP Controlled", "BP Controlled", "#e2f8ed"),
]
metric_cols = st.columns(5)
dark_kpi_fills = ["#263b59", "#482e3c", "#1e4543", "#372f57", "#20483c"]
for i, (col, (icon, label, key, color)) in enumerate(zip(metric_cols, metric_specs)):
    amount = kpis[key]
    delta = f"↑ {(amount-prior[key])/prior[key]*100:.0f}% vs prior year" if prior and prior[key] else ""
    with col:
        kpi_value = f"{amount/1_000_000:.1f}M" if amount >= 1_000_000 else f"{amount/1_000:.0f}K"
        kpi_fill = dark_kpi_fills[i] if night_mode else color
        st.markdown(f"<div class='kpi' style='background:{kpi_fill}'><div class='kpi-top'><span class='kpi-icon'>{icon}</span><span class='kpi-value'>{kpi_value}</span></div><div class='kpi-label'>{label}</div><div class='kpi-delta'>{delta}</div></div>", unsafe_allow_html=True)

if page == "Overview":
    row = st.columns([1.02, 1.35, .95])
    for col, title, caption in zip(row, ["Care Cascade", "Monthly Screening Trend", "By State / Region"], ["Share progressing through care", "Screened adults by month", "Highest screening volumes"]):
        with col:
            with st.container(border=True):
                st.markdown(f"### {title}\n<small>{caption}</small>", unsafe_allow_html=True)
                if title == "Care Cascade":
                    figure = charts.cascade(filtered)
                elif title == "Monthly Screening Trend":
                    figure = charts.monthly_trend(filtered)
                else:
                    figure = charts.state_rates(filtered)
                st.plotly_chart(charts.style_theme(figure, night_mode), width="stretch", config={"displayModeBar": False})

    row = st.columns([1.05, .95, 1.3])
    with row[0]:
        with st.container(border=True):
            st.markdown("### Age Group & Sex\n<small>Share of screened adults within sex</small>", unsafe_allow_html=True)
            st.plotly_chart(charts.style_theme(charts.age_sex(filtered), night_mode), width="stretch", config={"displayModeBar": False})
    with row[1]:
        with st.container(border=True):
            st.markdown("### Risk Factors\n<small>Estimated prevalence among screened adults</small>", unsafe_allow_html=True)
            st.plotly_chart(charts.style_theme(charts.risk_factors(filtered), night_mode), width="stretch", config={"displayModeBar": False})
    with row[2]:
        with st.container(border=True):
            st.markdown("### Follow-up Monitoring\n<small>Current performance against programme targets</small>", unsafe_allow_html=True)
            values = kpis
            indicators = [
                ("BP Control Rate", "≥ 50%", analytics.rate(values["BP Controlled"], values["On Treatment"])),
                ("Treatment Adherence", "≥ 70%", analytics.rate(filtered["Treatment Adherent"].sum(), values["On Treatment"])),
                ("Follow-up within 3 Months", "≥ 80%", analytics.rate(filtered["Follow-up within 3 Months"].sum(), values["On Treatment"])),
            ]
            rows_html = "".join(
                f"<tr><td>{name}</td><td>{target}</td><td>{current:.0f}%</td><td><span class='status-pill' style='background:{'#e94958' if current < float(target[2:-1]) else '#f5b51b'};color:{'#ffffff' if current < float(target[2:-1]) else '#483500'}'>{'Needs Attention' if current < float(target[2:-1]) else 'On Track'}</span></td></tr>"
                for name, target, current in indicators
            )
            st.markdown(f"<table class='follow-table'><thead><tr><th>Indicator</th><th>Target</th><th>Current</th><th>Status</th></tr></thead><tbody>{rows_html}</tbody></table>", unsafe_allow_html=True)
elif page == "Screening Trends":
    st.subheader("Monthly Screening Trend")
    st.plotly_chart(charts.style_theme(charts.monthly_trend(filtered), night_mode), width="stretch")
    st.dataframe(filtered.groupby("Month", as_index=False)["Screened"].sum(), hide_index=True, width="stretch")
elif page == "By State":
    st.subheader("Screening by State")
    st.plotly_chart(charts.style_theme(charts.state_rates(filtered), night_mode), width="stretch")
elif page == "Risk Factors":
    st.subheader("Risk Factors")
    st.plotly_chart(charts.style_theme(charts.risk_factors(filtered), night_mode), width="stretch")
elif page == "Patients Follow-up":
    st.subheader("Follow-up Monitoring")
    st.dataframe(filtered.groupby("State", as_index=False)[["On Treatment", "Treatment Adherent", "Follow-up within 3 Months", "BP Controlled"]].sum(), hide_index=True, width="stretch")
else:
    st.subheader("About this dashboard")
    st.write("This dashboard uses deterministic synthetic aggregate data for a Nigeria hypertension care and control demonstration. Values are illustrative and are not official statistics, patient records, or clinical guidance.")
    st.download_button("Download filtered cleaned dataset", filtered.to_csv(index=False).encode("utf-8"), "hypertension_care_filtered.csv", "text/csv", icon=":material/download:")

st.markdown("<div class='disclaimer'>ℹ️ &nbsp; Synthetic demo data — not for clinical decision-making. <span style='float:right'><i>Data-Driven Strategies for a Healthier Nigeria</i> &nbsp; 〰️</span></div>", unsafe_allow_html=True)
