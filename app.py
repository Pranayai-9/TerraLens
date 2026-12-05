"""TerraLens — Bengaluru Climate Risk Atlas (Streamlit Decision-Support Dashboard)."""

import json
import time

import folium
import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from src.climate_drivers import load_climate_drivers_context
from src.config import (
    BENGALURU_BBOX,
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    DATASET_PROVENANCE,
)
from src.gis.geometry import load_bengaluru_risk_gdf
from src.gis.map_view import render_gis_explorer
from src.recommendations import explain_location_risk

st.set_page_config(
    page_title="TerraLens — Bengaluru Climate Risk Atlas",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data():
    gdf = load_bengaluru_risk_gdf()
    daily_df = pd.read_csv(DATA_RAW_DIR / "bengaluru_climate_daily.csv", parse_dates=["date"])
    with open(DATA_PROCESSED_DIR / "validation_summary.json", "r", encoding="utf-8") as f:
        val_summary = json.load(f)
    with open(DATA_RAW_DIR / "bcap_reference.json", "r", encoding="utf-8") as f:
        bcap_ref = json.load(f)
    drivers = load_climate_drivers_context()
    return gdf, daily_df, val_summary, bcap_ref, drivers


def build_risk_folium_map(gdf: gpd.GeoDataFrame, score_col: str, cat_col: str, color_col: str, title: str):
    """Build an interactive Folium choropleth map for Bengaluru grid cells."""
    m = folium.Map(
        location=[BENGALURU_BBOX["center_lat"], BENGALURU_BBOX["center_lon"]],
        zoom_start=11,
        tiles="CartoDB positron",
    )

    def style_fn(feature):
        props = feature["properties"]
        return {
            "fillColor": props.get(color_col, "#95a5a6"),
            "color": "#2c3e50",
            "weight": 0.7,
            "fillOpacity": 0.68,
        }

    tooltip = folium.GeoJsonTooltip(
        fields=["cell_id", "cell_name", "zone", score_col, cat_col, "estimated_population"],
        aliases=["Cell ID:", "Area:", "Zone:", f"{title} Score:", "Category:", "Est. Population:"],
        localize=True,
    )

    folium.GeoJson(
        gdf.__geo_interface__,
        name=title,
        style_function=style_fn,
        tooltip=tooltip,
        highlight_function=lambda x: {"weight": 2.5, "color": "#000000", "fillOpacity": 0.85},
    ).add_to(m)

    return m


def render_location_details(row: pd.Series, hazard: str):
    """Render the explainable location details panel (H-E-V, top factors, rules, provenance)."""
    info = explain_location_risk(row, hazard=hazard)

    st.subheader(f"📍 {info['cell_name']}")
    st.caption(f"Cell ID: `{info['cell_id']}` | Zone: **{row['zone']}** | Area: {row['area_sqkm']} km² | Est. Pop: {int(row['estimated_population']):,}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Screening Index (R)", f"{info['score']:.1f}/100", info["category"])
    c2.metric("Hazard (H)", f"{info['H']:.1f}")
    c3.metric("Exposure (E)", f"{info['E']:.1f}")
    c4.metric("Vulnerability (V)", f"{info['V']:.1f}")

    st.info(info["explanation"])

    # Contributing factors horizontal bar chart
    st.markdown("**Major Risk Contributors (0–100 Normalised Indicators)**")
    ind_df = pd.DataFrame(info["all_indicators"]).sort_values("score", ascending=True)
    fig = px.bar(
        ind_df,
        x="score",
        y="label",
        orientation="h",
        range_x=[0, 100],
        color="score",
        color_continuous_scale="YlOrRd",
        height=300,
    )
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), showlegend=False, coloraxis_showscale=False, yaxis_title="", xaxis_title="Indicator Score (0-100)")
    st.plotly_chart(fig, use_container_width=True)

    # Rule-based adaptation recommendations
    st.markdown("**Suggested Adaptation Interventions (Rule-Based & Indicator-Traceable)**")
    for rec in info["recommendations"]:
        st.markdown(f"- **Trigger:** {rec['trigger']}  \n  **Action:** {rec['action']}")

    # Explicit Data Provenance & Resolution Transparency
    with st.expander("🔍 Data Provenance, Resolution & Limitations"):
        if hazard == "flood":
            keys = ["climate_historical", "elevation_dem", "infrastructure_lulc", "population_exposure"]
        else:
            keys = ["climate_historical", "infrastructure_lulc", "population_exposure"]
        for k in keys:
            p = DATASET_PROVENANCE[k]
            st.markdown(
                f"- **{p['name']}** (`{p['source']}`)  \n"
                f"  Resolution: `{p['spatial_resolution']}` | Coverage: `{p['temporal_coverage']}` | Type: `{p['value_type']}`  \n"
                f"  *Limitation:* {p['limitations']}"
            )


