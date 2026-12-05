"""Data ingestion module for TerraLens — Bengaluru Climate Risk Atlas.

Fetches real open datasets for Bengaluru:
1. ERA5 historical daily climate (Open-Meteo Archive API)
2. Copernicus DEM / SRTM elevation (Open-Meteo Elevation API)
3. OpenStreetMap urban exposure & green/blue features (Overpass API)
4. NOAA PSL Niño 3.4 (ENSO) & DMI (IOD) monthly climate driver indices
5. BCAP / KSNDMC Bengaluru reference benchmarks
"""

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import requests

from src.config import (
    BENGALURU_ANCHORS,
    BENGALURU_BBOX,
    DATA_RAW_DIR,
    GRID_COLS,
    GRID_ROWS,
)


def _generate_grid_centers(rows: int = GRID_ROWS, cols: int = GRID_COLS) -> List[Tuple[int, float, float]]:
    """Return list of (cell_id, lat, lon) for the Bengaluru spatial grid."""
    lats = np.linspace(BENGALURU_BBOX["min_lat"], BENGALURU_BBOX["max_lat"], rows + 1)
    lons = np.linspace(BENGALURU_BBOX["min_lon"], BENGALURU_BBOX["max_lon"], cols + 1)
    centers = []
    cid = 0
    for r in range(rows):
        lat_c = float((lats[r] + lats[r + 1]) / 2.0)
        for c in range(cols):
            lon_c = float((lons[c] + lons[c + 1]) / 2.0)
            centers.append((cid, lat_c, lon_c))
            cid += 1
    return centers


def fetch_bengaluru_climate_timeseries(
    start_date: str = "2015-01-01",
    end_date: str = "2025-12-31",
    force: bool = False,
) -> pd.DataFrame:
    """Fetch ERA5 historical daily climate data for Bengaluru city center."""
    out_path = DATA_RAW_DIR / "bengaluru_climate_daily.csv"
    if out_path.exists() and not force:
        return pd.read_csv(out_path, parse_dates=["date"])

    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": BENGALURU_BBOX["center_lat"],
        "longitude": BENGALURU_BBOX["center_lon"],
        "start_date": start_date,
        "end_date": end_date,
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "temperature_2m_mean",
            "precipitation_sum",
            "relative_humidity_2m_mean",
        ],
        "timezone": "Asia/Kolkata",
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    daily = resp.json()["daily"]
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(daily["time"]),
            "temp_max_c": daily["temperature_2m_max"],
            "temp_min_c": daily["temperature_2m_min"],
            "temp_mean_c": daily["temperature_2m_mean"],
            "precip_mm": daily["precipitation_sum"],
            "rh_mean_pct": daily["relative_humidity_2m_mean"],
        }
    )
    df.to_csv(out_path, index=False)
    return df


def fetch_bengaluru_spatial_climate(
    start_date: str = "2020-01-01",
    end_date: str = "2025-12-31",
    force: bool = False,
) -> pd.DataFrame:
    """Fetch ERA5 climate summaries across a 4x4 spatial sub-grid of Bengaluru in a single batched call."""
    out_path = DATA_RAW_DIR / "bengaluru_spatial_climate.csv"
    if out_path.exists() and not force:
        return pd.read_csv(out_path)

    lats = np.linspace(BENGALURU_BBOX["min_lat"] + 0.02, BENGALURU_BBOX["max_lat"] - 0.02, 4)
    lons = np.linspace(BENGALURU_BBOX["min_lon"] + 0.02, BENGALURU_BBOX["max_lon"] - 0.02, 4)
    coords = [(round(float(la), 4), round(float(lo), 4)) for la in lats for lo in lons]

    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": ",".join(str(c[0]) for c in coords),
        "longitude": ",".join(str(c[1]) for c in coords),
        "start_date": start_date,
        "end_date": end_date,
        "daily": ["temperature_2m_max", "temperature_2m_mean", "precipitation_sum"],
        "timezone": "Asia/Kolkata",
    }

    resp = None
    for attempt in range(4):
        resp = requests.get(url, params=params, timeout=60)
        if resp.status_code == 429:
            time.sleep(2.5 * (attempt + 1))
            continue
        resp.raise_for_status()
        break
    resp.raise_for_status()

    payload = resp.json()
    if isinstance(payload, dict):
        payload = [payload]

    records = []
    for idx, (item, (la, lo)) in enumerate(zip(payload, coords)):
        d = item["daily"]
        tmax = np.array(d["temperature_2m_max"], dtype=float)
        tmean = np.array(d["temperature_2m_mean"], dtype=float)
        pr = np.array(d["precipitation_sum"], dtype=float)
        years = max(1.0, len(pr) / 365.25)
        records.append(
            {
                "sample_id": idx,
                "lat": la,
                "lon": lo,
                "mean_annual_precip_mm": float(np.nansum(pr) / years),
                "heavy_rain_days_per_yr": float(np.nansum(pr >= 30.0) / years),
                "extreme_rain_p99_mm": float(np.nanpercentile(pr, 99)),
                "mean_tmax_c": float(np.nanmean(tmax)),
                "hot_days_ge35_per_yr": float(np.nansum(tmax >= 35.0) / years),
                "mean_temp_c": float(np.nanmean(tmean)),
            }
        )

    df = pd.DataFrame(records)
    df.to_csv(out_path, index=False)
    return df


