"""Urban Flood Risk Screening Engine (IPCC Hazard-Exposure-Vulnerability)."""

from typing import Dict, Tuple

import geopandas as gpd
import numpy as np
import pandas as pd

from src.config import BASELINE_WEIGHTS, RISK_CATEGORIES


def minmax_0_100(series: pd.Series, invert: bool = False) -> pd.Series:
    """Scale numeric series to 0-100 using min-max normalization."""
    s = series.astype(float)
    s_min, s_max = float(s.min()), float(s.max())
    if np.isclose(s_max, s_min):
        scaled = pd.Series(50.0, index=s.index)
    else:
        scaled = 100.0 * (s - s_min) / (s_max - s_min)
    if invert:
        scaled = 100.0 - scaled
    return scaled.clip(0.0, 100.0).round(2)


def classify_risk_score(score: float) -> Tuple[str, str]:
    """Map 0-100 screening score to (category, hex_color)."""
    for low, high, label, color in RISK_CATEGORIES:
        if low <= score < high:
            return label, color
    return "High", "#e74c3c"


def compute_flood_risk(
    grid: gpd.GeoDataFrame,
    weights: Dict[str, float] = None,
) -> gpd.GeoDataFrame:
    """Compute Flood Hazard (H), Exposure (E), Vulnerability (V), and Composite Screening Score (R)."""
    w = weights or BASELINE_WEIGHTS
    df = grid.copy()

    # Hazard (H): extreme rainfall + heavy rain days + low-lying terrain + local topographic depression
    df["f_ind_extreme_rain"] = minmax_0_100(df["extreme_rain_p99_mm"])
    df["f_ind_heavy_rain_days"] = minmax_0_100(df["heavy_rain_days_per_yr"])
    df["f_ind_low_elevation"] = minmax_0_100(df["elevation_mean_m"], invert=True)
    df["f_ind_topo_depression"] = minmax_0_100(df["local_depression_m"])

    df["flood_H"] = (
        0.30 * df["f_ind_extreme_rain"]
        + 0.20 * df["f_ind_heavy_rain_days"]
        + 0.30 * df["f_ind_low_elevation"]
        + 0.20 * df["f_ind_topo_depression"]
    ).round(2)

    # Exposure (E): population density + critical infrastructure (hospitals, schools)
    df["f_ind_pop_density"] = minmax_0_100(df["pop_density_per_sqkm"])
    df["f_ind_critical_infra"] = minmax_0_100(df["critical_infra_count"])

    df["flood_E"] = (
        0.65 * df["f_ind_pop_density"] + 0.35 * df["f_ind_critical_infra"]
    ).round(2)

    # Vulnerability (V): impervious surface + drainage/water proximity stress + low green absorption
    df["f_ind_impervious"] = minmax_0_100(df["impervious_pct"])
    df["f_ind_low_ndvi"] = minmax_0_100(df["ndvi_proxy"], invert=True)
    df["f_ind_drain_density"] = minmax_0_100(df["osm_water_drain_count"])

    df["flood_V"] = (
        0.55 * df["f_ind_impervious"]
        + 0.25 * df["f_ind_low_ndvi"]
        + 0.20 * df["f_ind_drain_density"]
    ).round(2)

    # Composite Screening Index R
    df["flood_R"] = (
        w["H"] * df["flood_H"] + w["E"] * df["flood_E"] + w["V"] * df["flood_V"]
    ).round(2)

    cats = df["flood_R"].apply(classify_risk_score)
    df["flood_category"] = [c[0] for c in cats]
    df["flood_color"] = [c[1] for c in cats]

    return df
