"""Sensor analytics: every reading charted against the crop's limits, plus the log.

Keeps the original page's content - soil moisture, temperature and humidity
history graphs and the complete sensor records - with a richer presentation.
"""

import streamlit as st

import farm_core
from ui import charts
from ui import components as c
from ui import state
from ui.i18n import crop_name, keep, lang, t
from ui.labels import ALERTS, CROP_NAMES, METRICS, fmt_metric, fmt_num

RULES = farm_core.rules()

c.render(c.page_header(
    t("Field intelligence"), "activity", t("Sensor analytics"),
    t("Every reading from the field station, charted against your crop's limits, with the complete sensor "
      "log below."),
))

controls = st.container()
with controls:
    limit = st.segmented_control(t("Show the last"), [25, 50, 100, 250], required=True,
                                 format_func=lambda n: t("{n} readings", n=n), key=keep("analytics_range", 100))
    st.session_state["analytics_range"] = limit
    # On its own line under the range picker, so longer translations never collide with it.
    live_html = (c.live_chip(True, "") if state.live()
                 else c.chip(t("A new reading is logged on each visit"), "neutral", "clock"))
    c.render(f'<div style="margin-top:.5rem">{live_html}</div>')


def stat_tile(frame, key):
    meta = METRICS[key]
    values = frame[key].dropna()
    latest = values.iloc[-1]
    if len(values) >= 2:
        delta = latest - values.iloc[-2]
        change = (t("No change since the last reading") if round(delta, meta["decimals"]) == 0 else
                  t("{arrow} {value} since the last reading", arrow="▲" if delta > 0 else "▼",
                    value=fmt_num(abs(delta), meta["decimals"])))
    else:
        change = t("First reading")
    return c.stat(t(meta["label"]), fmt_metric(key, latest), meta["unit"],
                  t("{change} · range {lo}–{hi}", change=change, lo=fmt_metric(key, values.min()),
                    hi=fmt_metric(key, values.max())),
                  meta["icon"])


@st.fragment(run_every=state.live_every(), key="analytics_live")
def analytics(limit):
    crop = state.crop()
    name = crop_name(CROP_NAMES.get(crop, crop), lower=True)
    profile = RULES["crops"][crop]
    try:
        state.take_reading()  # each view logs a reading, as the original page did
        frame = state.history_frame(limit)
    except farm_core.BackendError as exc:
        c.render(c.error_card(t("Can't load sensor history"), str(exc)))
        return
    if frame.empty:
        c.render(c.empty_state("activity", t("No readings yet"),
                               t("Open the Dashboard or turn on the live sensor feed to start logging readings.")))
        return

    c.render('<div class="sf-stats">' + "".join(stat_tile(frame, k) for k in METRICS) + "</div>")
    st.space("small")

    panels = [
        ("soil_moisture", t("Soil moisture history"),
         t("Shaded band: ideal range for {crop}.", crop=name),
         dict(band=(profile["moisture_low"], profile["moisture_high"],
                    t("Ideal for {crop} {low}–{high}%", crop=name, low=profile["moisture_low"],
                      high=profile["moisture_high"])),
              y_domain=(0, 100))),
        ("temperature", t("Temperature history"),
         t("Dashed line: heat-stress limit for {crop}.", crop=name),
         dict(rules=[(profile["heat_max"], t("Heat stress above {limit}°C", limit=profile["heat_max"]), charts.CRIT)])),
        ("humidity", t("Humidity history"),
         t("Dashed line: above this, with mild temperatures, fungal disease is more likely."),
         dict(rules=[(RULES["disease_humidity"], t("Disease-friendly above {limit}%", limit=RULES["disease_humidity"]),
                      charts.WARN)], y_domain=(0, 100))),
        ("rain_forecast_mm", t("Rain forecast history"),
         t("Forecast rain for the next 24 hours at each reading."),
         dict(kind="lollipop", decimals=0,
              rules=[(RULES["rain_delay_mm"], t("{mm} mm+: hold irrigation of dry soil", mm=RULES["rain_delay_mm"]),
                      charts.INK_2),
                     (RULES["flood_rain_mm"], t("{mm} mm+: heavy rain", mm=RULES["flood_rain_mm"]), charts.WARN)])),
    ]
    for key, title, subtitle, options in panels:
        meta = METRICS[key]
        with st.container(key=f"card_chart_{key}"):
            latest = c.chip(t("Latest {value} {unit}", value=fmt_metric(key, frame[key].iloc[-1]), unit=meta["unit"]),
                            "info", meta["icon"])
            c.render(c.section(title, subtitle, meta["icon"], right=latest))
            st.altair_chart(
                charts.trend(frame, key, t(meta["label"]), meta["unit"], **options),
                theme=None, width="stretch",
            )

    log = frame.sort_values("ts", ascending=False).copy()
    log["alerts"] = log["alerts"].map(lambda codes: [t(ALERTS.get(a, {"title": a})["title"]) for a in codes]
                                      if isinstance(codes, list) else [])
    log["crop"] = log["crop"].map(lambda k: crop_name(CROP_NAMES.get(k, str(k))))
    with st.container(key="card_log"):
        head, button = st.columns([3, 1], vertical_alignment="center")
        with head:
            c.render(c.section(t("Complete sensor records"), t("{n} readings, newest first.", n=f"{len(log):,}"),
                               "list_checks"))
        with button:
            with st.container(horizontal_alignment="right"):
                export = log.assign(alerts=log["alerts"].map(lambda a: "; ".join(a)))
                export["ts"] = export["ts"].map(lambda t: t.isoformat())
                st.download_button(t("Download CSV"), export.to_csv(index=False).encode("utf-8"),
                                   file_name="smartfarm-sensor-log.csv", mime="text/csv",
                                   icon=":material/download:", key="log_csv")
        st.dataframe(
            log[["ts", "crop", "soil_moisture", "temperature", "humidity", "rain_forecast_mm", "alerts"]],
            hide_index=True, width="stretch", height=min(42 + 36 * len(log), 460),
            column_config={
                "ts": st.column_config.DatetimeColumn(
                    t("Time"), format="D MMM, h:mm:ss a" if lang() == "en" else "DD/MM, HH:mm:ss"),
                "crop": st.column_config.TextColumn(t("Crop")),
                "soil_moisture": st.column_config.NumberColumn(t("Soil moisture"), format="%.1f %%"),
                "temperature": st.column_config.NumberColumn(t("Temperature"), format="%.1f °C"),
                "humidity": st.column_config.NumberColumn(t("Humidity"), format="%.1f %%"),
                "rain_forecast_mm": st.column_config.NumberColumn(t("Rain forecast"), format="%d mm"),
                "alerts": st.column_config.ListColumn(t("Alerts")),
            },
        )


analytics(limit)
