"""Streamlit GIS Map View component with live H-E-V weight sliders and satellite split view."""

from typing import Callable

import geopandas as gpd
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from src.flood_engine import classify_risk_score
from src.gis.map_builder import build_bengaluru_climate_map, build_satellite_split_map


def _reweight_gdf(gdf: gpd.GeoDataFrame, w_h: float, w_e: float, w_v: float) -> gpd.GeoDataFrame:
    """Recompute flood_R, heat_R, and compound categories in real time from slider weights."""
    total = max(1e-6, w_h + w_e + w_v)
    wh, we, wv = w_h / total, w_e / total, w_v / total

    out = gdf.copy()
    out["flood_R"] = (wh * out["flood_H"] + we * out["flood_E"] + wv * out["flood_V"]).round(2)
    out["heat_R"] = (wh * out["heat_H"] + we * out["heat_E"] + wv * out["heat_V"]).round(2)

    fc = out["flood_R"].apply(classify_risk_score)
    out["flood_category"] = [c[0] for c in fc]
    out["flood_color"] = [c[1] for c in fc]

    hc = out["heat_R"].apply(classify_risk_score)
    out["heat_category"] = [c[0] for c in hc]
    out["heat_color"] = [c[1] for c in hc]

    out["combined_score"] = ((out["flood_R"] + out["heat_R"]) / 2.0).round(2)
    return out


def render_gis_explorer(
    gdf: gpd.GeoDataFrame,
    default_hazard: str,
    render_details_fn: Callable[[pd.Series, str], None],
) -> None:
    """Render 65/35 split GIS Map + Location Intelligence Panel with live H-E-V sliders."""
    with st.expander("⚖️ Custom H–E–V Index Weights (Live Modelling)", expanded=False):
        wc1, wc2, wc3 = st.columns(3)
        w_h = wc1.slider("Hazard (H) Weight", 0.0, 1.0, 0.50, 0.05, key=f"wh_{default_hazard}")
        w_e = wc2.slider("Exposure (E) Weight", 0.0, 1.0, 0.30, 0.05, key=f"we_{default_hazard}")
        w_v = wc3.slider("Vulnerability (V) Weight", 0.0, 1.0, 0.20, 0.05, key=f"wv_{default_hazard}")
        gdf = _reweight_gdf(gdf, w_h, w_e, w_v)

    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.2, 1.2, 1.2, 1.0])

    hazard_labels = {
        "flood": "Urban Flooding (Pluvial)",
        "heat": "Extreme Heat (UHI & Air Temp)",
        "compound": "Combined Multi-Hazard (Bivariate)",
    }
    hazard_keys = list(hazard_labels.keys())
    active_hazard = ctrl1.selectbox(
        "Hazard Mode",
        hazard_keys,
        index=hazard_keys.index(default_hazard),
        format_func=lambda k: hazard_labels[k],
        key=f"haz_{default_hazard}",
    )

    if active_hazard == "compound":
        layer_options = ["Bivariate Risk Overlap"]
    elif active_hazard == "heat":
        layer_options = ["Risk Index (R)", "LST Surface Heat", "Hazard (H)", "Exposure (E)", "Vulnerability (V)"]
    else:
        layer_options = ["Risk Index (R)", "Hazard (H)", "Exposure (E)", "Vulnerability (V)"]

    active_layer = ctrl2.selectbox("Diagnostic Layer", layer_options, key=f"lay_{default_hazard}")
    basemap = ctrl3.selectbox(
        "Base Map",
        [
            "Esri World Imagery (Satellite)",
            "CartoDB dark_matter",
            "CartoDB positron",
            "OpenStreetMap",
        ],
        key=f"bm_{default_hazard}",
    )
    opacity = ctrl4.slider("Layer Opacity", 0.2, 1.0, 0.72, 0.05, key=f"op_{default_hazard}")

    ov1, ov2, ov3, ov4, ov5 = st.columns([1.1, 1.0, 1.0, 1.0, 1.3])
    show_raster = ov1.checkbox("Continuous Raster", value=True, key=f"ras_{default_hazard}")
    show_bcap = ov2.checkbox("BCAP Pins", value=True, key=f"bcap_{default_hazard}")
    show_water = ov3.checkbox("OSM Lakes", value=(active_hazard == "flood"), key=f"wat_{default_hazard}")
    show_green = ov4.checkbox("OSM Parks", value=(active_hazard == "heat"), key=f"grn_{default_hazard}")
    split_mode = ov5.checkbox("Satellite Split View", value=False, key=f"split_{default_hazard}")

    if active_hazard == "compound":
        tier_col = "compound_category"
        all_tiers = ["Compound High Risk", "Flood-Dominant", "Heat-Dominant", "Lower Combined Risk"]
        score_col = "combined_score"
    elif active_hazard == "flood":
        tier_col = "flood_category"
        all_tiers = ["High", "Moderate-High", "Moderate", "Lower"]
        score_col = "flood_R"
    else:
        tier_col = "heat_category"
        all_tiers = ["High", "Moderate-High", "Moderate", "Lower"]
        score_col = "heat_R"

    selected_tiers = st.multiselect(
        "Filter Risk Tiers",
        all_tiers,
        default=all_tiers,
        key=f"tier_{default_hazard}",
    )
    filtered = gdf[gdf[tier_col].isin(selected_tiers)] if selected_tiers else gdf

    if split_mode and active_hazard in ("flood", "heat"):
        st.caption("Left: Satellite True Color (Esri World Imagery) | Right: Continuous Hazard / LST Raster Overlay")
        dm = build_satellite_split_map(filtered, active_hazard=active_hazard)
        st_folium(dm, width=None, height=600, key=f"splitmap_{default_hazard}_{active_hazard}")
        return

    col_map, col_detail = st.columns([1.85, 1.0])
    with col_map:
        m = build_bengaluru_climate_map(
            filtered,
            active_hazard=active_hazard,
            active_layer=active_layer,
            basemap=basemap,
            opacity=opacity,
            show_continuous_raster=show_raster,
            show_bcap_markers=show_bcap,
            show_water_overlay=show_water,
            show_green_overlay=show_green,
        )
        map_out = st_folium(
            m,
            width=None,
            height=600,
            returned_objects=["last_object_clicked_tooltip", "last_active_drawing"],
            key=f"map_{default_hazard}_{active_hazard}_{active_layer}_{show_raster}",
        )

        selected_id = None
        if map_out and map_out.get("last_object_clicked_tooltip"):
            tip = str(map_out["last_object_clicked_tooltip"])
            for cid in gdf["cell_id"]:
                if cid in tip:
                    selected_id = cid
                    break

    with col_detail:
        options = gdf.sort_values(score_col, ascending=False)["cell_id"].tolist()
        default_idx = options.index(selected_id) if selected_id in options else 0
        chosen_id = st.selectbox(
            "Selected Location (click map or choose)",
            options,
            index=default_idx,
            format_func=lambda cid: (
                f"{cid} — {gdf.loc[gdf['cell_id'] == cid, 'cell_name'].values[0]} "
                f"({gdf.loc[gdf['cell_id'] == cid, score_col].values[0]:.1f})"
            ),
            key=f"sel_{default_hazard}",
        )
        row = gdf[gdf["cell_id"] == chosen_id].iloc[0]
        detail_hazard = "flood" if active_hazard in ("flood", "compound") else "heat"
        render_details_fn(row, detail_hazard)
