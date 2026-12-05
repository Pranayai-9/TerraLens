"""Validation, BCAP reference comparison, sensitivity analysis, and performance metrics."""

from typing import Any, Dict, List

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.config import BASELINE_WEIGHTS
from src.flood_engine import compute_flood_risk
from src.heat_engine import compute_heat_risk


def evaluate_bcap_reference_agreement(df: gpd.GeoDataFrame) -> Dict[str, Any]:
    """Compare screening scores against BCAP/KSNDMC flood and high-LST reference anchors."""
    flood_ref = df[df["bcap_flood_ref"] == True]
    flood_non = df[df["bcap_flood_ref"] == False]

    heat_ref = df[df["bcap_heat_ref"] == True]
    heat_non = df[df["bcap_heat_ref"] == False]

    flood_top_thresh = float(df["flood_R"].quantile(0.65))
    heat_top_thresh = float(df["heat_R"].quantile(0.65))

    flood_overlap = float((flood_ref["flood_R"] >= flood_top_thresh).mean() * 100.0) if len(flood_ref) else 0.0
    heat_overlap = float((heat_ref["heat_R"] >= heat_top_thresh).mean() * 100.0) if len(heat_ref) else 0.0

    return {
        "flood_ref_cell_count": int(len(flood_ref)),
        "flood_ref_mean_score": round(float(flood_ref["flood_R"].mean()), 2) if len(flood_ref) else 0.0,
        "flood_nonref_mean_score": round(float(flood_non["flood_R"].mean()), 2) if len(flood_non) else 0.0,
        "flood_top35_overlap_pct": round(flood_overlap, 1),
        "heat_ref_cell_count": int(len(heat_ref)),
        "heat_ref_mean_score": round(float(heat_ref["heat_R"].mean()), 2) if len(heat_ref) else 0.0,
        "heat_nonref_mean_score": round(float(heat_non["heat_R"].mean()), 2) if len(heat_non) else 0.0,
        "heat_ref_mean_lst_c": round(float(heat_ref["lst_summer_mean_c"].mean()), 2) if len(heat_ref) else 0.0,
        "heat_nonref_mean_lst_c": round(float(heat_non["lst_summer_mean_c"].mean()), 2) if len(heat_non) else 0.0,
        "heat_top35_overlap_pct": round(heat_overlap, 1),
    }


def run_sensitivity_analysis(base_grid: gpd.GeoDataFrame) -> List[Dict[str, Any]]:
    """Test sensitivity of top-20 hotspot rankings across alternative (H, E, V) weight schemes."""
    schemes = {
        "Baseline (0.50 / 0.30 / 0.20)": BASELINE_WEIGHTS,
        "Equal (0.34 / 0.33 / 0.33)": {"H": 0.34, "E": 0.33, "V": 0.33},
        "Hazard-Heavy (0.60 / 0.25 / 0.15)": {"H": 0.60, "E": 0.25, "V": 0.15},
        "Exposure-Vuln (0.40 / 0.35 / 0.25)": {"H": 0.40, "E": 0.35, "V": 0.25},
    }

    base_flood = compute_flood_risk(base_grid, BASELINE_WEIGHTS)
    base_heat = compute_heat_risk(base_grid, BASELINE_WEIGHTS)
    base_f_top20 = set(base_flood.nlargest(20, "flood_R")["cell_id"])
    base_h_top20 = set(base_heat.nlargest(20, "heat_R")["cell_id"])

    results = []
    for name, w in schemes.items():
        f_df = compute_flood_risk(base_grid, w)
        h_df = compute_heat_risk(base_grid, w)

        f_corr, _ = spearmanr(base_flood["flood_R"], f_df["flood_R"])
        h_corr, _ = spearmanr(base_heat["heat_R"], h_df["heat_R"])

        f_top20 = set(f_df.nlargest(20, "flood_R")["cell_id"])
        h_top20 = set(h_df.nlargest(20, "heat_R")["cell_id"])

        results.append(
            {
                "scheme": name,
                "flood_spearman_r": round(float(f_corr), 4),
                "flood_top20_overlap_pct": round(100.0 * len(base_f_top20 & f_top20) / 20.0, 1),
                "heat_spearman_r": round(float(h_corr), 4),
                "heat_top20_overlap_pct": round(100.0 * len(base_h_top20 & h_top20) / 20.0, 1),
            }
        )
    return results


def summarize_risk_distributions(df: gpd.GeoDataFrame) -> Dict[str, Any]:
    """Summarize category counts and exposed population in Moderate-High / High hotspots."""
    flood_counts = df["flood_category"].value_counts().to_dict()
    heat_counts = df["heat_category"].value_counts().to_dict()

    flood_hot = df[df["flood_R"] >= 50.0]
    heat_hot = df[df["heat_R"] >= 50.0]
    dual_hot = df[(df["flood_R"] >= 50.0) & (df["heat_R"] >= 50.0)]

    return {
        "flood_category_counts": flood_counts,
        "heat_category_counts": heat_counts,
        "flood_hotspot_cells": int(len(flood_hot)),
        "flood_hotspot_population": int(flood_hot["estimated_population"].sum()),
        "heat_hotspot_cells": int(len(heat_hot)),
        "heat_hotspot_population": int(heat_hot["estimated_population"].sum()),
        "dual_hotspot_cells": int(len(dual_hot)),
        "total_estimated_population": int(df["estimated_population"].sum()),
    }
