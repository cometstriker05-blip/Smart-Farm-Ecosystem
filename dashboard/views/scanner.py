"""AI disease detection: capture a leaf, run the model, act on the result."""

import base64
import hashlib
import io

import streamlit as st
from PIL import Image, ImageOps

import farm_core
from ui import components as c
from ui import state
from ui.i18n import crop_name, keep, t
from ui.icons import icon
from ui.labels import HEALTH_LABEL, HEALTH_TONE, SUPPORTED_CROPS, esc, fmt_num, split_label

# Start loading the model now so the first scan doesn't wait for it.
farm_core.warm_up_model()

c.render(c.page_header(
    t("Crop health"), "scan", t("AI disease detection"),
    t("Photograph a single leaf in good light. The model checks it against 26 conditions across 5 crops "
      "and tells you what to do next."),
))


def thumbnail_uri(data):
    """Downscale the photo for display (keeps the page light)."""
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    image.thumbnail((960, 960))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=84)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def specimen(uri, name, scanning=False):
    beam = '<div class="sf-scan-beam"></div>' if scanning else ""
    tag = (c.chip(t("Scanning…"), "warn", "scan") if scanning
           else c.chip(name or t("Leaf photo"), "neutral", "image"))
    return (
        f'<div class="sf-specimen{" scanning" if scanning else ""}">'
        f'<img src="{uri}" alt="{esc(t("Leaf photo to analyse"))}">'
        '<span class="sf-corner tl"></span><span class="sf-corner tr"></span>'
        '<span class="sf-corner bl"></span><span class="sf-corner br"></span>'
        f'{beam}<div class="sf-specimen-tag">{tag}</div></div>'
    )


def how_it_works():
    steps = [
        ("01", t("Capture"), t("Upload a sharp photo of one leaf, or take one with your phone camera.")),
        ("02", t("Analyse"), t("The model compares it with 26 known leaf conditions in seconds.")),
        ("03", t("Act"), t("See the likely condition, how sure the model is, and what to do next.")),
    ]
    steps_html = "".join(
        f'<div class="sf-step"><div class="sf-step-n">{n}</div><div>'
        f'<div class="sf-step-t">{esc(t)}</div><div class="sf-step-b">{esc(b)}</div></div></div>'
        for n, t, b in steps
    )
    tips = [("sun", t("Use daylight and avoid harsh shadows.")),
            ("target", t("Fill the frame with a single leaf.")),
            ("camera", t("Hold steady so the veins are in focus."))]
    tips_html = "".join(
        f'<div class="sf-zone"><div class="sf-zone-name" style="font-weight:500">'
        f'<span class="sf-kpi-icon" style="width:28px;height:28px;border-radius:9px">{icon(ic, 15)}</span>'
        f"{esc(text)}</div></div>"
        for ic, text in tips
    )
    crops = "".join(c.chip(crop_name(name), "neutral", "leaf") for name in SUPPORTED_CROPS)
    return (
        c.section(t("How it works"), t("Three steps from photo to advice."), "list_checks")
        + f'<div class="sf-steps" style="margin-top:1rem">{steps_html}</div>'
        + f'<div class="sf-mini-label">{esc(t("For a reliable result"))}</div>' + tips_html
        + f'<div class="sf-mini-label">{esc(t("Crops the model knows"))}</div>'
        + f'<div class="sf-chips" style="margin-top:.5rem">{crops}</div>'
    )


