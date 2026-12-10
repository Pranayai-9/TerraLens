# TerraLens — Formal Technical & Scientific Specification
**Project:** TerraLens: Bengaluru 3D Climate Risk Digital Atlas  
**Scope:** Phase 0 — Research, Problem Definition & System Specification  
**Study Area:** Bengaluru, Karnataka, India (`EPSG:4326` / `EPSG:32643`)  
**Version:** 2.0.0  

---

## 1. Problem Definition: What TerraLens Predicts

TerraLens is an **explainable, geospatial climate-risk screening and decision-support system** for urban neighbourhoods. Rather than acting as a real-time weather forecast, early-warning disaster alert, or 2D hydrodynamic flood-depth simulator, TerraLens predicts:

1. **Urban Pluvial Flood Susceptibility Index (`flood_R` $\in [0, 100]$):** Relative spatial propensity of each urban grid cell to experience rainfall-driven surface waterlogging and drainage surcharge, decomposed into Hazard (`flood_H`), Exposure (`flood_E`), and Vulnerability (`flood_V`).
2. **Urban Heat Stress & Land Surface Temperature (LST) Risk Index (`heat_R` $\in [0, 100]$):** Relative spatial propensity of each grid cell to experience elevated daytime surface heat and human thermal exposure, decomposed into `heat_H`, `heat_E`, and `heat_V`.
3. **Compound Multi-Hazard Classification:** A bivariate spatial classification identifying cells where both `flood_R >= 50.0` and `heat_R >= 50.0` coincide (**Compound High Risk**), alongside **Flood-Dominant**, **Heat-Dominant**, and **Lower Combined Risk** zones.

> **Scientific Boundary Conditions:**  
> - TerraLens explicitly distinguishes **Land Surface Temperature (LST proxy)** from **2 m near-surface air temperature (`temp_max_c`)**.  
> - Macro-scale ocean–atmosphere climate drivers (**ENSO** Niño 3.4 and **IOD** DMI) are tracked in a **strictly contextual seasonal monitor** (`src/climate_drivers.py`) and are **never** fed directly into local neighbourhood risk scores.

---

## 2. Pilot Geographical Boundary & Spatial Grid

Defined in `src/config.py`:

| Parameter | Specification |
| :--- | :--- |
| **Pilot City** | Bengaluru, Karnataka (BBMP / Urban Pilot Envelope) |
| **Geographic CRS** | `EPSG:4326` (WGS84) |
| **Metric CRS** | `EPSG:32643` (UTM Zone 43N) |
| **Bounding Box (WGS84)** | Latitude `12.8300° N` to `13.1400° N` \| Longitude `77.4600° E` to `77.7500° E` |
| **City Center Reference** | `12.9716° N`, `77.5946° E` |
| **Grid Resolution** | `10 × 10` regular spatial grid (`GRID_ROWS = 10`, `GRID_COLS = 10`, **100 spatial units**) |
| **Mean Cell Area** | `10.803 km²` per cell (~`3.2 km × 3.4 km`) |
| **Data Completeness** | `100.0%` (`0` missing values across all 100 cells) |

---

## 3. Hazard Definitions

### 3.1 Urban Pluvial Flood Susceptibility
Defined in `src/flood_engine.py`, urban flood susceptibility captures the interaction between extreme convective rainfall forcing, low-lying topographic convergence, and impaired urban drainage/infiltration:
- **Climatic Forcing:** 99th-percentile daily precipitation (`extreme_rain_p99_mm`) and annual heavy-rain frequency (`heavy_rain_days_per_yr`, days $\ge 30\text{ mm}$).
- **Terrain Convergence:** Low absolute elevation (`elevation_mean_m`, inverted) and local topographic depression (`local_depression_m`) relative to surrounding terrain.

### 3.2 Urban Heat Stress (LST Proxy)
Defined in `src/heat_engine.py`, urban heat risk captures thermal amplification driven by surface sealing and low canopy cover alongside synoptic summer air temperatures:
- **Thermal Forcing:** Summer Land Surface Temperature proxy (`lst_summer_mean_c`), annual hot-day frequency (`hot_days_ge35_per_yr`, days $T_{\max} \ge 35^\circ\text{C}$), and mean daily maximum air temperature (`mean_tmax_c`).

