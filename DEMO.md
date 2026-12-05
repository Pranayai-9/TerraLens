# TerraLens — Bengaluru Climate Risk Atlas
## Official Live GIS & Climate Modelling Demonstration Script (Review 2)

> **Core Thesis:** *"TerraLens does not merely show where climate risk exists on a map—it explains why that location is at risk using transparent IPCC Hazard–Exposure–Vulnerability indicators, grounds its findings against Bengaluru's authoritative BCAP/KSNDMC benchmarks, and recommends targeted adaptation actions."*

---

### Pre-Demo Setup (30 Seconds Before Review)
1. Launch the live dashboard:
   ```powershell
   streamlit run app.py
   ```
2. Open **http://localhost:8501** in full-screen browser mode.
3. Keep [bengaluru_hazard_map.html](bengaluru_hazard_map.html) open in a second tab as a zero-latency standalone GIS backup.

---

### Act 1: The Big Picture — Bengaluru's Climate Reality (`1. Climate Overview`)
* **What to show:** Point to the 4 city-wide KPI cards and the 2015–2025 ERA5 anomaly charts.
* **Key Talking Points:**
  * *"We analysed **100 spatial units (~10.8 km² each)** covering Greater Bengaluru using **4,018 days of ERA5 climate data**, **400 Copernicus/SRTM elevation samples**, and **5,629 OpenStreetMap urban features**—with **100% data completeness**."*
  * *"Across the city, **8 spatial units (~1.55M residents)** fall into Elevated Flood Risk, **19 units (~3.46M residents)** into Elevated Heat Risk, and **8 critical corridors** face **overlapping dual-hazard risk**."*
  * *"Notice the BCAP/KSNDMC baseline strip: **1,167 historical flood events (2013–2020)**, **372 vulnerable spots**, and a **+0.23°C/decade warming trend since 1975**."*

---

### Act 2: Where & Why Flooding Strikes (`2. Flood Risk Explorer`)
* **Interactive GIS Actions:**
  1. Keep **Base Map** on `Esri World Imagery (Satellite)` and **Continuous Raster** checked.
  2. Toggle **OSM Lakes** ON to reveal Bengaluru's interconnected lake chains (Bellandur–Varthur, Hebbal–Nagavara).
  3. Toggle **BCAP Pins** ON and click a blue/purple pin (e.g., **Bellandur**, **Koramangala**, or **Hebbal**).
  4. Click any high-risk polygon on the map to trigger the right-hand **Location Intelligence Panel**.
* **Key Talking Points:**
  * *"Look at how the continuous blue-violet flood susceptibility raster aligns with low-lying lake valleys and dense impervious corridors."*
  * *"Clicking **Bellandur / Koramangala** immediately decomposes the score into **Hazard (H)**, **Exposure (E)**, and **Vulnerability (V)**, ranks the top 4 physical drivers (topographic depression, extreme P99 rainfall, imperviousness, population exposure), and prescribes **rajakaluve desilting and permeable bioswales**."*
  * *"Crucially, the **Data Provenance** drawer states the exact resolution (~9 km ERA5, ~90 m DEM) and clarifies that this is a **pluvial susceptibility screening**, not a hydrodynamic depth forecast."*

---

### Act 3: Satellite Thermal Proof — Urban Heat Island (`3. Heat Risk Explorer`)
* **Interactive GIS Actions:**
  1. Switch to **3. Heat Risk Explorer** and select Diagnostic Layer → **`LST Surface Heat`**.
  2. Check **`Satellite Split View`** to launch the synchronized **DualMap** (True-Color Satellite on the left vs. Continuous Thermal LST Raster on the right).
  3. Uncheck `Satellite Split View`, turn **OSM Parks** ON, and switch Diagnostic Layer to **`Vulnerability (V)`** to show how green pockets (Cubbon Park, Lalbagh) cool surrounding cells.
  4. Open **"⚖️ Custom H–E–V Index Weights (Live Modelling)"** and slide **Vulnerability (V)** from `0.20` up to `0.50` to demonstrate live multi-criteria re-weighting.
* **Key Talking Points:**
  * *"In Split View, you can directly verify that dense concrete/industrial belts (**Peenya, Chickpet, Whitefield, Mahadevapura**) glow deep crimson in the thermal raster, while vegetated zones stay cooler."*
  * *"We explicitly separate **Land Surface Temperature (LST)** from **2 m near-surface air temperature**—a critical scientific distinction."*

---

### Act 4: Signature Visualisation — Compound Multi-Hazard Bivariate Map
* **Interactive GIS Actions:**
  1. On **2. Flood Risk Explorer** (or **3. Heat Risk Explorer**), change **Hazard Mode** → **`Combined Multi-Hazard (Bivariate)`**.
  2. Point out the **Deep Purple (`Compound High Risk`)** cells where **both Flood ≥ 50 and Heat ≥ 50** overlap.
  3. Switch to **4. Climate Risk Comparison** to show the 4-quadrant **Flood vs. Heat Scatter Plot** (bubble size = population) and compare **Peenya** vs. **Bellandur** side-by-side.
* **Key Talking Points:**
  * *"This bivariate map is our signature planning output: it tells BBMP planners which wards need **integrated Blue-Green Infrastructure (BGI)**—lake rejuvenation + urban forestry—to solve both flooding and heat simultaneously."*

---

### Act 5: Scientific Rigour & Global Climate Context (`5. Adaptation & Validation` & `6. Climate Drivers Monitor`)
* **Interactive GIS Actions:**
  1. Open **5. Adaptation & Validation** to show:
     * **BCAP Validation:** Flood reference cells average **39.24** vs **30.64** non-reference (**61.5%** in top 35%); Heat reference cells average **45.42** vs **39.05** non-reference (**57.1%** in top 35%).
     * **Sensitivity Analysis:** Spearman rank correlation **≥ 0.968** across 4 weighting schemes, proving hotspots are robust and not artifacts of arbitrary weights.
  2. Open **6. Climate Drivers Monitor** to show live **NOAA Niño 3.4 (ENSO)** and **IOD (DMI)** indices.
* **Closing Statement:**
  * *"We deliberately keep ENSO, IOD, and MJO in a separate contextual monitor so global ocean signals inform seasonal monsoon preparedness without distorting neighbourhood-level screening scores. TerraLens is fast (~1.6 s pipeline), 100% reproducible, and ready for urban resilience planning."*
