"""Altair charts in the SmartFarm style.

Rules (from the data-viz method): one series hue, 2px lines with a ~10% area
wash, hairline solid gridlines, a crosshair + tooltip layer, a direct label on
the latest point only, and reference lines labelled in text ink.
"""

import altair as alt
import pandas as pd

from . import i18n
from .i18n import t

FONT = "Anek Latin, Anek Tamil, Anek Devanagari, sans-serif"
INK = "#102A1E"
INK_2 = "#4F6357"
GRID = "#E6ECE2"
AXIS = "#C9D4C4"
DATA = "#1B7A72"
GOOD = "#2F8A50"
GOOD_TEXT = "#1E5E35"
WARN = "#B98200"
CRIT = "#C4382B"

# Readings further apart than this are drawn as separate line segments, so the
# chart never implies data across a gap when nobody was logging readings.
GAP = pd.Timedelta(hours=2)


def _style(chart, height):
    return (
        chart.properties(height=height)
        .configure(font=FONT, background="transparent", padding={"left": 0, "right": 6, "top": 10, "bottom": 0})
        .configure_view(stroke=None)
        .configure_axis(
            labelFont=FONT, labelColor=INK_2, labelFontSize=12, labelPadding=6,
            titleFont=FONT, titleColor=INK_2, titleFontSize=12, titleFontWeight=500,
            gridColor=GRID, gridWidth=1, domainColor=AXIS, tickColor=AXIS,
        )
        .configure_axisY(domain=False, ticks=False, labelPadding=8)
        .configure_axisX(grid=False, tickSize=4)
        .configure_text(font=FONT)
    )


def _gap_text(delta):
    hours = delta.total_seconds() / 3600
    if hours < 48:
        return t("{n} h gap", n=f"{hours:.0f}")
    return t("{n} d gap", n=f"{hours / 24:.0f}")


def _clock(moment, with_day):
    text = i18n.clock(moment)
    return f"{moment.day} {i18n.month(moment, short=True)} {text}" if with_day else text


