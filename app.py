import streamlit as st
from pathlib import Path
import base64

# ==========================================
# COSMORA CONFIGURATION
# ==========================================

ROOT = Path(__file__).parent
FIGURES = ROOT / "reports" / "figures"
REPORT = ROOT / "reports" / "COSMORA_candidate_assessment.md"
GALAXY_BG = ROOT / "assets" / "cosmora_galaxy.png"

st.set_page_config(
    page_title="COSMORA | Deep Space Observatory",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# GALAXY BACKGROUND
# ==========================================

if GALAXY_BG.exists():
    encoded = base64.b64encode(GALAXY_BG.read_bytes()).decode("utf-8")
    galaxy_url = f'url("data:image/png;base64,{encoded}")'
else:
    galaxy_url = "none"

# ==========================================
# CUSTOM CSS
# ==========================================

css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --bg: #100d18;
    --panel: #211927;
    --ink: #f2e9e4;
    --soft: #c0b1b1;
    --muted: #ad9aaa;
    --gold: #e3a17e;
    --line: #49364d;
    --rust: #d88a65;
}

* {
    box-sizing: border-box;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #100d18;
    background-image:
        linear-gradient(
            180deg,
            rgba(10,8,17,.48),
            rgba(10,8,17,.80)
        ),
        GALAXY_IMAGE;
    background-position: center;
    background-size: cover;
    background-attachment: fixed;
    background-repeat: no-repeat;
    color: var(--ink);
}

[data-testid="stHeader"] {
    background: rgba(16,13,24,.94);
}

.block-container {
    max-width: 1420px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: rgba(23,17,31,.97);
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] > div {
    padding-top: 1.8rem;
}

[data-testid="stSidebar"] hr {
    border-color: var(--line);
}

h1, h2, h3 {
    color: var(--ink) !important;
}

h1, h2 {
    font-family: 'Playfair Display', Georgia, serif !important;
    letter-spacing: -.025em;
}

h1 {
    font-size: 2.7rem !important;
}

h2 {
    font-size: 1.8rem !important;
}

p {
    color: var(--soft);
}

.brand {
    font: 600 2rem 'Playfair Display', Georgia, serif;
    color: #f6edf2;
    letter-spacing: -.04em;
}

.brand-mark {
    color: #d18a67;
    font-size: 1.45rem;
}

.brand-sub, .eyebrow, .sidebar-eyebrow {
    font-family: 'DM Mono', monospace;
    text-transform: uppercase;
    letter-spacing: .16em;
}

.brand-sub {
    color: #b9a6b5;
    font-size: .59rem;
    margin-top: .28rem;
}

.eyebrow {
    color: var(--gold);
    font-size: .66rem;
    margin-bottom: .42rem;
}

.sidebar-eyebrow {
    color: var(--gold);
    font-size: .62rem;
    margin-bottom: .7rem;
}

.sidebar-card {
    border: 1px solid #49364d;
    background: rgba(33,25,39,.96);
    padding: 14px;
    border-radius: 5px;
    color: #e9dce5;
    font-size: .78rem;
    line-height: 1.85;
}

.sidebar-card span {
    color: #e2a07d;
    font: 500 .58rem 'DM Mono', monospace;
    letter-spacing: .12em;
}

/* HERO */

.hero {
    position: relative;
    display: grid;
    grid-template-columns: minmax(0,1fr) 250px;
    align-items: center;
    column-gap: 22px;
    width: 100%;
    min-height: 315px;
    padding: 2rem 2.1rem;
    margin: .1rem 0 2rem;
    overflow: hidden;
    isolation: isolate;
    background:
        radial-gradient(
            ellipse at 78% 48%,
            rgba(156,89,112,.23),
            transparent 32%
        ),
        linear-gradient(
            110deg,
            rgba(25,18,34,.92),
            rgba(35,23,42,.86) 55%,
            rgba(48,29,45,.82)
        );
    border: 1px solid #543b51;
    border-radius: 7px;
}

.hero:before, .hero:after {
    content: "";
    position: absolute;
    z-index: -1;
    border: 1px solid rgba(226,160,125,.14);
    border-radius: 50%;
    pointer-events: none;
}

.hero:before {
    right: -120px;
    top: -180px;
    width: 430px;
    height: 430px;
}

.hero:after {
    right: -45px;
    top: -105px;
    width: 300px;
    height: 300px;
}

.hero-copy {
    position: relative;
    z-index: 2;
    min-width: 0;
}

.hero-kicker {
    display: inline-block;
    color: #e5a27e;
    border-block: 1px solid #98604f;
    padding: 6px 0;
    font: 500 .62rem 'DM Mono', monospace;
    letter-spacing: .12em;
    line-height: 1.7;
    margin-bottom: 1.25rem;
}

