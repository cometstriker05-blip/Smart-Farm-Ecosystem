"""Diagnosis history: every scan, what it found, and how sure the model was."""

import pandas as pd
import streamlit as st

import farm_core
from ui import charts
from ui import components as c
from ui import state
from ui.i18n import crop_name, keep, lang, t
from ui.labels import HEALTH_LABEL, esc, fmt_num

c.render(c.page_header(
    t("Crop health"), "history", t("Diagnosis history"),
    t("Every leaf the model has checked, what it found and how sure it was."),
))

try:
    items = state.diagnoses(500)
except farm_core.BackendError as exc:
    c.render(c.error_card(t("Can't load the diagnosis history"), str(exc)))
    st.stop()

if not items:
    with st.container(key="card_empty"):
        c.render(c.empty_state("scan", t("No scans yet"),
                               t("Scan your first leaf and every result will be kept here.")))
        st.page_link("views/scanner.py", label=t("Scan a leaf"), icon=":material/center_focus_strong:")
    st.stop()

frame = pd.DataFrame(items)
frame["status_label"] = frame["status"].map(lambda s: HEALTH_LABEL.get(s, s))
frame["finding_en"] = frame["crop"] + " · " + frame["condition"]
frame["crop"] = frame["crop"].map(crop_name)
frame["condition"] = frame["condition"].map(t)
frame["finding"] = frame["crop"] + " · " + frame["condition"]

# One filter row scopes everything below it.
f1, f2 = st.columns([1.4, 1], gap="medium", vertical_alignment="bottom")
with f1:
    query = st.text_input(t("Search findings"), placeholder=t("Search by crop or condition, e.g. rust"),
                          key="hist_query", label_visibility="collapsed")
with f2:
    statuses = st.pills(t("Health"), ["Healthy", "Needs attention", "Unhealthy"], format_func=t,
                        selection_mode="multi", key=keep("hist_status", []), label_visibility="collapsed")
    st.session_state["hist_status"] = statuses

view = frame
if query:
    needle = query.strip().lower()
    view = view[view["finding"].str.lower().str.contains(needle, regex=False)
                | view["finding_en"].str.lower().str.contains(needle, regex=False)]
if statuses:
    view = view[view["status_label"].isin(statuses)]

if view.empty:
    with st.container(key="card_nomatch"):
        c.render(c.empty_state("history", t("No scans match these filters"),
                               t("Clear the search or pick another health status.")))
    st.stop()

total = len(view)
healthy = int((view["tone"] == "good").sum())
problems = view[view["tone"] != "good"]
if problems.empty:
    top_issue, top_sub = t("None found"), t("No scan showed a problem")
else:
    top_counts = problems["finding"].value_counts()
    top_issue = top_counts.index[0]
    top_sub = t("{n} of {total} scans with a problem", n=top_counts.iloc[0], total=len(problems))
c.render(
    '<div class="sf-stats sf-rise" style="--d:60ms">'
    + c.stat(t("Scans"), f"{total:,}", sub=t("of {n} in total", n=f"{len(frame):,}"), icon_name="scan")
    + c.stat(t("Healthy leaves"), f"{healthy / total * 100:.0f}", "%",
             t("{n} of {total} scans", n=healthy, total=total), "check")
    + c.stat(t("Most frequent problem"), top_issue, sub=top_sub, icon_name="microscope", text=True)
    + c.stat(t("Average confidence"), fmt_num(view["confidence"].mean(), 1), "%", t("How sure the model was"), "target")
    + "</div>"
)
st.space("small")

left, right = st.columns([1.5, 1], gap="medium")
with left:
    with st.container(key="card_findings"):
        counts = view["finding"].value_counts()
        if len(counts) > 8:
            counts = pd.concat([counts.iloc[:7], pd.Series({t("Other findings"): counts.iloc[7:].sum()})])
        bars = counts.rename_axis("finding").reset_index(name="scans")
        c.render(c.section(t("What the model found"), t("Scans per finding, most frequent first."), "microscope"))
        st.altair_chart(charts.ranked_bars(bars, "finding", "scans", t("Scans")), theme=None, width="stretch")
with right:
    with st.container(key="card_split"):
        c.render(c.section(t("Health split"), t("Share of scans in each health status."), "leaf"))
        parts = []
        legend = []
        for status, tone in (("Healthy", "good"), ("Needs attention", "warn"), ("Unhealthy", "crit")):
            count = int((view["status_label"] == status).sum())
            if count == 0:
                continue
            share = count / total * 100
            label = f"{share:.0f}%" if share >= 12 else ""
            tip = t("{status}: {n} scans ({share}%)", status=t(status), n=count, share=f"{share:.0f}")
            parts.append(f'<div class="{tone}" style="flex:{count}" title="{esc(tip)}">{label}</div>')
            legend.append(f'<div class="sf-zone"><div class="sf-zone-name">'
                          f'<span class="sf-zone-sw" style="background:var(--sf-{tone})"></span>{esc(t(status))}</div>'
                          f'<div class="sf-alt-val">{count} · {share:.0f}%</div></div>')
        c.render(f'<div class="sf-seg" role="img" aria-label="{esc(t("Health split of scans"))}">' + "".join(parts) + "</div>"
                 + "".join(legend))

st.space("small")
with st.container(key="card_table"):
    c.render(c.section(t("All scans"), t("{n} scans, newest first.", n=f"{total:,}"), "history"))
    table = view.sort_values("id", ascending=False)[
        ["when", "crop", "condition", "status_label", "confidence", "filename"]
    ].copy()
    table["status_label"] = table["status_label"].map(t)
    colours = {t("Healthy"): "#1E5E35", t("Needs attention"): "#6B4700", t("Unhealthy"): "#8E2219"}
    styled = table.style.map(lambda v: f"color: {colours.get(v, '#102A1E')}; font-weight: 600",
                             subset=["status_label"])
    # Month names in grid dates are English-only, so other languages get numeric dates.
    when_format = "D MMM YYYY, h:mm a" if lang() == "en" else "DD/MM/YYYY, HH:mm"
    st.dataframe(
        styled, hide_index=True, width="stretch", height=min(42 + 36 * len(table), 520),
        column_config={
            "when": st.column_config.DatetimeColumn(t("Scanned"), format=when_format),
            "crop": st.column_config.TextColumn(t("Crop")),
            "condition": st.column_config.TextColumn(t("Condition")),
            "status_label": st.column_config.TextColumn(t("Health")),
            "confidence": st.column_config.ProgressColumn(t("Confidence"), format="%.1f%%",
                                                          min_value=0, max_value=100, color="#1B7A72"),
            "filename": st.column_config.TextColumn(t("Photo file")),
        },
    )
