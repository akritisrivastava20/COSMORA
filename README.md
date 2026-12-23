# COSMORA
### Exoplanet Discovery & Analysis Platform
**Discovering Worlds Beyond Our Own.**

COSMORA is a computational astrophysics project exploring exoplanet transit detection using real NASA TESS and Kepler light-curve observations.

## Planned capabilities
- Retrieve stellar light curves with Lightkurve
- Clean and normalize observations
- Search for periodic transit-like signals using Box Least Squares (BLS)
- Estimate candidate period, transit depth and duration
- Compare signals with known objects in the NASA Exoplanet Archive
- Explore results in an interactive Streamlit dashboard

> Scientific note: COSMORA identifies transit-like signals for further investigation. A signal is not, by itself, proof of a new exoplanet.

## Setup (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python test_environment.py
```

## Run the application
The dashboard will be added during the build. Once `app.py` is implemented:
```powershell
streamlit run app.py
```

## Project structure
- `src/` — reusable analysis modules
- `notebooks/` — exploratory astronomy notebooks
- `data/raw/` — downloaded observations (not committed)
- `data/processed/` — cleaned data (not committed)
- `data/sample/` — small sample datasets
- `reports/figures/` — generated plots
- `docs/` — scientific background and methodology
- `tests/` — automated tests