.hero h1 {
    color: #f6edf2 !important;
    font-size: clamp(2.5rem,5vw,3.55rem) !important;
    line-height: 1.05;
    margin: 0 0 .7rem;
}

.hero .tagline {
    color: #e5a27e;
    font: italic 1.18rem 'Playfair Display', Georgia, serif;
    margin-bottom: .85rem;
}

.hero .description {
    color: #cdbdc9;
    max-width: 600px;
    font-size: .88rem;
    line-height: 1.8;
}

/* PLANET */

/* =====================================
   COSMORA — CELESTIAL PLANET
===================================== */

.celestial {
    position: relative;
    width: 290px;
    height: 250px;
    justify-self: center;
    align-self: center;
    isolation: isolate;
    overflow: visible;
}

/* Distant orbital path */
.celestial::before {
    content: "";
    position: absolute;
    width: 285px;
    height: 190px;
    left: 2px;
    top: 23px;
    border: 1px solid rgba(218, 171, 153, 0.13);
    border-radius: 50%;
    transform: rotate(-23deg);
}

/* Main orbit ring */
.celestial-orbit {
    position: absolute;
    width: 265px;
    height: 104px;
    left: 12px;
    top: 77px;
    border: 1.5px solid rgba(232, 176, 143, 0.85);
    border-radius: 50%;
    transform: rotate(-24deg);
    z-index: 2;
    box-shadow: 0 0 12px rgba(224, 157, 128, 0.10);
}

/* Small orbiting moon */
.celestial-orbit::after {
    content: "";
    position: absolute;
    width: 11px;
    height: 11px;
    left: 36px;
    top: 9px;
    border-radius: 50%;
    background: radial-gradient(
        circle at 35% 30%,
        #fff0d0,
        #e8a47e 48%,
        #a65e58
    );
    box-shadow:
        0 0 10px rgba(244, 177, 133, 0.75),
        0 0 24px rgba(244, 177, 133, 0.3);
}

/* Planet atmosphere */
.celestial-planet {
    position: absolute;
    width: 146px;
    height: 146px;
    left: 83px;
    top: 39px;
    border-radius: 50%;
    z-index: 3;

    background:
        radial-gradient(
            ellipse at 31% 24%,
            rgba(255, 233, 192, 0.98) 0%,
            rgba(255, 207, 164, 0.8) 7%,
            transparent 23%
        ),
        radial-gradient(
            ellipse at 38% 38%,
            #e6a18d 0%,
            #ce8290 29%,
            #a35e79 55%,
            #57394f 82%,
            #302438 100%
        );

    box-shadow:
        inset -24px -13px 35px rgba(25, 14, 32, 0.72),
        inset 8px 5px 18px rgba(255, 211, 179, 0.18),
        0 0 25px rgba(208, 119, 127, 0.18),
        0 0 65px rgba(183, 106, 135, 0.12);
}

/* Subtle planetary surface bands */
.celestial-planet::after {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background: repeating-linear-gradient(
        175deg,
        transparent 0px,
        rgba(255, 214, 194, 0.045) 12px,
        transparent 25px,
        rgba(35, 20, 43, 0.07) 36px
    );
    opacity: 0.55;
}

/* Responsive */
@media(max-width: 900px) {
    .celestial {
        transform: scale(.85);
        transform-origin: center;
    }
}

@media(max-width: 640px) {
    .celestial {
        margin: 0 auto;
        transform: scale(.78);
        height: 205px;
    }
}
/* MISSION STATUS */

.mission-line {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 15px;
    border: 1px solid #594353;
    border-left: 3px solid #c68a70;
    border-radius: 4px;
    background: #211a28;
    color: #e0c9c4;
    font-size: .82rem;
    margin: .8rem 0 1.25rem;
}

.mission-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--gold);
    flex-shrink: 0;
}

/* METRIC CARDS */

.metric {
    position: relative;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 4px;
    padding: 16px 17px 14px;
    min-height: 112px;
}

.metric:before {
    content: "";
    position: absolute;
    left: 0;
    top: 13px;
    bottom: 13px;
    width: 2px;
    background: var(--rust);
}

.metric-label {
    color: var(--muted);
    font: 500 .61rem 'DM Mono', monospace;
    letter-spacing: .12em;
    text-transform: uppercase;
}

.metric-value {
    color: #f3e8ef;
    font: 600 1.8rem 'Playfair Display', Georgia, serif;
    margin-top: 11px;
}

.metric-note {
    color: #a58e9e;
    font-size: .68rem;
    margin-top: 1px;
}

