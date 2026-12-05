"""Master Folium/Leaflet map builder for TerraLens — Bengaluru Climate Risk Atlas."""

from typing import Optional

import folium
from folium.plugins import DualMap, Fullscreen, MiniMap, MousePosition, Search
import geopandas as gpd

from src.config import BENGALURU_BBOX
from src.gis.geometry import extract_osm_water_and_green_points
from src.gis.layers import (
    add_bcap_validation_markers,
    add_hazard_geojson_layer,
    add_water_and_green_overlays,
)
from src.gis.raster_overlay import build_continuous_raster_uri


def _legend_html(mode: str) -> str:
    """Return a floating HTML/CSS legend matching the active hazard/layer mode."""
    if mode == "compound":
        items = [
            ("#8e44ad", "Compound High Risk (Flood & Heat >= 50)"),
            ("#2980b9", "Flood-Dominant (>= 50)"),
            ("#d35400", "Heat-Dominant (>= 50)"),
            ("#bdc3c7", "Lower Combined Risk (< 50)"),
        ]
        title = "Compound Multi-Hazard"
    elif mode == "component":
        items = [
            ("#6a1b9a", "70 – 100 (Very High)"),
            ("#ab47bc", "50 – 69 (Elevated)"),
            ("#ce93d8", "25 – 49 (Moderate)"),
            ("#f3e5f5", "0 – 24 (Lower)"),
        ]
        title = "Component Score (0–100)"
    else:
        items = [
            ("#e74c3c", "70 – 100 (High)"),
            ("#e67e22", "50 – 69 (Moderate-High)"),
            ("#f1c40f", "25 – 49 (Moderate)"),
            ("#2ecc71", "0 – 24 (Lower)"),
        ]
        title = "Screening Index (0–100)"

    rows = "".join(
        f'<div style="display:flex;align-items:center;margin:3px 0;">'
        f'<span style="display:inline-block;width:13px;height:13px;background:{c};'
        f'border:1px solid #fff;margin-right:7px;border-radius:2px;"></span>'
        f'<span style="font-size:11px;color:#ecf0f1;">{lbl}</span></div>'
        for c, lbl in items
    )
    return f"""
    <div style="position:fixed;bottom:24px;right:16px;z-index:9999;
                background:rgba(20,24,33,0.88);padding:10px 12px;border-radius:8px;
                border:1px solid rgba(255,255,255,0.18);box-shadow:0 4px 12px rgba(0,0,0,0.4);
                font-family:sans-serif;max-width:230px;">
        <div style="font-size:12px;font-weight:700;color:#ffffff;margin-bottom:6px;">{title}</div>
        {rows}
    </div>
    """


