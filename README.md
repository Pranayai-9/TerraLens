# TerraLens — Bengaluru Climate Risk Atlas

An explainable, geospatial climate-risk screening and decision-support platform for **Bengaluru, Karnataka**, built for the **Environmental Science Project (BAIP508) — Review 2**.

## What TerraLens Answers
1. **Where is the risk?** Interactive GIS maps identifying urban pluvial flood susceptibility and extreme-heat hotspots across 100 Bengaluru spatial units.
2. **Why is the location at risk?** Explainable IPCC Hazard–Exposure–Vulnerability (`H`, `E`, `V`) decomposition and indicator-level attribution.
3. **What should be done?** Rule-based, indicator-traceable adaptation and mitigation recommendations, paired with transparent data provenance and quality labels.

## Imported Real Datasets for Bengaluru
- **Historical Climate (ERA5 via Open-Meteo Archive API):** Daily temperature, precipitation, and humidity (2015–2025) + 4×4 spatial sub-grid across Bengaluru.
- **Terrain Elevation (Copernicus DEM / SRTM via Open-Meteo Elevation API):** 400 elevation samples across Bengaluru used to derive low-lying terrain & local topographic depression.
- **Urban Exposure & Green/Blue Cover (OpenStreetMap Overpass API):** Hospitals, schools, parks, waterbodies, and industrial clusters.
- **Global Climate Drivers (NOAA PSL / CPC):** Monthly Niño 3.4 (ENSO) and Dipole Mode Index (IOD) series for the separate **Climate Drivers Monitor**.
- **Authoritative Local Reference (BCAP & KSNDMC):** Bengaluru Climate Action & Resilience Plan benchmarks (1,167 flood events, 372 vulnerable spots, +0.23°C/decade warming, high-LST & flood-prone reference zones).

## Quickstart
```bash
pip install -r requirements.txt
python -m src.data_ingestion
python -m src.pipeline
pytest
streamlit run app.py
```