def main():
    t_load = time.perf_counter()
    gdf, daily_df, val_summary, bcap_ref, drivers = load_data()
    load_ms = round((time.perf_counter() - t_load) * 1000, 1)

    st.sidebar.title("🌍 TerraLens")
    st.sidebar.caption("Bengaluru Climate Risk Atlas")
    page = st.sidebar.radio(
        "Navigation",
        [
            "1. Climate Overview",
            "2. Flood Risk Explorer",
            "3. Heat Risk Explorer",
            "4. Climate Risk Comparison",
            "5. Adaptation & Validation",
            "6. Climate Drivers Monitor",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Screening Disclaimer**")
    st.sidebar.caption(
        "TerraLens is an explainable geospatial screening & decision-support prototype for Bengaluru, "
        "not a real-time disaster warning or hydrodynamic flood model."
    )
    st.sidebar.caption(f"Data loaded in {load_ms} ms | {len(gdf)} spatial units")

    # ------------------------------------------------------------------
    # PAGE 1: CLIMATE OVERVIEW
    # ------------------------------------------------------------------
    if page == "1. Climate Overview":
        st.title("Bengaluru Climate Risk Atlas — Overview")
        st.markdown(
            "An explainable, geospatial decision-support platform answering **where** urban flood and extreme-heat risks concentrate, "
            "**why** those locations are vulnerable, and **what** evidence-based adaptation actions to prioritise."
        )

        dist = val_summary["distributions"]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Spatial Units Analysed", f"{len(gdf)} cells", f"~{gdf['area_sqkm'].mean():.1f} km²/cell")
        k2.metric("Flood Hotspots (R >= 50)", f"{dist['flood_hotspot_cells']} cells", f"{dist['flood_hotspot_population']:,} est. pop")
        k3.metric("Heat Hotspots (R >= 50)", f"{dist['heat_hotspot_cells']} cells", f"{dist['heat_hotspot_population']:,} est. pop")
        k4.metric("Dual-Hazard Overlap", f"{dist['dual_hotspot_cells']} cells", "Flood & Heat >= 50")

        st.markdown("### Historical Climate Trends (ERA5, Bengaluru 2015–2025)")
        daily_df["year"] = daily_df["date"].dt.year
        annual = (
            daily_df.groupby("year")
            .agg(
                mean_temp_c=("temp_mean_c", "mean"),
                mean_tmax_c=("temp_max_c", "mean"),
                total_precip_mm=("precip_mm", "sum"),
                hot_days=("temp_max_c", lambda s: int((s >= 35.0).sum())),
                heavy_rain_days=("precip_mm", lambda s: int((s >= 30.0).sum())),
            )
            .reset_index()
        )
        baseline_temp = annual["mean_temp_c"].mean()
        baseline_rain = annual["total_precip_mm"].mean()
        annual["temp_anom_c"] = (annual["mean_temp_c"] - baseline_temp).round(2)
        annual["rain_anom_pct"] = ((annual["total_precip_mm"] - baseline_rain) / baseline_rain * 100.0).round(1)

        c1, c2 = st.columns(2)
        with c1:
            fig_t = px.bar(
                annual,
                x="year",
                y="temp_anom_c",
                color="temp_anom_c",
                color_continuous_scale="RdBu_r",
                title="Annual Mean Temperature Anomaly (°C vs 2015–2025 Mean)",
            )
            st.plotly_chart(fig_t, use_container_width=True)
        with c2:
            fig_r = px.bar(
                annual,
                x="year",
                y="rain_anom_pct",
                color="rain_anom_pct",
                color_continuous_scale="BrBG",
                title="Annual Rainfall Anomaly (% vs 2015–2025 Mean)",
            )
            st.plotly_chart(fig_r, use_container_width=True)

        st.markdown("### Authoritative Bengaluru Climate Context (BCAP & KSNDMC)")
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("KSNDMC Flood Events (2013–20)", f"{bcap_ref['historical_flood_events_2013_2020']:,}")
        b2.metric("BCAP Flood-Vulnerable Spots", f"{bcap_ref['flood_vulnerable_locations_identified']}")
        b3.metric("Warming Rate (since 1975)", f"+{bcap_ref['mean_temp_increase_per_decade_since_1975_c']} °C/decade")
        b4.metric("Urban-Rural Night LST Delta", f">{bcap_ref['urban_rural_nighttime_lst_diff_c']} °C")

    # ------------------------------------------------------------------
    # PAGE 2: FLOOD RISK EXPLORER
    # ------------------------------------------------------------------
    elif page == "2. Flood Risk Explorer":
        st.title("Urban Flood Risk Explorer (Pluvial Susceptibility GIS)")
        st.caption(
            "Note: This screening index identifies terrain, rainfall, exposure, and imperviousness susceptibility. "
            "It does not predict exact flood depth or inundation duration."
        )
        render_gis_explorer(gdf, default_hazard="flood", render_details_fn=render_location_details)

    # ------------------------------------------------------------------
    # PAGE 3: HEAT RISK EXPLORER
    # ------------------------------------------------------------------
    elif page == "3. Heat Risk Explorer":
        st.title("Urban Heat Risk Explorer (UHI & Exposure GIS)")
        st.caption(
            "Scientific note: Land Surface Temperature (LST proxy) measures surface warmth and differs from "
            "near-surface air temperature (2 m ERA5 Tmax); both are tracked separately in the Heat Hazard score."
        )
        render_gis_explorer(gdf, default_hazard="heat", render_details_fn=render_location_details)

    # ------------------------------------------------------------------
    # PAGE 4: CLIMATE RISK COMPARISON
    # ------------------------------------------------------------------
    elif page == "4. Climate Risk Comparison":
        st.title("Multi-Hazard & Location Comparison")

        fig_scatter = px.scatter(
            gdf,
            x="flood_R",
            y="heat_R",
            size="estimated_population",
            color="zone",
            hover_name="cell_name",
            hover_data=["cell_id", "flood_category", "heat_category"],
            title="Bengaluru Spatial Units: Flood Screening Score vs Heat Screening Score",
            labels={"flood_R": "Flood Screening Index (0-100)", "heat_R": "Heat Screening Index (0-100)"},
        )
        fig_scatter.add_hline(y=50, line_dash="dash", line_color="orange")
        fig_scatter.add_vline(x=50, line_dash="dash", line_color="blue")
        st.plotly_chart(fig_scatter, use_container_width=True)

        st.markdown("### Side-by-Side Neighbourhood Comparison")
        c1, c2 = st.columns(2)
        names = gdf["cell_id"].tolist()
        loc_a = c1.selectbox("Location A", names, index=0, format_func=lambda x: f"{x} — {gdf.loc[gdf['cell_id']==x,'cell_name'].values[0]}")
        loc_b = c2.selectbox("Location B", names, index=min(5, len(names) - 1), format_func=lambda x: f"{x} — {gdf.loc[gdf['cell_id']==x,'cell_name'].values[0]}")

        ra = gdf[gdf["cell_id"] == loc_a].iloc[0]
        rb = gdf[gdf["cell_id"] == loc_b].iloc[0]

        comp_df = pd.DataFrame({
            "Metric": ["Flood Score (R)", "Flood H", "Flood E", "Flood V", "Heat Score (R)", "Heat H", "Heat E", "Heat V"],
            ra["cell_name"]: [ra["flood_R"], ra["flood_H"], ra["flood_E"], ra["flood_V"], ra["heat_R"], ra["heat_H"], ra["heat_E"], ra["heat_V"]],
            rb["cell_name"]: [rb["flood_R"], rb["flood_H"], rb["flood_E"], rb["flood_V"], rb["heat_R"], rb["heat_H"], rb["heat_E"], rb["heat_V"]],
        })
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # PAGE 5: ADAPTATION & VALIDATION
    # ------------------------------------------------------------------
    elif page == "5. Adaptation & Validation":
        st.title("Adaptation Prioritisation, Validation & Data Quality")

        st.markdown("### Top Priority Multi-Hazard Hotspots")
        gdf["combined_priority"] = ((gdf["flood_R"] + gdf["heat_R"]) / 2.0).round(2)
        top_df = gdf.sort_values("combined_priority", ascending=False).head(15)[
            ["cell_id", "cell_name", "zone", "flood_R", "flood_category", "heat_R", "heat_category", "estimated_population", "combined_priority"]
        ]
        st.dataframe(top_df, use_container_width=True, hide_index=True)

        st.markdown("### 1. Analytical Validation against BCAP / KSNDMC Reference Locations")
        bv = val_summary["bcap_validation"]
        v1, v2, v3, v4 = st.columns(4)
        v1.metric("BCAP Flood Ref Mean Score", f"{bv['flood_ref_mean_score']:.1f}", f"vs {bv['flood_nonref_mean_score']:.1f} non-ref")
        v2.metric("Flood Top-35% Overlap", f"{bv['flood_top35_overlap_pct']}%")
        v3.metric("BCAP Heat Ref Mean Score", f"{bv['heat_ref_mean_score']:.1f}", f"vs {bv['heat_nonref_mean_score']:.1f} non-ref")
        v4.metric("Heat Ref Mean LST Proxy", f"{bv['heat_ref_mean_lst_c']:.1f}°C", f"vs {bv['heat_nonref_mean_lst_c']:.1f}°C non-ref")

        st.markdown("### 2. Weighting Sensitivity Analysis")
        sens_df = pd.DataFrame(val_summary["sensitivity_analysis"])
        st.dataframe(sens_df, use_container_width=True, hide_index=True)

        st.markdown("### 3. Data Quality & Provenance Register")
        dq = val_summary["data_quality"]
        st.write(
            f"**Spatial Units:** {dq['total_spatial_units']} | **CRS:** `{dq['crs']}` | "
            f"**Completeness:** {dq['completeness_pct']}% | **Missing Values:** {dq['missing_values_count']} | "
            f"**Pipeline Runtime:** {val_summary['pipeline_execution_seconds']} s"
        )
        prov_rows = [
            {
                "Dataset": v["name"],
                "Source": v["source"],
                "Resolution": v["spatial_resolution"],
                "Coverage": v["temporal_coverage"],
                "Type": v["value_type"],
                "Limitations": v["limitations"],
            }
            for v in DATASET_PROVENANCE.values()
        ]
        st.dataframe(pd.DataFrame(prov_rows), use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # PAGE 6: CLIMATE DRIVERS MONITOR
    # ------------------------------------------------------------------
    elif page == "6. Climate Drivers Monitor":
        st.title("Climate Drivers & Seasonal Risk Context (ENSO, IOD, MJO)")
        st.warning(
            "Scientific Boundary: Large-scale climate drivers (ENSO, IOD, MJO) provide seasonal regional context. "
            "They are deliberately kept separate from local neighbourhood risk scores."
        )

        d1, d2, d3, d4 = st.columns(4)
        d1.metric("ENSO (Niño 3.4)", f"{drivers['latest_nino34']:+.2f} °C", drivers["enso_state"])
        d2.metric("IOD (DMI)", f"{drivers['latest_dmi']:+.2f} °C", drivers["iod_state"])
        d3.metric("JJAS Rain–Niño3.4 Corr", f"{drivers['jjas_nino_corr']:+.3f}", "2015–2025 Bengaluru")
        d4.metric("MJO Context", "Intraseasonal", "20–60 day tropical wave")

        st.info(drivers["interpretation"])

        nino_recent = drivers["nino_df"].tail(120)
        dmi_recent = drivers["dmi_df"].tail(120)

        c1, c2 = st.columns(2)
        with c1:
            fig_nino = px.area(
                nino_recent,
                x="date",
                y="nino34_anom_c",
                title="NOAA Niño 3.4 SST Anomaly (Last 10 Years)",
                labels={"nino34_anom_c": "SST Anomaly (°C)"},
            )
            fig_nino.add_hline(y=0.5, line_dash="dash", line_color="red")
            fig_nino.add_hline(y=-0.5, line_dash="dash", line_color="blue")
            st.plotly_chart(fig_nino, use_container_width=True)
        with c2:
            fig_dmi = px.area(
                dmi_recent,
                x="date",
                y="dmi_c",
                title="NOAA Indian Ocean Dipole (DMI, Last 10 Years)",
                labels={"dmi_c": "DMI (°C)"},
            )
            fig_dmi.add_hline(y=0.4, line_dash="dash", line_color="orange")
            fig_dmi.add_hline(y=-0.4, line_dash="dash", line_color="teal")
            st.plotly_chart(fig_dmi, use_container_width=True)


if __name__ == "__main__":
    main()
