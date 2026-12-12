"""Dashboard: how the farm is doing right now, and what to do about it."""

import os

import streamlit as st

import farm_core
from ui import components as c
from ui import state
from ui.farm_map import SWATCH, legend, render_map
from ui.i18n import crop_name, join, t
from ui.icons import icon
from ui.labels import (ALERTS, CROP_NAMES, LANGUAGES, METRICS, TONE_LABEL, alerts_tone,
                       esc, fmt_clock, fmt_day, fmt_metric, fmt_num, greeting)

RULES = farm_core.rules()
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(farm_core.__file__)), "static")
HAS_VIDEO = os.path.exists(os.path.join(STATIC_DIR, "hero.mp4"))
HAS_POSTER = os.path.exists(os.path.join(STATIC_DIR, "hero-poster.jpg"))


def metric_status(key, value, crop):
    profile = RULES["crops"][crop]
    name = crop_name(CROP_NAMES.get(crop, crop), lower=True)
    if key == "soil_moisture":
        low, high = profile["moisture_low"], profile["moisture_high"]
        if value < low:
            return c.chip(t("Dry for {crop} · below {low}%", crop=name, low=low), "warn")
        if value > high:
            return c.chip(t("Too wet for {crop} · above {high}%", crop=name, high=high), "warn")
        return c.chip(t("Ideal for {crop} · {low}–{high}%", crop=name, low=low, high=high), "good")
    if key == "temperature":
        limit = profile["heat_max"]
        if value > limit:
            return c.chip(t("Heat stress · above {limit}°C", limit=limit), "crit")
        return c.chip(t("Under {crop}'s {limit}°C limit", crop=name, limit=limit), "good")
    if key == "humidity":
        limit = RULES["disease_humidity"]
        if value > limit:
            return c.chip(t("Very humid · above {limit}%", limit=limit), "warn")
        return c.chip(t("Normal · up to {limit}%", limit=limit), "good")
    if value >= RULES["flood_rain_mm"]:
        return c.chip(t("Heavy rain due · next 24 h"), "warn", "cloud_rain")
    if value >= RULES["rain_delay_mm"]:
        return c.chip(t("Rain due · next 24 h"), "info", "cloud_rain")
    return c.chip(t("Little or no rain · 24 h"), "neutral", "sun")


def kpi_row(reading, history, crop):
    tiles = []
    for key, meta in METRICS.items():
        series = history[key].tolist()[-16:] if not history.empty else []
        if len(series) >= 2:
            delta = series[-1] - series[-2]
            if round(delta, meta["decimals"]) == 0:
                delta_text = t("No change")
            else:
                arrow = "▲" if delta > 0 else "▼"
                delta_text = t("{arrow} {value} since last", arrow=arrow,
                               value=fmt_num(abs(delta), meta["decimals"]))
        else:
            delta_text = t("First reading")
        tiles.append(c.kpi_tile(
            t(meta["label"]), meta["icon"], fmt_metric(key, reading[key]), meta["unit"],
            delta_text, metric_status(key, reading[key], crop), c.sparkline(series),
        ))
    return '<div class="sf-kpis">' + "".join(tiles) + "</div>"


