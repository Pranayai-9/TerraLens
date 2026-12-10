# Bellandur–Mahadevapura pilot data readiness

**Current status: city screening and local discovery only.** The available files locate both neighbourhood references and support the existing city atlas. The repository does not contain an approved pilot boundary, demonstrated upstream terrain and drainage coverage, or independent dated pilot-event outcomes.

## Coverage test

Use the configured Bellandur point (77.6762 E, 12.9279 N) and Mahadevapura point (77.6974 E, 12.9917 N), then use the union of their containing city grid cells, `BLR-03-07` and `BLR-05-08`, to count nearby records. The cells are coarse, disjoint city units for a reproducible check. The second also contains the KR Puram anchor. Point and footprint counts use covered-by or intersecting geometry in geographic coordinates. Nearest distances use EPSG:32643. This test gives no area-based coverage percentage for the proposed micro-catchment. [Anchor config](../src/config.py#L47) · [City grid](../data/processed/bengaluru_base_grid.geojson)

| Existing layer | Coverage result | Pilot use |
| --- | --- | --- |
| City grids and scores | One cell covers each point. Both cells have screening attributes. | Legacy context at roughly 3.15 × 3.43 km per cell. |
| OSM city boundary | The stored polygon covers both points and intersects the test cells. | Administrative comparison and map context. |
| City-centre climate and ocean indices | One city-centre climate request and no local ocean-index footprint. | Broad historical context. |
| Spatial climate summaries | Zero sample locations inside the two cells. Nearest samples are 3.47 km from Bellandur and 5.52 km from Mahadevapura. | Broad interpolation inputs only. Distance measures sample locations, not source pixel footprints. |
| Sampled elevation | Eight points inside the two cells. Nearest samples are 274 m and 757 m from the anchors respectively. | Reconnaissance. A DEM, outlets and connectivity are required for delineation. |
| OSM feature cache | 129 points or centres, including 28 hospitals, 8 schools, 33 industrial tags, 33 water tags and 27 parks. | Feature discovery. No verified outlines or connected roads and drains in the cache. |
| Central building polygons | Zero intersecting footprints. Maximum longitude is approximately 77.612256 E. | Central Bengaluru visualization only. |
| BCAP/KSNDMC reference | Bellandur, Mahadevapura and KR Puram anchors fall in the two cells. The heat flag is set for Mahadevapura and KR Puram. | Contextual reference markers. Anchor flags provide neither event timing nor survey coverage. |
| Population, vegetation and surface heat | Processed proxy values are available in both cells. | Coarse relative screening with proxy labels. |
| Independent observations | No local incident, complaints, LST or heat health CSV, and no independent gauge/sensor history found. | Real pilot validation remains unavailable. |

## Readiness decisions

- **Available now.** Use the 100-cell city baseline, city climate context, point-based feature discovery and the administrative overlay with their recorded support.
- **Awaiting geographical evidence.** Obtain terrain, verified outlets and an upstream drainage network before publishing a catchment extent. Compare grid candidates against native input support, positional uncertainty and processing cost. Reserve independent observations before using outcomes to choose predictive resolution.
- **Awaiting evaluation evidence.** Check actual dated observation coverage, feature availability at issue time, and independent events or thermal scenes before claiming prediction performance. No pilot prediction resolution is selected by this inventory.
- **Recheck once an AOI is approved.** Recompute intersections by dataset and acquisition period, including valid raster footprint, upstream network connectivity, stations and survey coverage. Use the catalog hashes to identify each local snapshot. [Dataset catalog](../data/metadata/dataset_catalog.csv) · [Missing-data matrix](DATA_GAPS.md)
