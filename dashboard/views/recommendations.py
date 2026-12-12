"""Farmer recommendations: today's action plan, most urgent first."""

import datetime as dt

import streamlit as st

import farm_core
from ui import components as c
from ui import state
from ui.icons import icon
from ui.i18n import t
from ui.labels import LEVEL_PRIORITY, LEVEL_TONE, METRICS, RISKS, esc, fmt_clock, fmt_metric, risk_title

GUIDANCE = {
    "High": "One or more environmental risks are high. Prioritise protective actions and inspect "
            "your field conditions.",
    "Moderate": "Some environmental conditions need attention. Follow the recommendations and "
                "monitor your farm.",
    "Low": "Environmental conditions are currently within the monitoring thresholds. "
           "Continue regular observation.",
}
ORDER = {"High": 0, "Moderate": 1, "Low": 2}

head, action = st.columns([3, 1], vertical_alignment="bottom")
with head:
    c.render(c.page_header(
        t("Field intelligence"), "list_checks", t("Farmer recommendations"),
        t("Today's action plan, most urgent first. Tick off each step as you finish it."),
    ))
with action:
    with st.container(horizontal_alignment="right"):
        regenerate = st.button(t("Make a new plan"), type="primary", icon=":material/refresh:", key="plan_go")

if regenerate or "plan_data" not in st.session_state:
    try:
        data = farm_core.get_json("farmer-recommendations")
        data["at"] = dt.datetime.now(dt.timezone.utc)
        data["id"] = st.session_state.get("plan_data", {}).get("id", 0) + 1
        st.session_state["plan_data"] = data
    except farm_core.BackendError as exc:
        c.render(c.error_card(t("Can't build a plan right now"), str(exc)))
        st.stop()

plan = st.session_state["plan_data"]
actions = sorted(plan["recommendations"], key=lambda r: ORDER.get(r["level"], 3))
done = sum(bool(st.session_state.get(f"done_{plan['id']}_{i}")) for i in range(len(actions)))
urgent = sum(r["level"] == "High" for r in actions)
overall = plan["overall_risk"]
tone = LEVEL_TONE[overall]

summary, conditions = st.columns([1.15, 1], gap="medium")
with summary:
    with st.container(key="card_summary"):
        pct = done / len(actions) * 100 if actions else 0
        c.render(
            c.section(t("Today's plan"), t("Made at {time} from the latest reading.", time=fmt_clock(state.local(plan["at"]))),
                      "list_checks", right=c.chip(t("Overall risk: {level}", level=t(overall)), tone))
            + '<div class="sf-sec" style="margin-top:1rem;align-items:flex-end">'
            f'<div class="sf-stat-value" style="margin:0">{done}<small>{esc(t("of {n} done", n=len(actions)))}</small></div>'
            f'<div class="sf-note">{esc(t("{urgent} urgent · {rest} to watch or routine", urgent=urgent, rest=len(actions) - urgent))}</div></div>'
            f'<div class="sf-progress" role="progressbar" aria-valuemin="0" aria-valuemax="{len(actions)}" '
            f'aria-valuenow="{done}"><div style="width:{pct:.0f}%"></div></div>'
        )
with conditions:
    with st.container(key="card_conditions"):
        readings = plan["sensor_readings"]
        rows = "".join(
            f'<div class="sf-zone"><div class="sf-zone-name" style="font-weight:500">'
            f'<span class="sf-kpi-icon" style="width:28px;height:28px;border-radius:9px">{icon(m["icon"], 15)}</span>'
            f'{esc(t(m["label"]))}</div><div class="sf-alt-val">{esc(fmt_metric(k, readings[k]))} {esc(m["unit"])}</div></div>'
            for k, m in METRICS.items()
        )
        c.render(c.section(t("Conditions behind this plan"), None, "activity") + rows)

st.space("small")
for i, item in enumerate(actions):
    level_tone = LEVEL_TONE[item["level"]]
    meta = RISKS.get(item["risk"], {"icon": "leaf"})
    with st.container(key=f"card_act_{level_tone}_{i}"):
        c.render(
            '<div class="sf-act-head">'
            f'<span class="sf-act-n">{i + 1:02d}</span>'
            f'<span class="sf-risk-icon {level_tone}" style="width:36px;height:36px;border-radius:12px">'
            f'{icon(meta["icon"], 18)}</span>'
            f'<div class="sf-act-title">{esc(risk_title(item["risk"]))}</div>'
            f'{c.chip(t(LEVEL_PRIORITY[item["level"]]), level_tone)}</div>'
            f'<div class="sf-act-body">{esc(t(item["recommendation"]))}</div>'
        )
        st.checkbox(t("Mark as done"), key=f"done_{plan['id']}_{i}")

st.space("small")
c.render(c.callout(t("General guidance"), t(GUIDANCE[overall]), "sprout"))
c.render('<div class="sf-note" style="margin-top:.8rem">'
         + esc(t("These recommendations are generated using simulated sensor readings and demonstration thresholds. "
                 "Verify field conditions before taking farming actions.")) + "</div>")
