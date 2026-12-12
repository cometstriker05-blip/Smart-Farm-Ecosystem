"""Field overview: an aerial farm map whose crop zones are coloured by status.

Each zone's colour comes from running that crop's rules against the latest
sensor reading (see farm_core.evaluate_zones). The layout is illustrative.
"""

import unicodedata

from .i18n import crop_name, t
from .labels import CROP_NAMES, TONE_LABEL, esc

# Several shades per tone so neighbouring plots read as separate fields.
FILLS = {
    "good": ["#5E9F51", "#6AAA5B", "#548F48", "#66A656", "#5A9A4E", "#71B062"],
    "warn": ["#DDAE34", "#E4B946", "#D4A22B", "#E0B33D", "#D9A930", "#E6BE52"],
    "crit": ["#CF5440", "#C64A37", "#D65E49", "#CB503C", "#C24533", "#D35A45"],
}
SWATCH = {"good": "#5E9F51", "warn": "#DDAE34", "crit": "#CF5440"}

ZONES = {
    "tomato": {
        "pattern": "rows",
        "frame": "34,28 324,22 336,198 40,208",
        "tag": (46, 36),
        "plots": [
            "40,40 175,34 182,112 46,118", "185,33 318,28 324,106 191,111",
            "47,126 183,120 189,196 52,202", "192,119 325,114 330,190 197,195",
        ],
    },
    "rice": {
        "pattern": "paddy",
        "frame": "370,24 700,16 703,242 382,250",
        "tag": (384, 40),
        "plots": [
            "376,36 504,30 508,98 380,104", "514,29 690,22 692,92 518,97",
            "381,112 509,106 513,172 385,178", "519,105 693,100 695,168 523,171",
            "386,186 514,180 518,236 390,242", "524,179 696,176 697,232 528,234",
        ],
    },
    "groundnut": {
        "pattern": "rows",
        "frame": "34,244 360,236 364,390 36,394",
        "tag": (46, 254),
        "plots": [
            "40,252 150,248 156,382 44,386", "160,247 262,243 268,378 165,381",
            "272,242 350,240 353,302 276,304", "277,312 353,310 356,378 280,380",
        ],
    },
}

TREES = [
    (16, 70, 11), (14, 150, 10), (20, 318, 10), (100, 406, 10), (214, 410, 11), (318, 404, 9),
    (500, 322, 11), (512, 372, 10), (702, 372, 13), (664, 402, 11), (402, 372, 12),
    (452, 396, 10), (384, 318, 9), (618, 404, 9),
]


def _defs():
    rows = "".join(
        f'<pattern id="sfRows-{t}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-5)">'
        f'<path d="M1 0V7" stroke="{ink}" stroke-width="2.2"/></pattern>'
        for t, ink in (("good", "rgba(255,255,255,.17)"), ("warn", "rgba(255,255,255,.24)"), ("crit", "rgba(255,255,255,.17)"))
    )
    paddy = "".join(
        f'<pattern id="sfPaddy-{t}" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-2)">'
        f'<path d="M0 2H9" stroke="{ink}" stroke-width="1.6"/><path d="M0 6.5H9" stroke="rgba(190,225,240,.18)" stroke-width="1"/></pattern>'
        for t, ink in (("good", "rgba(255,255,255,.16)"), ("warn", "rgba(255,255,255,.22)"), ("crit", "rgba(255,255,255,.16)"))
    )
    return (
        "<defs>"
        '<pattern id="sfGround" width="16" height="16" patternUnits="userSpaceOnUse">'
        '<circle cx="3" cy="4" r="1" fill="#C7D8AE"/><circle cx="11" cy="12" r="1.1" fill="#C3D4A9"/></pattern>'
        f"{rows}{paddy}"
        '<radialGradient id="sfPond" cx=".45" cy=".4" r=".75"><stop offset="0" stop-color="#9ED0E0"/>'
        '<stop offset=".7" stop-color="#6FAFC7"/><stop offset="1" stop-color="#4F95AF"/></radialGradient>'
        '<filter id="sfBlur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="16"/></filter>'
        '<filter id="sfLift" x="-10%" y="-10%" width="120%" height="120%">'
        '<feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0C3324" flood-opacity=".35"/></filter>'
        "</defs>"
    )


