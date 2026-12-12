"""Global styles for the SmartFarm field-station design system.

Tokens
------
paddy  #0C3324 / #12422F   sidebar and hero (deep chlorophyll green)
leaf   #2B7A4B             primary actions
dew    #F2F6EF             page background (cool, green-tinted)
turmeric #E0A00A           needs attention (always with icon + label)
chili  #C4382B             critical (always with icon + label)
canal  #1B7A72             sensor data series
Type: Anek (Latin + Tamil + Devanagari); headings use the wide cut.
"""

from urllib.parse import quote

import streamlit as st

_CONTOURS = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 640 320' fill='none' stroke='#CFE8D5' stroke-opacity='.17' stroke-width='1.2'>
<path d='M-20 268C80 228 170 278 270 243S450 178 660 218'/>
<path d='M-20 232C72 196 175 242 278 206S440 141 660 178'/>
<path d='M-20 196C92 166 184 206 286 174S430 104 660 138'/>
<path d='M-20 160C104 136 194 172 294 142S420 70 660 98'/>
<path d='M-20 124C116 106 204 138 302 110S410 38 660 60'/>
<path d='M488 92C530 58 606 70 606 114S530 162 494 136 456 116 488 92Z'/>
<path d='M508 98C536 78 584 86 584 114S538 144 514 128 488 112 508 98Z'/>
<path d='M528 104C544 94 566 98 566 113S544 128 532 121 518 110 528 104Z'/>
</svg>"""
_CONTOUR_URI = "data:image/svg+xml," + quote(" ".join(_CONTOURS.split()))

CSS = r"""
@import url("https://fonts.googleapis.com/css2?family=Anek+Latin:wdth,wght@75..125,100..800&family=Anek+Tamil:wdth,wght@75..125,100..800&family=Anek+Devanagari:wdth,wght@75..125,100..800&display=swap");
:root {
  --sf-paddy-900:#0C3324; --sf-paddy-800:#12422F; --sf-paddy-700:#1A5A3E;
  --sf-leaf-700:#226A3F; --sf-leaf-600:#2B7A4B; --sf-leaf-500:#3C9A5C;
  --sf-dew:#F2F6EF; --sf-surface:#FFFFFF; --sf-line:#DFE7DA; --sf-line-soft:#EAF0E6;
  --sf-ink:#102A1E; --sf-ink-2:#4F6357; --sf-ink-3:#647A6D;
  --sf-good:#2F8A50; --sf-good-strong:#26743F; --sf-good-tint:#E2F1E4; --sf-good-text:#1E5E35;
  --sf-warn:#E0A00A; --sf-warn-tint:#FBF0D2; --sf-warn-text:#6B4700;
  --sf-crit:#C4382B; --sf-crit-tint:#FBE3DF; --sf-crit-text:#8E2219;
  --sf-data:#1B7A72; --sf-data-tint:#DDF0EE; --sf-data-text:#11534D;
  --sf-spark:#A7B7AC;
  --sf-r-xl:28px; --sf-r-lg:22px; --sf-r-md:16px; --sf-r-sm:11px;
  --sf-shadow:0 1px 2px rgba(16,42,30,.05), 0 10px 28px -16px rgba(16,42,30,.18);
  --sf-font:"Anek Latin","Anek Tamil","Anek Devanagari",system-ui,sans-serif;
  --sf-mono:"IBM Plex Mono",ui-monospace,monospace;
  --sf-ease:cubic-bezier(.2,.7,.2,1);
}

/* Custom HTML is rendered through st.markdown; cancel its paragraph offset. */
[data-testid="stMarkdownContainer"]:has(> .sf-md) { margin-bottom: 0 !important; }