### 3.3 Compound Multi-Hazard Overlap
Defined in `src/gis/geometry.py` and `backend/main.py`:
- **Compound High Risk:** `flood_R >= 50.0` **AND** `heat_R >= 50.0` (`8` cells in baseline run)
- **Flood-Dominant:** `flood_R >= 50.0` and `heat_R < 50.0`
- **Heat-Dominant:** `heat_R >= 50.0` and `flood_R < 50.0`
- **Lower Combined Risk:** `flood_R < 50.0` and `heat_R < 50.0`
- **Combined Mean Score:** `combined_score = (flood_R + heat_R) / 2.0`

---

## 4. IPCC H–E–V Indicator Framework

Every raw indicator $x$ is normalized across the 100 grid cells to $[0, 100]$ via min-max scaling (`minmax_0_100` in `src/flood_engine.py`), with `invert=True` (`100 - scaled`) where lower raw values represent higher risk.

### 4.1 Composite Risk Equation & Tiers
$$R = w_H \cdot H + w_E \cdot E + w_V \cdot V$$
Baseline IPCC screening weights (`BASELINE_WEIGHTS` in `src/config.py`): **`w_H = 0.50`**, **`w_E = 0.30`**, **`w_V = 0.20`**.

| Score Range (`R`) | Risk Category | Hex Color |
| :--- | :--- | :--- |
| `0 <= R < 25` | **Lower** | `#2ecc71` |
| `25 <= R < 50` | **Moderate** | `#f1c40f` |
| `50 <= R < 70` | **Moderate-High** | `#e67e22` |
| `70 <= R < 101` | **High** | `#e74c3c` |

### 4.2 Flood H–E–V Sub-Indicators (`src/flood_engine.py`)
| Component | Indicator Key | Raw Variable | Normalization | Sub-Weight |
| :--- | :--- | :--- | :--- | :--- |
| **Hazard (`flood_H`)** | `f_ind_extreme_rain` | `extreme_rain_p99_mm` | Min-Max | `0.30` |
| | `f_ind_heavy_rain_days` | `heavy_rain_days_per_yr` | Min-Max | `0.20` |
| | `f_ind_low_elevation` | `elevation_mean_m` | Min-Max (Inverted) | `0.30` |
| | `f_ind_topo_depression` | `local_depression_m` | Min-Max | `0.20` |
| **Exposure (`flood_E`)** | `f_ind_pop_density` | `pop_density_per_sqkm` | Min-Max | `0.65` |
| | `f_ind_critical_infra` | `critical_infra_count` | Min-Max | `0.35` |
| **Vulnerability (`flood_V`)** | `f_ind_impervious` | `impervious_pct` | Min-Max | `0.55` |
| | `f_ind_low_ndvi` | `ndvi_proxy` | Min-Max (Inverted) | `0.25` |
| | `f_ind_drain_density` | `osm_water_drain_count` | Min-Max | `0.20` |

### 4.3 Heat H–E–V Sub-Indicators (`src/heat_engine.py`)
| Component | Indicator Key | Raw Variable | Normalization | Sub-Weight |
| :--- | :--- | :--- | :--- | :--- |
| **Hazard (`heat_H`)** | `h_ind_lst_summer` | `lst_summer_mean_c` | Min-Max | `0.50` |
| | `h_ind_hot_days` | `hot_days_ge35_per_yr` | Min-Max | `0.25` |
| | `h_ind_mean_tmax` | `mean_tmax_c` | Min-Max | `0.25` |
| **Exposure (`heat_E`)** | `h_ind_pop_density` | `pop_density_per_sqkm` | Min-Max | `0.70` |
| | `h_ind_critical_infra` | `critical_infra_count` | Min-Max | `0.30` |
| **Vulnerability (`heat_V`)** | `h_ind_low_ndvi` | `ndvi_proxy` | Min-Max (Inverted) | `0.45` |
| | `h_ind_impervious` | `impervious_pct` | Min-Max | `0.35` |
| | `h_ind_built_hub` | `osm_industrial_commercial_count + 0.5 * osm_residential_count` | Min-Max | `0.20` |

