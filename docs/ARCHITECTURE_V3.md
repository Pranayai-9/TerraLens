# TerraLens v3 architecture

The v3 target retains Bengaluru’s 100-cell screening atlas and adds an evidence-gated pilot for Bellandur–Mahadevapura. The existing city service is the compatibility baseline. The pilot design in these documents describes planned work. [Day 01 audit](../DAY_01_AUDIT.md) · [Day 02 freeze](../TERRALENS_ARCHITECTURE_V3.md) · [Repository Phase 0 v2 specification](TECHNICAL_SPECIFICATION.md)

The supplied Phase 0 v3.0.0 brief sets the research objectives. The audit establishes current implementation and evidence. The repository Phase 0 v2 specification remains a historical reference for city formulas and indicators.

## Existing architecture

Cached climate, terrain and OSM inputs enter the Python preprocessing pipeline. The flood and heat engines compute city H, E, V and composite scores. The pipeline writes CSV, GeoJSON and validation artifacts. The separate tuning program runs constrained fitting and Random Forest comparisons. FastAPI reads processed outputs and adds selected derived fields. The Vercel ASGI adapter routes API requests and React/TypeScript renders the results with MapLibre. The Streamlit/Folium route is a legacy presentation path. [Pipeline](../src/pipeline.py) · [Backend](../backend/main.py) · [Adapter](../api/index.py) · [Frontend](../frontend/src/App.tsx) · [Module decisions](TECHNICAL_DECISIONS.md)

## Revised system architecture

```mermaid
flowchart LR
    Raw[Versioned source deliveries] --> QA[Offline spatial and observation QA]
    QA --> Features[Issue-time feature tables]
    QA --> Labels[Dated outcomes and survey coverage]
    Features --> Runs[Hazard, impact and historical evaluation runs]
    Labels --> Runs
    Features --> Release[Validated public release artifacts]
    Runs --> Release
    Legacy[Legacy city artifacts] --> API[FastAPI on Vercel]
    Release --> API
    API --> UI[React and MapLibre]
```