/* ---------- Canvas ---------- */
.stApp {
  background:
    radial-gradient(1100px 520px at 108% -10%, rgba(60,154,92,.11), transparent 62%),
    radial-gradient(820px 460px at -14% 110%, rgba(27,122,114,.07), transparent 60%),
    var(--sf-dew);
}
[data-testid="stHeader"] { background: rgba(242,246,239,.74); backdrop-filter: blur(12px) saturate(1.2); -webkit-backdrop-filter: blur(12px) saturate(1.2); }
[data-testid="stDecoration"] { display: none; }
/* Top padding clears Streamlit's floating header (sidebar button, and the
   Fork / GitHub / menu buttons on Streamlit Community Cloud). */
[data-testid="stMainBlockContainer"] { max-width: 1320px; padding: 3.6rem 2.4rem 4.5rem; }
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"] { padding: 3.4rem .9rem 3rem; }
}
h1, h2, h3, .sf-display { font-stretch: 114%; letter-spacing: -.015em; }
.sf-icon { display: inline-block; flex: none; vertical-align: middle; }
:focus-visible { outline: 3px solid var(--sf-warn) !important; outline-offset: 2px; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebarContent"] {
  background:
    radial-gradient(420px 260px at 0% 0%, rgba(60,154,92,.20), transparent 70%),
    linear-gradient(180deg, #0C3324 0%, #0A2C20 100%);
}
[data-testid="stSidebarUserContent"] { padding-top: .25rem; padding-bottom: 2rem; }
.sf-brand { display: flex; align-items: center; gap: .8rem; padding: 0 .35rem .6rem; }
.sf-brand-mark { width: 44px; height: 44px; flex: none; filter: drop-shadow(0 6px 14px rgba(0,0,0,.25)); }
.sf-brand-name { font-stretch: 120%; font-weight: 750; font-size: 1.32rem; color: #F3F8F4; line-height: 1.02; letter-spacing: -.01em; }
.sf-brand-sub { font-size: .68rem; font-weight: 600; letter-spacing: .17em; text-transform: uppercase; color: #8FB49D; margin-top: .3rem; }
.sf-nav-label { font-size: .68rem; font-weight: 650; letter-spacing: .17em; text-transform: uppercase; color: #7FA58D; padding: .9rem .7rem .15rem; }
/* Streamlit pulls page links up/down with negative margins; undo it so neighbours never overlap. */
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(> [data-testid="stPageLink"]) { margin: 0 !important; }
[data-testid="stSidebar"] [data-testid="stPageLink"] a {
  border-radius: 12px; padding: .5rem .75rem; margin: 0; gap: .65rem;
  transition: background .18s var(--sf-ease), color .18s var(--sf-ease);
}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: rgba(255,255,255,.07); }
[data-testid="stSidebar"] [data-testid="stPageLink"] a span,
[data-testid="stSidebar"] [data-testid="stPageLink"] a p { color: #CFE3D6; font-weight: 500; font-size: .95rem; }
.sf-station {
  margin-top: .4rem; padding: .85rem .9rem; border-radius: 16px;
  background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.08);
  font-size: .8rem; color: #A9C8B4; line-height: 1.45;
}
.sf-station-row { display: flex; align-items: center; justify-content: space-between; gap: .5rem; }
.sf-station b { color: #E8F2EB; font-weight: 600; }
.sf-station .sf-dot { width: 8px; height: 8px; border-radius: 50%; background: #5FC07E; box-shadow: 0 0 0 3px rgba(95,192,126,.18); }

/* ---------- Page header ---------- */
.sf-head { margin: .1rem 0 1.15rem; }
.sf-eyebrow { display: inline-flex; align-items: center; gap: .5rem; font-size: .74rem; font-weight: 650; letter-spacing: .16em; text-transform: uppercase; color: var(--sf-leaf-600); }
.sf-eyebrow .sf-icon { width: 16px; height: 16px; }
.sf-title { font-size: clamp(2rem, 1.45rem + 1.7vw, 2.95rem); font-weight: 750; font-stretch: 116%; line-height: 1.02; color: var(--sf-ink); margin: .45rem 0 .5rem; letter-spacing: -.022em; }
.sf-lede { color: var(--sf-ink-2); font-size: 1.04rem; line-height: 1.5; max-width: 64ch; margin: 0; }

/* ---------- Cards ---------- */
.sf-card, div[class*="st-key-card"] {
  background: var(--sf-surface); border: 1px solid var(--sf-line);
  border-radius: var(--sf-r-lg); box-shadow: var(--sf-shadow);
}
.sf-card { padding: 1.2rem 1.3rem; }
div[class*="st-key-card"] { padding: 1.2rem 1.3rem 1.3rem; }
.sf-sec { display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
.sf-sec-title { margin: 0; font-size: 1.08rem; font-weight: 650; font-stretch: 108%; color: var(--sf-ink); display: flex; align-items: center; gap: .5rem; }
.sf-sec-title .sf-icon { color: var(--sf-leaf-600); }
.sf-sec-sub { margin: .2rem 0 0; color: var(--sf-ink-2); font-size: .89rem; line-height: 1.45; }
.sf-note { font-size: .8rem; color: var(--sf-ink-3); line-height: 1.5; margin: 0; }
.sf-divider { height: 1px; background: var(--sf-line-soft); margin: .9rem 0; border: 0; }

/* ---------- Chips ---------- */
.sf-chip { display: inline-flex; align-items: center; gap: .38rem; padding: .3rem .66rem .28rem; border-radius: 999px; font-size: .8rem; font-weight: 600; line-height: 1.15; white-space: nowrap; }
.sf-chip .sf-icon { width: 14px; height: 14px; }
.sf-chip.good { background: var(--sf-good-tint); color: var(--sf-good-text); }
.sf-chip.warn { background: var(--sf-warn-tint); color: var(--sf-warn-text); }
.sf-chip.crit { background: var(--sf-crit-tint); color: var(--sf-crit-text); }
.sf-chip.info { background: var(--sf-data-tint); color: var(--sf-data-text); }
.sf-chip.neutral { background: #EDF1EA; color: var(--sf-ink-2); }
.sf-chip.dark { background: rgba(255,255,255,.1); color: #E6F1E9; border: 1px solid rgba(255,255,255,.14); }
.sf-chips { display: flex; flex-wrap: wrap; gap: .45rem; }
.sf-live-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--sf-warn); animation: sf-pulse 2s infinite; }

/* ---------- Hero ---------- */
div.st-key-hero {
  position: relative; overflow: hidden; isolation: isolate;
  border-radius: var(--sf-r-xl); padding: 1.75rem 1.9rem 1.7rem;
  background:
    url("__CONTOURS__") right -40px top -10px / 720px auto no-repeat,
    radial-gradient(520px 300px at 92% 120%, rgba(224,160,10,.16), transparent 65%),
    radial-gradient(680px 360px at 0% -20%, rgba(60,154,92,.35), transparent 60%),
    linear-gradient(135deg, #14482F 0%, #0C3324 58%, #0A2A1E 100%);
  box-shadow: 0 26px 52px -30px rgba(12,51,36,.65);
}
div.st-key-hero [data-testid="stElementContainer"]:has(.sf-hero-media) { position: absolute; inset: 0; z-index: -1; margin: 0; width: auto !important; }
.sf-hero-media { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 30%; opacity: .82; }
.sf-hero-still { display: none; }
.sf-hero-video::-webkit-media-controls, .sf-hero-video::-webkit-media-controls-start-playback-button { display: none !important; -webkit-appearance: none; }
/* The scrim is pinned in px so it stays dark under the text column at every width
   (text ends ~540px in), and only the open right side shows the footage. */
.sf-hero-scrim { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(10,42,30,.95) 0, rgba(10,42,30,.86) 540px, rgba(10,42,30,.38) 820px, rgba(10,42,30,.14) 100%); }
.sf-hero-eyebrow { font-size: .76rem; font-weight: 650; letter-spacing: .16em; text-transform: uppercase; color: #9FC7AE; }
.sf-hero-title { font-size: clamp(2.2rem, 1.5rem + 2.4vw, 3.45rem); font-weight: 750; font-stretch: 122%; color: #F4FAF5; line-height: .98; letter-spacing: -.028em; margin: .5rem 0 .65rem; }
.sf-hero-text { color: #CFE3D6; font-size: 1.07rem; line-height: 1.5; max-width: 56ch; margin: 0; }
.sf-hero-text strong { color: #FFFFFF; font-weight: 650; }
.sf-hero-side { display: flex; flex-direction: column; align-items: flex-end; gap: .7rem; }
@media (max-width: 640px) { .sf-hero-side { align-items: flex-start; } div.st-key-hero { padding: 1.35rem 1.2rem; } }
div.st-key-hero [data-testid="stBaseButton-primary"] {
  background: var(--sf-warn); border-color: var(--sf-warn); color: var(--sf-ink);
  box-shadow: 0 10px 22px -12px rgba(224,160,10,.9);
}
div.st-key-hero [data-testid="stBaseButton-primary"]:hover { background: #EDB024; border-color: #EDB024; color: var(--sf-ink); }
div.st-key-hero [data-testid="stBaseButton-primary"] p { color: var(--sf-ink); font-weight: 650; }

/* ---------- KPI tiles ---------- */
.sf-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; }
@media (max-width: 1150px) { .sf-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) { .sf-kpis { grid-template-columns: 1fr; } }
.sf-kpi { background: var(--sf-surface); border: 1px solid var(--sf-line); border-radius: var(--sf-r-lg); box-shadow: var(--sf-shadow); padding: 1rem 1.1rem .95rem; display: flex; flex-direction: column; gap: .55rem; min-width: 0; }
.sf-kpi-head { display: flex; align-items: center; gap: .55rem; color: var(--sf-ink-2); font-size: .9rem; font-weight: 550; }
.sf-kpi-icon { width: 32px; height: 32px; border-radius: 10px; display: grid; place-items: center; background: var(--sf-data-tint); color: var(--sf-data); flex: none; }
.sf-kpi-row { display: flex; align-items: flex-end; justify-content: space-between; gap: .75rem; }
.sf-kpi-value { font-size: 2.2rem; font-weight: 650; color: var(--sf-ink); line-height: 1; letter-spacing: -.025em; }
.sf-kpi-unit { font-size: 1rem; font-weight: 550; color: var(--sf-ink-2); margin-left: .18rem; letter-spacing: 0; }
.sf-kpi-delta { font-size: .78rem; color: var(--sf-ink-3); padding-bottom: .2rem; text-align: right; line-height: 1.25; }
.sf-kpi .sf-chip, .sf-stat .sf-chip { white-space: normal; }
.sf-spark-wrap { position: relative; height: 34px; }
.sf-spark { width: 100%; height: 34px; display: block; overflow: visible; }
.sf-spark-dot { position: absolute; width: 8px; height: 8px; border-radius: 50%; background: var(--sf-data); box-shadow: 0 0 0 2px #fff; transform: translate(-50%, -50%); }
.sf-spark-empty { height: 34px; display: flex; align-items: center; font-size: .78rem; color: var(--sf-ink-3); }

/* ---------- Advisory and zone lists ---------- */
.sf-list { display: flex; flex-direction: column; gap: .6rem; }
.sf-adv { display: flex; gap: .75rem; align-items: flex-start; padding: .75rem .85rem; border-radius: 15px; background: #F7FAF5; border: 1px solid var(--sf-line-soft); }
.sf-adv-icon { width: 36px; height: 36px; border-radius: 12px; display: grid; place-items: center; flex: none; }
.sf-adv.good .sf-adv-icon { background: var(--sf-good-tint); color: var(--sf-good-text); }
.sf-adv.warn .sf-adv-icon { background: var(--sf-warn-tint); color: var(--sf-warn-text); }
.sf-adv.crit .sf-adv-icon { background: var(--sf-crit-tint); color: var(--sf-crit-text); }
.sf-adv-title { font-weight: 650; color: var(--sf-ink); font-size: .95rem; line-height: 1.3; }
.sf-adv-body { color: var(--sf-ink-2); font-size: .9rem; margin-top: .15rem; line-height: 1.45; }
.sf-zone { display: flex; align-items: center; justify-content: space-between; gap: .75rem; padding: .62rem 0; border-top: 1px solid var(--sf-line-soft); }
.sf-zone:first-child { border-top: 0; }
.sf-zone-name { display: flex; align-items: center; gap: .6rem; font-weight: 600; color: var(--sf-ink); font-size: .93rem; min-width: 0; }
.sf-zone > .sf-chip, .sf-zone > .sf-alt-val { flex: none; }
.sf-zone-sw { width: 12px; height: 12px; border-radius: 4px; flex: none; }
.sf-zone-sub { font-size: .8rem; color: var(--sf-ink-3); font-weight: 450; }
.sf-mini-label { font-size: .7rem; font-weight: 650; letter-spacing: .15em; text-transform: uppercase; color: var(--sf-ink-3); margin: 1rem 0 .2rem; }

/* ---------- Farm map ---------- */
.sf-map-frame { border-radius: 18px; overflow: hidden; background: #D9E5C6; border: 1px solid #D2DEC0; }
.sf-map { width: 100%; height: auto; display: block; }
.sf-map text { font-family: var(--sf-font); }
.sf-plot { transition: filter .25s var(--sf-ease); }
.sf-plot:hover { filter: brightness(1.08) saturate(1.06); }
.sf-cloud { animation: sf-drift 80s linear infinite; }
.sf-cloud.c2 { animation-duration: 110s; animation-delay: -55s; }
.sf-legend { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem 1.15rem; font-size: .82rem; color: var(--sf-ink-2); margin-top: .8rem; }
.sf-legend span { display: inline-flex; align-items: center; gap: .42rem; }
.sf-legend i { width: 11px; height: 11px; border-radius: 3px; display: inline-block; }
@media (max-width: 700px) { .sf-map .sf-zone-tag { display: none; } }

/* ---------- Meters ---------- */
.sf-meter { position: relative; height: 10px; border-radius: 999px; background: #EAF0E6; margin: .35rem 0 1.35rem; }
.sf-meter-fill { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 999px; transition: width .6s var(--sf-ease); }
.sf-meter-tick { position: absolute; top: -4px; bottom: -4px; width: 2px; margin-left: -1px; background: #fff; box-shadow: 0 0 0 1px rgba(16,42,30,.16); border-radius: 2px; }
.sf-meter-tick span { position: absolute; top: 17px; left: 50%; transform: translateX(-50%); font-size: .72rem; color: var(--sf-ink-3); white-space: nowrap; }
.sf-meter-thin { height: 6px; margin: .3rem 0 .2rem; }

/* ---------- Risk rows ---------- */
.sf-risk { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: .9rem; padding: 1rem 0 .2rem; border-top: 1px solid var(--sf-line-soft); }
.sf-risk:first-child { border-top: 0; padding-top: .3rem; }
.sf-risk-icon { width: 44px; height: 44px; border-radius: 14px; display: grid; place-items: center; }
.sf-risk-icon.good { background: var(--sf-good-tint); color: var(--sf-good-text); }
.sf-risk-icon.warn { background: var(--sf-warn-tint); color: var(--sf-warn-text); }
.sf-risk-icon.crit { background: var(--sf-crit-tint); color: var(--sf-crit-text); }
.sf-risk-top { display: flex; align-items: center; justify-content: space-between; gap: .75rem; flex-wrap: wrap; }
.sf-risk-name { font-weight: 650; font-size: 1rem; color: var(--sf-ink); }
.sf-risk-value { font-size: 1.35rem; font-weight: 650; color: var(--sf-ink); letter-spacing: -.01em; }
.sf-risk-value small { font-size: .85rem; color: var(--sf-ink-2); font-weight: 550; margin-left: .15rem; }
.sf-risk-msg { color: var(--sf-ink-2); font-size: .9rem; margin: -.25rem 0 .2rem; }

/* ---------- Banner ---------- */
.sf-banner { display: flex; align-items: center; gap: 1rem; padding: 1.1rem 1.25rem; border-radius: var(--sf-r-lg); border: 1px solid transparent; }
.sf-banner-icon { width: 52px; height: 52px; border-radius: 16px; display: grid; place-items: center; flex: none; background: rgba(255,255,255,.6); }
.sf-banner.good { background: var(--sf-good-tint); border-color: #C9E4CF; color: var(--sf-good-text); }
.sf-banner.warn { background: var(--sf-warn-tint); border-color: #F1DDA6; color: var(--sf-warn-text); }
.sf-banner.crit { background: var(--sf-crit-tint); border-color: #F1C6BF; color: var(--sf-crit-text); }
.sf-banner-title { font-size: 1.3rem; font-weight: 700; font-stretch: 110%; line-height: 1.15; }
.sf-banner-body { font-size: .94rem; margin-top: .15rem; opacity: .92; }

/* ---------- Stats ---------- */
.sf-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; }
@media (max-width: 1000px) { .sf-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.sf-stat { background: var(--sf-surface); border: 1px solid var(--sf-line); border-radius: var(--sf-r-lg); padding: .95rem 1.1rem; box-shadow: var(--sf-shadow); min-width: 0; }
.sf-stat-label { font-size: .84rem; color: var(--sf-ink-2); font-weight: 550; display: flex; align-items: center; gap: .45rem; }
.sf-stat-value { font-size: 1.85rem; font-weight: 650; color: var(--sf-ink); letter-spacing: -.02em; margin-top: .35rem; line-height: 1.05; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sf-stat-value.text { font-size: 1.12rem; line-height: 1.3; white-space: normal; letter-spacing: -.005em; font-weight: 650; }
.sf-stat-value small { font-size: .9rem; color: var(--sf-ink-2); font-weight: 550; margin-left: .15rem; }
.sf-stat-sub { font-size: .8rem; color: var(--sf-ink-3); margin-top: .3rem; }

/* ---------- Segmented bar ---------- */
.sf-seg { display: flex; gap: 2px; height: 28px; margin: .6rem 0 .7rem; }
.sf-seg > div { display: flex; align-items: center; padding: 0 .55rem; font-size: .78rem; font-weight: 650; border-radius: 4px; min-width: 0; overflow: hidden; white-space: nowrap; }
.sf-seg .good { background: var(--sf-good); color: #fff; }
.sf-seg .warn { background: var(--sf-warn); color: var(--sf-ink); }
.sf-seg .crit { background: var(--sf-crit); color: #fff; }

/* ---------- Scanner ---------- */
.sf-specimen { position: relative; border-radius: 20px; overflow: hidden; background: #0C3324; aspect-ratio: 4 / 3; box-shadow: inset 0 0 0 1px rgba(255,255,255,.06); }
.sf-specimen img { width: 100%; height: 100%; object-fit: contain; display: block; }
.sf-corner { position: absolute; width: 26px; height: 26px; border-color: #F4FAF5; border-style: solid; opacity: .9; }
.sf-corner.tl { top: 14px; left: 14px; border-width: 2.5px 0 0 2.5px; border-top-left-radius: 8px; }
.sf-corner.tr { top: 14px; right: 14px; border-width: 2.5px 2.5px 0 0; border-top-right-radius: 8px; }
.sf-corner.bl { bottom: 14px; left: 14px; border-width: 0 0 2.5px 2.5px; border-bottom-left-radius: 8px; }
.sf-corner.br { bottom: 14px; right: 14px; border-width: 0 2.5px 2.5px 0; border-bottom-right-radius: 8px; }
.sf-specimen-tag { position: absolute; left: 14px; bottom: 14px; margin-left: 32px; }
.sf-specimen.scanning::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(12,51,36,.05), rgba(12,51,36,.35)); }
.sf-scan-beam { position: absolute; left: 4%; right: 4%; height: 2px; top: 8%; z-index: 2; border-radius: 2px;
  background: linear-gradient(90deg, transparent, #F5C543 20%, #F5C543 80%, transparent);
  box-shadow: 0 0 22px 6px rgba(224,160,10,.45); animation: sf-scan 2.4s var(--sf-ease) infinite; }
.sf-steps { display: grid; gap: .95rem; }
.sf-step { display: grid; grid-template-columns: 46px minmax(0, 1fr); gap: .85rem; align-items: start; }
.sf-step-n { font-family: var(--sf-mono); font-size: .82rem; font-weight: 500; color: var(--sf-leaf-600); border: 1px solid #CFE2D3; border-radius: 13px; height: 46px; display: grid; place-items: center; background: #F4FAF2; }
.sf-step-t { font-weight: 650; color: var(--sf-ink); font-size: .98rem; }
.sf-step-b { color: var(--sf-ink-2); font-size: .9rem; margin-top: .1rem; line-height: 1.45; }
.sf-result-crop { font-size: .78rem; font-weight: 650; letter-spacing: .15em; text-transform: uppercase; color: var(--sf-ink-3); }
.sf-result-title { font-size: clamp(1.7rem, 1.3rem + 1.2vw, 2.3rem); font-weight: 750; font-stretch: 114%; line-height: 1.05; color: var(--sf-ink); margin: .3rem 0 .6rem; letter-spacing: -.02em; }
.sf-callout { border-radius: 16px; padding: .95rem 1.05rem; background: #F4F9F2; border: 1px solid var(--sf-line-soft); }
.sf-callout-title { font-weight: 650; color: var(--sf-ink); display: flex; align-items: center; gap: .5rem; font-size: .95rem; }
.sf-callout .sf-p { margin: .35rem 0 0; color: var(--sf-ink-2); font-size: .92rem; line-height: 1.5; }
.sf-alt { display: grid; grid-template-columns: minmax(0, 1fr) 64px; gap: .2rem .8rem; align-items: center; font-size: .88rem; color: var(--sf-ink-2); padding: .35rem 0; }
.sf-alt b { color: var(--sf-ink); font-weight: 600; }
.sf-alt-val { text-align: right; color: var(--sf-ink); font-weight: 600; font-variant-numeric: tabular-nums; }

/* ---------- Action plan ---------- */
div[class*="st-key-card_act_"] { border-left-width: 5px; }
div[class*="st-key-card_act_crit"] { border-left-color: var(--sf-crit); }
div[class*="st-key-card_act_warn"] { border-left-color: var(--sf-warn); }
div[class*="st-key-card_act_good"] { border-left-color: var(--sf-good); }
.sf-act-head { display: flex; align-items: center; gap: .75rem; flex-wrap: wrap; }
.sf-act-n { font-family: var(--sf-mono); font-size: .85rem; color: var(--sf-ink-3); }
.sf-act-title { font-weight: 650; font-size: 1.05rem; color: var(--sf-ink); flex: 1 1 auto; display: flex; align-items: center; gap: .5rem; }
.sf-act-body { color: var(--sf-ink-2); font-size: .95rem; line-height: 1.55; margin: .55rem 0 0; max-width: 75ch; }
div[class*="st-key-card_act_"]:has(input[type="checkbox"]:checked) { opacity: .72; box-shadow: none; }
div[class*="st-key-card_act_"]:has(input[type="checkbox"]:checked) .sf-act-body { text-decoration: line-through; text-decoration-color: rgba(79,99,87,.5); }
.sf-progress { height: 8px; border-radius: 999px; background: #E6EEE2; overflow: hidden; margin-top: .55rem; }
.sf-progress > div { height: 100%; background: var(--sf-leaf-600); border-radius: 999px; transition: width .5s var(--sf-ease); }

/* ---------- Quick actions ---------- */
div[class*="st-key-card_qa"] { position: relative; transition: transform .2s var(--sf-ease), box-shadow .2s var(--sf-ease), border-color .2s var(--sf-ease); }
div[class*="st-key-card_qa"]:hover { transform: translateY(-2px); border-color: #C5D8C8; box-shadow: 0 1px 2px rgba(16,42,30,.05), 0 18px 34px -20px rgba(16,42,30,.32); }
div[class*="st-key-card_qa"] [data-testid="stPageLink"] a::after { content: ""; position: absolute; inset: 0; border-radius: var(--sf-r-lg); }
.sf-qa-icon { width: 44px; height: 44px; border-radius: 14px; display: grid; place-items: center; background: var(--sf-good-tint); color: var(--sf-good-text); margin-bottom: .7rem; }
.sf-qa-title { font-weight: 650; font-size: 1.06rem; color: var(--sf-ink); }
.sf-qa-body { color: var(--sf-ink-2); font-size: .9rem; margin-top: .2rem; line-height: 1.45; }
.sf-recent { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .15rem .75rem; padding: .7rem 0; border-top: 1px solid var(--sf-line-soft); align-items: center; }
.sf-recent:first-child { border-top: 0; padding-top: .2rem; }
.sf-recent-title { font-weight: 600; color: var(--sf-ink); font-size: .93rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sf-recent-sub { font-size: .8rem; color: var(--sf-ink-3); }

/* ---------- Empty and error states ---------- */
.sf-empty { text-align: center; padding: 2.2rem 1rem; color: var(--sf-ink-2); }
.sf-empty-icon { width: 56px; height: 56px; border-radius: 18px; display: inline-grid; place-items: center; background: var(--sf-good-tint); color: var(--sf-good-text); margin-bottom: .8rem; }
.sf-empty-title { font-weight: 650; font-size: 1.1rem; color: var(--sf-ink); }
.sf-empty .sf-p { margin: .3rem auto 0; max-width: 46ch; font-size: .93rem; }

/* ---------- Native widgets ---------- */
.stButton button, .stDownloadButton button { font-weight: 600; min-height: 2.6rem; padding: .5rem 1.15rem; transition: background .18s var(--sf-ease), box-shadow .18s var(--sf-ease), border-color .18s var(--sf-ease); }
[data-testid="stBaseButton-primary"] { box-shadow: 0 8px 18px -12px rgba(43,122,75,.9); }
[data-testid="stBaseButton-primary"]:hover { background: var(--sf-leaf-700); border-color: var(--sf-leaf-700); }
[data-testid="stFileUploaderDropzone"] { background: #F6FAF3; border: 1.5px dashed #9DC4A8; border-radius: 18px; padding: 1.25rem 1.2rem; transition: background .18s, border-color .18s; }
[data-testid="stFileUploaderDropzone"]:hover { background: #EEF6EA; border-color: var(--sf-leaf-600); }
[data-testid="stAlert"] > div { border-radius: 14px; }
[data-testid="stVegaLiteChart"] { margin-top: .25rem; }

/* ---------- Motion ---------- */
@keyframes sf-rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
@keyframes sf-pulse { 0% { box-shadow: 0 0 0 0 rgba(224,160,10,.55); } 70% { box-shadow: 0 0 0 9px rgba(224,160,10,0); } 100% { box-shadow: 0 0 0 0 rgba(224,160,10,0); } }
@keyframes sf-drift { from { transform: translateX(-360px); } to { transform: translateX(1000px); } }
@keyframes sf-scan { 0% { top: 8%; } 50% { top: 90%; } 100% { top: 8%; } }
.sf-rise { animation: sf-rise .7s var(--sf-ease) both; animation-delay: var(--d, 0ms); }
@media (prefers-reduced-motion: reduce) {
  .sf-rise, .sf-live-dot, .sf-cloud, .sf-scan-beam { animation: none !important; }
  .sf-hero-video { display: none; }
  .sf-hero-still { display: block; }
  * { transition: none !important; }
}
""".replace("__CONTOURS__", _CONTOUR_URI)


def inject():
    """Apply the design system. Style-only HTML takes no space in the layout."""
    st.html(f"<style>{CSS}</style>")
