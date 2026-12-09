"""FastAPI backend for TerraLens — Bengaluru 3D Climate Risk Digital Atlas."""

import json
from functools import lru_cache
from typing import Any, Dict, List, Tuple

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.climate_drivers import load_climate_drivers_context
from src.config import (
    BENGALURU_ANCHORS,
    BENGALURU_BBOX,
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    DATASET_PROVENANCE,
)
from src.recommendations import explain_location_risk

app = FastAPI(
    title="TerraLens — Bengaluru 3D Climate Risk Digital Atlas API",
    version="2.0.0",
    description="Geospatial climate-risk screening, 3D GIS layers, explainability, and validation API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_BIV_COLORS = {
    "Compound High Risk": "#8e44ad",
    "Flood-Dominant": "#2980b9",
    "Heat-Dominant": "#d35400",
    "Lower Combined Risk": "#bdc3c7",
}


def _bivariate_category(flood_r: float, heat_r: float) -> str:
    f_high = flood_r >= 50.0
    h_high = heat_r >= 50.0
    if f_high and h_high:
        return "Compound High Risk"
    if f_high:
        return "Flood-Dominant"
    if h_high:
        return "Heat-Dominant"
    return "Lower Combined Risk"


@lru_cache(maxsize=1)
def _load_areas_geojson() -> Dict[str, Any]:
    with open(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson", "r", encoding="utf-8") as f:
        geojson = json.load(f)

    for feat in geojson.get("features", []):
        props = feat.get("properties", {})
        flood_r = float(props.get("flood_R", 0.0))
        heat_r = float(props.get("heat_R", 0.0))
        cat = _bivariate_category(flood_r, heat_r)
        props["compound_category"] = cat
        props["compound_color"] = _BIV_COLORS[cat]
        props["combined_score"] = round((flood_r + heat_r) / 2.0, 2)
    return geojson


@lru_cache(maxsize=1)
def _load_validation() -> Dict[str, Any]:
    with open(DATA_PROCESSED_DIR / "validation_summary.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def _extract_osm_water_green() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    osm_path = DATA_RAW_DIR / "osm_bengaluru.json"
    water_features: List[Dict[str, Any]] = []
    green_features: List[Dict[str, Any]] = []

    if osm_path.exists():
        with open(osm_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for el in data.get("elements", []):
            tags = el.get("tags", {})
            lat = el.get("lat") or el.get("center", {}).get("lat")
            lon = el.get("lon") or el.get("center", {}).get("lon")
            if lat is None or lon is None:
                continue
            name = tags.get("name", "Unnamed")
            if tags.get("natural") == "water" or tags.get("waterway") in ("drain", "stream", "canal"):
                if len(water_features) < 400:
                    water_features.append(
                        {
                            "type": "Feature",
                            "properties": {"name": name, "type": tags.get("natural") or tags.get("waterway")},
                            "geometry": {"type": "Point", "coordinates": [float(lon), float(lat)]},
                        }
                    )
            elif tags.get("leisure") == "park" or tags.get("landuse") == "forest":
                if len(green_features) < 400:
                    green_features.append(
                        {
                            "type": "Feature",
                            "properties": {"name": name, "type": tags.get("leisure") or tags.get("landuse")},
                            "geometry": {"type": "Point", "coordinates": [float(lon), float(lat)]},
                        }
                    )

    return (
        {"type": "FeatureCollection", "features": water_features},
        {"type": "FeatureCollection", "features": green_features},
    )


@app.get("/api/health")
def health() -> Dict[str, Any]:
    geojson = _load_areas_geojson()
    return {
        "status": "ok",
        "spatial_units": len(geojson.get("features", [])),
        "study_area": "Bengaluru, Karnataka",
    }


@app.get("/api/metadata")
def metadata() -> Dict[str, Any]:
    return {
        "bbox": BENGALURU_BBOX,
        "provenance": DATASET_PROVENANCE,
        "disclaimer": (
            "TerraLens is an analytical climate-risk screening prototype. "
            "It is not an operational weather forecast, disaster warning, or hydraulic flood simulator."
        ),
    }


@app.get("/api/summary")
def summary() -> Dict[str, Any]:
    val = _load_validation()
    with open(DATA_RAW_DIR / "bcap_reference.json", "r", encoding="utf-8") as f:
        bcap = json.load(f)
    return {"validation": val, "bcap_reference": bcap}


@app.get("/api/areas")
def get_areas() -> Dict[str, Any]:
    return _load_areas_geojson()


@app.get("/api/areas/{area_id}")
def get_area_detail(area_id: str) -> Dict[str, Any]:
    geojson = _load_areas_geojson()
    props = next(
        (
            feat["properties"]
            for feat in geojson.get("features", [])
            if feat.get("properties", {}).get("cell_id") == area_id
        ),
        None,
    )
    if props is None:
        raise HTTPException(status_code=404, detail=f"Area {area_id} not found")

    row = pd.Series(props)
    flood_exp = explain_location_risk(row, hazard="flood")
    heat_exp = explain_location_risk(row, hazard="heat")
    return {
        "properties": props,
        "flood": flood_exp,
        "heat": heat_exp,
    }


@app.get("/api/overlays/boundary")
def get_boundary() -> Dict[str, Any]:
    p = DATA_RAW_DIR / "boundaries" / "bengaluru_boundary.geojson"
    if not p.exists():
        return {"type": "FeatureCollection", "features": []}
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/overlays/buildings")
def get_buildings() -> Dict[str, Any]:
    p = DATA_RAW_DIR / "osm_buildings_central.geojson"
    if not p.exists():
        return {"type": "FeatureCollection", "features": []}
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/overlays/water-green")
def get_water_green() -> Dict[str, Any]:
    water, green = _extract_osm_water_green()
    return {"water": water, "green": green}


@app.get("/api/overlays/bcap-anchors")
def get_bcap_anchors() -> Dict[str, Any]:
    geojson = _load_areas_geojson()
    cells = [feat["properties"] for feat in geojson.get("features", [])]
    features = []
    for a in BENGALURU_ANCHORS:
        if not a["bcap_flood_ref"] and not a["bcap_heat_ref"]:
            continue
        nearest = min(
            cells,
            key=lambda c: (float(c["center_lat"]) - a["lat"]) ** 2 + (float(c["center_lon"]) - a["lon"]) ** 2,
        )
        ref_type = (
            "Dual (Flood + Heat)"
            if (a["bcap_flood_ref"] and a["bcap_heat_ref"])
            else ("Flood Ref" if a["bcap_flood_ref"] else "Heat LST Ref")
        )
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "name": a["name"],
                    "zone": a["zone"],
                    "ref_type": ref_type,
                    "bcap_flood_ref": a["bcap_flood_ref"],
                    "bcap_heat_ref": a["bcap_heat_ref"],
                    "cell_id": nearest["cell_id"],
                    "flood_R": float(nearest["flood_R"]),
                    "heat_R": float(nearest["heat_R"]),
                },
                "geometry": {"type": "Point", "coordinates": [a["lon"], a["lat"]]},
            }
        )
    return {"type": "FeatureCollection", "features": features}


