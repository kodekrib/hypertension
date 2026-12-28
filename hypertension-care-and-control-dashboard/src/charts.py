"""Plotly charts used by the hypertension care dashboard."""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BLUE = "#1475e8"
TEAL = "#10a887"


def cascade(data: pd.DataFrame) -> go.Figure:
    labels = ["Screened", "Elevated BP", "Diagnosed", "On Treatment", "Controlled"]
    values = [data[x].sum() for x in ["Screened", "Elevated BP", "Diagnosed", "On Treatment", "BP Controlled"]]
    base = values[0] or 1
    colors = ["#0756b5", "#1475e8", "#10a887", "#f5a400", "#7452d8"]
    widths = [1.0, .82, .64, .48, .32, .20]
    figure = go.Figure()
    for i, (label, value, color) in enumerate(zip(labels, values, colors)):
        top, bottom = 5 - i, 4 - i
        top_width, bottom_width = widths[i], widths[i + 1]
        top_left, top_right = (1 - top_width) / 2, (1 + top_width) / 2
        bottom_left, bottom_right = (1 - bottom_width) / 2, (1 + bottom_width) / 2
        figure.add_trace(go.Scatter(
            x=[top_left, top_right, bottom_right, bottom_left, top_left],
            y=[top, top, bottom, bottom, top], mode="lines", fill="toself",
            fillcolor=color, line={"color": "white", "width": 2}, hoverinfo="skip", showlegend=False,
        ))
        figure.add_annotation(x=.5, y=(top + bottom) / 2,
                              text=f"{value/1e6:.2f}M ({value/base:.0%})",
                              showarrow=False, font={"size": 12, "color": "white"})
        right_edge = (top_right + bottom_right) / 2
        figure.add_shape(type="line", x0=right_edge, x1=right_edge + .10,
                         y0=(top + bottom) / 2, y1=(top + bottom) / 2,
                         line={"color": "#68798c", "width": 1})
        figure.add_annotation(x=right_edge + .13, y=(top + bottom) / 2, text=label,
                              xanchor="left", showarrow=False, font={"size": 11, "color": "#152b4d"})
    figure.update_layout(margin={"l": 0, "r": 2, "t": 2, "b": 0}, height=265,
                         font={"color": "#152b4d"}, xaxis={"visible": False, "range": [0, 1.58]},
                         yaxis={"visible": False, "range": [0, 5]})
    return figure


def monthly_trend(data: pd.DataFrame) -> go.Figure:
    monthly = data.groupby("Month", as_index=False)["Screened"].sum().sort_values("Month")
    figure = px.line(monthly, x="Month", y="Screened", markers=True, color_discrete_sequence=[BLUE])
    figure.update_traces(line_width=3, hovertemplate="%{x|%b %Y}<br>%{y:,.0f} screened<extra></extra>")
    figure.update_layout(height=265, margin={"l": 10, "r": 8, "t": 8, "b": 4}, showlegend=False,
                         xaxis_title=None, yaxis_title="People screened", hovermode="x unified")
    figure.update_xaxes(dtick="M3", tickformat="%b\n%Y", showgrid=False)
    figure.update_yaxes(tickformat="~s", rangemode="tozero", gridcolor="#e8edf4")
    return figure


def state_rates(data: pd.DataFrame) -> go.Figure:
    grouped = data.groupby("State", as_index=False)["Screened"].sum()
    maximum = grouped["Screened"].max() or 1
    grouped["Screening index"] = grouped["Screened"] / maximum * 100
    grouped["Map state"] = grouped["State"].replace({"Nasarawa": "Nassarawa"})
    geometry_path = Path(__file__).parents[1] / "data" / "nigeria_states.geojson"
    with geometry_path.open(encoding="utf-8") as source:
        geojson = json.load(source)
    figure = go.Figure(go.Choropleth(
        geojson=geojson, locations=grouped["Map state"], z=grouped["Screening index"],
        featureidkey="properties.name_1", zmin=0, zmax=100,
        colorscale=[[0, "#a8d5f7"], [.4, "#65b5f2"], [.6, "#2589e5"], [.8, "#1475e8"], [1, "#0756b5"]],
        marker={"line": {"color": "white", "width": .7}},
        customdata=grouped[["State", "Screened"]],
        hovertemplate="%{customdata[0]}<br>Screened: %{customdata[1]:,.0f}<br>Screening index: %{z:.0f}<extra></extra>",
        colorbar={"title": "Screening<br>index", "tickvals": [20, 50, 70, 90],
                  "ticktext": ["< 40%", "40–59%", "60–79%", "≥ 80%"], "thickness": 13},
    ))
    figure.update_geos(fitbounds="locations", visible=False, projection_type="mercator")
    figure.update_layout(height=265, margin={"l": 0, "r": 0, "t": 0, "b": 0}, geo_bgcolor="rgba(0,0,0,0)")
    return figure


def age_sex(data: pd.DataFrame) -> go.Figure:
    grouped = data.groupby(["Age Group", "Sex"], as_index=False)["Screened"].sum()
    totals = data.groupby("Sex")["Screened"].sum()
    grouped["Percent"] = grouped.apply(lambda r: r["Screened"] / totals[r["Sex"]] * 100 if totals[r["Sex"]] else 0, axis=1)
    figure = px.bar(grouped, x="Age Group", y="Percent", color="Sex", barmode="group",
                    color_discrete_map={"Male": BLUE, "Female": TEAL}, text_auto=".0f")
    figure.update_traces(hovertemplate="%{x} · %{fullData.name}<br>%{y:.1f}% of screened group<extra></extra>")
    figure.update_layout(height=245, margin={"l": 8, "r": 8, "t": 8, "b": 8}, yaxis_title="Share within sex (%)", legend_title=None)
    figure.update_yaxes(gridcolor="#e8edf4", rangemode="tozero")
    return figure


def risk_factors(data: pd.DataFrame) -> go.Figure:
    screened = data["Screened"].sum() or 1
    columns = ["High BMI", "Smoking", "Physical Inactivity", "Diabetes"]
    values = [data[c].sum() / screened * 100 for c in columns]
    figure = go.Figure(go.Pie(labels=columns, values=values, hole=.64,
                              marker_colors=[BLUE, TEAL, "#f5a400", "#7452d8"],
                              textinfo="none", hovertemplate="%{label}: %{value:.1f}%<extra></extra>"))
    figure.add_annotation(text="52%<br><span style='font-size:10px'>at least one<br>risk factor</span>", x=.5, y=.5, showarrow=False, font_size=16)
    figure.update_layout(height=245, margin={"l": 4, "r": 4, "t": 8, "b": 8}, legend={"orientation": "v", "x": 1.02, "y": .5})
    return figure


def style_theme(figure: go.Figure, dark: bool) -> go.Figure:
    """Apply the active Streamlit appearance to text and chart surfaces."""
    text = "#e8eef7" if dark else "#142b4c"
    grid = "#35445a" if dark else "#e8edf4"
    surface = "#19283a" if dark else "rgba(0,0,0,0)"
    figure.update_layout(paper_bgcolor=surface, plot_bgcolor=surface, font_color=text)
    figure.update_xaxes(color=text, gridcolor=grid)
    figure.update_yaxes(color=text, gridcolor=grid)
    for annotation in figure.layout.annotations or []:
        if annotation.text and any(term in annotation.text for term in ["Screened", "Elevated", "Diagnosed", "Treatment", "Controlled"]):
            annotation.font.color = text
    return figure