**Spatial units.** Keep the legacy EPSG:4326 city lattice and its 10.803 km² mean cell area. Only 64.44% of its rectangular area intersected the stored city outline. Bellandur maps to BLR-03-07 and Mahadevapura shares BLR-05-08 with KR Puram. Add stable, versioned IDs for the pilot AOI, drainage basins, optional administrative wards, projected analytical cells and surveyed assets. A cell may intersect several wards or city cells. Store intersection area and fraction in a crosswalk keyed by both geometry versions. Area-weight intensive quantities over valid coverage. Allocate population counts conservatively using source support. Deduplicate asset IDs at boundaries. [Day 01 spatial measurements](../DAY_01_AUDIT.md#9-geospatial-assessment)

**Pilot boundary decision.** Identify documented outlets and drainage links around Bellandur–Mahadevapura, obtain a licensed DEM extending upstream, inspect datum/voids, condition terrain with justified culverts or channels, derive flow direction and accumulation, and delineate upstream areas. Compare outlets and watershed divides with independently mapped channels, lakes and storm drains. Record edited depressions and urban diversions. Multiple verified outlets can yield multiple subcatchments. Keep a provisional locality envelope for discovery until the hydrological boundary is reviewed. A name, ward or bounding rectangle alone cannot authorize flood routing.

**Resolution decision.** Use a common EPSG:32643 origin and evaluate aligned **100, 250 and 500 m** candidates plus subcatchment aggregation. Generate each directly from native inputs so cell edges at different scales need not nest. Compute terrain derivatives on the supported DEM lattice before aggregation. For each candidate record native footprint and independent source count per predictor, fraction observed, event-location uncertainty relative to cell width, independent labelled events/blocks, runtime, memory, export size and validation stability. A 100 m square contains at most 100 complete 10 m pixels and can still share the same rainfall observation with the entire basin. Raster pixels from one overpass and multiple cells copied from one gauge do not increase the independent event count.

Select the coarsest candidate that preserves the decision-relevant drainage or thermal contrasts in development data. Adopt a finer candidate only if independent observations resolve it, mapped differences persist across input perturbations and held-out development blocks, and the measured build/API budgets permit it. Lock the choice before final testing. With insufficient labels, publish native-resolution descriptive layers and subcatchment summaries with explicit support. Mark prediction resolution undecided. Register grid origin, cell width, mask, CRS, version and crosswalk. Preserve sliver area and flag low coverage.

**Required layers.** Pilot AOI, upstream catchments/outlets, administrative references, terrain and derivatives, channels/drains and crossings, lakes/water bodies, buildings, roads, critical facilities, population, land cover/imperviousness, vegetation, rainfall and thermal observations, historical survey footprints and station locations. Track missing layers individually. Terrain viewing tiles and central building footprints cannot establish pilot coverage.

## Flood, heat and H–E–V

| Pipeline | Inputs and target | Output and release rule |
|---|---|---|
| A. Pluvial flood hazard | Static terrain/drainage/imperviousness plus antecedent rainfall available by issue time. Proposed initial target is surveyed waterlogging during the following local day. Align event windows to the reporting precision. | Static susceptibility where input evidence supports it. Event probability requires independent surveyed positives/negatives and held-out calibration. Future observed rainfall is unavailable at issue time. Hindcasts using realized storm rainfall must carry a separate retrospective designation. |
| B. Heat hazard | Seasonal surface cover, prior thermal observations, meteorology and approved station inputs. First target is clear-sky LST at a declared overpass. A separate next-day maximum air-temperature target needs matched stations. | LST or air temperature in °C under distinct product IDs. Mask cloud gaps and future overpass features. Human heat-stress classes require independent physiological/environmental criteria and suitable air temperature, RH or measured WBGT. |
| C. H–E–V impact screening | H from a declared hazard product or baseline, E from people/assets in its footprint, V from susceptibility to harm. | Publish H, E, V, coverage and weighted terms. Baseline score is 0.50H + 0.30E + 0.20V on 0–100 components. Population or deprivation cannot increase physical flood occurrence or surface temperature by construction. Physical urban-form effects may enter hazard with a documented mechanism. |
| D. Statistical weight calibration | Separate flood/heat consequence targets such as verified affected households or aggregated heat-health outcomes, with reporting coverage and population denominator. | Fit constrained weights on training folds with regularization towards legacy values. Estimate link/intercept for probabilities or count/rate model with appropriate exposure offset. Report bounds, redundancy, coefficient uncertainty and optimizer failures. Retain legacy weights when impact evidence is absent. |
| E. ML benchmarking | Identical eligible rows, target, time horizon, folds and training-only transforms for competing estimators. | Compare simple persistence/climatology or prevalence, interpretable linear/logistic model, RF, and XGBoost for the full Phase 0 benchmark. Include legacy H–E–V as a ranking comparator where meaningful. Record a pending XGBoost comparison if time/dependency gates prevent it. The release then makes no full-benchmark superiority claim. |
| F. Historical validation | Immutable event and imagery/station groups, survey masks, feature availability, unit version and withheld outcomes. | Reconstruct each issue-time dataset, generate out-of-fold predictions, join held-out outcomes, and map residuals/misses on surveyed support. Keep unavailable values masked throughout scoring and fitting. |
| G. Compound screening | Compatible flood and heat screening surfaces for one release, unit and declared reference periods. | Retain bivariate classes using provisional threshold 50. Show sensitivity at 40/50/60 and affected area/population changes. Unknown if either required input is missing. The mean is descriptive. Temporal joint-event modelling requires aligned dates and separate joint labels. |

**Evidence baseline.** The legacy flood AUCs were 0.6844 / 0.6888 / 0.6879 for baseline, tuned and RF. Heat baseline and RF were 0.6175 and 0.7097. The reported flood weights 0.5014/0.3410/0.1576 summarize fold fits to anchor flags. The 13 flood-positive and seven heat-positive cells among 100 provide no verified negative survey coverage. Preserve results in an explicitly labelled legacy experiment. Existing RF training fails with NaN continuous labels and the classifier maps NaN to High. These are release-blocking for pilot paths. [Day 01 statistical findings](../DAY_01_AUDIT.md#8-statistical-and-ml-assessment)

**Experiment protocol.** Freeze outcome, units, population, horizon, eligible observation footprint, baseline, decision threshold and primary metric before inspecting final outcomes. Group duplicate reports, pixels from one scene, events and shared observation sources. Train on earlier events, validate on later events, and reserve whole final events. Also test held-out spatial blocks with a buffer chosen from source footprint and training-data spatial dependence. Report temporal-only, spatial-only and joint transfer results where feasible. Prevent the same event or overlapping outcome windows from crossing event partitions. Fit scalers, imputers, weights, hyperparameters and probability calibration only inside training/development folds. Archive fold IDs, seeds, availability cutoff and version hashes. Exclude future OSM vintages or mark historical reconstruction unsupported.

**Metrics and promotion.** Report independent counts, prevalence, coverage, event/block counts, baseline and paired deltas. Flood labels support precision/recall/F1 and PR-AUC, with ROC-AUC supplementary. For probability use reliability curves and Brier against a prevalence baseline. For surveyed extents use IoU/spatial F1. Depth requires measured depth for MAE/RMSE. For temperature report bias, MAE/RMSE in °C and R² where defined. For H–E–V ranking use Spearman and top-k recall against a matched consequence target. Quantify uncertainty by resampling whole independent events/blocks. If a fold lacks class support, report the undefined metric and counts. If too few independent units support intervals, label results exploratory. Promote only for the tested scope when the preregistered primary criterion beats the simple baseline on independent evaluation, uncertainty supports improvement, and calibration/coverage checks pass. Keep an inconclusive candidate offline. Never convert a 0–100 screening score into a probability by division alone.

## Frontend and backend

Retain the current React, TypeScript, MapLibre, FastAPI and ASGI entry points. Add a read-only route group for release-scoped pilot products. Keep heavy geospatial processing, training and historical replay offline. The browser pins one release and selected unit while navigating Atlas, Predict, Observe, Historical Analysis and Model Evaluation. Load core map data first, fetch optional overlays on demand and allow per-panel retries. Use one scenario calculation for map and detail, reject a zero-sum weight vector and label baseline-only evaluation. The Day 01 browser test measured about 70 px of visible map width at 390 px. The roadmap tests collapsible panels against that regression. [API contracts](API_CONTRACTS.md) · [Frontend audit](../DAY_01_AUDIT.md#10-frontendbackend-assessment)

## Deployment architecture

Keep Vercel frontend hosting and the current API rewrite. The target release build uses the existing frontend lockfile and recorded runtime versions. Validate public artifacts before promotion and reference them by immutable release ID. Publish a previous-release pointer for rollback. Report read failures, build age and observation freshness separately. Package small public deliverables with the existing deployment and evaluate object storage for larger rasters against measured limits. [Vercel config](../vercel.json) · [Data publication](DATA_ARCHITECTURE.md)

## Testing strategy

The audit records 15 Python tests, 3 frontend tests, a successful production build and regeneration of both scores for all 100 city cells. It also records local startup, live HTTP checks and the desktop/mobile browser observations. The referenced `BASELINE_TESTS.md` could not be located and these counts are the Day 01 results. [Executed baseline and commands](../DAY_01_AUDIT.md#11-testing-baseline)

- Preserve all city cell IDs, valid score fields and legacy API contracts. Use the audit’s scratch regeneration workflow to compare both scores without overwriting shipped artifacts.
- Test CRS and join behaviour, crosswalk area and population conservation, null propagation, malformed observations and sparse continuous targets.
- Test historical feature cutoffs, group isolation, training-only preprocessing, same-row benchmark comparisons and defined behaviour for single-class folds.
- Exercise v3 response contracts, release pinning, geographic and temporal bounds, public-field filtering and fixture exclusion.
- Run desktop and 390 px browser smoke tests for map controls, search, scenario consistency and partial failures. Before promotion, verify URL rewrites, published checksums and rollback. [Acceptance by day](DEVELOPMENT_ROADMAP.md)

## Related documents

- [MVP scope and release gates](MVP_SCOPE.md)
- [Technical decisions and open questions](TECHNICAL_DECISIONS.md)
- [Data architecture](DATA_ARCHITECTURE.md)
- [API contracts](API_CONTRACTS.md)
- [Development roadmap](DEVELOPMENT_ROADMAP.md)