@app.get("/api/analysis/trends")
def get_trends() -> Dict[str, Any]:
    daily = pd.read_csv(DATA_RAW_DIR / "bengaluru_climate_daily.csv", parse_dates=["date"])
    daily["year"] = daily["date"].dt.year
    annual = (
        daily.groupby("year")
        .agg(
            mean_temp_c=("temp_mean_c", "mean"),
            mean_tmax_c=("temp_max_c", "mean"),
            total_precip_mm=("precip_mm", "sum"),
            hot_days=("temp_max_c", lambda s: int((s >= 35.0).sum())),
            heavy_rain_days=("precip_mm", lambda s: int((s >= 30.0).sum())),
        )
        .reset_index()
    )
    base_t = annual["mean_temp_c"].mean()
    base_r = annual["total_precip_mm"].mean()
    annual["temp_anom_c"] = (annual["mean_temp_c"] - base_t).round(2)
    annual["rain_anom_pct"] = ((annual["total_precip_mm"] - base_r) / base_r * 100.0).round(1)
    annual["mean_temp_c"] = annual["mean_temp_c"].round(2)
    annual["total_precip_mm"] = annual["total_precip_mm"].round(1)
    return {"annual": annual.to_dict(orient="records")}


@app.get("/api/drivers")
def get_drivers() -> Dict[str, Any]:
    ctx = load_climate_drivers_context()
    nino_recent = ctx["nino_df"].tail(120).copy()
    dmi_recent = ctx["dmi_df"].tail(120).copy()
    nino_recent["date"] = nino_recent["date"].dt.strftime("%Y-%m-%d")
    dmi_recent["date"] = dmi_recent["date"].dt.strftime("%Y-%m-%d")
    return {
        "latest_nino34": ctx["latest_nino34"],
        "latest_nino_date": ctx["latest_nino_date"],
        "enso_state": ctx["enso_state"],
        "latest_dmi": ctx["latest_dmi"],
        "latest_dmi_date": ctx["latest_dmi_date"],
        "iod_state": ctx["iod_state"],
        "jjas_nino_corr": ctx["jjas_nino_corr"],
        "interpretation": ctx["interpretation"],
        "nino_series": nino_recent[["date", "nino34_anom_c"]].to_dict(orient="records"),
        "dmi_series": dmi_recent[["date", "dmi_c"]].to_dict(orient="records"),
    }
