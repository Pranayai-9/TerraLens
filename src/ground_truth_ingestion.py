"""Real ground-truth & satellite dataset ingestion for TerraLens calibration and validation.

Supports schema-validated ingestion and spatial-grid aggregation for:
1. KSNDMC historical flood incident counts (CSV: lat, lon, incident_count)
2. BBMP waterlogging complaints / Sahaaya logs (CSV: lat, lon, complaint_count)
3. MODIS / Landsat Land Surface Temperature (CSV: lat, lon, lst_c)
4. Heat-stress health / hospital records (CSV: lat, lon, heat_cases)
5. OpenCity Bengaluru CKAN metadata discovery (optional network lookup)
6. Fallback / baseline alignment with BCAP reference anchors (bcap_flood_ref, bcap_heat_ref)
"""

from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple

import geopandas as gpd
import numpy as np
import pandas as pd
import requests
from shapely.geometry import Point

from src.config import BENGALURU_BBOX, CRS_WGS84, DATA_RAW_DIR

GROUND_TRUTH_DIR = DATA_RAW_DIR / "ground_truth"
GROUND_TRUTH_DIR.mkdir(parents=True, exist_ok=True)

GROUND_TRUTH_SPECS: Dict[str, Dict[str, Any]] = {
    "ksndmc_flood": {
        "filename": "ksndmc_flood_incidents.csv",
        "required_cols": ["lat", "lon", "incident_count"],
        "value_col": "incident_count",
        "agg": "sum",
        "target_col": "gt_flood_incidents",
        "source": "KSNDMC Historical Flood Incident Records",
    },
    "bbmp_waterlogging": {
        "filename": "bbmp_waterlogging_complaints.csv",
        "required_cols": ["lat", "lon", "complaint_count"],
        "value_col": "complaint_count",
        "agg": "sum",
        "target_col": "gt_bbmp_complaints",
        "source": "BBMP Sahaaya / OpenCity Waterlogging Complaints",
    },
    "satellite_lst": {
        "filename": "satellite_lst_bengaluru.csv",
        "required_cols": ["lat", "lon", "lst_c"],
        "value_col": "lst_c",
        "agg": "mean",
        "target_col": "gt_satellite_lst_c",
        "source": "MODIS MOD11A2 / Landsat 8-9 Land Surface Temperature",
    },
    "heat_health": {
        "filename": "heat_stress_health_records.csv",
        "required_cols": ["lat", "lon", "heat_cases"],
        "value_col": "heat_cases",
        "agg": "sum",
        "target_col": "gt_heat_health_cases",
        "source": "IDSP / BBMP Heat-Stress Health Records",
    },
}


def validate_point_dataset_schema(
    df: pd.DataFrame,
    required_cols: List[str],
    value_col: str,
    allow_empty: bool = False,
) -> pd.DataFrame:
    """Validate required columns, coordinate bounds, and numeric types for point ground-truth CSVs."""
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if not allow_empty and df.empty:
        raise ValueError("Dataset is empty; expected at least one record.")

    out = df.copy()
    for col in ("lat", "lon", value_col):
        out[col] = pd.to_numeric(out[col], errors="raise")
        if out[col].isna().any():
            raise ValueError(f"Column '{col}' contains NaN or non-numeric values.")

    # Check coordinates fall within expanded Bengaluru metropolitan envelope
    lat_ok = out["lat"].between(BENGALURU_BBOX["min_lat"] - 0.15, BENGALURU_BBOX["max_lat"] + 0.15)
    lon_ok = out["lon"].between(BENGALURU_BBOX["min_lon"] - 0.15, BENGALURU_BBOX["max_lon"] + 0.15)
    if not (lat_ok.all() and lon_ok.all()):
        raise ValueError("Coordinates fall outside Bengaluru metropolitan bounding box.")

    if (out[value_col] < 0).any() and value_col != "lst_c":
        raise ValueError(f"Column '{value_col}' cannot contain negative counts.")

    return out


def aggregate_points_to_grid(
    df: pd.DataFrame,
    grid_gdf: gpd.GeoDataFrame,
    value_col: str,
    agg: Literal["sum", "mean"] = "sum",
) -> pd.Series:
    """Spatially join point observations onto the 100-cell Bengaluru grid."""
    if df.empty:
        return pd.Series(0.0 if agg == "sum" else np.nan, index=grid_gdf.index)

    pts = gpd.GeoDataFrame(
        df[[value_col]].copy(),
        geometry=[Point(float(lo), float(la)) for lo, la in zip(df["lon"], df["lat"])],
        crs=CRS_WGS84,
    )
    grid = grid_gdf[["cell_id", "geometry"]].copy()
    if grid.crs is None or str(grid.crs) != CRS_WGS84:
        grid = grid.to_crs(CRS_WGS84)

    joined = gpd.sjoin(pts, grid, how="inner", predicate="within")
    if joined.empty:
        return pd.Series(0.0 if agg == "sum" else np.nan, index=grid_gdf.index)

    grouped = joined.groupby("cell_id")[value_col].agg(agg)
    mapped = grid_gdf["cell_id"].map(grouped)
    if agg == "sum":
        return mapped.fillna(0.0).astype(float)
    return mapped.astype(float)


def load_ground_truth_targets(
    grid_gdf: gpd.GeoDataFrame,
    ground_truth_dir: Optional[Path] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Load any available real ground-truth CSVs and merge with BCAP reference anchors.

    Returns:
        (targets_df aligned to grid_gdf['cell_id'], provenance_status dict)
    """
    gt_dir = ground_truth_dir or GROUND_TRUTH_DIR
    targets = pd.DataFrame({"cell_id": grid_gdf["cell_id"].values}, index=grid_gdf.index)
    targets["bcap_flood_ref"] = grid_gdf["bcap_flood_ref"].astype(int).values
    targets["bcap_heat_ref"] = grid_gdf["bcap_heat_ref"].astype(int).values

    status: Dict[str, Any] = {"loaded_datasets": [], "missing_datasets": []}

    for key, spec in GROUND_TRUTH_SPECS.items():
        path = gt_dir / spec["filename"]
        if path.exists():
            raw_df = pd.read_csv(path)
            valid_df = validate_point_dataset_schema(
                raw_df, spec["required_cols"], spec["value_col"]
            )
            targets[spec["target_col"]] = aggregate_points_to_grid(
                valid_df, grid_gdf, spec["value_col"], agg=spec["agg"]
            ).values
            status["loaded_datasets"].append(
                {
                    "key": key,
                    "path": str(path),
                    "records": int(len(valid_df)),
                    "source": spec["source"],
                }
            )
        else:
            status["missing_datasets"].append(
                {
                    "key": key,
                    "expected_path": str(path),
                    "required_cols": spec["required_cols"],
                    "source": spec["source"],
                }
            )

    return targets, status


def discover_opencity_bengaluru_datasets(
    query: str = "bengaluru flood",
    rows: int = 5,
    timeout: int = 10,
) -> List[Dict[str, str]]:
    """Query OpenCity Bengaluru CKAN API for public flood/waterlogging/ward datasets."""
    url = "https://data.opencity.in/api/3/action/package_search"
    resp = requests.get(url, params={"q": query, "rows": rows}, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    results = []
    for pkg in payload.get("result", {}).get("results", []):
        resources = pkg.get("resources", [])
        csv_url = next((r.get("url", "") for r in resources if str(r.get("format", "")).upper() == "CSV"), "")
        results.append(
            {
                "title": pkg.get("title", ""),
                "name": pkg.get("name", ""),
                "csv_url": csv_url,
            }
        )
    return results