/* INFORMATION PANELS */

.panel {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 4px;
    padding: 17px 18px;
    margin-bottom: 1rem;
}

.panel-title {
    color: #f0e5ec;
    font-weight: 700;
    font-size: .92rem;
    margin-bottom: .75rem;
}

.panel-row {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    padding: 7px 0;
    border-bottom: 1px solid #382a3b;
    color: var(--muted);
    font-size: .78rem;
}

.panel-row:last-child {
    border: 0;
}

.panel-row b {
    color: #eadde6;
    font-weight: 650;
    text-align: right;
}

.section-top {
    margin: 1.55rem 0 .95rem;
}

.section-top .sub {
    color: var(--muted);
    font-size: .8rem;
    margin-top: .25rem;
}

/* NAVIGATION */

[data-testid="stSidebar"] [data-testid="stButton"] {
    margin-bottom: .38rem;
}

[data-testid="stSidebar"] [data-testid="stButton"] button {
    min-height: 45px;
    text-align: left;
    padding: .62rem .82rem;
    border-radius: 7px;
    border: 1px solid transparent;
    background: transparent;
    color: #cfc2d0;
    box-shadow: none;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: #302337;
    border-color: #594052;
    color: #f7e8e8;
}

[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
    background: linear-gradient(100deg,#593748,#3b293c);
    border: 1px solid #986b70;
    color: #fff1e9;
    box-shadow: inset 3px 0 0 #e5a27e;
}

[data-testid="stSidebar"] [data-testid="stButton"] button [data-testid="stIconMaterial"] {
    color: #d99a7c;
}

/* GENERAL BUTTONS */

.stButton button, .stDownloadButton button {
    background: #493044;
    border: 1px solid #65465b;
    border-radius: 7px;
    color: #f5efe4;
    font-weight: 650;
}

.stButton button:hover, .stDownloadButton button:hover {
    background: #624055;
    border-color: #c58b78;
    color: white;
}

/* FOOTER */

.footer {
    border-top: 1px solid var(--line);
    margin-top: 3rem;
    padding-top: 1.25rem;
    text-align: center;
    color: var(--muted);
    font: .62rem 'DM Mono', monospace;
    line-height: 1.9;
    letter-spacing: .06em;
}

/* RESPONSIVE */

@media(max-width:900px) {
    .hero {
        grid-template-columns: minmax(0,1fr) 175px;
        column-gap: 12px;
        min-height: 290px;
        padding: 1.55rem;
    }

    .celestial {
        width: 175px;
        height: 165px;
    }

    .celestial-orbit {
        width: 180px;
        height: 72px;
        left: -3px;
        top: 48px;
    }

    .celestial-planet {
        width: 88px;
        height: 88px;
        right: 18px;
        top: 39px;
    }
}

@media(max-width:640px) {
    .hero {
        display: block;
        min-height: 0;
        padding: 1.45rem;
    }

    .celestial {
        width: 100%;
        height: 115px;
        margin-top: .6rem;
    }

    .celestial-orbit {
        left: 50%;
        top: 20px;
        transform: translateX(-50%) rotate(-20deg);
        width: 190px;
        height: 66px;
    }

    .celestial-planet {
        right: calc(50% - 42px);
        top: 2px;
        width: 82px;
        height: 82px;
    }
}
</style>
"""

css = css.replace("GALAXY_IMAGE", galaxy_url)

# Render CSS directly as HTML
st.html(css)


# ==========================================
# HTML RENDERING HELPER
# ==========================================

def html(content):
    st.html(content)


# ==========================================
# REUSABLE COMPONENTS
# ==========================================

def metric_card(label, value, note="COSMORA analysis"):
    html(f"""
    <div class="metric">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """)


def section_heading(label, heading, caption=None):
    sub = f'<div class="sub">{caption}</div>' if caption else ""

    html(f"""
    <div class="section-top">
        <div class="eyebrow">{label}</div>
        <h2 style="margin:0">{heading}</h2>
        {sub}
    </div>
    """)


def info_panel(title, lines):
    rows = "".join(
        f'<div class="panel-row"><span>{a}</span><b>{b}</b></div>'
        for a, b in lines
    )

    html(f"""
    <div class="panel">
        <div class="panel-title">{title}</div>
        {rows}
    </div>
    """)


def show_figure(filename, title, caption=None):
    path = FIGURES / filename

    if path.exists():
        html(f'<div class="panel-title">{title}</div>')

        if caption:
            st.caption(caption)

        st.image(str(path), use_container_width=True)
    else:
        st.info(f"Figure not generated yet: {filename}")
# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    html("""
    <div class="brand">
        <span class="brand-mark">✦</span> COSMORA
    </div>
    <div class="brand-sub">A JOURNEY THROUGH DEEP SPACE</div>
    """)

    st.markdown("---")

    html("""
    <div class="sidebar-eyebrow">
        Mission navigation
    </div>
    """)

    nav_items = [
        ("Overview", ":material/home:"),
        ("Transit Analysis", ":material/monitoring:"),
        ("Physical Modelling", ":material/orbit:"),
        ("Validation & Diagnostics", ":material/verified:"),
        ("Scientific Report", ":material/description:")
    ]

    if "cosmora_page" not in st.session_state:
        st.session_state.cosmora_page = "Overview"

    for label, icon in nav_items:

        active = st.session_state.cosmora_page == label

        if st.button(
            label,
            key=f"nav_{label}",
            icon=icon,
            type="primary" if active else "secondary",
            use_container_width=True
        ):
            st.session_state.cosmora_page = label
            st.rerun()

    page = st.session_state.cosmora_page

    st.markdown("---")

    html("""
    <div class="sidebar-eyebrow">
        Active star system
    </div>

    <div class="sidebar-card">
        <span>TELESCOPE</span><br>
        <b>NASA TESS</b><br>

        <span>STAR SYSTEM</span><br>
        <b>Pi Mensae</b><br>

        <span>SECTOR · CAMERA · CCD</span><br>
        <b>01 · 4 · 2</b><br>

        <span>OBSERVATION COUNT</span><br>
        <b>18,257</b>
    </div>
    """)

    st.caption("COSMORA / VERSION 1.0")
    st.caption("Computational astronomy research")


# ==========================================
# PAGE 1 — OVERVIEW
# ==========================================

if page == "Overview":

    html("""
    <div class="hero">

        <div class="hero-copy">

            <div class="hero-kicker">
                DEEP SPACE OBSERVATORY
                &nbsp; / &nbsp;
                TESS SECTOR 01
            </div>

            <h1>COSMORA</h1>

            <div class="tagline">
                Mapping worlds beyond our own.
            </div>

            <div class="description">
                Beyond the familiar constellations, COSMORA studies
                real telescope photometry, searches for repeating
                transit signatures and models the faint shadows of
                worlds crossing distant stars.
            </div>

        </div>

        <div class="celestial">
            <div class="celestial-orbit"></div>
            <div class="celestial-planet"></div>
        </div>

    </div>
    """)

    section_heading(
        "01 / Mission status",
        "Exoplanet candidate overview",
        "A transit-like signal identified in NASA TESS photometry."
    )

    html("""
    <div class="mission-line">
        <span class="mission-dot"></span>
        <b>TRANSIT-LIKE CANDIDATE</b>
        <span>· Further scientific validation required</span>
    </div>
    """)

    cols = st.columns(4, gap="medium")

    metrics = [
        ("Orbital period", "6.2702 d", "BLS detected period"),
        ("Transit depth", "187.80 ppm", "BLS signal depth"),
        ("Transit events", "05", "Events analysed"),
        ("Model RMS", "119.06 ppm", "Multi-transit residuals")
    ]

    for col, args in zip(cols, metrics):
        with col:
            metric_card(*args)

    left, right = st.columns(2, gap="large")

    with left:

        section_heading(
            "02 / Observation",
            "TESS mission"
        )

        info_panel("Observation record", [
            ("Target", "Pi Mensae"),
            ("Mission", "NASA TESS"),
            ("Sector", "01"),
            ("Camera", "4"),
            ("CCD", "2"),
            ("Valid observations", "18,257"),
            ("Observation duration", "27.88 days")
        ])

    with right:

        section_heading(
            "03 / Model",
            "Transit parameters"
        )

        info_panel("Multi-transit BATMAN fit", [
            ("Radius ratio", "0.017029"),
            ("Scaled semi-major axis", "7.6689 R★"),
            ("Inclination", "83.308°"),
            ("Modelled duration", "3.056 hours"),
            ("Transit model", "BATMAN"),
            ("Fit type", "Five-event fit")
        ])

    section_heading(
        "04 / Light curve",
        "The transit signature",
        "Photometric observations folded at the detected orbital period."
    )

    show_figure(
        "binned_transit.png",
        "Phase-folded light curve"
    )

    st.caption(
        "A transit-like photometric signal is not, by itself, "
        "proof of a confirmed exoplanet."
    )


# ==========================================
# PAGE 2 — TRANSIT ANALYSIS
# ==========================================

elif page == "Transit Analysis":

    section_heading(
        "02 / Signal detection",
        "Transit analysis",
        "From cleaned photometry to periodic transit detection."
    )

    cols = st.columns(3, gap="medium")

    metrics = [
        ("Detected period", "6.2702 d", "Box Least Squares"),
        ("Transit depth", "187.80 ppm", "BLS depth estimate"),
        ("BLS duration", "2.52 h", "Refined duration reference")
    ]

    for col, args in zip(cols, metrics):
        with col:
            metric_card(*args)

    st.markdown("---")

    show_figure(
        "cleaned_lightcurve.png",
        "01 · Cleaned TESS light curve",
        "Normalized observations after preprocessing."
    )

    show_figure(
        "bls_periodogram.png",
        "02 · Box Least Squares periodogram",
        "Period search for recurring transit-like signals."
    )

    show_figure(
        "binned_transit.png",
        "03 · Phase-folded transit",
        "Photometric observations folded at the detected period."
    )


# ==========================================
# PAGE 3 — PHYSICAL MODELLING
# ==========================================

elif page == "Physical Modelling":

    section_heading(
        "03 / Planetary geometry",
        "Physical transit modelling",
        "Multi-event BATMAN model and parameter uncertainty analysis."
    )

    cols = st.columns(3, gap="medium")

    metrics = [
        ("Radius ratio", "0.017029", "Rp / R★"),
        ("a / R★", "7.6689", "Scaled semi-major axis"),
        ("Inclination", "83.308°", "Orbital inclination")
    ]

    for col, args in zip(cols, metrics):
        with col:
            metric_card(*args)

    st.markdown("---")

    show_figure(
        "multi_transit_model.png",
        "01 · Multi-transit physical model",
        "Theoretical transit model compared with five observed events."
    )

    show_figure(
        "parameter_uncertainty.png",
        "02 · Parameter uncertainty landscape",
        "Approximate exploration of the fitted parameter space."
    )

    show_figure(
        "parameter_bootstrap.png",
        "03 · Bootstrap parameter uncertainty",
        "Distribution from 200 successful bootstrap fits."
    )


# ==========================================
# PAGE 4 — VALIDATION & DIAGNOSTICS
# ==========================================

elif page == "Validation & Diagnostics":

    section_heading(
        "04 / Scientific validation",
        "Candidate diagnostics",
        "Checking event consistency, residual structure and possible false positives."
    )

    html("""
    <div class="mission-line">
        <span class="mission-dot"></span>
        <b>VALIDATION IN PROGRESS</b>
        <span>· Photometry alone cannot confirm a planet</span>
    </div>
    """)

    show_figure(
        "candidate_validation.png",
        "01 · Odd-even and secondary-phase diagnostics"
    )

    show_figure(
        "parameter_robustness.png",
        "02 · Parameter robustness analysis"
    )

    show_figure(
        "multi_transit_residuals.png",
        "03 · Multi-transit residuals"
    )

    cols = st.columns(3, gap="medium")

    metrics = [
        ("Odd-even difference", "55.33 ppm", ""),
        ("Out-of-transit RMS", "122.82 ppm", ""),
        ("Secondary trial depth", "18.42 ppm", "Exploratory phase scan")
    ]

    for col, args in zip(cols, metrics):
        with col:
            metric_card(*args)

    st.warning(
        "The secondary-phase scan is exploratory. It is not a formal "
        "eclipse detection or a false-alarm probability assessment."
    )


# ==========================================
# PAGE 5 — SCIENTIFIC REPORT
# ==========================================

elif page == "Scientific Report":

    section_heading(
        "05 / Research documentation",
        "Scientific assessment",
        "Consolidated findings from the COSMORA analysis pipeline."
    )

    if REPORT.exists():

        report_text = REPORT.read_text(encoding="utf-8")

        info_panel("COSMORA candidate assessment", [
            ("Document", "Scientific assessment"),
            ("Contents", "Detection · Modelling · Uncertainty · Validation"),
            ("Classification", "Transit-like candidate"),
            ("Status", "Further validation required")
        ])

        st.download_button(
            "↓ Download scientific report",
            data=report_text,
            file_name="COSMORA_candidate_assessment.md",
            mime="text/markdown"
        )

        st.markdown("---")
        st.markdown(report_text)

    else:

        st.error("Scientific report not found.")

        st.caption(
            "Expected location: "
            "reports/COSMORA_candidate_assessment.md"
        )


# ==========================================
# FOOTER
# ==========================================

html("""
<div class="footer">
    COSMORA · DISCOVERING WORLDS BEYOND OUR OWN<br>
    NASA TESS DATA ANALYSIS / COMPUTATIONAL ASTRONOMY<br>

</div>
""")