def _text_width(text, size, bold=False):
    """Rough rendered width in px. Tamil and Devanagari letters run wider than
    Latin ones; combining marks (which stack on a letter) take no width."""
    width = 0.0
    for ch in text:
        if unicodedata.category(ch) == "Mn":
            continue
        width += (0.78 if ord(ch) > 0x900 else 0.56) * size
    return width * (1.06 if bold else 1.0)


def _tag(x, y, crop_label, status_label, tone, selected):
    crop_w = _text_width(crop_label, 13, bold=True)
    status_w = _text_width(status_label, 12)
    width = 30 + crop_w + 10 + status_w + 14
    bg, ink, sub = ("#0C3324", "#F4FAF5", "#B9D4C2") if selected else ("#FFFFFF", "#102A1E", "#4F6357")
    return (
        f'<g class="sf-zone-tag" transform="translate({x},{y})" filter="url(#sfLift)">'
        f'<rect width="{width:.0f}" height="28" rx="14" fill="{bg}" fill-opacity="{1 if selected else .94}"/>'
        f'<rect x="11" y="9" width="10" height="10" rx="3" fill="{SWATCH[tone]}" stroke="{bg}" stroke-width="1.5"/>'
        # One text run, so the status always starts after the crop name, whatever its real width.
        f'<text x="29" y="18.6" font-size="13" font-weight="700" fill="{ink}">{esc(crop_label)}'
        f'<tspan dx="8" font-size="12" font-weight="500" fill="{sub}">{esc(status_label)}</tspan></text>'
        "</g>"
    )


