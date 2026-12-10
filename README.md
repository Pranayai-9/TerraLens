# 🌍 TerraLens — Bengaluru Climate Risk Atlas

**An Explainable, Geospatial Climate-Risk Screening & Decision-Support Platform for Bengaluru, Karnataka**  
*Environmental Science Project (BAIP508) | Department of AI & ML, BMS Institute of Technology & Management (2026–27)*

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![GeoPandas](https://img.shields.io/badge/GIS-GeoPandas%20%7C%20Folium%20%7C%20Leaflet-2ecc71.svg)](https://geopandas.org/)
[![Framework](https://img.shields.io/badge/Framework-IPCC%20H--E--V-orange.svg)](https://www.ipcc.ch/)
[![Tests](https://img.shields.io/badge/Tests-5%2F5%20Passing-brightgreen.svg)](tests/test_terralens.py)

---

## TerraLens v3 design

The Day 02 documentation records the planned Bengaluru and Bellandur–Mahadevapura architecture and the conditions for releasing pilot products.

- [System architecture](docs/ARCHITECTURE_V3.md) and [technical decisions](docs/TECHNICAL_DECISIONS.md)
- [MVP scope](docs/MVP_SCOPE.md) and [development roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Data architecture](docs/DATA_ARCHITECTURE.md) and [API contracts](docs/API_CONTRACTS.md)

## 🎯 Product Philosophy: Three Central Questions

Rather than acting as a generic weather dashboard, **TerraLens** converts scattered climate, terrain, demographic, and urban-infrastructure datasets into explainable spatial intelligence:

| Question | What TerraLens Delivers |
| :--- | :--- |
| **1. Where is the risk?** | Interactive Leaflet GIS maps, continuous satellite-style thermal/flood rasters, and bivariate multi-hazard overlap maps across **100 Bengaluru spatial units**. |
| **2. Why is the location at risk?** | Transparent **IPCC Hazard ($H$) – Exposure ($E$) – Vulnerability ($V$)** decomposition (`R = 0.5H + 0.3E + 0.2V`) with ranked indicator attribution. |
| **3. What should be done?** | Rule-based, indicator-traceable adaptation interventions (e.g., *rajakaluve* desilting, permeable bioswales, urban tree canopy, cool roofs, Blue-Green Infrastructure) paired with explicit data provenance and resolution limits. |

> **Scientific Scope Boundary:** TerraLens is an urban **screening and decision-support prototype**, not a real-time disaster warning system or hydrodynamic flood-depth simulator. Large-scale climate drivers (**ENSO, IOD, MJO**) are tracked in a **separate contextual monitor** and are never fed directly into neighbourhood risk scores.

---

## 🗺️ GIS Maps & Climate Modelling Outputs (Real Bengaluru Data)

### 1. Urban Flood Susceptibility vs. Urban Heat Island (LST Proxy)
![Bengaluru Flood and Heat GIS Maps](docs/images/bengaluru_flood_heat_gis.png)

* **Left — Flood Susceptibility (`flood_R`):** Integrates ERA5 extreme rainfall ($P_{99}$ & heavy rain days $\ge 30\text{ mm/yr}$), Copernicus/SRTM low-lying terrain & local topographic depression, OSM critical infrastructure, population exposure, and impervious surface %.
* **Right — Urban Heat Island (`lst_summer_mean_c`):** Combines ERA5 air temperature ($T_{\max}$, hot days $\ge 35^\circ\text{C}$) with imperviousness and NDVI vegetation proxies. *TerraLens explicitly distinguishes Land Surface Temperature (LST) from 2 m near-surface air temperature.*

### 2. Compound Multi-Hazard Overlap (Signature Bivariate Map)
![Bengaluru Compound Multi-Hazard Bivariate Map](docs/images/bengaluru_bivariate_map.png)

* Identifies **8 critical Bengaluru corridors** where **both Flood ($\ge 50$) and Heat ($\ge 50$)** coincide—highlighting priority zones for **integrated Blue-Green Infrastructure (BGI)** (lake rejuvenation + urban forestry).

### 3. Historical Climate Trends (ERA5, Bengaluru 2015–2025)
![Bengaluru ERA5 Historical Climate Trends](docs/images/bengaluru_era5_trends.png)

---

## 🚀 Project Evolution: From Phase 1 Foundation to Production-Ready Stage

| Stage | Milestone | Key Deliverables & Engineering Outcomes |
| :--- | :--- | :--- |
| **Phase 1: Conceptual Foundation** | Problem Definition & Architecture Design | Defined IPCC H–E–V screening framework, 8-stage data-to-guidance pipeline, illustrative `R = 0.5H + 0.3E + 0.2V` model, and initial wireframe (`Climate_Risk_ESC_Report.pdf`). |
| **Phase A: Data Foundation** | Real Bengaluru Open-Data Ingestion ([`src/data_ingestion.py`](src/data_ingestion.py)) | Imported **4,018** daily ERA5 records (2015–2025), **16** spatial climate points, **400** Copernicus/SRTM elevation samples, **5,629** OpenStreetMap features, **923** months of NOAA Niño 3.4 & **917** months of IOD DMI indices, plus **18** BCAP/KSNDMC anchors. |
| **Phase B: Geospatial & Risk Engine** | Preprocessing & Dual Hazard Scoring ([`src/preprocessing.py`](src/preprocessing.py), [`src/flood_engine.py`](src/flood_engine.py), [`src/heat_engine.py`](src/heat_engine.py)) | Harmonized `EPSG:4326` / `EPSG:32643` (UTM Zone 43N) across 100 spatial units (`10.803 km²/cell`, **100.0% completeness**); built independent Flood and Heat H–E–V engines and rule-based attribution ([`src/recommendations.py`](src/recommendations.py)). |
| **Phase C: Interactive GIS & Dashboard** | Leaflet Multi-Layer GIS & 6-Page App ([`src/gis/`](src/gis/), [`app.py`](app.py)) | Built continuous `ImageOverlay` thermal/flood rasters, synchronized **Satellite Split View (`DualMap`)**, **live H–E–V weight sliders**, OSM lake/park overlays, BCAP validation pins, and standalone [`bengaluru_hazard_map.html`](bengaluru_hazard_map.html). |
| **Phase D: Validation & Production** | Benchmarking, Sensitivity & Testing ([`src/validation.py`](src/validation.py), [`tests/test_terralens.py`](tests/test_terralens.py)) | Validated against BCAP/KSNDMC hotspots, ran 4-scheme Spearman sensitivity analysis (`r >= 0.968`), achieved `1.596 s` pipeline runtime, passed `5/5` pytest checks, and authored [`DEMO.md`](DEMO.md). |

---

## 🏗️ System Architecture

```text
  CLIMATE & DRIVER DATA          GEOSPATIAL & TERRAIN           DEMOGRAPHIC & REFERENCE
  ERA5 (Open-Meteo) | NOAA       Copernicus DEM | OSM           WorldPop Proxy | BCAP/KSNDMC
            \                           |                           /
             +--------------------------+--------------------------+
                                        |
                                        v
                        DATA INGESTION & QUALITY CHECKS
                   CRS (EPSG:4326 / 32643) | Completeness (100%)
                                        |
                                        v
                        GEOSPATIAL GRID & RASTER JOINING
                      100 Bengaluru Units + 240x240 Rasters
                                        |
                          +-------------+-------------+
                          |                           |
                          v                           v
                    FLOOD ENGINE                 HEAT ENGINE
                   (H, E, V -> R)               (H, E, V -> R)
                          |                           |
                          +-------------+-------------+
                                        |
                                        v
                   EXPLAINABILITY & RULE-BASED ADAPTATION
               Top-4 Drivers | Provenance | BGI Recommendations
                                        |
                                        v
             STREAMLIT + FOLIUM/LEAFLET + PLOTLY DASHBOARD (6 PAGES)
          [Overview | Flood GIS | Heat GIS | Comparison | Validation]
                     + Separate ENSO / IOD / MJO Context Panel
```

---

## 📊 Dataset Provenance & Resolution Transparency

| Dataset | Source | Spatial Resolution | Temporal Coverage | Value Type |
| :--- | :--- | :--- | :--- | :--- |
| **Historical Climate** | ECMWF ERA5 / Open-Meteo Archive | ~9–25 km | 2015–2025 (daily) | Modelled (Reanalysis) |
| **Terrain Elevation** | Copernicus DEM / NASA SRTM | ~90 m sampled to grid | Static baseline | Observed (Satellite Radar) |
| **Urban Features & Green/Blue** | OpenStreetMap (Overpass API) | Vector (5,629 elements) | 2026 snapshot | Observed (Crowd-sourced) |
| **Population Exposure** | WorldPop / BBMP Density Calibration | ~100 m aggregated | 2020–2025 baseline | Modelled |
| **Climate Drivers (ENSO / IOD)** | NOAA PSL / CPC (Niño 3.4, DMI) | Ocean basin indices | 1950–present (monthly) | Observed (Ocean-Atmosphere) |
| **Local Validation Benchmarks** | BCAP (BBMP/WRI/C40) & KSNDMC | City / 18 anchor zones | 1975–2022 / 2013–2020 | Observed / Published |

---

## 📈 Observed Analytical & Validation Results

* **Pipeline Execution Time:** `1.596 s` (100 spatial units, 0 missing values, 100.0% completeness).
* **Flood Hotspot Distribution:** `8` Moderate-High cells (~`1,555,367` est. population), `60` Moderate, `32` Lower.
* **Heat Hotspot Distribution:** `3` High + `16` Moderate-High cells (`19` hotspots, ~`3,462,012` est. population), `65` Moderate, `16` Lower.
* **BCAP Reference Agreement:**
  * BCAP Flood Reference cells mean score: **`39.24`** vs. **`30.64`** non-reference (**`61.5%`** in top 35%).
  * BCAP Heat Reference cells mean score: **`45.42`** vs. **`39.05`** non-reference (**`57.1%`** in top 35%).
* **Weighting Sensitivity (Spearman $\rho$ vs. Baseline `0.50 / 0.30 / 0.20`):**
  * Equal (`0.34 / 0.33 / 0.33`): Flood $\rho = 0.9687$ (`95%` top-20 overlap) | Heat $\rho = 0.9813$ (`90%` overlap).
  * Hazard-Heavy (`0.60 / 0.25 / 0.15`): Flood $\rho = 0.9875$ (`75%` overlap) | Heat $\rho = 0.9894$ (`95%` overlap).
  * Exposure-Vuln (`0.40 / 0.35 / 0.25`): Flood $\rho = 0.9852$ (`95%` overlap) | Heat $\rho = 0.9911$ (`95%` overlap).

---

## 📚 Relevant Research Papers & Authoritative References

1. **IPCC (2014 / 2022):** *Climate Change 2014: Impacts, Adaptation, and Vulnerability (AR5 WGII)* & *AR6 WGII*, Cambridge Univ. Press — Foundational Hazard–Exposure–Vulnerability risk framework.
2. **BBMP, WRI India & C40 Cities (2024):** *Bengaluru Climate Action and Resilience Plan (BCAP)* — Documents 1,167 KSNDMC flood events (2013–2020), 372 flood-vulnerable locations, +0.23°C/decade warming since 1975, >1.5°C urban-rural nighttime LST delta, and Peenya/Hebbal/Nagarabhavi/Chickpet heat hotspots. [BCAP Summary](https://apps.bbmpgov.in/bcap/PDF/BCAP_Summary%20Doc_01042024.pdf)
3. **CSTEP (2024–2026):** *Developing an EbA Feasibility Tool (DEFT) for Bengaluru* — High-resolution blue-green infrastructure, social vulnerability, and nature-based adaptation planning. [Global EbA Fund](https://globalebafund.org/project/developing-an-eba-feasibility-tool-deft-for-climate-adaptation-in-indian-cities-a-study-of-bengaluru-karnataka/)
4. **IIT Mandi, IIT Guwahati & CSTEP (2024):** *District-Level Climate Risk Assessment for India: Mapping Flood and Drought Risks Using IPCC Framework* — 698 Indian districts evaluated under H–E–V. [CSTEP](https://cstep.in/publication/district-level-climate-risk-assessment-for-india-mapping-flood-and-drought-risks-using-ipcc-framework/)
5. **CEEW (2025):** *How Extreme Heat is Impacting India: Assessing District-level Heat Risk* — 734 districts across 35 indicators combining temperature, humidity, daytime/nighttime heat, and socioeconomic vulnerability. [CEEW](https://www.ceew.in/publications/mapping-climate-risks-and-impacts-of-extreme-heatwave-disaster-in-indian-districts)
6. **ScienceDirect (2026):** *Mapping multi-hazard flood and drought risk in a rapidly growing region: A ward-level assessment in the Bengaluru metropolitan region, India* — Ward-level spatial multi-hazard risk assessment. [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2212420926004814)
7. **GFDRR:** *ThinkHazard!* — Multi-hazard screening methodology & limitations of hazard-only classification. [GFDRR](https://gfdrr.github.io/thinkhazardmethods/)
8. **H. Hersbach et al. (2020):** *"The ERA5 global reanalysis,"* *Q. J. R. Meteorol. Soc.*, vol. 146, no. 730, pp. 1999–2049.
9. **S. A. Tehrany, B. Pradhan, and M. N. Jebur (2014):** *"Flood susceptibility mapping using a novel ensemble weights-of-evidence and support vector machine models in GIS,"* *J. Hydrol.*, vol. 512, pp. 332–343.
10. **C. E. Reid et al. (2009):** *"Mapping community determinants of heat vulnerability,"* *Environ. Health Perspect.*, vol. 117, no. 11, pp. 1730–1736.
11. **A. J. Tatem (2017):** *"WorldPop, open data for spatial demography,"* *Sci. Data*, vol. 4, Art. no. 170004.
12. **M. Haklay and P. Weber (2008):** *"OpenStreetMap: User-generated street maps,"* *IEEE Pervasive Comput.*, vol. 7, no. 4, pp. 12–18.

---

## ⚡ Quickstart & Live Demo

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Re-fetch live Bengaluru datasets
python -m src.data_ingestion

# 3. Run analytical pipeline & validation
python -m src.pipeline

# 4. Run automated test suite
python -m pytest -v

# 5. Launch the 6-page interactive Streamlit GIS dashboard
streamlit run app.py
```

* 📖 **Review 2 Live Demo Walkthrough:** See [DEMO.md](DEMO.md) for the step-by-step 5-Act GIS presentation script.
* 🗺️ **Standalone Map:** Open [bengaluru_hazard_map.html](bengaluru_hazard_map.html) directly in any browser.

---

## 👥 Project Team & Guide
* **Team Members:** Pranay P (`1TD24AI130`), Sudeep G (`1BY24AI168`), Mohamed Saqlain (`1BY25AI417`), Hemantha R C (`1BY25AI413`)
* **Guide:** Prof. Ashwini S S — Department of Artificial Intelligence and Machine Learning, BMSIT&M, Bengaluru