---

## 5. Historical Outcome Labels & Ground-Truth Calibration

TerraLens supports a **two-tier ground-truth architecture** (`src/ground_truth_ingestion.py`):

1. **Tier 1 — Published BCAP / KSNDMC Reference Anchors (`data/raw/bcap_reference.json`):**
   - Derived from the Bengaluru Climate Action & Resilience Plan (BBMP/WRI/C40) and KSNDMC assessments (`1,167` historical flood events 2013–2020; `372` flood-vulnerable locations).
   - Maps `18` Bengaluru neighbourhood anchors (`BENGALURU_ANCHORS`) onto the 100-cell grid, yielding **`13` flood reference cells (`bcap_flood_ref`)** and **`7` high-LST heat reference cells (`bcap_heat_ref`)**.
2. **Tier 2 — Schema-Validated Drop-In Ground Truth (`data/raw/ground_truth/`):**
   - Automatically overrides binary anchors in `select_calibration_target()` when empirical CSVs are supplied:
     - `ksndmc_flood_incidents.csv` (`lat`, `lon`, `incident_count` → spatially summed to `gt_flood_incidents`)
     - `bbmp_waterlogging_complaints.csv` (`lat`, `lon`, `complaint_count` → spatially summed to `gt_bbmp_complaints`)
     - `satellite_lst_bengaluru.csv` (`lat`, `lon`, `lst_c` → spatially averaged to `gt_satellite_lst_c`)
     - `heat_stress_health_records.csv` (`lat`, `lon`, `heat_cases` → spatially summed to `gt_heat_health_cases`)

---

## 6. Data Sources & Availability

Tracked in `DATASET_PROVENANCE` (`src/config.py`) and `data/processed/validation_summary.json`:

| Dataset | Source | Spatial Resolution | Temporal Coverage | Ingested Volume | Value Type |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Historical Climate** | ECMWF ERA5 / Open-Meteo Archive API | ~9–25 km | 2015-01-01 to 2025-12-31 | `4,018` daily records + `16` spatial points | Modelled (Reanalysis) |
| **Terrain Elevation** | Copernicus DEM / NASA SRTM | ~90 m sampled to 3.2 km grid | Static baseline | `400` elevation samples | Observed (Satellite Radar) |
| **Urban Features & Blue/Green** | OpenStreetMap (Overpass API) | Vector (buildings, roads, parks, waterways) | 2026 snapshot | `5,629` OSM elements | Observed (Crowd-sourced) |
| **Population Exposure** | WorldPop / BBMP Ward Density Calibration | ~100 m aggregated to grid | 2020–2025 baseline | `9,548,762` est. total pop | Modelled |
| **Climate Drivers (ENSO / IOD)** | NOAA PSL / CPC (Niño 3.4, DMI) | Ocean basin indices | 1950–present (monthly) | `923` Niño 3.4 + `917` DMI months | Observed (Ocean-Atmosphere) |
| **Validation Benchmarks** | BCAP (BBMP/WRI/C40) & KSNDMC | City / 18 anchor zones | 1975–2022 / 2013–2020 | `18` anchors (`13` flood, `7` heat cells) | Observed / Published |

---

## 7. Model Architecture

TerraLens combines an **interpretable linear MCDA core** with **constrained weight calibration**, **non-linear ML benchmarking**, and **rule-based adaptation playbooks**:

1. **Preprocessing & Spatial Join (`src/preprocessing.py`):** Harmonizes `EPSG:4326` and `EPSG:32643` metrics across 100 cells and verifies 100% completeness.
2. **Scoring & Attribution (`src/flood_engine.py`, `src/heat_engine.py`, `src/recommendations.py`):**
   - Computes $H$, $E$, $V$, and $R$ per cell.
   - Ranks top-4 contributing indicators and maps threshold triggers to 9 research-backed `INTERVENTION_PLAYBOOKS` (with step-by-step engineering procedures, SVG technical diagrams, and policy/academic citations).
