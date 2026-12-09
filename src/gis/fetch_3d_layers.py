"""Fetch real Bengaluru administrative boundary and OSM 3D building footprints."""

import json
from pathlib import Path
import requests
from shapely.geometry import Polygon

from src.config import DATA_RAW_DIR

BOUNDARIES_DIR = DATA_RAW_DIR / "boundaries"
BOUNDARIES_DIR.mkdir(parents=True, exist_ok=True)


def fetch_bengaluru_boundary(force: bool = False) -> dict:
    """Fetch Bengaluru administrative boundary GeoJSON from OSM Nominatim."""
    out_path = BOUNDARIES_DIR / "bengaluru_boundary.geojson"
    if out_path.exists() and not force:
        with open(out_path, "r", encoding="utf-8") as f:
            return json.load(f)

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": "Bengaluru, Karnataka, India",
        "format": "geojson",
        "polygon_geojson": 1,
        "limit": 1,
    }
    headers = {"User-Agent": "TerraLens-Bengaluru-3D-Atlas/1.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return data


def fetch_central_3d_buildings(force: bool = False) -> dict:
    """Fetch OSM building footprints with levels/height in Central Bengaluru for 3D extrusion."""
    out_path = DATA_RAW_DIR / "osm_buildings_central.geojson"
    if out_path.exists() and not force:
        with open(out_path, "r", encoding="utf-8") as f:
            return json.load(f)

    # Central Bengaluru (Vidhana Soudha, Cubbon Park, MG Road, Shivajinagar, Majestic)
    bbox = "12.962,77.575,12.986,77.612"
    query = f"""
    [out:json][timeout:40];
    (
      way["building"]({bbox});
    );
    out body;
    >;
    out skel qt;
    """
    urls = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    headers = {"User-Agent": "TerraLens-Bengaluru-3D-Atlas/1.0", "Accept": "application/json"}

    raw = None
    for u in urls:
        try:
            r = requests.post(u, data={"data": query}, headers=headers, timeout=45)
            r.raise_for_status()
            raw = r.json()
            if raw.get("elements"):
                break
        except Exception:
            continue

    if not raw or not raw.get("elements"):
        fc = {"type": "FeatureCollection", "features": []}
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(fc, f)
        return fc

    nodes = {
        el["id"]: (el["lon"], el["lat"])
        for el in raw["elements"]
        if el["type"] == "node"
    }

    features = []
    for el in raw["elements"]:
        if el["type"] != "way" or "nodes" not in el:
            continue
        coords = [nodes[nid] for nid in el["nodes"] if nid in nodes]
        if len(coords) < 4:
            continue
        if coords[0] != coords[-1]:
            coords.append(coords[0])
        tags = el.get("tags", {})

        # Parse real height or building:levels; otherwise mark as estimated
        raw_h = tags.get("height")
        raw_lvl = tags.get("building:levels")
        height_source = "estimated_default"
        height_m = 10.0
        if raw_h:
            try:
                height_m = float(str(raw_h).replace("m", "").strip())
                height_source = "osm_height"
            except ValueError:
                pass
        elif raw_lvl:
            try:
                height_m = max(3.5, float(raw_lvl) * 3.5)
                height_source = "osm_levels_x3.5m"
            except ValueError:
                pass

        features.append(
            {
                "type": "Feature",
                "properties": {
                    "osm_id": el["id"],
                    "name": tags.get("name", ""),
                    "building": tags.get("building", "yes"),
                    "height_m": round(min(180.0, max(3.5, height_m)), 1),
                    "height_source": height_source,
                },
                "geometry": {"type": "Polygon", "coordinates": [coords]},
            }
        )
        if len(features) >= 3500:
            break

    fc = {"type": "FeatureCollection", "features": features}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(fc, f)
    return fc


if __name__ == "__main__":
    b = fetch_bengaluru_boundary()
    bld = fetch_central_3d_buildings()
    print("Boundary features:", len(b.get("features", [])))
    print("3D Building footprints:", len(bld.get("features", [])))
