"""Geospatial preprocessing and indicator preparation for Bengaluru."""

import json
from typing import Any, Dict, List, Tuple

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point, box

from src.config import (
    BENGALURU_ANCHORS,
    BENGALURU_BBOX,
    CRS_UTM_43N,
    CRS_WGS84,
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    GRID_COLS,
    GRID_ROWS,
)


def create_bengaluru_grid(rows: int = GRID_ROWS, cols: int = GRID_COLS) -> gpd.GeoDataFrame:
    """Create a 10x10 regular spatial grid over Bengaluru in EPSG:4326."""
    lat_edges = np.linspace(BENGALURU_BBOX["min_lat"], BENGALURU_BBOX["max_lat"], rows + 1)
    lon_edges = np.linspace(BENGALURU_BBOX["min_lon"], BENGALURU_BBOX["max_lon"], cols + 1)

    records = []
    cid = 0
    for r in range(rows):
        for c in range(cols):
            geom = box(lon_edges[c], lat_edges[r], lon_edges[c + 1], lat_edges[r + 1])
            clat = float((lat_edges[r] + lat_edges[r + 1]) / 2.0)
            clon = float((lon_edges[c] + lon_edges[c + 1]) / 2.0)

            # Match nearest Bengaluru anchor for human-readable identification
            best_anchor = min(
                BENGALURU_ANCHORS,
                key=lambda a: (a["lat"] - clat) ** 2 + (a["lon"] - clon) ** 2,
            )
            dist_deg = float(np.hypot(best_anchor["lat"] - clat, best_anchor["lon"] - clon))
            near_label = best_anchor["name"] if dist_deg < 0.032 else f"Near {best_anchor['name']}"

            # Check if any BCAP reference anchor falls inside this cell
            contained_anchors = [
                a for a in BENGALURU_ANCHORS
                if lat_edges[r] <= a["lat"] <= lat_edges[r + 1]
                and lon_edges[c] <= a["lon"] <= lon_edges[c + 1]
            ]
            bcap_flood_ref = any(a["bcap_flood_ref"] for a in contained_anchors)
            bcap_heat_ref = any(a["bcap_heat_ref"] for a in contained_anchors)
            if contained_anchors:
                cell_name = " / ".join(a["name"] for a in contained_anchors[:2])
                zone = contained_anchors[0]["zone"]
            else:
                cell_name = f"{near_label} (G{r:02d}-{c:02d})"
                zone = best_anchor["zone"]

            records.append(
                {
                    "cell_id": f"BLR-{r:02d}-{c:02d}",
                    "row": r,
                    "col": c,
                    "cell_name": cell_name,
                    "zone": zone,
                    "center_lat": round(clat, 5),
                    "center_lon": round(clon, 5),
                    "bcap_flood_ref": bcap_flood_ref,
                    "bcap_heat_ref": bcap_heat_ref,
                    "geometry": geom,
                }
            )
            cid += 1

    gdf = gpd.GeoDataFrame(records, crs=CRS_WGS84)
    gdf_utm = gdf.to_crs(CRS_UTM_43N)
    gdf["area_sqkm"] = (gdf_utm.geometry.area / 1e6).round(3)
    return gdf


def _idw_interpolate(
    target_lats: np.ndarray,
    target_lons: np.ndarray,
    src_lats: np.ndarray,
    src_lons: np.ndarray,
    src_vals: np.ndarray,
    power: float = 2.0,
) -> np.ndarray:
    """Inverse-distance-weighted interpolation from source points to grid cell centers."""
    out = np.zeros(len(target_lats), dtype=float)
    for i, (la, lo) in enumerate(zip(target_lats, target_lons)):
        dists = np.hypot(src_lats - la, src_lons - lo)
        if np.any(dists < 1e-8):
            out[i] = src_vals[np.argmin(dists)]
        else:
            w = 1.0 / (dists ** power)
            out[i] = float(np.sum(w * src_vals) / np.sum(w))
    return out


