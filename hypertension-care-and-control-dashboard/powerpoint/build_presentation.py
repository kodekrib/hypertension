"""Build the corporate briefing deck from the cleaned synthetic dashboard data."""

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).parents[1]
OUT = Path(__file__).parent / "hypertension-care-and-control-briefing.pptx"
MAP_OUT = Path(__file__).parent / "nigeria-screening-index.png"
DATA = pd.read_csv(ROOT / "data" / "hypertension_care_cleaned.csv", parse_dates=["Month"])
YEAR = DATA.loc[DATA["Month"].dt.year.eq(2026)].copy()
NAVY = "0C2547"
BLUE = "1475E8"
TEAL = "10A887"
GOLD = "F5A400"
PURPLE = "7452D8"
RED = "E94958"
INK = "142B4C"
MUTED = "68798C"
BG = "F4F7FB"
WHITE = "FFFFFF"
PALE = ["E6F0FF", "FFEBEF", "E2FAF6", "F0EAFF", "E2F8ED"]
STAGES = ["Screened", "Elevated BP", "Diagnosed", "On Treatment", "BP Controlled"]
LABELS = ["Adults screened", "Elevated BP", "Diagnosed", "On treatment", "BP controlled"]
COLORS = [BLUE, RED, TEAL, PURPLE, "119B67"]


def color(hex_value: str) -> RGBColor:
    return RGBColor.from_string(hex_value)


