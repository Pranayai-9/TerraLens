# TerraLens v3 technical decisions

These decisions formalize the Day 02 design against the implementation established by Day 01. [Day 02 freeze](../TERRALENS_ARCHITECTURE_V3.md) · [Day 01 audit](../DAY_01_AUDIT.md)

## Existing module dispositions

Decisions apply to responsibilities. A replacement inside a working module can be limited to its pilot path.

| Decision | Existing module or asset | Frozen disposition and evidence |
|---|---|---|
| RETAIN | `src/config.py` city bounds, grid, baseline weights and bands | Freeze city IDs, formulas and baseline version. Preserve 0.50/0.30/0.20 and both engines’ existing subweights for comparison. Put pilot configuration in a separate versioned record. |
| REFINE | `src/data_ingestion.py`, provenance in `src/config.py` | Preserve raw snapshots. Track fetch outcome, dates, units, rights and checksum. A failed OSM refresh must preserve the last good release. |
| RETAIN | `src/preprocessing.py:create_bengaluru_grid` and existing city snapshots | Preserve all 100 valid cells. Publish their overlap with the reference boundary as metadata. Clipping them would change the comparison population. |
| REBUILD | Pilot feature construction currently represented by city proxies in `src/preprocessing.py` | Introduce measured pilot terrain, land cover, thermal and exposure features. Core-distance population, count-derived NDVI and formula-derived LST remain identified as city proxies. |
| REFINE | `src/flood_engine.py`, `src/heat_engine.py` | Preserve valid-input city scoring. Propagate unknown scores/categories. Reserve hazard-only prediction for separate estimators. |
| REFINE | `src/ground_truth_ingestion.py` | Reuse schema and join tests. Add event identity, coverage, time, measurement support and deduplication. Preserve unknown counts in unsurveyed cells. |
| REFINE | `src/model_tuning.py` optimizer and RF | Preserve the reproducible anchor experiment. Mask sparse targets before fitting all estimators. Persist splits, scaler, predictors, fit status and training domain. |
| REBUILD | Independent evaluation path currently represented by zone folds and anchor agreement in `src/model_tuning.py` and `src/validation.py` | Keep the old diagnostics under a legacy experiment ID. Build event/time/block holdouts for pilot inference. |
| REFINE | `src/pipeline.py`, `data/processed/` | Add offline, versioned build and validation before promoting one manifest. Keep the existing artifact reader. |
| RETAIN | `src/climate_drivers.py` | Contextual ENSO/IOD and city trends with observation dates. The current streams end in different months. |
| REFINE | `src/recommendations.py` | Preserve authored interventions. Rank composite contributions by actual weighted terms and distinguish observed, inferred and missing evidence. |
| REFINE | `src/gis/geometry.py`, `src/gis/fetch_3d_layers.py` | Require known CRS and deterministic assignment. Retain central building overlays with height source. Default heights account for 3,187 of 3,500 buildings. |
| DEFER | `app.py`, `src/gis/{layers,map_builder,map_view,raster_overlay}.py`, `test_map.py`, exported HTML | Preserve Streamlit/Folium and export smoke tests. Develop new product views in React. |
| REFINE | `backend/main.py`, `api/index.py`, `vercel.json` | Preserve public routes, adapter and hosting. Add typed read-only product contracts and release-specific caches. |
| REFINE | `frontend/src/App.tsx`, `types.ts`, `riskUtils.ts`, Map3D, LocationPanel, AnalyticsDrawer | Share scenario state, typed errors and null handling. At 390 px the audit measured a 70 px map. Make mobile controls and detail collapsible. |
| RETAIN | React entry point, InterventionDetailModal, Vite proxy and MapLibre rendering | Reuse existing navigation, detail content and scene. Terrain tiles and risk prisms remain display layers. |
| REFINE | `tests/`, frontend tests, dependency/build manifests | Preserve the 15 Python and 3 frontend tests. Add compatibility, missing-target, spatial conservation, split integrity and cross-view tests. Record exact build environment. |

The audit regenerated both score fields for every cell and matched the public area and summary payloads. The current serving path reads offline artifacts. Its interactive reweighting happens in the browser. [Pipeline](../src/pipeline.py#L18) · [API loader](../backend/main.py#L55) · [Client calculation](../frontend/src/App.tsx#L112)

## Frozen decisions and engineering reasons

1. **Retain the city baseline and version the pilot separately.** The offline rebuild matched all 100 city scores and published route payloads. A city clipping or scoring change would break comparisons with that reference.
2. **Choose pilot support from evidence.** Test 100, 250 and 500 m grids plus subcatchments. Store native footprint and observation coverage independently of the output geometry.
3. **Keep physical hazard, H–E–V screening and societal impact distinct.** A model of waterlogging or temperature uses physically justified predictors. Impact calibration requires measured consequences. Keep the threshold of 50 as a provisional compound screening rule and retain the existing baseline weights and indicator weights.
4. **Keep anchor agreement as a legacy experiment.** The audit reproduced the reported AUC values with 13 flood and seven heat reference cells. Unflagged cells lack surveyed absence. Use event, time and buffered spatial holdouts for pilot claims.
5. **Publish observed support and unknowns explicitly.** Classifier fallback to High and sparse-target RF failure are demonstrated defects. Fix them in the planned implementation and check valid-score parity.
6. **Use the current stack and artifact-based serving.** Reuse React, MapLibre, FastAPI and Vercel. Version products independently of source inputs. Evaluate additional drivers, databases or serving infrastructure only when data format or measured workload requires them. [Architecture](ARCHITECTURE_V3.md) · [MVP scope](MVP_SCOPE.md)

## Open technical questions and decision gates

| Question | Evidence required | When to resolve |
| --- | --- | --- |
| Which outlets and upstream areas define the pilot? | Licensed DEM, independently mapped drains/crossings and reviewed outlet placement. | Days 04–05 |
| Which resolution is scientifically defensible? | Native footprints, label-location uncertainty, independent counts and measured cost/validation stability. | Day 05 provisional, freeze before final testing |
| Which observation and impact sources can be used and redistributed? | Actual deliveries, quality, licences, survey coverage and permitted public fields. | Day 04 inventory, review on intake |
| Which flood and temperature targets and horizons can be evaluated? | Dated event windows, gauge/scene coverage and issue-time predictor availability. | Days 07–08 |
| What acceptance thresholds and split buffers fit each eligible experiment? | Development support, spatial dependence and intended decision. | Day 07 before final outcomes |
| What query limits and hosting budgets should be set? | Measured artifact payloads, query cost and preview deployment behaviour. | Days 10–11, verify Day 13 |

The standalone `BASELINE_TESTS.md` referenced in the implementation brief was not located. Use the audit’s executed baseline until that report is available. [Testing baseline](../DAY_01_AUDIT.md#11-testing-baseline)