def trend(df, field, label, unit, decimals=1, band=None, rules=(), y_domain=None,
          height=230, kind="line"):
    """Sensor readings in order, evenly spaced, with gaps marked.

    Readings are logged on visits, so long gaps are normal. Spacing readings
    evenly keeps every point readable; a labelled marker shows each gap and
    lines never bridge it. The tooltip always shows the exact time.

    band:  (low, high, text) shaded reference range, e.g. a crop's ideal moisture.
    rules: [(value, text, colour)] labelled reference lines (thresholds).
    kind:  "line" (area wash + line) or "lollipop" (discrete amounts like rain).
    """
    data = df[["ts", field]].dropna().sort_values("ts").reset_index(drop=True)
    data["ts"] = data["ts"].dt.tz_localize(None)  # already in the visitor's zone
    data["idx"] = range(len(data))
    gaps = data["ts"].diff()
    data["segment"] = (gaps > GAP).cumsum()
    lonely = data[data.groupby("segment")["idx"].transform("size") == 1]
    fmt = f".{decimals}f"
    suffix = {"%": "%", "°C": "°", "mm": " mm"}.get(unit, "")
    count = len(data)

    with_day = data["ts"].dt.date.nunique() > 1
    labels = [_clock(t, with_day) for t in data["ts"]]
    ticks = sorted({round(i * (count - 1) / 5) for i in range(6)}) if count > 1 else [0]
    label_expr = "[" + ",".join('"' + s + '"' for s in labels) + "][datum.value]"
    x = alt.X("idx:Q", title=None,
              scale=alt.Scale(domain=[-0.6, max(count - 0.4, 0.6)], nice=False, zero=False),
              axis=alt.Axis(values=ticks, labelExpr=label_expr, labelOverlap=True, grid=False))
    scale = (alt.Scale(domain=list(y_domain), nice=False, zero=False, clamp=True)
             if y_domain else alt.Scale(nice=True, zero=(kind == "lollipop")))
    axis_y = alt.Axis(tickCount=4, labelExpr=f"datum.label + '{suffix}'")
    y = alt.Y(f"{field}:Q", title=None, scale=scale, axis=axis_y)

    base = alt.Chart(data).encode(x=x)
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["idx"], empty=False, clear="pointerout")
    layers = []

    if band:
        low, high, text = band
        frame = pd.DataFrame({"lo": [low], "hi": [high], "text": [text]})
        layers.append(alt.Chart(frame).mark_rect(color=GOOD, opacity=0.09).encode(y="lo:Q", y2="hi:Q"))
        layers.append(
            alt.Chart(frame).mark_text(align="left", baseline="top", dx=8, dy=6, color=GOOD_TEXT,
                                       fontSize=11.5, fontWeight=600)
            .encode(x=alt.value(0), y="hi:Q", text="text:N"))

    for value, text, colour in rules:
        frame = pd.DataFrame({"v": [value], "text": [text]})
        layers.append(alt.Chart(frame).mark_rule(color=colour, strokeDash=[5, 4], strokeWidth=1.3)
                      .encode(y="v:Q"))
        layers.append(
            alt.Chart(frame).mark_text(align="left", baseline="bottom", dx=8, dy=-5, color=INK_2,
                                       fontSize=11.5, fontWeight=600)
            .encode(x=alt.value(0), y="v:Q", text="text:N"))

    breaks = data.loc[gaps > GAP, ["idx"]].copy()
    if not breaks.empty:
        breaks["at"] = breaks["idx"] - 0.5
        breaks["text"] = [_gap_text(gaps[i]) for i in breaks.index]
        layers.append(alt.Chart(breaks).mark_rule(color="#B9C7BD", strokeWidth=1, strokeDash=[2, 3])
                      .encode(x=alt.X("at:Q")))
        layers.append(alt.Chart(breaks).mark_text(baseline="top", dy=2, color=INK_2, fontSize=10.5,
                                                  fontWeight=600)
                      .encode(x=alt.X("at:Q"), y=alt.value(0), text="text:N"))

    if kind == "lollipop":
        layers.append(base.mark_rule(color=DATA, strokeWidth=2, strokeCap="round")
                      .encode(y=y, y2=alt.datum(0)))
        layers.append(base.mark_circle(color=DATA, size=52, opacity=1, stroke="white", strokeWidth=1.5)
                      .encode(y=y))
    else:
        area_y = alt.Y(f"{field}:Q", title=None, scale=scale, stack=None, axis=axis_y)
        layers.append(base.mark_area(color=DATA, opacity=0.10, interpolate="monotone", clip=True)
                      .encode(y=area_y, detail="segment:N"))
        layers.append(base.mark_line(color=DATA, strokeWidth=2, interpolate="monotone",
                                     strokeCap="round", strokeJoin="round", clip=True)
                      .encode(y=y, detail="segment:N"))
        if not lonely.empty:
            layers.append(alt.Chart(lonely).mark_point(filled=True, size=50, color=DATA, opacity=1)
                          .encode(x=x, y=y))

    tooltip = [
        alt.Tooltip("ts:T", title=t("Time"),
                    format="%d %b %Y, %I:%M:%S %p" if i18n.lang() == "en" else "%d/%m/%Y, %H:%M:%S"),
        alt.Tooltip(f"{field}:Q", title=f"{label} ({unit})", format=fmt),
    ]
    layers.append(base.mark_point(size=420, opacity=0).encode(y=y, tooltip=tooltip).add_params(hover))
    layers.append(base.mark_rule(color="#8FA597", strokeWidth=1)
                  .encode(opacity=alt.condition(hover, alt.value(0.9), alt.value(0))))
    layers.append(base.mark_point(filled=True, size=80, color=DATA, stroke="white", strokeWidth=2)
                  .encode(y=y, opacity=alt.condition(hover, alt.value(1), alt.value(0)), tooltip=tooltip))

    last = data.tail(1)
    if not last.empty:
        layers.append(alt.Chart(last).mark_point(filled=True, size=80, color=DATA, stroke="white",
                                                 strokeWidth=2, opacity=1).encode(x=x, y=y))
        layers.append(alt.Chart(last).mark_text(align="right", baseline="bottom", dx=-9, dy=-9,
                                                color=INK, fontSize=12.5, fontWeight=700)
                      .encode(x=x, y=y, text=alt.Text(f"{field}:Q", format=fmt)))

    return _style(alt.layer(*layers), height)


def ranked_bars(frame, category, value, value_title, height_per=34):
    """Ranked horizontal bars (one hue), value printed at each bar tip."""
    rows = len(frame)
    y = alt.Y(f"{category}:N", sort="-x", title=None,
              axis=alt.Axis(labelLimit=230, ticks=False, domain=False, labelPadding=10, labelFontSize=12.5))
    x = alt.X(f"{value}:Q", title=None, axis=None, scale=alt.Scale(nice=False, zero=True,
              domain=[0, max(1, float(frame[value].max()) * 1.18)]))
    base = alt.Chart(frame).encode(y=y, x=x, tooltip=[
        alt.Tooltip(f"{category}:N", title=t("Finding")), alt.Tooltip(f"{value}:Q", title=value_title)])
    bars = base.mark_bar(color=DATA, size=18, cornerRadiusEnd=4)
    text = base.mark_text(align="left", dx=7, color=INK, fontSize=12.5, fontWeight=700).encode(text=f"{value}:Q")
    return _style(alt.layer(bars, text), max(120, rows * height_per))
