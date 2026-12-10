"""Read-only spatial preparation for pilot evidence. No geometry repair or imputation."""

from dataclasses import dataclass
from math import ceil, floor, isfinite
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from pyproj import CRS
from shapely import union_all
from shapely.geometry import box
from shapely.geometry.base import BaseGeometry

from src.config import CRS_UTM_43N


def validate_crs(value: object, expected: object | None = None) -> CRS:
    """Parse a declared CRS and optionally require equivalence to a second CRS."""
    if value is None:
        raise ValueError("Missing CRS. Supply verified source metadata before processing.")
    parsed = CRS.from_user_input(value)
    if expected is not None and not parsed.equals(CRS.from_user_input(expected)):
        raise ValueError(f"CRS mismatch: {parsed.to_string()} versus {expected}")
    return parsed


def vector_metadata(frame: gpd.GeoDataFrame) -> dict:
    """Inspect geometry, bounds, field types and missing counts without dropping rows."""
    geom = frame.geometry
    missing = geom.isna()
    empty = geom.is_empty
    present = geom[~(missing | empty)]
    attrs = frame.drop(columns=geom.name)
    return {
        "rows": len(frame),
        "crs": frame.crs.to_string() if frame.crs else None,
        "bounds": present.total_bounds.tolist() if len(present) else None,
        "geometry_types": present.geom_type.value_counts().to_dict(),
        "missing_geometry": int(missing.sum()),
        "empty_geometry": int(empty.sum()),
        "invalid_geometry": int((~present.is_valid).sum()),
        "attribute_types": attrs.dtypes.astype(str).to_dict(),
        "missing_attributes": attrs.isna().sum().to_dict(),
    }


def validate_geometry(frame: gpd.GeoDataFrame) -> None:
    """Reject missing, empty or topologically invalid features with source row labels."""
    geom = frame.geometry
    bad = geom.isna() | geom.is_empty | ~geom.is_valid
    if bad.any():
        raise ValueError(f"Unusable geometry at row(s) {frame.index[bad].tolist()[:10]}")


def reproject(frame: gpd.GeoDataFrame, target_crs: object) -> gpd.GeoDataFrame:
    """Transform a validated copy to the explicitly requested target CRS."""
    validate_crs(frame.crs)
    validate_geometry(frame)
    result = frame.to_crs(validate_crs(target_crs))
    validate_geometry(result)
    return result


def _mask_geometry(mask: gpd.GeoDataFrame) -> BaseGeometry:
    validate_crs(mask.crs)
    validate_geometry(mask)
    if mask.empty or not mask.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Mask must contain at least one polygon and only polygonal geometry")
    return union_all(mask.geometry.array)


def clip_vector(frame: gpd.GeoDataFrame, mask: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Return exact intersections in source order, including lower-dimensional touches."""
    validate_crs(frame.crs, validate_crs(mask.crs))
    validate_geometry(frame)
    region = _mask_geometry(mask)
    positions = np.sort(frame.sindex.query(region, predicate="intersects"))
    result = frame.iloc[positions].copy()
    result.geometry = result.geometry.intersection(region)
    return result


def generate_grid(mask: gpd.GeoDataFrame, width_m: int) -> gpd.GeoDataFrame:
    """Generate full origin-aligned pilot squares with positive masked area, row-major."""
    validate_crs(mask.crs, CRS_UTM_43N)
    if type(width_m) is not int or width_m not in (100, 250, 500):
        raise ValueError("Choose a pilot candidate width of 100, 250 or 500 metres")
    region = _mask_geometry(mask)
    west, south, east, north = region.bounds
    records = []
    for row in range(floor(south / width_m), ceil(north / width_m)):
        for col in range(floor(west / width_m), ceil(east / width_m)):
            x, y = col * width_m, row * width_m
            square = box(x, y, x + width_m, y + width_m)
            area = square.intersection(region).area
            if area > 0:
                records.append({
                    "unit_id": f"BM-G32643-{width_m}-{col}-{row}",
                    "row": row, "col": col, "mask_area_m2": area,
                    "coverage_fraction": area / width_m**2, "geometry": square,
                })
    return gpd.GeoDataFrame(records, geometry="geometry", crs=mask.crs)


@dataclass(frozen=True)
class RasterMetadata:
    """Native affine pixel grid and band metadata in Rasterio coefficient order."""

    crs: CRS
    width: int
    height: int
    transform: tuple[float, ...]
    bounds: tuple[float, ...]
    resolution: tuple[float, float]
    dtypes: tuple[str, ...]
    nodata: tuple[float | None, ...]
    mask_flags: tuple[tuple[str, ...], ...]


def raster_metadata(path: Path) -> RasterMetadata:
    """Inspect an affine georeferenced raster header without reading or filling pixels."""
    with rasterio.open(path) as src:
        crs = validate_crs(src.crs)
        affine = src.transform
        if not all(isfinite(x) for x in affine) or affine.is_degenerate:
            raise ValueError("Invalid affine grid")
        return RasterMetadata(
            crs, src.width, src.height, tuple(affine)[:6], tuple(src.bounds),
            src.res, src.dtypes, src.nodatavals,
            tuple(tuple(flag.name for flag in flags) for flags in src.mask_flag_enums),
        )


def rasters_aligned(first: RasterMetadata, second: RasterMetadata) -> bool:
    """Test exact coincident pixel footprints for direct pixel-by-pixel operations."""
    return (first.crs.equals(second.crs) and first.width == second.width
            and first.height == second.height and first.transform == second.transform)
