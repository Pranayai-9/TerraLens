"""Explainable risk attribution and rule-based adaptation recommendations."""

from typing import Any, Dict, List
import pandas as pd


FLOOD_INDICATOR_LABELS = {
    "f_ind_extreme_rain": "Extreme rainfall intensity (P99)",
    "f_ind_heavy_rain_days": "Heavy rainfall frequency (>=30 mm/day)",
    "f_ind_low_elevation": "Low-lying terrain elevation",
    "f_ind_topo_depression": "Local topographic depression / runoff accumulation",
    "f_ind_pop_density": "High residential population density",
    "f_ind_critical_infra": "Exposed hospitals & schools",
    "f_ind_impervious": "Extensive impervious / paved surface",
    "f_ind_low_ndvi": "Low vegetation / permeable cover",
    "f_ind_drain_density": "Drainage network / lake-channel stress",
}

HEAT_INDICATOR_LABELS = {
    "h_ind_lst_summer": "Elevated Land Surface Temperature (LST proxy)",
    "h_ind_hot_days": "Frequent hot days (>=35°C)",
    "h_ind_mean_tmax": "Elevated mean maximum air temperature",
    "h_ind_pop_density": "High population heat exposure",
    "h_ind_critical_infra": "Exposed schools & healthcare facilities",
    "h_ind_low_ndvi": "Limited vegetation / tree canopy (low NDVI)",
    "h_ind_impervious": "High heat-retaining impervious surface",
    "h_ind_built_hub": "Dense industrial / commercial / built-up cluster",
}


def explain_location_risk(row: pd.Series, hazard: str = "flood") -> Dict[str, Any]:
    """Return top contributing indicators, plain-English explanation, and rule-based interventions."""
    if hazard == "flood":
        labels = FLOOD_INDICATOR_LABELS
        score = float(row["flood_R"])
        h_val, e_val, v_val = float(row["flood_H"]), float(row["flood_E"]), float(row["flood_V"])
        cat = str(row["flood_category"])
    else:
        labels = HEAT_INDICATOR_LABELS
        score = float(row["heat_R"])
        h_val, e_val, v_val = float(row["heat_H"]), float(row["heat_E"]), float(row["heat_V"])
        cat = str(row["heat_category"])

    contrib = [
        {"indicator": k, "label": desc, "score": round(float(row[k]), 1)}
        for k, desc in labels.items()
        if k in row
    ]
    contrib.sort(key=lambda x: x["score"], reverse=True)
    top_factors = contrib[:4]

    # Plain-English explanation derived directly from top indicators
    top_names = ", ".join(f["label"].lower() for f in top_factors[:3])
    explanation = (
        f"{row['cell_name']} receives a {cat} {hazard} screening score ({score:.1f}/100; "
        f"H={h_val:.1f}, E={e_val:.1f}, V={v_val:.1f}), primarily driven by {top_names}."
    )

    # Rule-based, indicator-traceable adaptation recommendations
    recommendations: List[Dict[str, str]] = []

    if hazard == "flood":
        if row.get("f_ind_topo_depression", 0) >= 55 or row.get("f_ind_low_elevation", 0) >= 60:
            recommendations.append({
                "trigger": f"Low-lying terrain / topographic depression (H-terrain={max(row.get('f_ind_topo_depression', 0), row.get('f_ind_low_elevation', 0)):.0f}/100)",
                "action": "Audit stormwater drain capacity, desilt rajakaluves (primary storm drains), and protect natural lake-chain floodplains.",
            })
        if row.get("f_ind_impervious", 0) >= 60 or row.get("f_ind_low_ndvi", 0) >= 60:
            recommendations.append({
                "trigger": f"High impervious surface ({row.get('impervious_pct', 0):.0f}%) & low permeable cover",
                "action": "Install permeable pavements, roadside bioswales, and urban rain gardens to reduce peak surface runoff.",
            })
        if row.get("f_ind_pop_density", 0) >= 60 or row.get("f_ind_critical_infra", 0) >= 50:
            recommendations.append({
                "trigger": f"High population ({int(row.get('estimated_population', 0)):,}) & critical infrastructure exposure",
                "action": "Prioritise pre-monsoon ward emergency readiness, pump staging, and safe access routes to schools/hospitals.",
            })
        if row.get("f_ind_extreme_rain", 0) >= 60:
            recommendations.append({
                "trigger": f"Elevated extreme rainfall intensity (P99={row.get('extreme_rain_p99_mm', 0):.1f} mm/day)",
                "action": "Integrate ward-level cloudburst / intense-rainfall drainage buffers and retention ponds.",
            })
    else:
        if row.get("h_ind_lst_summer", 0) >= 60 or row.get("h_ind_low_ndvi", 0) >= 60:
            recommendations.append({
                "trigger": f"Elevated surface heat (LST proxy={row.get('lst_summer_mean_c', 0):.1f}°C) & low vegetation (NDVI={row.get('ndvi_proxy', 0):.2f})",
                "action": "Expand avenue tree canopy, pocket parks, and shaded pedestrian corridors to mitigate Urban Heat Island intensity.",
            })
        if row.get("h_ind_impervious", 0) >= 60 or row.get("h_ind_built_hub", 0) >= 55:
            recommendations.append({
                "trigger": f"Dense built-up / impervious surfaces ({row.get('impervious_pct', 0):.0f}%)",
                "action": "Promote cool-roof reflective coatings on industrial/commercial sheds and high-albedo street materials.",
            })
        if row.get("h_ind_pop_density", 0) >= 60 or row.get("h_ind_critical_infra", 0) >= 50:
            recommendations.append({
                "trigger": f"High exposed population ({int(row.get('estimated_population', 0)):,}) & vulnerable facilities",
                "action": "Establish accessible public cooling centres, shaded transit stops, and Heat Action Plan health advisories.",
            })

    # Multi-hazard overlap rule
    if float(row.get("flood_R", 0)) >= 50 and float(row.get("heat_R", 0)) >= 50:
        recommendations.append({
            "trigger": f"Overlapping multi-hazard hotspot (Flood={row['flood_R']:.1f}, Heat={row['heat_R']:.1f})",
            "action": "Prioritise integrated Blue-Green Infrastructure (lake rejuvenation + urban forestry) for co-benefits across flood & heat.",
        })

    if not recommendations:
        recommendations.append({
            "trigger": "Lower baseline screening score",
            "action": "Maintain existing green/blue buffers and monitor land-use change to prevent future risk escalation.",
        })

    return {
        "cell_id": row["cell_id"],
        "cell_name": row["cell_name"],
        "hazard": hazard,
        "score": score,
        "category": cat,
        "H": h_val,
        "E": e_val,
        "V": v_val,
        "top_factors": top_factors,
        "all_indicators": contrib,
        "explanation": explanation,
        "recommendations": recommendations,
    }