def join_elevation_features(grid: gpd.GeoDataFrame, elev_df: pd.DataFrame) -> gpd.GeoDataFrame:
    """Aggregate SRTM/Copernicus elevation points into each grid cell and compute terrain indicators."""
    elev_gdf = gpd.GeoDataFrame(
        elev_df,
        geometry=gpd.points_from_xy(elev_df["lon"], elev_df["lat"]),
        crs=CRS_WGS84,
    )
    joined = gpd.sjoin(elev_gdf, grid[["cell_id", "geometry"]], how="inner", predicate="within")
    stats = (
        joined.groupby("cell_id")["elevation_m"]
        .agg(elevation_mean_m="mean", elevation_min_m="min", elevation_std_m="std")
        .reset_index()
    )
    stats["elevation_std_m"] = stats["elevation_std_m"].fillna(0.0)
    out = grid.merge(stats, on="cell_id", how="left")

    # Fill any cell without direct sample via IDW
    missing_mask = out["elevation_mean_m"].isna()
    if missing_mask.any():
        out.loc[missing_mask, "elevation_mean_m"] = _idw_interpolate(
            out.loc[missing_mask, "center_lat"].values,
            out.loc[missing_mask, "center_lon"].values,
            elev_df["lat"].values,
            elev_df["lon"].values,
            elev_df["elevation_m"].values,
        )
        out["elevation_min_m"] = out["elevation_min_m"].fillna(out["elevation_mean_m"])
        out["elevation_std_m"] = out["elevation_std_m"].fillna(2.0)

    # Compute local topographic depression (neighbour mean - cell mean) as flow-accumulation proxy
    elev_matrix = out.pivot(index="row", columns="col", values="elevation_mean_m").values
    local_dep = np.zeros_like(elev_matrix)
    rows, cols = elev_matrix.shape
    for r in range(rows):
        for c in range(cols):
            r0, r1 = max(0, r - 1), min(rows, r + 2)
            c0, c1 = max(0, c - 1), min(cols, c + 2)
            nbr_mean = float(np.mean(elev_matrix[r0:r1, c0:c1]))
            local_dep[r, c] = max(0.0, nbr_mean - elev_matrix[r, c])

    dep_flat = []
    for _, row_data in out.iterrows():
        dep_flat.append(float(local_dep[int(row_data["row"]), int(row_data["col"])]))
    out["local_depression_m"] = np.round(dep_flat, 2)
    return out


def join_climate_features(grid: gpd.GeoDataFrame, spatial_climate_df: pd.DataFrame) -> gpd.GeoDataFrame:
    """Interpolate ERA5 spatial climate indicators onto the Bengaluru grid."""
    out = grid.copy()
    cols_to_interp = [
        "mean_annual_precip_mm",
        "heavy_rain_days_per_yr",
        "extreme_rain_p99_mm",
        "mean_tmax_c",
        "hot_days_ge35_per_yr",
        "mean_temp_c",
    ]
    for col in cols_to_interp:
        out[col] = np.round(
            _idw_interpolate(
                out["center_lat"].values,
                out["center_lon"].values,
                spatial_climate_df["lat"].values,
                spatial_climate_df["lon"].values,
                spatial_climate_df[col].values,
            ),
            2,
        )
    return out


