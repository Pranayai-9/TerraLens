"""Property-based invariants and model-tuning tests for TerraLens."""

import geopandas as gpd
import numpy as np
import pandas as pd

from src.config import DATA_PROCESSED_DIR
from src.flood_engine import compute_flood_risk
from src.heat_engine import compute_heat_risk
from src.model_tuning import (
    evaluate_spatial_cv,
    fit_constrained_hev_weights,
    run_weight_tuning,
    select_calibration_target,
)

VALID_CATEGORIES = {"Lower", "Moderate", "Moderate-High", "High"}


def test_risk_score_invariants_across_random_weights():
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    rng = np.random.default_rng(42)

    for _ in range(10):
        raw = rng.dirichlet([1.0, 1.0, 1.0])
        w = {"H": float(raw[0]), "E": float(raw[1]), "V": float(raw[2])}

        f_df = compute_flood_risk(gdf, weights=w)
        h_df = compute_heat_risk(gdf, weights=w)

        assert f_df["flood_R"].between(0.0, 100.0).all()
        assert h_df["heat_R"].between(0.0, 100.0).all()
        assert set(f_df["flood_category"]).issubset(VALID_CATEGORIES)
        assert set(h_df["heat_category"]).issubset(VALID_CATEGORIES)


def test_hazard_monotonicity_invariant():
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    base_f = compute_flood_risk(gdf)
    perturbed = gdf.copy()
    perturbed.loc[perturbed.index[0], "extreme_rain_p99_mm"] = float(gdf["extreme_rain_p99_mm"].max()) + 20.0
    pert_f = compute_flood_risk(perturbed)
    assert float(pert_f.loc[0, "flood_H"]) >= float(base_f.loc[0, "flood_H"])


def test_constrained_weight_optimization_binary_and_continuous():
    gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    scored = compute_heat_risk(compute_flood_risk(gdf))

    w_bin = fit_constrained_hev_weights(
        scored, scored["bcap_flood_ref"].astype(int), hazard="flood", is_binary=True
    )
    assert abs(sum(w_bin.values()) - 1.0) < 1e-3
    assert all(0.05 <= v <= 0.85 for v in w_bin.values())

    # Continuous synthetic LST target
    cont_y = scored["lst_summer_mean_c"]
    w_cont = fit_constrained_hev_weights(scored, cont_y, hazard="heat", is_binary=False)
    assert abs(sum(w_cont.values()) - 1.0) < 1e-3
    assert all(0.05 <= v <= 0.85 for v in w_cont.values())


def test_spatial_cv_and_tuning_pipeline():
    report = run_weight_tuning(save_output=False)
    for hazard in ("flood", "heat"):
        sec = report[hazard]
        assert sec["n_spatial_folds"] >= 2
        assert abs(sum(sec["recommended_weights"].values()) - 1.0) < 1e-3
        assert "baseline_cv_metrics" in sec
        assert "tuned_cv_metrics" in sec
        assert "random_forest_cv_metrics" in sec
        imp_sum = sum(item["importance"] for item in sec["top_indicator_importances"])
        assert abs(imp_sum - 1.0) < 1e-2


def test_select_calibration_target_prefers_ground_truth():
    df = pd.DataFrame(
        {
            "bcap_flood_ref": [0, 1, 0],
            "bcap_heat_ref": [1, 0, 0],
            "gt_flood_incidents": [0.0, 12.0, 3.0],
        }
    )
    y_f, name_f, is_bin_f = select_calibration_target(df, "flood")
    assert name_f == "gt_flood_incidents"
    assert not is_bin_f
    assert list(y_f) == [0.0, 12.0, 3.0]

    y_h, name_h, is_bin_h = select_calibration_target(df, "heat")
    assert name_h == "bcap_heat_ref"
    assert is_bin_h