def render_map(zones, selected):
    """zones: {crop: {"tone": good|warn|crit, "messages": [..]}}; selected: crop key."""
    parts = [
        '<svg class="sf-map" viewBox="0 0 720 420" role="img" aria-labelledby="sfMapT sfMapD">',
        f'<title id="sfMapT">{esc(t("Field overview"))}</title>',
        '<desc id="sfMapD">' + esc(" ".join(
            t("{crop} zone: {status}.", crop=crop_name(CROP_NAMES.get(c, c)), status=t(TONE_LABEL[z["tone"]]))
            for c, z in zones.items())) + "</desc>",
        _defs(),
        '<rect width="720" height="420" fill="#D9E5C6"/><rect width="720" height="420" fill="url(#sfGround)"/>',
    ]
    # bunds around each zone
    for crop, geo in ZONES.items():
        parts.append(f'<polygon points="{geo["frame"]}" fill="#CBDCB2" stroke="#C2D3A6" stroke-width="1.5" stroke-linejoin="round"/>')
    # road and canal
    road = "M-10 218 C70 214 130 210 180 212 S300 222 356 228 S480 252 540 258 S680 262 730 262"
    parts.append(f'<path d="{road}" fill="none" stroke="#CFC19C" stroke-width="19" stroke-linecap="round"/>')
    parts.append(f'<path d="{road}" fill="none" stroke="#E9DFC3" stroke-width="14" stroke-linecap="round"/>')
    parts.append(f'<path d="{road}" fill="none" stroke="#F4EDD9" stroke-width="1.5" stroke-dasharray="10 12" stroke-linecap="round"/>')
    canal = "M362 -6 C356 60 370 130 362 228"
    parts.append(f'<path d="{canal}" fill="none" stroke="#6FAAC2" stroke-width="8" stroke-linecap="round"/>')
    parts.append(f'<path d="{canal}" fill="none" stroke="#B8DDEA" stroke-width="2.4" stroke-linecap="round"/>')

    # plots
    for crop, geo in ZONES.items():
        zone = zones.get(crop, {"tone": "good", "messages": []})
        tone = zone["tone"]
        name = crop_name(CROP_NAMES.get(crop, crop.title()))
        note = zone["messages"][0] if zone.get("messages") else ""
        for i, points in enumerate(geo["plots"]):
            fill = FILLS[tone][i % len(FILLS[tone])]
            title = t("{crop} · plot {n}", crop=name, n=i + 1) + f"\n{t(TONE_LABEL[tone])}" + (f"\n{note}" if note else "")
            parts.append(
                f'<g class="sf-plot"><title>{esc(title)}</title>'
                f'<polygon points="{points}" fill="{fill}" stroke="rgba(12,51,36,.18)" stroke-width="1.2" stroke-linejoin="round"/>'
                f'<polygon points="{points}" fill="url(#sf{"Paddy" if geo["pattern"] == "paddy" else "Rows"}-{tone})"/></g>'
            )

    # pond, farmhouse, trees
    parts.append('<ellipse cx="592" cy="349" rx="86" ry="46" fill="#C9D9B0"/>')
    parts.append('<ellipse cx="590" cy="346" rx="80" ry="41" fill="url(#sfPond)"/>')
    parts.append('<path d="M548 334 C566 326 592 328 612 334" stroke="#D5EEF6" stroke-opacity=".55" stroke-width="2" fill="none" stroke-linecap="round"/>')
    parts.append(f'<g><title>{esc(t("Farmhouse"))}</title><rect x="418" y="296" width="58" height="38" rx="3" fill="#E9E1CF" stroke="#CFC3A6"/>'
                 '<rect x="414" y="292" width="66" height="23" rx="3" fill="#8E9EA3"/>'
                 '<rect x="414" y="313" width="66" height="23" rx="3" fill="#7D8E93"/>'
                 '<path d="M414 314H480" stroke="#62737A" stroke-width="2"/></g>')
    for x, y, r in TREES:
        parts.append(
            f'<ellipse cx="{x + 3}" cy="{y + 4}" rx="{r}" ry="{r * .8:.1f}" fill="#0C3324" fill-opacity=".16"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#3E7B45"/>'
            f'<circle cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .55:.1f}" fill="#5B9658"/>'
        )

    # selected zone outline, then tags on top
    if selected in ZONES:
        parts.append(f'<polygon points="{ZONES[selected]["frame"]}" fill="none" stroke="#FFFFFF" '
                     'stroke-width="3" stroke-linejoin="round" filter="url(#sfLift)"/>')
    for crop, geo in ZONES.items():
        zone = zones.get(crop, {"tone": "good"})
        x, y = geo["tag"]
        parts.append(_tag(x, y, crop_name(CROP_NAMES.get(crop, crop.title())), t(TONE_LABEL[zone["tone"]]),
                          zone["tone"], crop == selected))

    # compass
    parts.append('<g transform="translate(694,300)" aria-hidden="true"><circle r="15" fill="#FFFFFF" fill-opacity=".9"/>'
                 '<path d="M0 -10 L4 2 L0 0 L-4 2 Z" fill="#0C3324"/>'
                 '<text y="11" text-anchor="middle" font-size="8.5" font-weight="700" fill="#4F6357">N</text></g>')

    # drifting cloud shadows (the page's one ambient motion)
    parts.append('<g class="sf-cloud" aria-hidden="true"><g filter="url(#sfBlur)" fill="#0C3324" fill-opacity=".12">'
                 '<ellipse cx="0" cy="130" rx="120" ry="52"/><ellipse cx="80" cy="150" rx="90" ry="44"/></g></g>')
    parts.append('<g class="sf-cloud c2" aria-hidden="true"><g filter="url(#sfBlur)" fill="#0C3324" fill-opacity=".1">'
                 '<ellipse cx="0" cy="320" rx="140" ry="56"/><ellipse cx="-90" cy="300" rx="80" ry="40"/></g></g>')
    parts.append("</svg>")
    return '<div class="sf-map-frame">' + "".join(parts) + "</div>"


def legend():
    items = "".join(
        f'<span><i style="background:{SWATCH[k]}"></i>{esc(t(TONE_LABEL[k]))}</span>' for k in ("good", "warn", "crit")
    )
    return (
        f'<div class="sf-legend">{items}'
        f'<span style="margin-left:auto;color:var(--sf-ink-3)">{esc(t("Outlined zone = your selected crop"))}</span></div>'
    )
