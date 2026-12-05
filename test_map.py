"""Standalone test script exporting an interactive Bengaluru multi-hazard GIS map to HTML."""

from src.gis.geometry import load_bengaluru_risk_gdf
from src.gis.map_builder import build_bengaluru_climate_map


def main():
    gdf = load_bengaluru_risk_gdf()
    m = build_bengaluru_climate_map(
        gdf,
        active_hazard="compound",
        active_layer="Bivariate Risk Overlap",
        basemap="CartoDB dark_matter",
        opacity=0.72,
        show_bcap_markers=True,
        show_water_overlay=True,
        show_green_overlay=True,
    )
    out_html = "bengaluru_hazard_map.html"
    m.save(out_html)
    print(f"Saved interactive GIS map to {out_html} ({len(gdf)} spatial units)")


if __name__ == "__main__":
    main()
