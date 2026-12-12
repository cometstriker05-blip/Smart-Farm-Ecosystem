"""Environmental risks: heat, dry soil, humidity and heavy rain right now."""

import datetime as dt

import streamlit as st

import farm_core
from ui import components as c
from ui import state
from ui.icons import icon
from ui.i18n import join, t
from ui.labels import LEVEL_TONE, METRICS, RISKS, esc, fmt_clock, fmt_metric, risk_title

RULES = farm_core.rules()

GUIDANCE = {
    "High": "Immediate attention is recommended. Check the high-risk environmental conditions "
            "and take suitable protective measures.",
    "Moderate": "Some environmental conditions need attention. Monitor your farm regularly "
                "and take preventive measures.",
    "Low": "Environmental conditions are currently within the monitoring thresholds. "
           "Continue regular observation.",
}

head, action = st.columns([3, 1], vertical_alignment="bottom")
with head:
    c.render(c.page_header(
        t("Field intelligence"), "shield", t("Environmental risks"),
        t("How heat, dry soil, humidity and heavy rain threaten the field right now, measured against fixed "
          "risk thresholds."),
    ))
with action:
    with st.container(horizontal_alignment="right"):
        rerun = st.button(t("Run a new analysis"), type="primary", icon=":material/refresh:", key="risk_go")

if rerun or "risk_data" not in st.session_state:
    try:
        data = farm_core.get_json("environmental-risks")
        data["at"] = dt.datetime.now(dt.timezone.utc)
        st.session_state["risk_data"] = data
    except farm_core.BackendError as exc:
        c.render(c.error_card(t("Can't analyse the field right now"), str(exc)))
        st.stop()

data = st.session_state["risk_data"]
overall = data["overall_risk"]
risks = data["risks"]
elevated = [r for r in risks if r["level"] != "Low"]
tone = LEVEL_TONE[overall]

if elevated:
    names = join(t(r["risk"].replace(" Risk", "").lower()) for r in elevated)
    body = t("{n} of {total} factors are elevated: {names}.", n=len(elevated), total=len(risks), names=names)
else:
    body = t("All {n} factors are within their normal ranges.", n=len(risks))
c.render(c.banner(tone, {"good": "check", "warn": "alert", "crit": "octagon"}[tone],
                  t("Overall risk: {level}", level=t(overall)), body))
st.space("small")


def risk_row(risk):
    name = risk["risk"]
    meta = RISKS[name]
    metric = METRICS[meta["metric"]]
    level_tone = LEVEL_TONE[risk["level"]]
    moderate, high = RULES["risk"][name]
    unit = metric["unit"]
    lo, hi = meta["scale"]
    ticks = [(moderate, f"{moderate}{unit}"), (high, f"{high}{unit}")]
    sign = "≤" if meta["inverse"] else "≥"
    thresholds = t("Moderate at {sign}{moderate}{unit} · high at {sign}{high}{unit}",
                   sign=sign, moderate=moderate, high=high, unit=unit)
    label = risk_title(name)
    level = t(risk["level"])
    return (
        '<div class="sf-risk">'
        f'<div class="sf-risk-icon {level_tone}">{icon(meta["icon"], 22)}</div>'
        "<div>"
        '<div class="sf-risk-top">'
        f'<div><div class="sf-risk-name">{esc(label)}</div>'
        f'<div style="margin-top:.3rem">{c.chip(t("{level} risk", level=level), level_tone)}</div></div>'
        f'<div class="sf-risk-value">{esc(fmt_metric(meta["metric"], risk["value"]))}<small>{esc(unit)}</small></div>'
        "</div>"
        + c.meter(risk["value"], lo, hi, level_tone, ticks,
                  label=f"{label}: {risk['value']}{unit}, {level}")
        + f'<div class="sf-risk-msg">{esc(t(risk["message"]))}</div>'
        + f'<div class="sf-note" style="margin:.1rem 0 .3rem">{esc(thresholds)}</div>'
        "</div></div>"
    )


left, right = st.columns([1.6, 1], gap="medium")
with left:
    with st.container(key="card_risks"):
        stamp = c.chip(t("Analysed at {time}", time=fmt_clock(state.local(data["at"]))), "neutral", "clock")
        c.render(c.section(t("Risk factors"), t("Each factor against its moderate and high thresholds."),
                           "gauge", right=stamp))
        c.render('<div style="margin-top:.6rem">' + "".join(risk_row(r) for r in risks) + "</div>")
with right:
    with st.container(key="card_guidance"):
        c.render(c.section(t("What this means"), None, "sprout"))
        c.render(c.callout(t("Overall risk: {level}", level=t(overall)), t(GUIDANCE[overall]),
                           {"good": "check", "warn": "alert", "crit": "octagon"}[tone]))
        readings = data["sensor_readings"]
        rows = "".join(
            f'<div class="sf-zone"><div class="sf-zone-name" style="font-weight:500">'
            f'<span class="sf-kpi-icon" style="width:28px;height:28px;border-radius:9px">{icon(m["icon"], 15)}</span>'
            f'{esc(t(m["label"]))}</div><div class="sf-alt-val">{esc(fmt_metric(k, readings[k]))} {esc(m["unit"])}</div></div>'
            for k, m in METRICS.items()
        )
        c.render(f'<div class="sf-mini-label">{esc(t("Readings used"))}</div>' + rows)
        c.render('<div class="sf-note" style="margin-top:1rem">'
                 + esc(t("Risk levels are based on simulated sensor readings and initial demonstration thresholds. "
                         "They are not confirmed field warnings.")) + "</div>")
    st.page_link("views/recommendations.py", label=t("Turn these risks into an action plan"),
                 icon=":material/checklist:")
