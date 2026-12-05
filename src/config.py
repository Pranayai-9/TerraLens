"""Configuration, spatial bounds, weights, thresholds, and dataset provenance for TerraLens."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = ROOT_DIR / "data" / "raw"
DATA_PROCESSED_DIR = ROOT_DIR / "data" / "processed"

# Ensure directories exist
DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Bengaluru BBMP / Urban Pilot Bounding Box (WGS84)
BENGALURU_BBOX = {
    "min_lat": 12.8300,
    "max_lat": 13.1400,
    "min_lon": 77.4600,
    "max_lon": 77.7500,
    "center_lat": 12.9716,
    "center_lon": 77.5946,
}

# Spatial Grid Configuration (10 x 10 = 100 cells, ~3.2 km x 3.4 km per cell)
GRID_ROWS = 10
GRID_COLS = 10

# CRS Definitions
CRS_WGS84 = "EPSG:4326"
CRS_UTM_43N = "EPSG:32643"  # UTM Zone 43N for Bengaluru metric calculations

# Baseline IPCC H-E-V Composite Screening Weights (illustrative, sensitivity-tested)
BASELINE_WEIGHTS = {
    "H": 0.50,
    "E": 0.30,
    "V": 0.20,
}

# Risk Category Thresholds (0-100 screening index)
RISK_CATEGORIES = [
    (0, 25, "Lower", "#2ecc71"),
    (25, 50, "Moderate", "#f1c40f"),
    (50, 70, "Moderate-High", "#e67e22"),
    (70, 101, "High", "#e74c3c"),
]

# Major Bengaluru Neighbourhoods / Reference Anchors (for labelling grid cells & BCAP validation)
BENGALURU_ANCHORS = [
    {"name": "Peenya Industrial Area", "zone": "Dasarahalli / West", "lat": 13.0285, "lon": 77.5197, "bcap_heat_ref": True, "bcap_flood_ref": False},
    {"name": "Hebbal", "zone": "Yelahanka / North", "lat": 13.0354, "lon": 77.5988, "bcap_heat_ref": True, "bcap_flood_ref": True},
    {"name": "Nagarabhavi", "zone": "RR Nagar / West", "lat": 12.9592, "lon": 77.5082, "bcap_heat_ref": True, "bcap_flood_ref": False},
    {"name": "Chickpet / Majestic", "zone": "Central / West", "lat": 12.9698, "lon": 77.5750, "bcap_heat_ref": True, "bcap_flood_ref": True},
    {"name": "Koramangala", "zone": "South-East", "lat": 12.9352, "lon": 77.6245, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Bellandur", "zone": "Mahadevapura / East", "lat": 12.9279, "lon": 77.6762, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Varthur", "zone": "Mahadevapura / East", "lat": 12.9406, "lon": 77.7400, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Whitefield", "zone": "Mahadevapura / East", "lat": 12.9698, "lon": 77.7499, "bcap_heat_ref": True, "bcap_flood_ref": True},
    {"name": "Mahadevapura", "zone": "East", "lat": 12.9917, "lon": 77.6974, "bcap_heat_ref": True, "bcap_flood_ref": True},
    {"name": "Bommanahalli", "zone": "South", "lat": 12.9030, "lon": 77.6240, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Yelahanka", "zone": "North", "lat": 13.1007, "lon": 77.5963, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Jayanagar", "zone": "South", "lat": 12.9299, "lon": 77.5824, "bcap_heat_ref": False, "bcap_flood_ref": False},
    {"name": "Indiranagar", "zone": "East", "lat": 12.9784, "lon": 77.6408, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Electronic City", "zone": "South", "lat": 12.8452, "lon": 77.6602, "bcap_heat_ref": True, "bcap_flood_ref": True},
    {"name": "Kengeri", "zone": "RR Nagar / South-West", "lat": 12.9077, "lon": 77.4820, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "KR Puram", "zone": "East", "lat": 13.0012, "lon": 77.6961, "bcap_heat_ref": True, "bcap_flood_ref": True},
    {"name": "Bannerghatta / Hulimavu", "zone": "South", "lat": 12.8740, "lon": 77.5960, "bcap_heat_ref": False, "bcap_flood_ref": True},
    {"name": "Malleshwaram", "zone": "West", "lat": 13.0031, "lon": 77.5643, "bcap_heat_ref": False, "bcap_flood_ref": False},
]

# Dataset Provenance Registry
DATASET_PROVENANCE = {
    "climate_historical": {
        "name": "ERA5 / Open-Meteo Historical Reanalysis",
        "source": "ECMWF ERA5 / Open-Meteo Archive API",
        "spatial_resolution": "~9-25 km (ERA5 / ERA5-Land)",
        "temporal_coverage": "2015-01-01 to 2025-12-31",
        "value_type": "Modelled (Reanalysis)",
        "limitations": "Coarse atmospheric grid; captures synoptic/city-scale rainfall & temperature, not street-level microclimate.",
    },
    "elevation_dem": {
        "name": "Copernicus DEM / NASA SRTM Elevation",
        "source": "Open-Elevation / Open-Meteo Elevation API (SRTM/Copernicus 90m)",
        "spatial_resolution": "~90 m sampled to 3.2 km grid",
        "temporal_coverage": "Static terrain baseline",
        "value_type": "Observed (Satellite Radar)",
        "limitations": "Does not include sub-surface stormwater pipe capacity or recent micro-grading.",
    },
    "infrastructure_lulc": {
        "name": "OpenStreetMap Urban Features",
        "source": "OpenStreetMap Overpass API",
        "spatial_resolution": "Vector (building/road/park/waterway)",
        "temporal_coverage": "Current snapshot (2026)",
        "value_type": "Observed (Crowd-sourced)",
        "limitations": "Completeness varies across peripheral wards; used as exposure & green/blue cover proxy.",
    },
    "population_exposure": {
        "name": "Bengaluru Spatial Population Proxy",
        "source": "WorldPop / BBMP Ward Density Calibration",
        "spatial_resolution": "~100 m aggregated to grid",
        "temporal_coverage": "2020-2025 baseline",
        "value_type": "Modelled",
        "limitations": "Modelled residential density; daytime commuter population may be higher in commercial/industrial hubs.",
    },
    "climate_drivers": {
        "name": "NOAA CPC ENSO & IOD Indices",
        "source": "NOAA Physical Sciences Laboratory / CPC",
        "spatial_resolution": "Ocean basin indices (Niño 3.4, DMI)",
        "temporal_coverage": "1950-present (monthly)",
        "value_type": "Observed (Ocean-Atmosphere)",
        "limitations": "Large-scale seasonal drivers only; not deterministic predictors of Bengaluru neighbourhood weather.",
    },
    "bcap_reference": {
        "name": "Bengaluru Climate Action & Resilience Plan (BCAP) & KSNDMC",
        "source": "BBMP, WRI India, C40 Cities, KSNDMC",
        "spatial_resolution": "City / Vulnerable-location level",
        "temporal_coverage": "1975-2022 (climate), 2013-2020 (floods)",
        "value_type": "Observed / Published Assessment",
        "limitations": "Historical reference benchmark (1,167 flood events, 372 vulnerable spots) used for validation.",
    },
}
