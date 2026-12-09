"""Model weight training, constrained optimization, and spatial cross-validation for TerraLens."""

import json
from typing import Any, Dict, List, Literal, Optional, Tuple

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold

from src.config import BASELINE_WEIGHTS, DATA_PROCESSED_DIR
from src.flood_engine import compute_flood_risk
from src.ground_truth_ingestion import load_ground_truth_targets
from src.heat_engine import compute_heat_risk

FLOOD_INDICATOR_COLS = [
    "f_ind_extreme_rain",
    "f_ind_heavy_rain_days",
    "f_ind_low_elevation",
    "f_ind_topo_depression",
    "f_ind_pop_density",
    "f_ind_critical_infra",
    "f_ind_impervious",
    "f_ind_low_ndvi",
    "f_ind_drain_density",
]

HEAT_INDICATOR_COLS = [
    "h_ind_lst_summer",
    "h_ind_hot_days",
    "h_ind_mean_tmax",
    "h_ind_pop_density",
    "h_ind_critical_infra",
    "h_ind_low_ndvi",
    "h_ind_impervious",
    "h_ind_built_hub",
]


def select_calibration_target(
    targets_df: pd.DataFrame,
    hazard: Literal["flood", "heat"],
) -> Tuple[pd.Series, str, bool]:
    """Select the best available calibration target (real incident/satellite data or BCAP anchors).

    Returns:
        (target_series, target_name, is_binary)
    """
    if hazard == "flood":
        for col in ("gt_flood_incidents", "gt_bbmp_complaints"):
            if col in targets_df.columns and targets_df[col].nunique() > 1:
                return targets_df[col].astype(float), col, False
        return targets_df["bcap_flood_ref"].astype(int), "bcap_flood_ref", True

    for col in ("gt_heat_health_cases", "gt_satellite_lst_c"):
        if col in targets_df.columns and targets_df[col].nunique() > 1:
            return targets_df[col].astype(float), col, False
    return targets_df["bcap_heat_ref"].astype(int), "bcap_heat_ref", True


def fit_constrained_hev_weights(
    df: pd.DataFrame,
    y: pd.Series,
    hazard: Literal["flood", "heat"],
    is_binary: bool = True,
    reg_lambda: float = 0.05,
    min_weight: float = 0.05,
    max_weight: float = 0.85,
) -> Dict[str, float]:
    """Optimize (H, E, V) weights with SLSQP subject to w_i in [min_weight, max_weight], sum(w)=1."""
    prefix = "flood" if hazard == "flood" else "heat"
    H = df[f"{prefix}_H"].to_numpy(dtype=float) / 100.0
    E = df[f"{prefix}_E"].to_numpy(dtype=float) / 100.0
    V = df[f"{prefix}_V"].to_numpy(dtype=float) / 100.0
    y_arr = y.to_numpy(dtype=float)
    w0 = np.array([BASELINE_WEIGHTS["H"], BASELINE_WEIGHTS["E"], BASELINE_WEIGHTS["V"]], dtype=float)

    if len(np.unique(y_arr)) < 2:
        return dict(BASELINE_WEIGHTS)

    if not is_binary:
        y_min, y_max = float(np.nanmin(y_arr)), float(np.nanmax(y_arr))
        y_norm = (y_arr - y_min) / (y_max - y_min) if not np.isclose(y_max, y_min) else np.zeros_like(y_arr)
        valid = ~np.isnan(y_norm)

        def loss_cont(w: np.ndarray) -> float:
            pred = w[0] * H[valid] + w[1] * E[valid] + w[2] * V[valid]
            mse = float(np.mean((pred - y_norm[valid]) ** 2))
            reg = reg_lambda * float(np.sum((w - w0) ** 2))
            return mse + reg

        objective = loss_cont
    else:
        def loss_bin(w: np.ndarray) -> float:
            score = w[0] * H + w[1] * E + w[2] * V
            # Calibrated logistic mapping centered at median risk score
            logit = 6.0 * (score - float(np.mean(score)))
            prob = np.clip(1.0 / (1.0 + np.exp(-logit)), 1e-6, 1.0 - 1e-6)
            bce = -float(np.mean(y_arr * np.log(prob) + (1.0 - y_arr) * np.log(1.0 - prob)))
            reg = reg_lambda * float(np.sum((w - w0) ** 2))
            return bce + reg

        objective = loss_bin

    res = minimize(
        objective,
        x0=w0,
        method="SLSQP",
        bounds=[(min_weight, max_weight)] * 3,
        constraints=[{"type": "eq", "fun": lambda w: float(np.sum(w) - 1.0)}],
        options={"ftol": 1e-8, "maxiter": 200},
    )

    w_opt = res.x if res.success else w0
    w_opt = np.clip(w_opt, min_weight, max_weight)
    w_opt = w_opt / float(np.sum(w_opt))
    return {
        "H": round(float(w_opt[0]), 4),
        "E": round(float(w_opt[1]), 4),
        "V": round(float(w_opt[2]), 4),
    }


