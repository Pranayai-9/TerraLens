"""Unit and integration tests for TerraLens — Bengaluru Climate Risk Atlas."""

import json
import pandas as pd
import geopandas as gpd

from src.config import DATA_PROCESSED_DIR
from src.climate_drivers import classify_enso, classify_iod, load_climate_drivers_context
from src.flood_engine import classify_risk_score, minmax_0_100
from src.recommendations import explain_location_risk


def test_minmax_normalization():
    s = pd.Series([10.0, 20.0, 30.0])
    scaled = minmax_0_100(s)
    assert list(scaled) == [0.0, 50.0, 100.0]

    inv = minmax_0_100(s, invert=True)
    assert list(inv) == [100.0, 50.0, 0.0]


def test_risk_categories():
    assert classify_risk_score(10.0)[0] == "Lower"
    assert classify_risk_score(35.0)[0] == "Moderate"
    assert classify_risk_score(60.0)[0] == "Moderate-High"
    assert classify_risk_score(85.0)[0] == "High"


def test_climate_driver_classifiers():
    assert classify_enso(1.8) == "Strong El Niño"
    assert classify_enso(0.6) == "El Niño"
    assert classify_enso(0.0) == "ENSO Neutral"
    assert classify_enso(-0.8) == "La Niña"
    assert classify_iod(0.5) == "Positive IOD"
    assert classify_iod(-0.5) == "Negative IOD"


def test_processed_outputs_and_explainability():
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    assert len(gdf) == 100
    assert gdf["flood_R"].between(0, 100).all()
    assert gdf["heat_R"].between(0, 100).all()

    top_flood = gdf.sort_values("flood_R", ascending=False).iloc[0]
    exp = explain_location_risk(top_flood, hazard="flood")
    assert len(exp["top_factors"]) == 4
    assert len(exp["recommendations"]) >= 1
    first_rec = exp["recommendations"][0]
    for key in ("id", "title", "trigger", "action", "diagram_key", "expected_impact", "steps", "research_basis"):
        assert key in first_rec
    assert len(first_rec["steps"]) >= 2
    assert "image_detail" in first_rec["steps"][0]
    assert len(first_rec["research_basis"]) >= 1

    with open(DATA_PROCESSED_DIR / "validation_summary.json", "r", encoding="utf-8") as f:
        val = json.load(f)
    assert val["data_quality"]["completeness_pct"] == 100.0
    assert len(val["sensitivity_analysis"]) == 4

    drivers = load_climate_drivers_context()
    assert "latest_nino34" in drivers
    assert "latest_dmi" in drivers


def test_gis_map_builder():
    from src.gis.geometry import extract_osm_water_and_green_points, load_bengaluru_risk_gdf
    from src.gis.map_builder import build_bengaluru_climate_map

    gdf = load_bengaluru_risk_gdf()
    assert "compound_category" in gdf.columns
    assert "compound_color" in gdf.columns

    water_gdf, green_gdf = extract_osm_water_and_green_points()
    assert len(water_gdf) > 0
    assert len(green_gdf) > 0

    for hazard in ("flood", "heat", "compound"):
        m = build_bengaluru_climate_map(gdf, active_hazard=hazard)
        html_str = m.get_root().render()
        assert "leaflet" in html_str.lower()


def test_fastapi_backend_endpoints():
    from fastapi.testclient import TestClient
    from backend.main import app

    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/summary").status_code == 200
    areas = client.get("/api/areas").json()
    assert len(areas["features"]) == 100
    cid = areas["features"][0]["properties"]["cell_id"]
    detail = client.get(f"/api/areas/{cid}").json()
    assert "flood" in detail and "heat" in detail
    assert client.get("/api/overlays/buildings").status_code == 200
    assert client.get("/api/drivers").status_code == 200

