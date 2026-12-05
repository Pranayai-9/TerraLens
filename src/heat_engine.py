"""Urban Heat Risk Screening Engine (IPCC Hazard-Exposure-Vulnerability)."""

from typing import Dict

import geopandas as gpd

from src.config import BASELINE_WEIGHTS
from src.flood_engine import classify_risk_score, minmax_0_100


def compute_heat_risk(
    grid: gpd.GeoDataFrame,
    weights: Dict[str, float] = None,
) -> gpd.GeoDataFrame:
    """Compute Heat Hazard (H), Exposure (E), Vulnerability (V), and Composite Screening Score (R)."""
    w = weights or BASELINE_WEIGHTS
    df = grid.copy()

    # Hazard (H): Summer LST proxy + hot days (>=35°C/yr) + mean Tmax
    df["h_ind_lst_summer"] = minmax_0_100(df["lst_summer_mean_c"])
    df["h_ind_hot_days"] = minmax_0_100(df["hot_days_ge35_per_yr"])
    df["h_ind_mean_tmax"] = minmax_0_100(df["mean_tmax_c"])

    df["heat_H"] = (
        0.50 * df["h_ind_lst_summer"]
        + 0.25 * df["h_ind_hot_days"]
        + 0.25 * df["h_ind_mean_tmax"]
    ).round(2)

    # Exposure (E): Population density + critical infrastructure (schools, hospitals)
    df["h_ind_pop_density"] = minmax_0_100(df["pop_density_per_sqkm"])
    df["h_ind_critical_infra"] = minmax_0_100(df["critical_infra_count"])

    df["heat_E"] = (
        0.70 * df["h_ind_pop_density"] + 0.30 * df["h_ind_critical_infra"]
    ).round(2)

    # Vulnerability (V): Low vegetation (inverted NDVI) + imperviousness + built-up hubs
    df["h_ind_low_ndvi"] = minmax_0_100(df["ndvi_proxy"], invert=True)
    df["h_ind_impervious"] = minmax_0_100(df["impervious_pct"])
    built_hub = df["osm_industrial_commercial_count"] + 0.5 * df["osm_residential_count"]
    df["h_ind_built_hub"] = minmax_0_100(built_hub)

    df["heat_V"] = (
        0.45 * df["h_ind_low_ndvi"]
        + 0.35 * df["h_ind_impervious"]
        + 0.20 * df["h_ind_built_hub"]
    ).round(2)

    # Composite Screening Index R
    df["heat_R"] = (
        w["H"] * df["heat_H"] + w["E"] * df["heat_E"] + w["V"] * df["heat_V"]
    ).round(2)

    cats = df["heat_R"].apply(classify_risk_score)
    df["heat_category"] = [c[0] for c in cats]
    df["heat_color"] = [c[1] for c in cats]

    return df