def box(slide, x, y, w, h, fill, rounded=True, line=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.fill.background() if line is None else None
    if line:
        shape.line.color.rgb = color(line)
        shape.line.width = Pt(1)
    return shape


def text(slide, value, x, y, w, h, size=16, fill=INK, bold=False, align=PP_ALIGN.LEFT,
         font="Aptos", valign=MSO_ANCHOR.MIDDLE, margin=.04, italic=False):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_after = Pt(0)
    run = p.add_run()
    run.text = value
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color(fill)
    return shape


def new_slide(prs, title, kicker=None, dark=False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = NAVY if dark else BG
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(bg)
    if not dark:
        box(slide, 0, 0, 13.333, .12, BLUE, rounded=False)
    if kicker:
        text(slide, kicker.upper(), .58, .33, 5.7, .25, size=9, fill=("78D5CB" if dark else BLUE), bold=True)
    if title:
        text(slide, title, .58, .64, 12.15, .58, size=25, fill=(WHITE if dark else NAVY), bold=True)
    return slide


def footer(slide, page, dark=False):
    fill = "B8C8DD" if dark else "74849A"
    text(slide, "SYNTHETIC DEMO DATA  •  NOT OFFICIAL HEALTH STATISTICS  •  NOT FOR CLINICAL DECISION-MAKING",
         .58, 7.12, 11.2, .18, size=7.2, fill=fill, bold=True)
    text(slide, f"{page:02d}", 12.1, 7.08, .55, .22, size=8, fill=fill, align=PP_ALIGN.RIGHT, bold=True)


def add_card(slide, x, y, w, h, title, value, sub, fill, accent, value_size=24):
    box(slide, x, y, w, h, fill, line="DCE5EF")
    box(slide, x, y, .07, h, accent, rounded=False)
    text(slide, title.upper(), x + .18, y + .15, w - .32, .24, size=8.5, fill=MUTED, bold=True)
    text(slide, value, x + .18, y + .46, w - .32, .45, size=value_size, fill=NAVY, bold=True)
    text(slide, sub, x + .18, y + .99, w - .32, .26, size=9, fill=INK)


def money_count(value):
    return f"{value / 1_000_000:.2f}M" if value >= 1_000_000 else f"{value / 1_000:.0f}K"


def draw_map():
    totals = YEAR.groupby("State")["Screened"].sum().to_dict()
    maximum = max(totals.values())
    geo = __import__("json").loads((ROOT / "data" / "nigeria_states.geojson").read_text(encoding="utf-8"))
    canvas = Image.new("RGB", (740, 760), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    width, height = canvas.size
    coords = []
    for feature in geo["features"]:
        if feature["properties"].get("name_1") == "Water body":
            continue
        geometry = feature["geometry"]
        polys = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for poly in polys:
            ring = poly[0]
            coords.extend(ring)
    min_x, max_x = min(p[0] for p in coords), max(p[0] for p in coords)
    min_y, max_y = min(p[1] for p in coords), max(p[1] for p in coords)
    scale = min((width - 60) / (max_x - min_x), (height - 60) / (max_y - min_y))
    off_x = (width - (max_x - min_x) * scale) / 2
    off_y = (height - (max_y - min_y) * scale) / 2
    palette = ["#A8D5F7", "#65B5F2", "#2589E5", "#1475E8", "#0756B5"]
    for feature in geo["features"]:
        props = feature["properties"]
        name = props.get("name_1")
        if name == "Water body":
            continue
        state_name = "Nasarawa" if name == "Nassarawa" else name
        index = totals.get(state_name, 0) / maximum * 100
        band = 0 if index < 40 else 1 if index < 60 else 2 if index < 80 else 4
        geometry = feature["geometry"]
        polys = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for poly in polys:
            for ring in poly:
                pts = [(off_x + (lon - min_x) * scale, height - off_y - (lat - min_y) * scale) for lon, lat in ring]
                draw.polygon(pts, fill=palette[band], outline="#FFFFFF", width=2)
    canvas.save(MAP_OUT)


def build():
    draw_map()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "Hypertension Care & Control Dashboard — Corporate Briefing"
    prs.core_properties.subject = "Synthetic dashboard demonstration and data-readiness briefing"
    prs.core_properties.author = "Kodekrib Technologies"
    vals = [int(YEAR[k].sum()) for k in STAGES]
    rates = [vals[0], vals[1] / vals[0], vals[2] / vals[1], vals[3] / vals[2], vals[4] / vals[3]]

    # 1 — Cover
    slide = new_slide(prs, None, dark=True)
    box(slide, 0, 0, 13.333, .14, TEAL, rounded=False)
    box(slide, .58, .48, 3.02, 1.03, WHITE, line="DCE5EF")
    slide.shapes.add_picture(str(ROOT / "assets" / "Kodekrib.jpg"), Inches(.70), Inches(.57), width=Inches(2.78))
    text(slide, "CORPORATE BRIEFING  |  NIGERIA", .72, 2.12, 4.5, .28, size=10, fill="7BD7CC", bold=True)
    text(slide, "Hypertension Care\n& Control Dashboard", .68, 2.56, 7.2, 1.55, size=34, fill=WHITE, bold=True)
    text(slide, "Screening. Diagnosis. Treatment. Better Control.", .72, 4.30, 7.15, .4, size=17, fill="DCEAFF", italic=True)
    box(slide, 8.62, 1.95, 3.95, 3.25, "15385F", line="2A4A70")
    text(slide, "2026 SYNTHETIC DEMO COHORT", 8.95, 2.27, 3.28, .3, size=9, fill="9CC9FF", bold=True)
    text(slide, "2.80M", 8.95, 2.75, 3.28, .77, size=42, fill=WHITE, bold=True)
    text(slide, "screened records", 8.98, 3.55, 3.25, .34, size=16, fill=WHITE)
    text(slide, "Illustrative values only — not official health statistics.", 8.98, 4.18, 3.15, .62, size=11, fill="DCEAFF")
    text(slide, "Prototype overview • Data readiness • Next steps", .72, 5.48, 7.1, .36, size=12, fill="B8C8DD")
    footer(slide, 1, dark=True)

    # 2 — Executive snapshot
    slide = new_slide(prs, "A single view follows the modeled care pathway", "Executive snapshot")
    text(slide, "Illustrative 2026 cohort · five dashboard headline measures", .62, 1.36, 10.7, .26, size=11, fill=MUTED)
    card_data = [
        ("Screened", money_count(vals[0]), "100% of modeled cohort", PALE[0], BLUE),
        ("Elevated BP", money_count(vals[1]), f"{vals[1]/vals[0]:.0%} of screened", PALE[1], RED),
        ("Diagnosed", money_count(vals[2]), f"{vals[2]/vals[0]:.0%} of screened", PALE[2], TEAL),
        ("On treatment", money_count(vals[3]), f"{vals[3]/vals[0]:.0%} of screened", PALE[3], PURPLE),
        ("BP controlled", money_count(vals[4]), f"{vals[4]/vals[0]:.0%} of screened", PALE[4], "119B67"),
    ]
    for i, (name, value, sub, fill, accent) in enumerate(card_data):
        add_card(slide, .60 + i * 2.53, 1.91, 2.34, 1.62, name, value, sub, fill, accent)
    box(slide, .62, 4.04, 12.08, 1.55, WHITE, line="DCE5EF")
    text(slide, "WHAT THE DASHBOARD BRINGS TOGETHER", .9, 4.28, 5.3, .24, size=9, fill=BLUE, bold=True)
    text(slide, "Cascade  ·  monthly screening  ·  state view  ·  age & sex  ·  risk factors  ·  follow-up", .9, 4.68, 10.95, .42, size=16, fill=NAVY, bold=True)
    text(slide, "Filters: year, state, age group, and sex  |  Appearance: light and night modes", .9, 5.22, 11, .24, size=10, fill=MUTED)
    footer(slide, 2)

    # 3 — Care cascade
    slide = new_slide(prs, "The cascade makes hand-offs visible", "Modeled care pathway")
    x0, y0, full_w, bar_h, gap = .98, 1.62, 6.18, .63, .17
    bar_colors = [BLUE, "1672D9", TEAL, GOLD, PURPLE]
    for i, (label, value, bar_color) in enumerate(zip(LABELS, vals, bar_colors)):
        width = full_w * (1 - i * .16)
        x = x0 + (full_w - width) / 2
        y = y0 + i * (bar_h + gap)
        box(slide, x, y, width, bar_h, bar_color, rounded=False)
        conversion = "100%" if i == 0 else f"{value / vals[0]:.0%} of screened"
        text(slide, f"{money_count(value)}  ·  {conversion}", x + .1, y + .07, width - .2, .42, size=15, fill=WHITE, bold=True, align=PP_ALIGN.CENTER)
        text(slide, label, 7.55, y + .05, 2.5, .45, size=13, fill=INK, bold=True)
    box(slide, 9.98, 1.61, 2.64, 4.0, WHITE, line="DCE5EF")
    text(slide, "STAGE CONVERSION", 10.22, 1.88, 2.13, .24, size=9, fill=BLUE, bold=True)
    for i, (name, conversion) in enumerate([("Elevated → diagnosed", vals[2]/vals[1]), ("Diagnosed → treated", vals[3]/vals[2]), ("Treated → controlled", vals[4]/vals[3])]):
        yy = 2.42 + i * .89
        text(slide, name, 10.22, yy, 2.04, .29, size=10, fill=MUTED)
        text(slide, f"{conversion:.0%}", 10.22, yy + .28, 2.05, .36, size=21, fill=NAVY, bold=True)
    text(slide, "Approximate modeled gaps: 209K elevated not diagnosed · 169K diagnosed not treated · 101K treated not controlled", .95, 6.44, 11.6, .36, size=10, fill=INK, bold=True)
    footer(slide, 3)

    # 4 — Trend
    slide = new_slide(prs, "Screened totals rise in the generated series", "Synthetic trend")
    yearly = DATA.groupby(DATA["Month"].dt.year)["Screened"].sum()
    max_v = yearly.max()
    chart_x, chart_y, chart_h = 1.20, 2.05, 3.50
    box(slide, .62, 1.54, 8.35, 4.88, WHITE, line="DCE5EF")
    for tick in range(4):
        yy = chart_y + chart_h - tick * chart_h / 3
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(chart_x), Inches(yy), Inches(7.15), Inches(.009))
        line.fill.solid(); line.fill.fore_color.rgb = color("E5EAF1"); line.line.fill.background()
        text(slide, f"{tick * max_v / 3 / 1_000_000:.1f}M", .75, yy - .12, .38, .22, size=8, fill=MUTED, align=PP_ALIGN.RIGHT)
    for i, (yr, value) in enumerate(yearly.items()):
        bh = value / max_v * chart_h
        bx = 2.02 + i * 2.24
        by = chart_y + chart_h - bh
        box(slide, bx, by, 1.15, bh, [BLUE, TEAL, PURPLE][i], rounded=False)
        text(slide, f"{value/1_000_000:.1f}M", bx - .16, by - .42, 1.48, .32, size=16, fill=NAVY, bold=True, align=PP_ALIGN.CENTER)
        text(slide, str(yr), bx - .1, chart_y + chart_h + .16, 1.35, .3, size=12, fill=INK, bold=True, align=PP_ALIGN.CENTER)
    box(slide, 9.30, 1.54, 3.40, 4.88, NAVY)
    text(slide, "MODELED CHANGE", 9.65, 1.95, 2.72, .28, size=9, fill="9CC9FF", bold=True)
    text(slide, f"+{yearly.loc[2025]/yearly.loc[2024]-1:.0%}", 9.65, 2.48, 2.75, .55, size=31, fill=WHITE, bold=True)
    text(slide, "2024 → 2025", 9.68, 3.02, 2.5, .24, size=10, fill="DCEAFF")
    text(slide, f"+{yearly.loc[2026]/yearly.loc[2025]-1:.0%}", 9.65, 3.61, 2.75, .55, size=31, fill=WHITE, bold=True)
    text(slide, "2025 → 2026", 9.68, 4.15, 2.5, .24, size=10, fill="DCEAFF")
    text(slide, "Growth is built into the seeded demo totals. It is not a real-world trend estimate.", 9.65, 4.78, 2.68, .9, size=11, fill="DCEAFF")
    footer(slide, 4)

    # 5 — Risk and follow-up
    slide = new_slide(prs, "Risk and follow-up panels show the measures to define", "Generated supporting measures")
    box(slide, .62, 1.52, 5.90, 4.92, WHITE, line="DCE5EF")
    text(slide, "RISK-FACTOR FIELDS", .94, 1.88, 4.9, .28, size=10, fill=BLUE, bold=True)
    risk = [("Physical inactivity", 66, BLUE), ("High BMI", 52, TEAL), ("Diabetes", 28, GOLD), ("Smoking", 24, PURPLE)]
    for i, (name, percent, fill) in enumerate(risk):
        yy = 2.43 + i * .79
        text(slide, name, .96, yy, 1.7, .3, size=11, fill=INK, bold=True)
        box(slide, 2.72, yy + .02, 2.60, .25, "EAF0F6", rounded=False)
        box(slide, 2.72, yy + .02, 2.60 * percent / 100, .25, fill, rounded=False)
        text(slide, f"{percent}%", 5.48, yy - .04, .58, .34, size=12, fill=NAVY, bold=True, align=PP_ALIGN.RIGHT)
    text(slide, "Factors can overlap; percentages do not add to a unique-person total.", .96, 5.80, 5.05, .36, size=9, fill=MUTED, italic=True)
    box(slide, 6.80, 1.52, 5.90, 4.92, WHITE, line="DCE5EF")
    text(slide, "FOLLOW-UP MONITORING", 7.12, 1.88, 4.9, .28, size=10, fill=BLUE, bold=True)
    follow = [
        ("BP controlled among treated", vals[4] / vals[3] * 100, 50, "86% among treated; 22.1% of screened"),
        ("Treatment adherence", YEAR["Treatment Adherent"].sum() / vals[3] * 100, 70, "64% of modeled treated count"),
        ("Follow-up within 3 months", YEAR["Follow-up within 3 Months"].sum() / vals[3] * 100, 80, "72% of modeled treated count"),
    ]
    for i, (name, current, target, sub) in enumerate(follow):
        yy = 2.40 + i * 1.12
        text(slide, name, 7.14, yy, 2.65, .3, size=11, fill=INK, bold=True)
        text(slide, f"{current:.0f}%", 10.83, yy - .02, 1.25, .38, size=19, fill=NAVY, bold=True, align=PP_ALIGN.RIGHT)
        text(slide, f"Illustrative target {target}%  ·  {sub}", 7.14, yy + .42, 4.85, .26, size=9, fill=MUTED)
        box(slide, 7.14, yy + .77, 4.82, .11, "EAF0F6", rounded=False)
        box(slide, 7.14, yy + .77, 4.82 * min(current / max(target, current), 1), .11, (TEAL if current >= target else GOLD), rounded=False)
    footer(slide, 5)

    # 6 — Map
    slide = new_slide(prs, "The map is a relative volume view, not a screening rate", "Geographic lens")
    box(slide, .62, 1.48, 7.35, 5.15, WHITE, line="DCE5EF")
    slide.shapes.add_picture(str(MAP_OUT), Inches(2.45), Inches(1.72), height=Inches(4.62))
    box(slide, 8.30, 1.48, 4.40, 5.15, NAVY)
    text(slide, "HOW TO READ THIS MAP", 8.68, 1.91, 3.55, .3, size=10, fill="9CC9FF", bold=True)
    text(slide, "Each state is shaded by its screened-record count relative to the highest state count in the current filter selection.", 8.68, 2.43, 3.47, 1.10, size=15, fill=WHITE)
    text(slide, "It is not a population screening rate. No eligible-population denominator is included in the synthetic data.", 8.68, 3.77, 3.47, .98, size=12, fill="DCEAFF")
    text(slide, "State values are generated allocations. Do not use the map to rank actual need or service performance.", 8.68, 5.04, 3.47, .9, size=12, fill="DCEAFF")
    footer(slide, 6)

    # 7 — Operational use
    slide = new_slide(prs, "Turn the cascade into better data questions", "How to move from prototype to operating view")
    cards = [
        ("01", "Validate the source", "Nominate an owner. Confirm reporting coverage, deduplication, and the date window before loading operational records.", BLUE),
        ("02", "Lock the definitions", "Agree what counts as screened, elevated, diagnosed, treated, controlled, adherent, and followed up.", TEAL),
        ("03", "Add denominators", "Bring eligible-population and service-coverage denominators before calling any state measure a rate.", PURPLE),
    ]
    for i, (number, heading, body, accent) in enumerate(cards):
        xx = .62 + i * 4.07
        box(slide, xx, 1.77, 3.76, 3.67, WHITE, line="DCE5EF")
        text(slide, number, xx + .28, 2.10, .72, .52, size=24, fill=accent, bold=True)
        text(slide, heading, xx + .28, 2.83, 3.13, .48, size=17, fill=NAVY, bold=True)
        text(slide, body, xx + .28, 3.50, 3.15, 1.36, size=12, fill=INK, valign=MSO_ANCHOR.TOP)
    box(slide, .62, 5.84, 11.98, .62, "E4EEFB")
    text(slide, "Use the dashboard to surface questions; use validated data and accountable review to answer them.", .94, 5.99, 11.3, .28, size=12, fill=NAVY, bold=True)
    footer(slide, 7)

    # 8 — Decision and safeguards
    slide = new_slide(prs, "Agree the data foundation before operational interpretation", "Decision requested")
    box(slide, .62, 1.52, 7.40, 4.95, NAVY)
    text(slide, "REQUESTED NEXT STEP", .98, 1.94, 6.5, .30, size=10, fill="9CC9FF", bold=True)
    text(slide, "Nominate a data owner and agree on the first validated extract.", .98, 2.47, 6.42, 1.20, size=25, fill=WHITE, bold=True)
    asks = ["Approved source and access route", "Shared measure and denominator definitions", "Reporting window, refresh cadence, and privacy review"]
    for i, item in enumerate(asks):
        text(slide, "•  " + item, 1.02, 4.10 + i * .48, 6.4, .32, size=12, fill="DCEAFF")
    box(slide, 8.42, 1.52, 4.20, 4.95, WHITE, line="DCE5EF")
    text(slide, "SAFE INTERPRETATION", 8.77, 1.94, 3.45, .30, size=10, fill=BLUE, bold=True)
    text(slide, "Synthetic aggregates only", 8.77, 2.52, 3.38, .46, size=16, fill=NAVY, bold=True)
    text(slide, "Not patient records\nNot official Nigerian statistics\nNot clinical decision support", 8.77, 3.12, 3.25, 1.22, size=12, fill=INK)
    text(slide, "Once definitions and source data are agreed, replace the generated dataset and review the output with programme teams.", 8.77, 4.74, 3.22, 1.08, size=11, fill=MUTED)
    footer(slide, 8)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(f"Created {OUT}")


if __name__ == "__main__":
    build()