def fetch_bengaluru_elevation(force: bool = False) -> pd.DataFrame:
    """Fetch Copernicus/SRTM elevation (m) for a dense 20x20 Bengaluru sampling grid."""
    out_path = DATA_RAW_DIR / "bengaluru_elevation_grid.csv"
    if out_path.exists() and not force:
        return pd.read_csv(out_path)

    lats = np.linspace(BENGALURU_BBOX["min_lat"], BENGALURU_BBOX["max_lat"], 20)
    lons = np.linspace(BENGALURU_BBOX["min_lon"], BENGALURU_BBOX["max_lon"], 20)
    pts = [(round(float(la), 5), round(float(lo), 5)) for la in lats for lo in lons]

    url = "https://api.open-meteo.com/v1/elevation"
    elevations: List[float] = []
    batch_size = 100
    for i in range(0, len(pts), batch_size):
        batch = pts[i : i + batch_size]
        lat_str = ",".join(str(p[0]) for p in batch)
        lon_str = ",".join(str(p[1]) for p in batch)
        resp = requests.get(url, params={"latitude": lat_str, "longitude": lon_str}, timeout=30)
        resp.raise_for_status()
        elevations.extend(resp.json()["elevation"])
        time.sleep(0.1)

    df = pd.DataFrame(
        {
            "lat": [p[0] for p in pts],
            "lon": [p[1] for p in pts],
            "elevation_m": elevations,
        }
    )
    df.to_csv(out_path, index=False)
    return df


def fetch_bengaluru_osm_features(force: bool = False) -> Dict[str, Any]:
    """Fetch OpenStreetMap hospitals, schools, parks, waterbodies & industrial zones in Bengaluru."""
    out_path = DATA_RAW_DIR / "osm_bengaluru.json"
    if out_path.exists() and not force:
        with open(out_path, "r", encoding="utf-8") as f:
            return json.load(f)

    bbox_str = (
        f"{BENGALURU_BBOX['min_lat']},{BENGALURU_BBOX['min_lon']},"
        f"{BENGALURU_BBOX['max_lat']},{BENGALURU_BBOX['max_lon']}"
    )
    query = f"""
    [out:json][timeout:30];
    (
      node["amenity"~"^(hospital|school)$"]({bbox_str});
      way["leisure"="park"]({bbox_str});
      way["natural"="water"]({bbox_str});
      way["landuse"="industrial"]({bbox_str});
    );
    out center tags;
    """
    urls = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    headers = {
        "User-Agent": "TerraLens-Bengaluru-Climate-Risk/1.0 (academic-project)",
        "Accept": "application/json",
    }
    last_err = ""
    for url in urls:
        try:
            resp = requests.post(url, data={"data": query}, headers=headers, timeout=45)
            resp.raise_for_status()
            data = resp.json()
            if data.get("elements"):
                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                return data
        except Exception as exc:
            last_err = str(exc)
            continue
    fallback = {"elements": [], "error": last_err, "fetched_at": datetime.now(timezone.utc).isoformat()}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(fallback, f)
    return fallback


