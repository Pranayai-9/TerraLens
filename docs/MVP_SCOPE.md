# TerraLens v3 MVP scope

The Day 13 engineering release is a working Bengaluru atlas plus a pilot evidence and screening workflow. Scientific readiness is evaluated for each product and for its declared area, time window and target. [Architecture](ARCHITECTURE_V3.md) · [Development roadmap](DEVELOPMENT_ROADMAP.md)

## P0 engineering release

- Reproducible citywide baseline, explicit H–E–V weights and threshold semantics, unknown-safe scoring, synchronized scenario displays and a usable narrow-screen map.
- Versioned pilot geography workflow, native-support inventory, source rights, quality/lineage metadata, measured grid decision or documented evidence gap. Publish only defensible pilot layers.
- Separate physical hazard and societal impact interfaces, sparse-label-safe estimation, training-only preprocessing, grouped historical replay, baseline/RF evaluation interfaces and eligibility statuses. Actual predictions and fitted impact weights must clear their own data gates.
- A batch observation import contract and quality checks, five thin working dashboard views, typed versioned FastAPI reads, production smoke checks and reversible artifact release.

## P1 evidence-dependent work

- Accepted pilot catchment and validated finer analytical products where source access permits. Run real event/scene backtests and calibration as soon as sufficient independent observations exist. These remain required scientific milestones for claiming validated prediction.
- Additional authorized station exports, calibrated co-location pilot, measured exposure/vulnerability improvements and ward-level summaries. XGBoost completes the Phase 0 comparison when installed and evaluated on the same folds. Held-out permutation importance, repeated blocks and threshold sensitivity can deepen the experiment.
- Raster tiles or object storage when measured payload limits justify them. Integrate existing published monitoring before hardware procurement.

## P2 research and scaling extensions

- Temporally interacting flood/heat models, calibrated joint-event probability, hydraulic depth or surcharge simulation, health/WBGT impact prediction with appropriate outcomes, and a maintained multi-sensor network.
- AHP priors, PCA redundancy studies, GAMs, SHAP and comparative interaction analysis. Test each against an explicit research question.
- PostGIS, TiTiler, Earth Engine, MLflow, DVC and containerized analytical services when concurrent editing, raster load, dataset size or experiment volume warrants them. Preserve the frozen dataset, product and API interfaces across such changes.

**Day 13 sign-off.** Record engineering readiness and scientific readiness separately for each product. The engineering MVP passes with a functioning Bengaluru atlas, an honest pilot evidence inventory and tested end-to-end interfaces. An incomplete catchment stays provisional. An unsupported predictive product stays unavailable. Subsequent evidence can unlock a product without changing the city baseline or the public contract.

## Release eligibility by product

| Product | Engineering acceptance | Scientific publication gate |
| --- | --- | --- |
| Bengaluru screening | All 100 cells retain baseline scores and IDs. | Describe the supplied proxies, resolution and legacy H–E–V model. |
| Pilot layers and screening | Register geography, inputs, coverage and unknown cells. | Publish only licensed layers with verified spatial support. A catchment requires reviewed outlets and terrain. |
| Flood event probability | Serve typed eligibility and units. | Require dated surveyed events, observed absence, issue-time rainfall inputs and held-out calibration. |
| Surface and air temperature | Provide distinct IDs and °C units. | Require independent quality-screened thermal scenes or matched air temperature stations for the corresponding target. |
| Calibrated impact estimate | Expose H, E, V and provenance. | Require verified consequence observations, denominators and independent evaluation. |
| Observe and historical experiments | Accept batch imports and expose honest availability. | Publish authorized measurements with coverage and quality. Restrict performance claims to independent scored events. |

Observed gaps remain visible in the dashboard and the release record. Fixtures exercise engineering contracts in tests and preview environments. [Observation requirements](DATA_ARCHITECTURE.md) · [Status semantics](API_CONTRACTS.md)
