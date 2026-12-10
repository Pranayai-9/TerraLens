"""Build the Day 03 elevation-point sample from the local inventory."""

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

from src.config import CRS_WGS84, DATA_PROCESSED_DIR, DATA_RAW_DIR
from src.gis.pilot_preprocessing import clip_vector, vector_metadata


def select_elevation_points(source: Path) -> gpd.GeoDataFrame:
    """Select source records in BM-AOI-SEARCH v1, retaining null elevation values."""
    rows = pd.read_csv(source, usecols=["lon", "lat", "elevation_m"])
    coords = rows[["lon", "lat"]].apply(pd.to_numeric, errors="raise")
    if (not np.isfinite(coords).all().all() or not coords.lon.between(-180, 180).all()
            or not coords.lat.between(-90, 90).all()):
        raise ValueError("Missing or out-of-range source longitude/latitude")
    points = gpd.GeoDataFrame(
        rows.assign(source_row=rows.index + 1),
        geometry=gpd.points_from_xy(coords.lon, coords.lat), crs=CRS_WGS84,
    )
    mask = gpd.GeoDataFrame(geometry=[box(77.64, 12.90, 77.72, 13.00)], crs=CRS_WGS84)
    return clip_vector(points, mask)


def main() -> None:
    """Write the fixed processed sample as UTF-8 GeoJSON and print its QA report."""
    points = select_elevation_points(DATA_RAW_DIR / "bengaluru_elevation_grid.csv")
    path = DATA_PROCESSED_DIR / "pilot_search_elevation_points.geojson"
    payload = points.to_json(drop_id=True, na="null", allow_nan=False, indent=2)
    path.write_bytes((payload + "\n").encode("utf-8"))
    print(json.dumps(vector_metadata(points), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
