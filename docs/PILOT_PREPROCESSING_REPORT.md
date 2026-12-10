# Day 03 pilot preprocessing

## Reproduce the sample

From the repository root, run the following commands in the project Python environment.

```sh
python -m pip install -r requirements-dev.txt
python -m src.gis.pilot_sample
python -m pytest -q
```

The sample command reads the cached elevation CSV, writes a single processed GeoJSON and prints field and geometry quality counts. Its fixed output path permits repeat builds. Source row numbers are one-based data records, excluding the header. The longitude/latitude convention follows the elevation ingestion routine. Input positions must be finite and in range. Points on the search-window edge qualify. Missing measurements remain null. [Source CSV](../data/raw/bengaluru_elevation_grid.csv) · [Ingestion code](../src/data_ingestion.py) · [Sample command](../src/gis/pilot_sample.py) · [Processed points](../data/processed/pilot_search_elevation_points.geojson)

## Use the processing components

- Read a vector with GeoPandas and pass its frame to `vector_metadata` for native bounds, declared CRS, geometry types, missing/empty/invalid geometry counts and per-field types and null counts. Use `validate_geometry` before processing. Row labels in failures identify features for investigation.
- Use `validate_crs` to check a declaration or require a specific CRS. Use `reproject(frame, target_crs)` when a transformation is intended. Source metadata must establish the declaration. Coordinate plausibility alone cannot verify it.
- Use `clip_vector(frame, mask)` for polygon masks in the same CRS. It queries the GeoPandas spatial index, then intersects matching features in input order. A boundary contact can yield a line or point. Filter by positive area or length when the analytical quantity requires it.
- Use `generate_grid(metric_mask, width_m)` in EPSG:32643. Widths of 100, 250 and 500 m follow the pilot specification. Full square geometry is retained with its stable ID, masked area and coverage fraction. Use the masked area when totalling coverage.
- Use `raster_metadata(path)` on affine georeferenced raster files for shape, CRS, bounds, resolution, transform, per-band dtype, nodata and mask flags. Band count is the length of the dtype tuple. Header metadata describes masking conventions. Actual missing-pixel counts require reading the band mask. Use `rasters_aligned(a, b)` for strict grid equality before pixel-wise arithmetic. A false result requires review and an explicit resampling decision.

The pilot path reuses the project CRS and data paths. Existing city preprocessing includes IDW and the cartographic overlay interpolates pixels for display. Both serve different purposes from preserving pilot source measurements. Rasterio is a development dependency for file inspection and tests. [Processing module](../src/gis/pilot_preprocessing.py) · [Spatial specification](PILOT_SPATIAL_SPECIFICATION.md)

## Execution record

- Selected 36 of 400 elevation records in `BM-AOI-SEARCH` version 1. All 36 exported coordinates and elevations matched an independent numeric filter on the source. Recorded elevations span 864–912 m. The output has 36 valid points, zero null elevations and zero missing or empty geometries. This is sampled terrain in a search rectangle. Upstream coverage and flow connectivity remain unresolved.
- Verified identical output bytes on two successive builds. SHA-256 of the input file was `e92f3c7fd68e4042d5daa7c4beda051c06ed3139cf8d5c19fefad8c7122c90ed`. SHA-256 of the generated UTF-8/LF GeoJSON was `e39acd86b58eb202ce4c0b10b7dfbfbc2adb3a9a52b950dcb361469c656c8885`.
- Projected the four-corner search polygon and generated 9,816 full squares with positive overlap at 100 m, 1,620 at 250 m and 437 at 500 m. Verified unique IDs and conservation of projected mask area to an absolute numerical tolerance of 0.00001 square metres. The tolerance checks arithmetic. It conveys no field accuracy.
- Full Python suite passed **24 tests**, including nine pilot cases. Seven warnings came from existing dependencies or city application paths. Raster checks used temporary synthetic GeoTIFFs because the inventory contained no native pilot raster. The actual-data run exercised the vector path. [Tests](../tests/test_pilot_preprocessing.py) · [Dataset inventory](DATASET_INVENTORY.md)