def _parse_noaa_matrix_table(text: str, start_year_min: int = 1950) -> pd.DataFrame:
    """Parse NOAA PSL space-separated Year x 12-Month matrix format into tidy DataFrame."""
    rows = []
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) == 13:
            try:
                year = int(parts[0])
            except ValueError:
                continue
            if year < start_year_min or year > 2030:
                continue
            for m_idx, val_str in enumerate(parts[1:], start=1):
                val = float(val_str)
                if val <= -90.0 or val >= 90.0:
                    continue
                rows.append({"year": year, "month": m_idx, "date": f"{year}-{m_idx:02d}-01", "value": val})
    df = pd.DataFrame(rows)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df


def fetch_climate_drivers(force: bool = False) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Fetch NOAA PSL Niño 3.4 anomaly and Indian Ocean Dipole (DMI) monthly indices."""
    nino_path = DATA_RAW_DIR / "noaa_nino34.csv"
    dmi_path = DATA_RAW_DIR / "noaa_iod_dmi.csv"

    if nino_path.exists() and dmi_path.exists() and not force:
        return pd.read_csv(nino_path, parse_dates=["date"]), pd.read_csv(dmi_path, parse_dates=["date"])

    nino_url = "https://psl.noaa.gov/data/correlation/nina34.anom.data"
    dmi_url = "https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data"

    nino_resp = requests.get(nino_url, timeout=30)
    nino_resp.raise_for_status()
    nino_df = _parse_noaa_matrix_table(nino_resp.text)
    nino_df.rename(columns={"value": "nino34_anom_c"}, inplace=True)
    nino_df.to_csv(nino_path, index=False)

    dmi_resp = requests.get(dmi_url, timeout=30)
    dmi_resp.raise_for_status()
    dmi_df = _parse_noaa_matrix_table(dmi_resp.text)
    dmi_df.rename(columns={"value": "dmi_c"}, inplace=True)
    dmi_df.to_csv(dmi_path, index=False)

    return nino_df, dmi_df


def save_bcap_reference() -> Dict[str, Any]:
    """Save authoritative BCAP & KSNDMC reference benchmarks for Bengaluru validation."""
    out_path = DATA_RAW_DIR / "bcap_reference.json"
    ref = {
        "source": "Bengaluru Climate Action and Resilience Plan (BCAP, BBMP/WRI/C40) & KSNDMC",
        "historical_flood_events_2013_2020": 1167,
        "flood_vulnerable_locations_identified": 372,
        "mean_temp_increase_per_decade_since_1975_c": 0.23,
        "annual_heat_or_severe_heatwave_days_1975_2022": 60,
        "urban_rural_nighttime_lst_diff_c": 1.5,
        "high_lst_reference_areas": ["Peenya Industrial Area", "Hebbal", "Nagarabhavi", "Chickpet / Majestic"],
        "flood_reference_areas": [
            "Hebbal", "Chickpet / Majestic", "Koramangala", "Bellandur", "Varthur",
            "Whitefield", "Mahadevapura", "Bommanahalli", "Yelahanka", "Indiranagar",
            "Electronic City", "Kengeri", "KR Puram", "Bannerghatta / Hulimavu"
        ],
        "anchors": BENGALURU_ANCHORS,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(ref, f, indent=2)
    return ref


def ingest_all(force: bool = False) -> Dict[str, Any]:
    """Run all Bengaluru dataset ingestion steps and return summary statistics."""
    t0 = time.perf_counter()
    daily_df = fetch_bengaluru_climate_timeseries(force=force)
    spatial_df = fetch_bengaluru_spatial_climate(force=force)
    elev_df = fetch_bengaluru_elevation(force=force)
    osm_data = fetch_bengaluru_osm_features(force=force)
    nino_df, dmi_df = fetch_climate_drivers(force=force)
    bcap_ref = save_bcap_reference()
    elapsed = round(time.perf_counter() - t0, 2)

    return {
        "daily_climate_rows": len(daily_df),
        "spatial_climate_points": len(spatial_df),
        "elevation_points": len(elev_df),
        "osm_elements": len(osm_data.get("elements", [])),
        "nino34_months": len(nino_df),
        "dmi_months": len(dmi_df),
        "bcap_anchors": len(bcap_ref["anchors"]),
        "ingestion_seconds": elapsed,
    }


if __name__ == "__main__":
    summary = ingest_all()
    print(json.dumps(summary, indent=2))