def join_osm_and_exposure_features(grid: gpd.GeoDataFrame, osm_data: Dict[str, Any]) -> gpd.GeoDataFrame:
    """Aggregate OpenStreetMap features and calibrated population/land-cover proxies per grid cell."""
    elements = osm_data.get("elements", [])
    pts = []
    for el in elements:
        tags = el.get("tags", {})
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None or lon is None:
            continue

        amenity = tags.get("amenity", "")
        leisure = tags.get("leisure", "")
        landuse = tags.get("landuse", "")
        natural = tags.get("natural", "")
        waterway = tags.get("waterway", "")

        cat = "other"
        if amenity in ("hospital", "clinic"):
            cat = "hospital"
        elif amenity == "school":
            cat = "school"
        elif leisure == "park" or landuse == "forest" or natural == "wood":
            cat = "green"
        elif natural == "water" or waterway in ("drain", "stream", "canal"):
            cat = "water_drain"
        elif landuse in ("industrial", "commercial"):
            cat = "industrial_commercial"
        elif landuse == "residential":
            cat = "residential"

        if cat != "other":
            pts.append({"category": cat, "lat": float(lat), "lon": float(lon)})

    out = grid.copy()
    cats = ["hospital", "school", "green", "water_drain", "industrial_commercial", "residential"]
    for c in cats:
        out[f"osm_{c}_count"] = 0

    if pts:
        osm_gdf = gpd.GeoDataFrame(
            pts,
            geometry=gpd.points_from_xy([p["lon"] for p in pts], [p["lat"] for p in pts]),
            crs=CRS_WGS84,
        )
        joined = gpd.sjoin(osm_gdf, out[["cell_id", "geometry"]], how="inner", predicate="within")
        counts = joined.groupby(["cell_id", "category"]).size().unstack(fill_value=0)
        for c in cats:
            if c in counts.columns:
                out[f"osm_{c}_count"] = out["cell_id"].map(counts[c]).fillna(0).astype(int)

    out["critical_infra_count"] = out["osm_hospital_count"] + out["osm_school_count"]

    # Calibrated population density & urban imperviousness combining distance from core + OSM signals
    dist_core = np.hypot(
        out["center_lat"] - BENGALURU_BBOX["center_lat"],
        out["center_lon"] - BENGALURU_BBOX["center_lon"],
    )
    core_factor = np.exp(-((dist_core / 0.11) ** 2))
    infra_signal = (
        out["critical_infra_count"] + out["osm_residential_count"] * 0.5 + out["osm_industrial_commercial_count"] * 0.7
    )
    infra_norm = infra_signal / max(1.0, float(infra_signal.max()))

    # Approximate Bengaluru population density (persons / sqkm), scaled realistically (1,500 - 32,000)
    out["pop_density_per_sqkm"] = np.round(1800 + 22000 * (0.65 * core_factor + 0.35 * infra_norm), 0)
    out["estimated_population"] = np.round(out["pop_density_per_sqkm"] * out["area_sqkm"], 0).astype(int)

    # Impervious surface % (higher in industrial/commercial/core, lower where parks/peri-urban exist)
    green_signal = out["osm_green_count"] / max(1.0, float(out["osm_green_count"].max()))
    raw_imp = 38.0 + 48.0 * (0.6 * core_factor + 0.4 * infra_norm) - 18.0 * green_signal
    out["impervious_pct"] = np.round(np.clip(raw_imp, 18.0, 92.0), 1)

    # Vegetation / NDVI proxy (0.08 to 0.62)
    raw_ndvi = 0.48 - 0.30 * (out["impervious_pct"] / 100.0) + 0.14 * green_signal
    out["ndvi_proxy"] = np.round(np.clip(raw_ndvi, 0.08, 0.65), 3)

    # Urban Heat Island LST proxy (°C) = ERA5 mean Tmax + imperviousness/NDVI UHI delta
    out["lst_summer_mean_c"] = np.round(
        out["mean_tmax_c"] + 2.5 + 4.8 * (out["impervious_pct"] / 100.0) - 3.2 * out["ndvi_proxy"],
        2,
    )

    return out


def build_processed_grid() -> Tuple[gpd.GeoDataFrame, Dict[str, Any]]:
    """Run full preprocessing pipeline and return GeoDataFrame + data quality report."""
    spatial_climate_df = pd.read_csv(DATA_RAW_DIR / "bengaluru_spatial_climate.csv")
    elev_df = pd.read_csv(DATA_RAW_DIR / "bengaluru_elevation_grid.csv")
    with open(DATA_RAW_DIR / "osm_bengaluru.json", "r", encoding="utf-8") as f:
        osm_data = json.load(f)

    grid = create_bengaluru_grid()
    grid = join_elevation_features(grid, elev_df)
    grid = join_climate_features(grid, spatial_climate_df)
    grid = join_osm_and_exposure_features(grid, osm_data)

    # Data quality summary
    numeric_cols = grid.select_dtypes(include=[np.number]).columns.tolist()
    missing_cells = int(grid[numeric_cols].isna().sum().sum())
    total_cells = int(len(grid) * len(numeric_cols))
    quality_report = {
        "total_spatial_units": int(len(grid)),
        "crs": CRS_WGS84,
        "metric_crs": CRS_UTM_43N,
        "cell_area_sqkm_mean": round(float(grid["area_sqkm"].mean()), 3),
        "missing_values_count": missing_cells,
        "completeness_pct": round(100.0 * (1.0 - missing_cells / max(1, total_cells)), 2),
        "osm_elements_ingested": len(osm_data.get("elements", [])),
        "elevation_samples_ingested": len(elev_df),
        "era5_spatial_samples_ingested": len(spatial_climate_df),
    }

    out_geojson = DATA_PROCESSED_DIR / "bengaluru_base_grid.geojson"
    grid.to_file(out_geojson, driver="GeoJSON")
    return grid, quality_report
