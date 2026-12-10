"""Pilot preprocessing contracts, including raster behaviour on synthetic fixtures."""

import geopandas as gpd
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point, Polygon, box

from src.gis.pilot_preprocessing import (
    clip_vector, generate_grid, raster_metadata, rasters_aligned,
    reproject, validate_crs, validate_geometry, vector_metadata,
)
from src.gis.pilot_sample import select_elevation_points


def layer(*shapes, crs="EPSG:32643"):
    return gpd.GeoDataFrame(geometry=list(shapes), crs=crs)


def test_crs_and_explicit_reprojection():
    points = layer(Point(77.68, 12.94), crs=4326)
    result = reproject(points, 32643)
    assert validate_crs(result.crs, "EPSG:32643").is_projected
    assert result.geometry.iloc[0].x > 500000
    assert reproject(result, 4326).geometry.iloc[0].distance(points.geometry.iloc[0]) < 1e-8
    assert points.crs.to_epsg() == 4326
    with pytest.raises(ValueError, match="Missing CRS"):
        reproject(layer(Point(1, 1), crs=None), 4326)
    with pytest.raises(ValueError, match="mismatch"):
        clip_vector(points, layer(box(0, 0, 1, 1)))


def test_quality_report_and_invalid_geometry():
    frame = layer(Polygon([(0, 0), (1, 1), (1, 0), (0, 1)]), None, Point())
    frame["reading"] = [1.0, None, None]
    report = vector_metadata(frame)
    assert [report[k] for k in ("missing_geometry", "empty_geometry", "invalid_geometry")] == [1, 1, 1]
    assert report["missing_attributes"] == {"reading": 2}
    with pytest.raises(ValueError, match="Unusable geometry"):
        validate_geometry(frame)


def test_indexed_clip_preserves_order_attributes_and_touches():
    frame = layer(box(2, 2, 4, 4), box(0, 0, 2, 2), box(5, 5, 6, 6))
    frame.index = [9, 2, 13]
    frame["reading"] = [None, 3, 4]
    clipped = clip_vector(frame, layer(box(1, 1, 2, 2)))
    assert clipped.index.tolist() == [9, 2]
    assert clipped.geom_type.tolist() == ["Point", "Polygon"]
    assert clipped.geometry.area.tolist() == [0, 1]
    assert clipped.reading.isna().tolist() == [True, False]
    assert clip_vector(frame, layer(box(10, 10, 11, 11))).empty


@pytest.mark.parametrize("width", [100, 250, 500])
def test_grid_origin_area_and_stable_ids(width):
    mask = layer(box(600010, 1400010, 600610, 1400610))
    grid = generate_grid(mask, width)
    assert grid.unit_id.is_unique
    assert grid.unit_id.iloc[0] == f"BM-G32643-{width}-{600010 // width}-{1400010 // width}"
    assert grid.mask_area_m2.sum() == pytest.approx(600**2)
    assert (grid.area == width**2).all()
    assert grid.coverage_fraction.between(0, 1, inclusive="right").all()
    assert grid.equals(generate_grid(mask, width))


def test_grid_requires_metric_polygon_and_candidate_width():
    with pytest.raises(ValueError, match="mismatch"):
        generate_grid(layer(box(1, 1, 2, 2), crs=4326), 100)
    with pytest.raises(ValueError, match="polygon"):
        generate_grid(layer(Point(1, 1)), 100)
    with pytest.raises(ValueError, match="width"):
        generate_grid(layer(box(1, 1, 2, 2)), 0)


def test_raster_metadata_masks_and_alignment(tmp_path):
    def write(name, shift, crs="EPSG:32643", width=2):
        path = tmp_path / name
        with rasterio.open(path, "w", driver="GTiff", width=width, height=2,
                           count=1, dtype="int16", nodata=-9999, crs=crs,
                           transform=from_origin(600000 + shift, 1400000, 30, 30)) as dst:
            pixels = np.ones((2, width), dtype="int16")
            pixels[0, 0] = -9999
            dst.write(pixels, 1)
        return raster_metadata(path)

    native = write("native.tif", 0)
    assert native.resolution == (30, 30) and native.nodata == (-9999,)
    assert native.mask_flags == (("nodata",),)
    assert native.dtypes == ("int16",) and native.bounds == (600000, 1399940, 600060, 1400000)
    assert rasters_aligned(native, write("same.tif", 0))
    assert not rasters_aligned(native, write("shifted.tif", 15))
    assert not rasters_aligned(native, write("narrow.tif", 0, width=1))
    assert not rasters_aligned(native, write("other-crs.tif", 0, crs="EPSG:32644"))
    with pytest.raises(ValueError, match="Missing CRS"):
        write("no-crs.tif", 0, crs=None)


def test_sample_keeps_unknown_measurements_and_rejects_missing_positions(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("lon,lat,elevation_m\n77.64,12.90,\n77.3,12.9,800\n")
    result = select_elevation_points(path)
    assert result.source_row.tolist() == [1]
    assert result.elevation_m.isna().all()
    path.write_text("lon,lat,elevation_m\n77.64,,850\n")
    with pytest.raises(ValueError, match="longitude/latitude"):
        select_elevation_points(path)
