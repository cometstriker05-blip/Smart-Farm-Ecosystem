"""HTML building blocks. Every function returns a string; render with st.html.

All user or model text passes through esc() before it reaches HTML.
"""

import streamlit as st

from .icons import icon
from .i18n import t
from .labels import TONE_ICON, esc


def lang_is_en():
    from .i18n import lang
    return lang() == "en"


def render(markup):
    """Render custom HTML. st.markdown keeps inline SVG (st.html strips it).

    Whitespace is collapsed so markdown never mistakes indentation for code.
    """
    body = " ".join(str(markup).split())
    st.markdown(f'<div class="sf-md">{body}</div>', unsafe_allow_html=True)


def page_header(eyebrow, eyebrow_icon, title, lede):
    return (
        '<header class="sf-head sf-rise">'
        f'<div class="sf-eyebrow">{icon(eyebrow_icon, 16)}{esc(eyebrow)}</div>'
        f'<div class="sf-title" role="heading" aria-level="1">{esc(title)}</div>'
        f'<div class="sf-lede">{esc(lede)}</div>'
        "</header>"
    )


def section(title, subtitle=None, icon_name=None, right=""):
    ic = icon(icon_name, 18) if icon_name else ""
    sub = f'<div class="sf-sec-sub">{esc(subtitle)}</div>' if subtitle else ""
    return (
        '<div class="sf-sec">'
        f'<div><div class="sf-sec-title" role="heading" aria-level="2">{ic}{esc(title)}</div>{sub}</div>'
        f"<div>{right}</div>"
        "</div>"
    )


def chip(text, tone="neutral", icon_name=None, show_icon=True):
    name = icon_name or TONE_ICON.get(tone)
    ic = icon(name, 14, 2.1) if (show_icon and name) else ""
    return f'<span class="sf-chip {tone}">{ic}{esc(text)}</span>'


def live_chip(live, reading_time_text, dark=False):
    cls = "dark" if dark else "neutral"
    if live:
        return f'<span class="sf-chip {cls}"><span class="sf-live-dot"></span>' + esc(t("Live · updates every 5 s")) + '</span>'
    return f'<span class="sf-chip {cls}">{icon("clock", 14, 2.1)}{esc(t("Reading at {time}", time=reading_time_text))}</span>'


def sparkline(values, width=240, height=34, pad=4):
    vals = [float(v) for v in values if v is not None]
    if len(vals) < 2:
        return f'<div class="sf-spark-empty">{esc(t("Collecting readings…"))}</div>'
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    step = (width - 2 * pad) / (len(vals) - 1)
    pts = [(pad + i * step, pad + (1 - (v - lo) / span) * (height - 2 * pad)) for i, v in enumerate(vals)]
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lx, ly = pts[-1]
    return (
        '<div class="sf-spark-wrap">'
        f'<svg class="sf-spark" viewBox="0 0 {width} {height}" preserveAspectRatio="none" aria-hidden="true">'
        f'<path d="{path}" fill="none" stroke="#A7B7AC" stroke-width="1.6" vector-effect="non-scaling-stroke" '
        'stroke-linejoin="round" stroke-linecap="round"/></svg>'
        f'<span class="sf-spark-dot" style="left:{lx / width * 100:.2f}%;top:{ly / height * 100:.2f}%"></span>'
        "</div>"
    )


def kpi_tile(label, icon_name, value_text, unit, delta_text, status_html, spark_html):
    return (
        '<div class="sf-kpi">'
        f'<div class="sf-kpi-head"><span class="sf-kpi-icon">{icon(icon_name, 17)}</span>{esc(label)}</div>'
        '<div class="sf-kpi-row">'
        f'<div class="sf-kpi-value">{esc(value_text)}<span class="sf-kpi-unit">{esc(unit)}</span></div>'
        f'<div class="sf-kpi-delta">{esc(delta_text)}</div>'
        "</div>"
        f"{spark_html}"
        f"<div>{status_html}</div>"
        "</div>"
    )


def stat(label, value, unit="", sub="", icon_name=None, text=False):
    """Stat tile. text=True for word values (smaller type that wraps)."""
    ic = icon(icon_name, 16) if icon_name else ""
    unit_html = f"<small>{esc(unit)}</small>" if unit else ""
    sub_html = f'<div class="sf-stat-sub">{esc(sub)}</div>' if sub else ""
    return (
        '<div class="sf-stat">'
        f'<div class="sf-stat-label">{ic}{esc(label)}</div>'
        f'<div class="sf-stat-value{" text" if text else ""}" title="{esc(value)}">{esc(value)}{unit_html}</div>'
        f"{sub_html}</div>"
    )


TONE_FILL = {"good": "var(--sf-good)", "warn": "var(--sf-warn)", "crit": "var(--sf-crit)", "data": "var(--sf-data)"}


def meter(value, lo, hi, tone, ticks=(), thin=False, label=None):
    """Horizontal meter. ticks: [(value, text)]. Fill colour carries severity."""
    span = (hi - lo) or 1
    pct = max(0.0, min(100.0, (float(value) - lo) / span * 100))
    tick_html = "".join(
        f'<span class="sf-meter-tick" style="left:{max(0, min(100, (t - lo) / span * 100)):.2f}%">'
        f"<span>{esc(text)}</span></span>"
        for t, text in ticks
    )
    aria = f' role="img" aria-label="{esc(label)}"' if label else ' aria-hidden="true"'
    cls = "sf-meter sf-meter-thin" if thin else "sf-meter"
    return (
        f'<div class="{cls}"{aria}>'
        f'<div class="sf-meter-fill" style="width:{pct:.2f}%;background:{TONE_FILL.get(tone, tone)}"></div>'
        f"{tick_html}</div>"
    )


def banner(tone, icon_name, title, body):
    return (
        f'<div class="sf-banner {tone} sf-rise">'
        f'<div class="sf-banner-icon">{icon(icon_name, 26, 2)}</div>'
        f'<div><div class="sf-banner-title">{esc(title)}</div>'
        f'<div class="sf-banner-body">{esc(body)}</div></div>'
        "</div>"
    )


def callout(title, body, icon_name="info"):
    return (
        '<div class="sf-callout">'
        f'<div class="sf-callout-title">{icon(icon_name, 17)}{esc(title)}</div>'
        f'<div class="sf-p">{esc(body)}</div></div>'
    )


def empty_state(icon_name, title, body):
    return (
        '<div class="sf-empty">'
        f'<div class="sf-empty-icon">{icon(icon_name, 26)}</div>'
        f'<div class="sf-empty-title">{esc(title)}</div>'
        f'<div class="sf-p">{esc(body)}</div></div>'
    )


def error_card(title, detail):
    return (
        '<div class="sf-banner crit">'
        f'<div class="sf-banner-icon">{icon("octagon", 26, 2)}</div>'
        f'<div><div class="sf-banner-title">{esc(title)}</div>'
        f'<div class="sf-banner-body">{esc(detail)}</div></div></div>'
    )
