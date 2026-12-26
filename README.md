# 🌌 COSMORA
### An Exoplanet Transit Analysis & Discovery Platform

**Discovering Worlds Beyond Our Own.**
     Exploring distant planetary systems through real space telescope observations.
---

## 🚀 Overview

**COSMORA** is a computational astrophysics platform designed to detect, analyse and investigate potential exoplanet transit signals using real astronomical observations from NASA's Transiting Exoplanet Survey Satellite (TESS).

The project implements an end-to-end photometric analysis pipeline, combining signal processing, statistical detection, physical transit modelling and scientific diagnostics in an interactive Streamlit dashboard.

COSMORA aims to make the process of exploring exoplanet candidates more accessible through computational astronomy and data-driven analysis.

## ✨ Key Features

- **Astronomical Data Acquisition:** Retrieve real TESS light-curve observations using Lightkurve.
- **Data Preprocessing:** Handle missing values, remove outliers, flatten long-term trends and normalize stellar flux.
- **Transit Detection:** Search for periodic transit-like signals using the Box Least Squares (BLS) algorithm.
- **Candidate Characterization:** Estimate orbital period, transit duration, transit depth and radius ratio.
- **Phase-Folded Analysis:** Visualize recurring transit signatures across multiple orbital cycles.
- **Individual Transit Diagnostics:** Investigate consistency between observed transit events.
- **Transit Timing Analysis:** Calculate observed-minus-calculated (O-C) timing residuals.
- **Physical Transit Modelling:** Fit theoretical transit profiles using the BATMAN package.
- **Uncertainty Analysis:** Explore parameter uncertainties through bootstrap resampling.
- **Candidate Validation:** Examine odd-even transit differences, secondary-phase signals and model residuals.
- **Interactive Dashboard:** Explore analysis results through a Streamlit-based interface.

## 🔬 Scientific Methodology

COSMORA follows a multi-stage computational workflow:

1. **Data Acquisition** — Obtain stellar photometry from NASA TESS observations.
2. **Preprocessing** — Clean, normalize and flatten the light curve.
3. **Signal Detection** — Apply Box Least Squares to identify periodic transit-like signals.
4. **Candidate Analysis** — Estimate transit parameters and generate phase-folded visualizations.
5. **Event Analysis** — Examine individual transit depths and timing variations.
6. **Physical Modelling** — Fit transit profiles using BATMAN.
7. **Uncertainty Estimation** — Investigate the stability of fitted parameters.
8. **Validation Diagnostics** — Assess potential false-positive indicators and residual structure.
9. **Visualization & Reporting** — Present findings through the interactive dashboard and scientific assessment.

## 🏗️ System Architecture

The following diagram illustrates the end-to-end COSMORA analysis pipeline, from astronomical data acquisition to candidate assessment and visualization.

```mermaid
flowchart TD
    A["NASA TESS Observations"] --> B["Lightkurve Data Acquisition"]
    B --> C["Raw Light Curve"]
    C --> D["Data Preprocessing"]
    D --> E["Cleaned & Normalized Flux"]

    E --> F["Box Least Squares (BLS)"]
    F --> G["Transit Candidate Detection"]

    G --> H["Candidate Characterization"]
    H --> I["Orbital Period & Transit Depth"]
    H --> J["Transit Duration & Radius Ratio"]

    G --> K["Individual Transit Analysis"]
    K --> L["Transit Timing & Ephemeris"]

    H --> M["BATMAN Physical Modelling"]
    M --> N["Parameter Estimation"]
    N --> O["Bootstrap Uncertainty Analysis"]

    G --> P["Validation Diagnostics"]
    L --> P
    O --> P

    P --> Q["Candidate Assessment"]
    Q --> R["Streamlit Dashboard"]
    Q --> S["Scientific Report"]
```
## 🪐 Current Analysis

**Target:** Pi Mensae  
**Mission:** NASA TESS  
**Sector:** 1  
**Camera:** 4  
**CCD:** 2  
**Observations:** 18,257  
**Observation duration:** 27.88 days

