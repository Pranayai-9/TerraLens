# TerraLens v3 API contracts

These are design contracts for planned additions. Existing clients continue to use the city routes.

## Legacy compatibility surface

The current city endpoints cover health, metadata, summary and BCAP context, area collection and detail, four overlays, annual trends and climate drivers. Keep their current payload shapes and area IDs. Unknown city area detail returns 404. [FastAPI routes](../backend/main.py#L118) · [Observed contracts](../DAY_01_AUDIT.md#10-frontendbackend-assessment)

## Proposed release-scoped surface

**Boundary.** Offline jobs ingest, process, fit, backtest and export products. FastAPI validates release manifests, filters bounded public artifacts and serves read-only results. React and MapLibre render those results. The city atlas remains available through existing `/api/*` contracts. Introduce additive `/api/v3` routes via the current ASGI adapter. Keep training, GDAL processing, large rasters and private observations out of the serverless function. Cache by immutable release ID and allow rollback by switching the promoted manifest.

| Proposed GET resource | Query and success payload | Consumer |
|---|---|---|
| `/api/v3/releases/current` | Release ID, schema/model/grid versions, available products, AOI status, build time, source manifest links and evidence limitations | All views pin the same release for a session |
| `/api/v3/units` | Required release and scope, optional bbox/layer. GeoJSON FeatureCollection with stable unit ID, coverage and area. Bound response size. | Atlas city/pilot switch, selection, layers |
| `/api/v3/products/{product_id}` | Release, unit or bbox, issue/valid time, optional immutable scenario ID. Typed values or features with units, method, support, status, intervals and H/E/V contributions when applicable. | Predict and map/detail |
| `/api/v3/observations` | Release, variable, bbox/unit and bounded time window. Paginated permitted measurements with observed time, source, resolution, QC and calibration status. | Observe and station/history views |
| `/api/v3/events/{event_id}` and `/api/v3/events` | Release and optionally date/hazard. Event index or detail with survey footprint, observed/predicted layer IDs, issue time and error layer link. | Historical Analysis |
| `/api/v3/evaluations/{run_id}` | Immutable run, target, evidence tier, status, folds, sample support, metrics/units, calibration, uncertainty and comparator results | Model Evaluation |

**Example product record.** A request for a known pilot flood probability product before supervised validation can return HTTP 200 with the following typed record. The identifiers below illustrate the contract.

```json
{"schema_version":3,"release_id":"example-release","unit_id":"example-unit","product_id":"flood_probability","status":"insufficient_evidence","value":null,"units":"probability","reason":"independent_event_labels_missing","model_version":null,"issue_time":null,"valid_interval":null,"uncertainty":null}
```

Ready records require method/version, issue or snapshot time, valid interval, source IDs, spatial support and observed/imputed coverage. Distinguish unavailable datasets from a successfully queried empty time window. Use 404 for unknown IDs, 422 for malformed filters, 503 for unreadable release, and typed error detail with a stable code. Paginate observations by stable cursor. Serve public GeoJSON in WGS84. Limit time/area before loading large payloads. Honouring licence restrictions precedes publication.

**View behaviour.** Atlas loads core geography first and optional overlays on demand. Predict shows distinct susceptibility, thermal, impact and probability products with units and eligibility. A client-only hypothetical scenario uses one normalized weight vector and one shared calculation for maps, details, legends, counts and anchors. Label baseline-only validation explicitly. Reject a zero-sum vector. Observe exposes station timing, provenance and quality or the actual data gap. Historical Analysis exposes event boundaries and survey gaps alongside errors. Model Evaluation separates legacy anchor agreement from independent experiments and reports unavailable metrics with reasons. Keep the selected unit and release stable across views, cancel stale requests, allow retry per panel, and use a collapsible mobile layer manager/detail sheet.

## Client contract checks

- Resolve the current release once, then request resources against the returned release ID. A failed request leaves the client able to retry against the same release.
- For a known product whose evidence gate has not passed, the payload uses an explicit unavailable status and a null value. A successfully queried time window with no measurements returns an empty collection and coverage metadata.
- Return versioned spatial units and stable IDs to support map selection and cross-view consistency. Verify UTC timestamps with offsets and longitude/latitude geometry order.
- Exercise ready and unavailable records, bounded/paginated reads, 404/422/503, old-client compatibility and restricted field exclusion. Freeze concrete filter caps after measuring artifact cost. [Roadmap](DEVELOPMENT_ROADMAP.md)
