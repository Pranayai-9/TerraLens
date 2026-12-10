# Bellandur–Mahadevapura acquisition plan

Run independent observation requests and pilot geography work in parallel. A usable catchment allows descriptive products. Independent observations determine whether predictive evaluation is possible. This discovery run checked product and agency metadata. No data files were acquired and no agency requests were submitted. [Source findings](EXTERNAL_DATA_SOURCES.md) · [Ranked acquisition matrix](../data/metadata/acquisition_matrix.csv)

## 1. Define the provisional request area and windows

- Start with the two-city-cell locality probe and upstream reconnaissance area. Mark that footprint provisional. Redraw extraction bounds once the DEM and verified drainage outlets identify contributing areas. [Locality probe](PILOT_DATA_READINESS.md#coverage-test)
- Use early September 2022 as a first archive-search window. Confirm individual event times with field or agency evidence before treating them as target labels. Request broader history and covered comparison periods, including inspected dry windows. Record timing uncertainty.
- Select warm-season Landsat overpasses and seek matching observations for surface temperature. For air-temperature and RH history, seek matching station records and preserve siting, calibration and time metadata.

## 2. Start access enquiries

1. **KSNDMC and IMD.** Ask for station IDs, coordinates, uncertainty, measurement height/datum, operational dates, cadence, timezone, QC, rainfall intervals or resets and a sample export. Request overlapping rainfall, temperature and RH windows. Ask operators for verified water-level records. Use the IMD availability/cost enquiry to establish alternate or independent station coverage. [KSNDMC network](https://ksndmc.org/en/Activities/Weather) · [IMD portal](https://dsp.imdpune.gov.in/index.php)
2. **Municipal authorities and KSRSAC.** Ask the asset and incident custodians for dated incident/inspection records with surveyed footprint, confirmed absence, geocoding uncertainty and stable IDs. Request drain/crossing/outfall geometries, municipal lake boundaries and GIS layer dates, source, positional accuracy and export rights. Prefer redacted records and approved public aggregates. [BCAP context](https://apps.bbmpgov.in/bcap/PDF/BCAP_FullReport_091224.pdf) · [BBMP stormwater listing](https://site.bbmp.gov.in/PDF/staffmapping/swd.htm) · [Municipal lakes](https://site.bbmp.gov.in/lakes.html) · [K-GIS programme](https://negd.gov.in/isl/Directory/statedata/42)
3. **NRSC.** Search event records by confirmed time, compare actual acquisition and survey footprints, and request a georeferenced product with masks and reuse terms if the portal provides only a report. Use PDF maps as contextual evidence if a usable extent cannot be obtained. [NRSC event portal](https://bhuvan-app1.nrsc.gov.in/disaster/usrtasks/flood/flood.php?uname=empty)

## 3. Stage open and account-based products

| Work item | What to retrieve | Intake decision |
| --- | --- | --- |
| Terrain and base assets | One GLO-30 tile set and one full OSM geometry subset covering the provisional upstream footprint | Keep masks, CRS/datum and attribution. Verify network crossings and outlets against agency evidence before delineation. |
| Thermal and vegetation | Landsat L2SP and Sentinel-2 L2A for selected dates | Preserve exact scene IDs, acquisition timestamps and QA. Require valid thermal coverage and match seasonal comparison and overpass times. |
| Inundation | NRSC event products when available, or selected Sentinel-1 scenes | Require an overlapping observation footprint. Retain sensor times, permanent water masks and classification lineage. Keep ambiguous radar areas unknown. |
| Exposure and water context | WorldCover 2021 v200, WorldPop 2020 India count grid, one JRC water baseline tile or authorized lake layer | Check vintage, legend, useful coverage and permission. Preserve population totals under AOI allocation and distinguish lake boundary from surface water occurrence. |
| Climate covariates | IMD years that overlap events and selected IMERG granules as needed | Verify units, timezone/interval, data gaps, latency and effective footprint. Add ERA5-Land only for a gap or prespecified comparison. |
| Fallbacks | NASADEM, MODIS, NRSC land cover or Open Buildings when the preferred product cannot answer the specific question | Record the gap or sensitivity test that justifies acquiring a second product. |

A recent OSM extract or building release can support present-day reconnaissance. Use only evidence appropriate to the event date when reconstructing historical conditions. Record documented availability time for every forecast-style feature. Separate retrospective forcing using realized storm rain from forecast evaluation. [Architecture protocol](ARCHITECTURE_V3.md)

## 4. Validate and record each delivery

1. Check filenames and product, scene or station identifiers against the matrix and local catalog before retrieving. Keep one archive copy per product version and acquisition. Record the query, provider URL, AOI version, product ID, retrieval time, temporal and native spatial support, rights, checksum and acquisition status. [Local catalogue](../data/metadata/dataset_catalog.csv)
2. Preserve raw files in a versioned path. Put cropped, reprojected and quality-masked versions in derived storage. Inspect nodata and raster alignment, preserve the native footprint, and use EPSG:32643 for metric analysis. For aggregation, propagate valid coverage and use count-conserving population allocation. [Data architecture](DATA_ARCHITECTURE.md)
3. Verify timestamp conventions, completeness, sensor siting/datum, station changes, clock alignment and duplicate event reports. Keep surveyed positives, surveyed negatives and unknowns distinct. Store permissions for public derivatives independently of access to raw records.
4. Reserve independent events, spatial blocks and/or scenes before outcome-informed grid choice. Group duplicates and derivatives of the same original scene or event. Verify event-time availability and keep final evidence out of model or threshold selection. Apply field or independent scene checks before interpreting a satellite flood proxy as evaluation evidence. [MVP release gates](MVP_SCOPE.md)

## Readiness gates

- **Catchment work** starts with terrain and a verified upstream outlet and network review. Open rasters alone do not resolve urban pipes, crossings and diversions.
- **Independent flood evaluation** requires dated outcomes and measured survey support, including verified absence for probability models. If access fails, publish the lack of eligibility and retain contextual markers.
- **Independent heat evaluation** requires clear-sky held-out thermal scenes for LST or independent calibrated station records for air temperature and humidity. Restrict claims to their measurement support.
- **Public release** uses only authorized artefacts with documented lineage, QA and coverage. Keep acquisition and forecast readiness distinct. [Missing-data matrix](DATA_GAPS.md)
