"""Generate smooth continuous raster PNG overlays (LST & Flood Susceptibility) for Folium ImageOverlay."""

import io
import base64
from typing import Tuple

import geopandas as gpd
import numpy as np
from matplotlib import cm
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
from scipy.interpolate import griddata

from src.config import BENGALURU_BBOX


def _points_to_rgba_base64(
    lats: np.ndarray,
    lons: np.ndarray,
    vals: np.ndarray,
    cmap_name: str = "thermal",
    vmin: float = None,
    vmax: float = None,
    resolution: int = 240,
) -> Tuple[str, list]:
    """Interpolate spatial values onto a smooth 240x240 raster and return (data_uri, [[s,w],[n,e]])."""
    min_lat, max_lat = BENGALURU_BBOX["min_lat"], BENGALURU_BBOX["max_lat"]
    min_lon, max_lon = BENGALURU_BBOX["min_lon"], BENGALURU_BBOX["max_lon"]

    grid_lon = np.linspace(min_lon, max_lon, resolution)
    grid_lat = np.linspace(min_lat, max_lat, resolution)
    glon, glat = np.meshgrid(grid_lon, grid_lat)

    # Smooth cubic + nearest fallback interpolation
    zi = griddata((lons, lats), vals, (glon, glat), method="cubic")
    zi_near = griddata((lons, lats), vals, (glon, glat), method="nearest")
    zi = np.where(np.isnan(zi), zi_near, zi)

    # Radial urban mask so edges fade softly like satellite-clipped city rasters
    clat, clon = BENGALURU_BBOX["center_lat"], BENGALURU_BBOX["center_lon"]
    r_norm = np.hypot((glat - clat) / ((max_lat - min_lat) * 0.52), (glon - clon) / ((max_lon - min_lon) * 0.52))
    alpha_mask = np.clip(1.0 - np.maximum(0.0, r_norm - 0.82) / 0.25, 0.0, 1.0)

    v0 = float(np.nanmin(zi)) if vmin is None else vmin
    v1 = float(np.nanmax(zi)) if vmax is None else vmax
    norm = np.clip((zi - v0) / max(1e-6, v1 - v0), 0.0, 1.0)

    if cmap_name == "thermal":
        cmap = LinearSegmentedColormap.from_list(
            "uhi_thermal",
            ["#2ecc71", "#a3e635", "#facc15", "#f97316", "#dc2626", "#7f1d1d"],
        )
    elif cmap_name == "flood":
        cmap = LinearSegmentedColormap.from_list(
            "flood_suscept",
            ["#e0f2fe", "#7dd3fc", "#38bdf8", "#0284c7", "#1e3a8a", "#7e22ce"],
        )
    else:
        cmap = cm.get_cmap("viridis")

    rgba = cmap(norm)
    rgba[..., 3] = alpha_mask * 0.88
    # Flip vertically so row 0 is North (top of image)
    rgba_uint8 = (np.flipud(rgba) * 255).astype(np.uint8)

    img = Image.fromarray(rgba_uint8, mode="RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    bounds = [[min_lat, min_lon], [max_lat, max_lon]]
    return f"data:image/png;base64,{b64}", bounds


def build_continuous_raster_uri(gdf: gpd.GeoDataFrame, column: str, cmap_name: str = "thermal") -> Tuple[str, list]:
    """Generate a continuous raster data URI from Bengaluru grid cell centers."""
    lats = gdf["center_lat"].values.astype(float)
    lons = gdf["center_lon"].values.astype(float)
    vals = gdf[column].values.astype(float)
    return _points_to_rgba_base64(lats, lons, vals, cmap_name=cmap_name)