### Preliminary Candidate Parameters

| Parameter | Estimated value |
|---|---:|
| Orbital period | 6.27019 days |
| BLS transit depth | 187.40 ppm |
| BLS transit duration reference | 2.52 hours |
| BATMAN fitted radius ratio | 0.01703 |
| Scaled semi-major axis | 7.6689 |
| Orbital inclination | 83.308° |
| Multi-transit model RMS | 119.06 ppm |

*These values represent preliminary computational analysis and are subject to model assumptions, observational noise and further validation.*

## 🖥️ Interactive Dashboard

COSMORA includes a Streamlit dashboard with five major sections:

- Mission Overview
- Transit Analysis
- Physical Modelling
- Validation & Diagnostics
- Scientific Report

Launch the application locally:

```bash
streamlit run app.py
```
## 🖥️ Dashboard Preview

COSMORA provides an interactive observatory-style interface for exploring exoplanet transit analysis.

### Mission Overview

![COSMORA Overview](assets/screenshots/overview.png)

### Candidate Status & Key Parameters

![Mission Status](assets/screenshots/mission_status.png)

### TESS Observation & Physical Model

![Observation and Model](assets/screenshots/observation_model.png)

### Transit Analysis

![Phase Folded Light Curve](assets/screenshots/transit_lightcurve.png)

## 🛠️ Technology Stack

| Technology | Application |
|---|---|
| Python | Core programming |
| Lightkurve | Astronomical light-curve analysis |
| Astropy | Astronomical computation and BLS |
| NumPy & Pandas | Numerical computation and data handling |
| SciPy | Scientific optimization |
| BATMAN | Physical transit modelling |
| Matplotlib | Scientific visualization |
| Streamlit | Interactive dashboard |
| NASA TESS | Astronomical observations |

## 📁 Project Structure

```text
COSMORA/
│
├── app.py
├── requirements.txt
├── test_environment.py
│
├── src/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── transit_detector.py
│   ├── candidate_analyzer.py
│   ├── transit_depth_analysis.py
│   ├── transit_timing.py
│   ├── ephemeris_refinement.py
│   ├── candidate_ranker.py
│   └── visualizer.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
│
├── reports/
│   ├── figures/
│   └── COSMORA_candidate_assessment.md
│
├── assets/
├── notebooks/
├── tests/
└── docs/
```

*The structure above describes the intended project organization; individual modules may evolve during development.*

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or later
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/akritisrivastava20/COSMORA.git
cd COSMORA
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify the environment

```bash
python test_environment.py
```

### 5. Launch COSMORA

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

## ⚠️ Scientific Limitations

COSMORA is an independent computational research prototype.

- A periodic transit-like signal does not establish the existence of an exoplanet.
- Stellar variability, eclipsing binaries and instrumental systematics may produce similar photometric signatures.
- Transit parameter estimates depend on stellar assumptions, limb-darkening coefficients and model choices.
- The current analysis uses a limited observation baseline and a small number of transit events.
- Independent confirmation requires additional observations and validation, potentially including radial velocity measurements and follow-up photometry.

**Current classification: Transit-like exoplanet candidate — further validation required.**

COSMORA does not claim a confirmed exoplanet discovery.

## 🔭 Future Scope

- Integration with additional TESS sectors and Kepler observations.
- Automated access to NASA Exoplanet Archive metadata.
- Improved correlated-noise modelling and statistical significance tests.
- Advanced false-positive discrimination.
- More robust transit parameter estimation.
- Interactive orbital visualization.
- Reproducible analysis exports and automated reporting.

## 👩‍💻 Author & Development

Developed as an independent computational astrophysics project, combining astronomy, scientific programming, data analysis and interactive visualization.

**GitHub:** [@akritisrivastava20](https://github.com/akritisrivastava20)

**Repository:** [COSMORA](https://github.com/akritisrivastava20/COSMORA)

---