def hero(zones, crop, taken_at):
    moment = state.now()
    name = crop_name(CROP_NAMES.get(crop, crop))
    lower = crop_name(CROP_NAMES.get(crop, crop), lower=True)
    mine = zones[crop]
    others = [crop_name(CROP_NAMES[k]) for k, z in zones.items() if k != crop and z["tone"] != "good"]
    if mine["tone"] == "good":
        sentence = t("Your <strong>{crop}</strong> zone is inside all of its limits.", crop=esc(lower))
        if others:
            template = "{crops} needs attention." if len(others) == 1 else "{crops} need attention."
            sentence += " " + t(template, crops=esc(join(others)))
        else:
            sentence += " " + t("Every crop zone looks healthy right now.")
    else:
        titles = [t(ALERTS[code]["title"]) for code in mine["alerts"]]
        if c.lang_is_en():
            titles = [x.lower() for x in titles]
        sentence = t("Your <strong>{crop}</strong> zone needs attention: {problems}.",
                     crop=esc(lower), problems=esc(", ".join(titles)))

    with st.container(key="hero"):
        if HAS_VIDEO:
            poster = ' poster="app/static/hero-poster.jpg"' if HAS_POSTER else ""
            # The still stands in for the video when the visitor's device asks for reduced motion.
            still = ('<img class="sf-hero-media sf-hero-still" src="app/static/hero-poster.jpg" alt="">'
                     if HAS_POSTER else "")
            st.html(f'{still}<video class="sf-hero-media sf-hero-video" autoplay muted loop playsinline '
                    f'preload="auto" disablepictureinpicture disableremoteplayback aria-hidden="true"{poster}>'
                    '<source src="app/static/hero.mp4" type="video/mp4"></video>'
                    '<div class="sf-hero-scrim"></div>')
        left, right = st.columns([3, 1.1], vertical_alignment="top")
        with left:
            c.render(
                f'<div class="sf-hero-eyebrow">{esc(t("{day} · {crop} field", day=fmt_day(moment), crop=name))}</div>'
                f'<div class="sf-hero-title" role="heading" aria-level="1">{esc(greeting(moment))}</div>'
                f'<div class="sf-hero-text">{sentence}</div>'
            )
            st.button(t("Take a new reading"), key="hero_reading", type="primary",
                      icon=":material/refresh:")
        with right:
            c.render('<div class="sf-hero-side">'
                     f'{c.live_chip(state.live(), fmt_clock(state.local(taken_at)), dark=True)}</div>')


def advisory(latest, zones, crop, lang):
    name = crop_name(CROP_NAMES.get(crop, crop), lower=True)
    items = []
    codes = latest.get("alerts") or ["OK"]
    for code, message in zip(codes, latest.get("messages") or []):
        meta = ALERTS.get(code, ALERTS["OK"])
        items.append(
            f'<div class="sf-adv {meta["tone"]}"><div class="sf-adv-icon">{icon(meta["icon"], 18)}</div>'
            f'<div><div class="sf-adv-title">{esc(t(meta["title"]))}</div>'
            f'<div class="sf-adv-body">{esc(message)}</div></div></div>'
        )
    rows = []
    for key, zone in zones.items():
        tone = zone["tone"]
        detail = ", ".join(t(ALERTS[a]["title"]) for a in zone["alerts"]) or t("Within limits")
        marker = " · " + t("selected") if key == crop else ""
        rows.append(
            '<div class="sf-zone"><div class="sf-zone-name">'
            f'<span class="sf-zone-sw" style="background:{SWATCH[tone]}"></span>'
            f'<div>{esc(crop_name(CROP_NAMES.get(key, key)))}<div class="sf-zone-sub">{esc(detail)}{esc(marker)}</div></div></div>'
            f"{c.chip(t(TONE_LABEL[tone]), tone)}</div>"
        )
    return (
        c.section(t("Today's advisory"),
                  t("For your {crop} zone · {language}", crop=name, language=LANGUAGES.get(lang, lang)), "sprout")
        + '<div class="sf-list" style="margin-top:.9rem">' + "".join(items) + "</div>"
        + f'<div class="sf-mini-label">{esc(t("All crop zones"))}</div>'
        + "".join(rows)
    )


@st.fragment(run_every=state.live_every(), key="dashboard_live")
def live_overview():
    crop, lang = state.crop(), state.lang()
    try:
        latest = state.take_reading()
        history = state.history_frame(16)
    except farm_core.BackendError as exc:
        c.render(c.error_card(t("Can't reach the field station"),
                              t("The dashboard couldn't get a sensor reading. Details: {error}", error=exc)))
        return
    reading = latest["reading"]
    zones = farm_core.evaluate_zones(reading, lang)
    for zone in zones.values():
        zone["tone"] = alerts_tone(zone["alerts"])

    hero(zones, crop, latest["taken_at"])
    st.space("small")
    c.render(kpi_row(reading, history, crop))
    st.space("small")

    map_col, side_col = st.columns([1.7, 1], gap="medium")
    with map_col:
        with st.container(key="card_map"):
            stamp = c.chip(t("Reading at {time}", time=fmt_clock(state.local(latest["taken_at"]))), "neutral", "clock")
            c.render(c.section(t("Field overview"),
                               t("Each crop zone is checked against its own limits using the latest reading."),
                               "map", right=stamp))
            c.render(render_map(zones, crop) + legend())
    with side_col:
        with st.container(key="card_today"):
            c.render(advisory(latest, zones, crop, lang))


live_overview()
