"""End-to-end reproducible pipeline for TerraLens — Bengaluru Climate Risk Atlas."""

import json
import time
from typing import Any, Dict

from src.config import DATA_PROCESSED_DIR
from src.flood_engine import compute_flood_risk
from src.heat_engine import compute_heat_risk
from src.preprocessing import build_processed_grid
from src.validation import (
    evaluate_bcap_reference_agreement,
    run_sensitivity_analysis,
    summarize_risk_distributions,
)


def run_pipeline() -> Dict[str, Any]:
    """Execute preprocessing, flood & heat scoring, validation, and save processed outputs."""
    t0 = time.perf_counter()

    base_grid, quality_report = build_processed_grid()
    flood_grid = compute_flood_risk(base_grid)
    combined_grid = compute_heat_risk(flood_grid)

    # Save master GeoJSON and tabular CSV
    geojson_path = DATA_PROCESSED_DIR / "bengaluru_climate_risk.geojson"
    csv_path = DATA_PROCESSED_DIR / "bengaluru_climate_risk.csv"
    combined_grid.to_file(geojson_path, driver="GeoJSON")
    combined_grid.drop(columns=["geometry"]).to_csv(csv_path, index=False)

    # Validation & sensitivity
    bcap_eval = evaluate_bcap_reference_agreement(combined_grid)
    sensitivity = run_sensitivity_analysis(base_grid)
    distributions = summarize_risk_distributions(combined_grid)

    elapsed = round(time.perf_counter() - t0, 3)

    summary = {
        "pipeline_execution_seconds": elapsed,
        "data_quality": quality_report,
        "distributions": distributions,
        "bcap_validation": bcap_eval,
        "sensitivity_analysis": sensitivity,
    }

    with open(DATA_PROCESSED_DIR / "validation_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary


if __name__ == "__main__":
    res = run_pipeline()
    print(json.dumps(res, indent=2))