def build_bengaluru_climate_map(
    gdf: gpd.GeoDataFrame,
    active_hazard: str = "flood",
    active_layer: str = "Risk Index (R)",
    basemap: str = "Esri World Imagery (Satellite)",
    opacity: float = 0.72,
    show_continuous_raster: bool = True,
    show_bcap_markers: bool = True,
    show_water_overlay: bool = False,
    show_green_overlay: bool = False,
) -> folium.Map:
    """Build the interactive multi-layer Bengaluru GIS map with plugins and dynamic legend."""
    m = folium.Map(
        location=[BENGALURU_BBOX["center_lat"], BENGALURU_BBOX["center_lon"]],
        zoom_start=11,
        min_zoom=10,
        max_zoom=16,
        tiles=None,
    )

    # Base maps
    basemap_specs = [
        ("CartoDB dark_matter", "Dark Matter (High Contrast)", None),
        ("CartoDB positron", "Positron (Light / Print)", None),
        ("OpenStreetMap", "OpenStreetMap", None),
        (
            "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            "Esri World Imagery (Satellite)",
            "Tiles &copy; Esri",
        ),
    ]
    for tiles_arg, name, attr in basemap_specs:
        is_default = (tiles_arg == basemap) or (name == basemap)
        kwargs = {"tiles": tiles_arg, "name": name, "show": is_default}
        if attr:
            kwargs["attr"] = attr
        folium.TileLayer(**kwargs).add_to(m)

    # Determine active columns & legend mode
    legend_mode = "risk"
    if active_hazard == "compound":
        score_col = "combined_score"
        cat_col = "compound_category"
        color_col = "compound_color"
        layer_title = "Compound Multi-Hazard Risk"
        palette = "risk"
        legend_mode = "compound"
    elif active_hazard == "flood":
        layer_map = {
            "Risk Index (R)": ("flood_R", "flood_category", "flood_color", "Flood Screening Index", "risk", "risk"),
            "Hazard (H)": ("flood_H", "flood_H", None, "Flood Hazard (H)", "component", "component"),
            "Exposure (E)": ("flood_E", "flood_E", None, "Flood Exposure (E)", "component", "component"),
            "Vulnerability (V)": ("flood_V", "flood_V", None, "Flood Vulnerability (V)", "component", "component"),
        }
        score_col, cat_col, color_col, layer_title, palette, legend_mode = layer_map.get(
            active_layer, layer_map["Risk Index (R)"]
        )
    else:
        layer_map = {
            "Risk Index (R)": ("heat_R", "heat_category", "heat_color", "Heat Screening Index", "heat", "risk"),
            "Hazard (H)": ("heat_H", "heat_H", None, "Heat Hazard (H)", "component", "component"),
            "Exposure (E)": ("heat_E", "heat_E", None, "Heat Exposure (E)", "component", "component"),
            "Vulnerability (V)": ("heat_V", "heat_V", None, "Heat Vulnerability (V)", "component", "component"),
            "LST Surface Heat": ("h_ind_lst_summer", "lst_summer_mean_c", None, "Summer LST Proxy (0-100)", "heat", "risk"),
        }
        score_col, cat_col, color_col, layer_title, palette, legend_mode = layer_map.get(
            active_layer, layer_map["Risk Index (R)"]
        )

    if show_continuous_raster and active_hazard in ("flood", "heat"):
        cmap_choice = "thermal" if active_hazard == "heat" else "flood"
        raster_col = "lst_summer_mean_c" if (active_hazard == "heat" and active_layer == "LST Surface Heat") else score_col
        data_uri, bounds = build_continuous_raster_uri(gdf, raster_col, cmap_name=cmap_choice)
        folium.raster_layers.ImageOverlay(
            name=f"{layer_title} (Continuous Raster)",
            image=data_uri,
            bounds=bounds,
            opacity=opacity,
            interactive=False,
            zindex=2,
        ).add_to(m)

    primary_gj = add_hazard_geojson_layer(
        m,
        gdf,
        layer_name=layer_title,
        score_col=score_col,
        cat_col=cat_col,
        color_col=color_col,
        palette=palette,
        opacity=0.18 if (show_continuous_raster and active_hazard in ("flood", "heat")) else opacity,
    )

    # Overlays
    if show_bcap_markers:
        add_bcap_validation_markers(m, gdf)

    if show_water_overlay or show_green_overlay:
        water_gdf, green_gdf = extract_osm_water_and_green_points()
        add_water_and_green_overlays(
            m, water_gdf, green_gdf, show_water=show_water_overlay, show_green=show_green_overlay
        )

    # Cartographic Plugins
    Fullscreen(position="topleft").add_to(m)
    MiniMap(toggle_display=True, position="bottomleft").add_to(m)
    MousePosition(position="topright", prefix="Lat/Lon: ").add_to(m)
    Search(
        layer=primary_gj,
        geom_type="Polygon",
        placeholder="Search Bengaluru area...",
        collapsed=True,
        search_label="cell_name",
    ).add_to(m)

    folium.LayerControl(collapsed=True).add_to(m)
    m.get_root().html.add_child(folium.Element(_legend_html(legend_mode)))
    return m


def build_satellite_split_map(gdf: gpd.GeoDataFrame, active_hazard: str = "heat") -> DualMap:
    """Build side-by-side Satellite True Color (left) vs Continuous Hazard Raster (right)."""
    dm = DualMap(
        location=[BENGALURU_BBOX["center_lat"], BENGALURU_BBOX["center_lon"]],
        zoom_start=11,
        tiles=None,
    )
    esri_url = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    folium.TileLayer(tiles=esri_url, attr="Tiles &copy; Esri", name="Satellite True Color").add_to(dm.m1)
    folium.TileLayer(tiles=esri_url, attr="Tiles &copy; Esri", name="Satellite + Hazard").add_to(dm.m2)

    if active_hazard == "heat":
        uri, bounds = build_continuous_raster_uri(gdf, "lst_summer_mean_c", cmap_name="thermal")
        title = "Bengaluru Urban Heat Island (LST Proxy)"
        mode = "risk"
    else:
        uri, bounds = build_continuous_raster_uri(gdf, "flood_R", cmap_name="flood")
        title = "Bengaluru Flood Susceptibility"
        mode = "risk"

    folium.raster_layers.ImageOverlay(image=uri, bounds=bounds, opacity=0.78, name=title).add_to(dm.m2)
    dm.m2.get_root().html.add_child(folium.Element(_legend_html(mode)))
    return dm