def result_panel(result):
    crop, condition = split_label(result["label"])
    crop_label = crop_name(crop)
    status = result.get("health_status", "Unhealthy")
    tone = HEALTH_TONE.get(status, "crit")
    confidence = float(result.get("confidence", 0))
    banner_icon = {"good": "check", "warn": "alert", "crit": "octagon"}[tone]
    banner_body = t({"good": "No disease signs found on this leaf.",
                     "warn": "This leaf needs attention soon.",
                     "crit": "Signs of crop disease were found."}[tone])
    low = result.get("low_confidence")
    if condition.lower() == "healthy":
        eyebrow, title = crop_label, t("Healthy leaf")
    else:
        eyebrow, title = f"{crop_label} · {t(result.get('category', ''))}", t(condition)

    alternatives = [p for p in result.get("top_predictions", [])[1:3] if float(p["confidence"]) >= 1.0]
    if alternatives:
        alt_rows = "".join(
            f'<div class="sf-alt"><div><b>{esc(t(split_label(p["label"])[1]))}</b> · {esc(crop_name(split_label(p["label"])[0]))}'
            f'{c.meter(p["confidence"], 0, 100, "data", thin=True)}</div>'
            f'<div class="sf-alt-val">{fmt_num(p["confidence"], 1)}%</div></div>'
            for p in alternatives
        )
    else:
        alt_rows = (f'<div class="sf-note" style="margin-top:.3rem">'
                    f'{esc(t("No close alternatives. The model strongly prefers this match."))}</div>')

    low_html = (c.callout(t("The model isn't sure about this photo"),
                          t("Treat this as a rough guess. Retake a closer, sharper photo of one leaf in daylight."),
                          "alert") + '<div style="height:.75rem"></div>') if low else ""
    return (
        c.banner(tone, banner_icon, t(HEALTH_LABEL.get(status, status)), banner_body)
        + '<div style="height:1.1rem"></div>'
        + f'<div class="sf-result-crop">{esc(eyebrow)}</div>'
        + f'<div class="sf-result-title" role="heading" aria-level="2">{esc(title)}</div>'
        + '<div class="sf-sec" style="align-items:flex-end">'
        + f'<div class="sf-stat-label">{esc(t("Model confidence"))}</div>'
        + f'<div class="sf-risk-value">{fmt_num(confidence, 1)}<small>%</small></div></div>'
        + c.meter(confidence, 0, 100, "data", label=t("Model confidence {value} percent", value=f"{confidence:.1f}"))
        + low_html
        + c.callout(t("What to do"), t(result.get("recommendation") or "No recommendation available."), "sprout")
        + f'<div class="sf-mini-label">{esc(t("Other possibilities"))}</div>' + alt_rows
        + f'<div class="sf-note" style="margin-top:1rem">{esc(t(result.get("disclaimer", "")))}</div>'
    )


left, right = st.columns([1, 1.08], gap="large")

with left:
    with st.container(key="card_capture"):
        c.render(c.section(t("Leaf photo"), t("Upload a photo or use your camera."), "camera"))
        mode = st.segmented_control(
            t("Image source"), ["Upload a photo", "Use camera"], format_func=t, required=True,
            key=keep("scan_mode", "Upload a photo"), label_visibility="collapsed",
        )
        st.session_state["scan_mode"] = mode
        if mode == "Use camera":
            photo = st.camera_input(t("Take a photo of one leaf"), key="scan_camera", label_visibility="collapsed")
        else:
            photo = st.file_uploader(t("Choose a leaf photo"), type=["jpg", "jpeg", "png", "webp"],
                                     key="scan_file", label_visibility="collapsed")

        if photo is not None:
            data = photo.getvalue()
            digest = hashlib.sha1(data).hexdigest()
            thumbs = st.session_state.setdefault("scan_thumbs", {})
            if digest not in thumbs:
                try:
                    thumbs.clear()
                    thumbs[digest] = thumbnail_uri(data)
                except Exception:
                    thumbs[digest] = None
            uri = thumbs[digest]
            preview = st.empty()
            if uri is None:
                preview.markdown("")
                c.render(c.error_card(t("Can't read this image"), t("Upload a valid JPG, PNG or WebP photo.")))
            else:
                with preview.container():
                    c.render(specimen(uri, photo.name))
                if st.button(t("Scan this leaf"), type="primary", icon=":material/center_focus_strong:",
                             key="scan_go", width="stretch"):
                    with preview.container():
                        c.render(specimen(uri, photo.name, scanning=True))
                    try:
                        result = farm_core.diagnose(photo.name or "leaf.jpg", data, photo.type)
                        st.session_state["scan_result"] = {"digest": digest, "result": result}
                        st.session_state.pop("scan_error", None)
                    except farm_core.BackendError as exc:
                        st.session_state["scan_error"] = {"digest": digest, "message": str(exc)}
                    with preview.container():
                        c.render(specimen(uri, photo.name))

with right:
    with st.container(key="card_result"):
        saved = st.session_state.get("scan_result")
        error = st.session_state.get("scan_error")
        current = hashlib.sha1(photo.getvalue()).hexdigest() if photo is not None else None
        if error and error["digest"] == current:
            c.render(c.error_card(t("The scan didn't finish"), error["message"]))
        elif saved and saved["digest"] == current:
            c.render(result_panel(saved["result"]))
            st.page_link("views/history.py", label=t("Saved to diagnosis history — view all scans"),
                         icon=":material/history:")
        else:
            c.render(how_it_works())
