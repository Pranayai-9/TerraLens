"""GIS geometry loading, CRS handling, and OSM water/green overlay extraction."""

import json
from typing import Tuple

import geopandas as gpd
from shapely.geometry import Point

from src.config import CRS_UTM_43N, CRS_WGS84, DATA_PROCESSED_DIR, DATA_RAW_DIR


def load_bengaluru_risk_gdf(simplify_tol: float = 0.0001) -> gpd.GeoDataFrame:
    """Load processed Bengaluru risk GeoDataFrame in EPSG:4326 and add compound bivariate fields."""
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    if gdf.crs is None or str(gdf.crs) != CRS_WGS84:
        gdf = gdf.to_crs(CRS_WGS84)

    if simplify_tol > 0:
        gdf["geometry"] = gdf["geometry"].simplify(simplify_tol, preserve_topology=True)

    # Compute Compound Multi-Hazard Bivariate classification
    def _bivariate_cat(row):
        f_high = float(row["flood_R"]) >= 50.0
        h_high = float(row["heat_R"]) >= 50.0
        if f_high and h_high:
            return "Compound High Risk"
        if f_high:
            return "Flood-Dominant"
        if h_high:
            return "Heat-Dominant"
        return "Lower Combined Risk"

    biv_colors = {
        "Compound High Risk": "#8e44ad",
        "Flood-Dominant": "#2980b9",
        "Heat-Dominant": "#d35400",
        "Lower Combined Risk": "#bdc3c7",
    }

    gdf["compound_category"] = gdf.apply(_bivariate_cat, axis=1)
    gdf["compound_color"] = gdf["compound_category"].map(biv_colors)
    gdf["combined_score"] = ((gdf["flood_R"] + gdf["heat_R"]) / 2.0).round(2)
    return gdf


def compute_metric_areas(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Ensure area_sqkm is computed in EPSG:32643 (UTM Zone 43N)."""
    out = gdf.copy()
    utm = out.to_crs(CRS_UTM_43N)
    out["area_sqkm"] = (utm.geometry.area / 1e6).round(3)
    return out


def extract_osm_water_and_green_points() -> Tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Extract real OSM lakes/waterbodies and parks/green spaces from cached osm_bengaluru.json."""
    osm_path = DATA_RAW_DIR / "osm_bengaluru.json"
    water_rows = []
    green_rows = []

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
                water_rows.append({"name": name, "type": tags.get("natural") or tags.get("waterway"), "geometry": Point(float(lon), float(lat))})
            elif tags.get("leisure") == "park" or tags.get("landuse") == "forest":
                green_rows.append({"name": name, "type": tags.get("leisure") or tags.get("landuse"), "geometry": Point(float(lon), float(lat))})

    water_gdf = gpd.GeoDataFrame(water_rows, crs=CRS_WGS84) if water_rows else gpd.GeoDataFrame(columns=["name", "type", "geometry"], crs=CRS_WGS84)
    green_gdf = gpd.GeoDataFrame(green_rows, crs=CRS_WGS84) if green_rows else gpd.GeoDataFrame(columns=["name", "type", "geometry"], crs=CRS_WGS84)
    return water_gdf, green_gdf