3. **Constrained Weight Optimization (`src/model_tuning.py`):**
   - Optimizes $(w_H, w_E, w_V)$ via `scipy.optimize.minimize` (`SLSQP`) subject to $w_i \in [0.05, 0.85]$ and $\sum w_i = 1.0$, with L2 regularization toward `BASELINE_WEIGHTS`.
   - Benchmarks against a non-linear `RandomForestClassifier` / `RandomForestRegressor` (`scikit-learn`) to surface indicator importances and interaction effects.
4. **Production Serving & 3D Atlas UI (`backend/main.py`, `api/index.py`, `frontend/`):**
   - Lightweight JSON-backed FastAPI backend served via Vercel serverless ASGI path restoration.
   - React + TypeScript + MapLibre GL 3D Digital Atlas with `@vercel/analytics` telemetry.

---

## 8. Evaluation Methodology & Observed Benchmarks

### 8.1 BCAP Reference Agreement (`src/validation.py`)
- **Flood:** BCAP reference cells mean `flood_R` = **`39.24`** vs. **`30.64`** non-reference (**`61.5%`** in top 35%).
- **Heat:** BCAP reference cells mean `heat_R` = **`45.42`** vs. **`39.05`** non-reference (**`57.1%`** in top 35%).

### 8.2 Weighting Sensitivity Analysis (`src/validation.py`)
Evaluated across 4 schemes against Baseline (`0.50 / 0.30 / 0.20`):
- **Equal (`0.34 / 0.33 / 0.33`):** Flood Spearman $\rho = 0.9687$ (`95%` top-20 overlap) | Heat $\rho = 0.9813$ (`90%` overlap).
- **Hazard-Heavy (`0.60 / 0.25 / 0.15`):** Flood $\rho = 0.9875$ (`75%` overlap) | Heat $\rho = 0.9894$ (`95%` overlap).
- **Exposure-Vuln (`0.40 / 0.35 / 0.25`):** Flood $\rho = 0.9852$ (`95%` overlap) | Heat $\rho = 0.9911$ (`95%` overlap).

### 8.3 4-Fold Spatial Cross-Validation (`GroupKFold` by Bengaluru `zone`, `src/model_tuning.py`)
Prevents spatial autocorrelation leakage between adjacent cells (`data/processed/tuned_weights.json`):
- **Flood (`bcap_flood_ref`):** Baseline `ROC-AUC = 0.6844` vs. Tuned H–E–V `ROC-AUC = 0.6888` (`H=0.5014, E=0.3410, V=0.1576`) vs. RandomForest `0.6879`.
- **Heat (`bcap_heat_ref`):** Baseline `ROC-AUC = 0.6175` (`top20_recall = 0.2857`) vs. RandomForest `ROC-AUC = 0.7097` (`top20_recall = 0.5714`), highlighting `h_ind_built_hub` (`0.2328`) and `h_ind_critical_infra` (`0.1375`) as top empirical predictors.

### 8.4 Automated Testing Suite (`tests/` & `frontend/`)
- **`pytest` (15/15 passing):** Unit & endpoint tests ([test_terralens.py](file:///c:/Users/ASUS/TerraLens/tests/test_terralens.py)), GeoJSON/CSV schema & spatial-join contracts ([test_data_contracts.py](file:///c:/Users/ASUS/TerraLens/tests/test_data_contracts.py)), and random-weight `[0, 100]` / monotonicity / SLSQP / spatial-CV invariants ([test_model_tuning.py](file:///c:/Users/ASUS/TerraLens/tests/test_model_tuning.py)).
- **Frontend Unit Tests (`node --test`, 3/3 passing):** Risk tier & compound classification consistency ([riskUtils.test.ts](file:///c:/Users/ASUS/TerraLens/frontend/src/riskUtils.test.ts)).
