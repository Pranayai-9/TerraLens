"""Folium/Leaflet layer builders for TerraLens Bengaluru GIS maps."""

import folium
import geopandas as gpd
import pandas as pd

from src.config import BENGALURU_ANCHORS


def score_to_hex(val: float, palette: str = "risk") -> str:
    """Map a 0-100 score to a hex color for risk or diagnostic H/E/V layers."""
    if palette == "heat":
        if val >= 70:
            return "#bd0026"
        if val >= 50:
            return "#f03b20"
        if val >= 25:
            return "#fd8d3c"
        return "#fecc5c"
    if palette == "component":
        if val >= 70:
            return "#6a1b9a"
        if val >= 50:
            return "#ab47bc"
        if val >= 25:
            return "#ce93d8"
        return "#f3e5f5"
    # Default 4-tier screening palette
    if val >= 70:
        return "#e74c3c"
    if val >= 50:
        return "#e67e22"
    if val >= 25:
        return "#f1c40f"
    return "#2ecc71"


def add_hazard_geojson_layer(
    m: folium.Map,
    gdf: gpd.GeoDataFrame,
    layer_name: str,
    score_col: str,
    cat_col: str,
    color_col: str = None,
    palette: str = "risk",
    opacity: float = 0.72,
) -> folium.GeoJson:
    """Add an interactive GeoJSON choropleth layer with hover tooltip and highlight."""
    plot_gdf = gdf.copy()
    if color_col is None or color_col not in plot_gdf.columns:
        plot_gdf["_fill_hex"] = plot_gdf[score_col].apply(lambda v: score_to_hex(float(v), palette=palette))
        active_color_col = "_fill_hex"
    else:
        active_color_col = color_col

    def style_fn(feature):
        props = feature["properties"]
        fill = props.get(active_color_col, "#95a5a6")
        # Muted opacity for Lower Combined Risk in bivariate mode
        cell_op = opacity * 0.45 if props.get(cat_col) == "Lower Combined Risk" else opacity
        return {
            "fillColor": fill,
            "color": "#ffffff",
            "weight": 0.7,
            "opacity": 0.55,
            "fillOpacity": cell_op,
        }

    tooltip_fields = ["cell_id", "cell_name", "zone", score_col, cat_col, "estimated_population"]
    tooltip_aliases = ["Cell ID:", "Area:", "Zone:", f"{layer_name}:", "Tier:", "Est. Population:"]
    if cat_col == score_col:
        tooltip_fields = ["cell_id", "cell_name", "zone", score_col, "estimated_population"]
        tooltip_aliases = ["Cell ID:", "Area:", "Zone:", f"{layer_name}:", "Est. Population:"]

    gj = folium.GeoJson(
        plot_gdf.__geo_interface__,
        name=layer_name,
        style_function=style_fn,
        highlight_function=lambda x: {"weight": 2.5, "color": "#00f2fe", "fillOpacity": min(0.95, opacity + 0.15)},
        tooltip=folium.GeoJsonTooltip(
            fields=tooltip_fields,
            aliases=tooltip_aliases,
            localize=True,
            sticky=True,
        ),
    )
    gj.add_to(m)
    return gj


def add_bcap_validation_markers(m: folium.Map, gdf: gpd.GeoDataFrame) -> folium.FeatureGroup:
    """Add toggleable BCAP & KSNDMC ground-truth reference markers."""
    fg = folium.FeatureGroup(name="BCAP & KSNDMC Reference Anchors", show=True)

    for anchor in BENGALURU_ANCHORS:
        is_f = anchor["bcap_flood_ref"]
        is_h = anchor["bcap_heat_ref"]
        if not is_f and not is_h:
            continue

        # Find containing/nearest cell score
        dists = (gdf["center_lat"] - anchor["lat"]) ** 2 + (gdf["center_lon"] - anchor["lon"]) ** 2
        nearest = gdf.loc[dists.idxmin()]

        if is_f and is_h:
            color = "purple"
            icon = "exclamation-sign"
            ref_type = "BCAP Flood + High-LST Reference"
        elif is_f:
            color = "blue"
            icon = "tint"
            ref_type = "BCAP / KSNDMC Flood Reference"
        else:
            color = "red"
            icon = "fire"
            ref_type = "BCAP High-LST Heat Reference"

        popup_html = (
            f"<b>{anchor['name']}</b><br>"
            f"<i>{ref_type}</i><br>"
            f"Zone: {anchor['zone']}<br>"
            f"TerraLens Flood Score: <b>{nearest['flood_R']:.1f}</b> ({nearest['flood_category']})<br>"
            f"TerraLens Heat Score: <b>{nearest['heat_R']:.1f}</b> ({nearest['heat_category']})"
        )
        folium.Marker(
            location=[anchor["lat"], anchor["lon"]],
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=f"{anchor['name']} ({ref_type})",
            icon=folium.Icon(color=color, icon=icon, prefix="glyphicon"),
        ).add_to(fg)

    fg.add_to(m)
    return fg


def add_water_and_green_overlays(
    m: folium.Map,
    water_gdf: gpd.GeoDataFrame,
    green_gdf: gpd.GeoDataFrame,
    show_water: bool = False,
    show_green: bool = False,
) -> None:
    """Add OSM lakes/waterbodies and parks/green spaces as lightweight circle overlays."""
    if not water_gdf.empty:
        fg_w = folium.FeatureGroup(name="OSM Lakes & Waterways", show=show_water)
        for _, row in water_gdf.head(350).iterrows():
            folium.CircleMarker(
                location=[row.geometry.y, row.geometry.x],
                radius=4,
                color="#00b4d8",
                fill=True,
                fill_color="#00b4d8",
                fill_opacity=0.65,
                tooltip=f"Water: {row['name']} ({row['type']})",
            ).add_to(fg_w)
        fg_w.add_to(m)

    if not green_gdf.empty:
        fg_g = folium.FeatureGroup(name="OSM Parks & Green Cover", show=show_green)
        for _, row in green_gdf.head(400).iterrows():
            folium.CircleMarker(
                location=[row.geometry.y, row.geometry.x],
                radius=3.5,
                color="#2ecc71",
                fill=True,
                fill_color="#2ecc71",
                fill_opacity=0.6,
                tooltip=f"Green: {row['name']} ({row['type']})",
            ).add_to(fg_g)
        fg_g.add_to(m)
