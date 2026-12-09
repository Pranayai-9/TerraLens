"""Data-contract and ground-truth ingestion tests for TerraLens."""

import geopandas as gpd
import pandas as pd
import pytest

from src.config import DATA_PROCESSED_DIR
from src.ground_truth_ingestion import (
    aggregate_points_to_grid,
    load_ground_truth_targets,
    validate_point_dataset_schema,
)


def test_processed_geojson_contract():
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    assert len(gdf) == 100
    assert str(gdf.crs) == "EPSG:4326"
    assert gdf.isna().sum().sum() == 0

    for col in ("flood_H", "flood_E", "flood_V", "flood_R", "heat_H", "heat_E", "heat_V", "heat_R"):
        assert col in gdf.columns
        assert gdf[col].between(0.0, 100.0).all()


def test_validate_point_dataset_schema_rejects_bad_inputs():
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_point_dataset_schema(pd.DataFrame({"lat": [12.97]}), ["lat", "lon", "incident_count"], "incident_count")

    with pytest.raises(ValueError, match="outside Bengaluru"):
        validate_point_dataset_schema(
            pd.DataFrame({"lat": [28.61], "lon": [77.20], "incident_count": [3]}),
            ["lat", "lon", "incident_count"],
            "incident_count",
        )

    with pytest.raises(ValueError, match="negative"):
        validate_point_dataset_schema(
            pd.DataFrame({"lat": [12.97], "lon": [77.59], "incident_count": [-2]}),
            ["lat", "lon", "incident_count"],
            "incident_count",
        )


def test_aggregate_points_to_grid_sum_and_mean():
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    c0 = gdf.iloc[0]
    pts = pd.DataFrame(
        {
            "lat": [float(c0["center_lat"]), float(c0["center_lat"])],
            "lon": [float(c0["center_lon"]), float(c0["center_lon"])],
            "val": [4.0, 6.0],
        }
    )

    summed = aggregate_points_to_grid(pts, gdf, "val", agg="sum")
    assert float(summed.iloc[0]) == 10.0
    assert float(summed.iloc[1:].sum()) == 0.0

    averaged = aggregate_points_to_grid(pts, gdf, "val", agg="mean")
    assert float(averaged.iloc[0]) == 5.0
    assert averaged.iloc[1:].isna().all()


def test_load_ground_truth_targets_from_directory(tmp_path):
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    c0 = gdf.iloc[0]
    c1 = gdf.iloc[1]

    pd.DataFrame(
        {
            "lat": [float(c0["center_lat"]), float(c1["center_lat"])],
            "lon": [float(c0["center_lon"]), float(c1["center_lon"])],
            "incident_count": [12, 5],
        }
    ).to_csv(tmp_path / "ksndmc_flood_incidents.csv", index=False)

    pd.DataFrame(
        {
            "lat": [float(c0["center_lat"]), float(c1["center_lat"])],
            "lon": [float(c0["center_lon"]), float(c1["center_lon"])],
            "lst_c": [36.5, 31.2],
        }
    ).to_csv(tmp_path / "satellite_lst_bengaluru.csv", index=False)

    targets, status = load_ground_truth_targets(gdf, ground_truth_dir=tmp_path)
    assert len(targets) == 100
    assert len(status["loaded_datasets"]) == 2
    assert len(status["missing_datasets"]) == 2
    assert float(targets.loc[0, "gt_flood_incidents"]) == 12.0
    assert float(targets.loc[0, "gt_satellite_lst_c"]) == 36.5