def _score_predictions(y_true: np.ndarray, y_score: np.ndarray, is_binary: bool) -> Dict[str, float]:
    """Compute ranking and calibration metrics for binary or continuous targets."""
    if is_binary and len(np.unique(y_true)) == 2:
        auc = float(roc_auc_score(y_true, y_score))
        top20_thresh = float(np.quantile(y_score, 0.80))
        top20_recall = float(np.mean(y_score[y_true == 1] >= top20_thresh))
        prob = np.clip(y_score / 100.0, 0.0, 1.0)
        brier = float(brier_score_loss(y_true, prob))
        return {
            "roc_auc": round(auc, 4),
            "top20_recall": round(top20_recall, 4),
            "brier_score": round(brier, 4),
        }

    valid = ~np.isnan(y_true)
    if valid.sum() >= 3 and len(np.unique(y_true[valid])) > 1:
        rho, _ = spearmanr(y_true[valid], y_score[valid])
        return {"spearman_r": round(float(rho), 4)}
    return {}


def evaluate_spatial_cv(
    df: pd.DataFrame,
    y: pd.Series,
    hazard: Literal["flood", "heat"],
    is_binary: bool = True,
    n_splits: int = 4,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Evaluate Baseline H-E-V, Tuned H-E-V, and RandomForest using Spatial GroupKFold by zone."""
    groups = df["zone"].astype(str).to_numpy()
    unique_groups = len(np.unique(groups))
    splits = min(n_splits, unique_groups)
    gkf = GroupKFold(n_splits=splits)

    ind_cols = FLOOD_INDICATOR_COLS if hazard == "flood" else HEAT_INDICATOR_COLS
    prefix = "flood" if hazard == "flood" else "heat"
    X = df[ind_cols].to_numpy(dtype=float)
    y_arr = y.to_numpy(dtype=float)

    oof_base = np.zeros(len(df), dtype=float)
    oof_tuned = np.zeros(len(df), dtype=float)
    oof_rf = np.zeros(len(df), dtype=float)
    fold_weights: List[Dict[str, float]] = []

    for train_idx, test_idx in gkf.split(X, y_arr, groups):
        train_df = df.iloc[train_idx]
        test_df = df.iloc[test_idx]
        y_train = y.iloc[train_idx]

        # 1. Baseline H-E-V
        oof_base[test_idx] = (
            BASELINE_WEIGHTS["H"] * test_df[f"{prefix}_H"]
            + BASELINE_WEIGHTS["E"] * test_df[f"{prefix}_E"]
            + BASELINE_WEIGHTS["V"] * test_df[f"{prefix}_V"]
        ).to_numpy(dtype=float)

        # 2. Constrained Tuned H-E-V (fit ONLY on training folds)
        w_fold = fit_constrained_hev_weights(train_df, y_train, hazard=hazard, is_binary=is_binary)
        fold_weights.append(w_fold)
        oof_tuned[test_idx] = (
            w_fold["H"] * test_df[f"{prefix}_H"]
            + w_fold["E"] * test_df[f"{prefix}_E"]
            + w_fold["V"] * test_df[f"{prefix}_V"]
        ).to_numpy(dtype=float)

        # 3. Non-linear Random Forest benchmark
        if is_binary and len(np.unique(y_train)) == 2:
            rf = RandomForestClassifier(
                n_estimators=120, max_depth=4, min_samples_leaf=3, random_state=random_state
            )
            rf.fit(X[train_idx], y_arr[train_idx])
            oof_rf[test_idx] = rf.predict_proba(X[test_idx])[:, 1] * 100.0
        elif not is_binary and len(np.unique(y_train)) > 1:
            rf_reg = RandomForestRegressor(
                n_estimators=120, max_depth=4, min_samples_leaf=3, random_state=random_state
            )
            rf_reg.fit(X[train_idx], y_arr[train_idx])
            oof_rf[test_idx] = rf_reg.predict(X[test_idx])
        else:
            oof_rf[test_idx] = oof_base[test_idx]

    # Full-dataset RandomForest feature importances for explainability insight
    if is_binary and len(np.unique(y_arr)) == 2:
        rf_full = RandomForestClassifier(
            n_estimators=150, max_depth=4, min_samples_leaf=3, random_state=random_state
        )
        rf_full.fit(X, y_arr)
        importances = rf_full.feature_importances_
    elif not is_binary and len(np.unique(y_arr)) > 1:
        rf_full = RandomForestRegressor(
            n_estimators=150, max_depth=4, min_samples_leaf=3, random_state=random_state
        )
        rf_full.fit(X, y_arr)
        importances = rf_full.feature_importances_
    else:
        importances = np.ones(len(ind_cols)) / len(ind_cols)

    mean_weights = {
        k: round(float(np.mean([fw[k] for fw in fold_weights])), 4)
        for k in ("H", "E", "V")
    }
    # Re-normalize mean_weights to exact sum 1.0
    total_w = sum(mean_weights.values())
    if total_w > 0:
        mean_weights = {k: round(v / total_w, 4) for k, v in mean_weights.items()}

    ranked_features = sorted(
        [
            {"indicator": col, "importance": round(float(imp), 4)}
            for col, imp in zip(ind_cols, importances)
        ],
        key=lambda d: d["importance"],
        reverse=True,
    )

    return {
        "n_spatial_folds": splits,
        "recommended_weights": mean_weights,
        "baseline_cv_metrics": _score_predictions(y_arr, oof_base, is_binary),
        "tuned_cv_metrics": _score_predictions(y_arr, oof_tuned, is_binary),
        "random_forest_cv_metrics": _score_predictions(y_arr, oof_rf, is_binary),
        "top_indicator_importances": ranked_features,
    }


def run_weight_tuning(
    grid_gdf: Optional[gpd.GeoDataFrame] = None,
    save_output: bool = True,
) -> Dict[str, Any]:
    """Run end-to-end ground-truth loading, constrained weight tuning, and spatial CV."""
    if grid_gdf is None:
        raw_gdf = gpd.read_file(DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson")
    else:
        raw_gdf = grid_gdf.copy()

    scored_df = compute_heat_risk(compute_flood_risk(raw_gdf))
    targets_df, gt_status = load_ground_truth_targets(scored_df)

    flood_y, flood_target_name, flood_binary = select_calibration_target(targets_df, "flood")
    heat_y, heat_target_name, heat_binary = select_calibration_target(targets_df, "heat")

    flood_cv = evaluate_spatial_cv(scored_df, flood_y, hazard="flood", is_binary=flood_binary)
    heat_cv = evaluate_spatial_cv(scored_df, heat_y, hazard="heat", is_binary=heat_binary)

    report = {
        "ground_truth_status": gt_status,
        "baseline_weights": BASELINE_WEIGHTS,
        "flood": {
            "target": flood_target_name,
            "is_binary": flood_binary,
            **flood_cv,
        },
        "heat": {
            "target": heat_target_name,
            "is_binary": heat_binary,
            **heat_cv,
        },
    }

    if save_output:
        out_path = DATA_PROCESSED_DIR / "tuned_weights.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    return report


if __name__ == "__main__":
    print(json.dumps(run_weight_tuning(), indent=2))
