import React, { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import { BasemapId, HazardLayer, ViewMode3D } from '../types';

interface Map3DProps {
  areasGeoJson: any;
  boundaryGeoJson: any;
  buildingsGeoJson: any;
  waterGeoJson: any;
  greenGeoJson: any;
  bcapGeoJson: any;
  activeLayer: HazardLayer;
  viewMode: ViewMode3D;
  basemap: BasemapId;
  opacity: number;
  terrainExaggeration: number;
  prismScale: number;
  showBuildings: boolean;
  showWater: boolean;
  showGreen: boolean;
  showBcap: boolean;
  showBoundary: boolean;
  selectedAreaId: string | null;
  onSelectArea: (cellId: string) => void;
  flyToCoords: [number, number] | null;
}

const BASEMAP_TILES: Record<BasemapId, { tiles: string[]; attribution: string }> = {
  light: {
    tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
    attribution: '&copy; OpenStreetMap contributors',
  },
  dark: {
    tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}'],
    attribution: 'Tiles &copy; Esri',
  },
  satellite: {
    tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],
    attribution: 'Tiles &copy; Esri',
  },
};

function getColorExpression(layer: HazardLayer): any {
  if (layer === 'compound') {
    return ['get', 'compound_color'];
  }
  if (layer === 'elevation_mean_m') {
    return [
      'interpolate',
      ['linear'],
      ['get', 'elevation_mean_m'],
      840, '#991b1b',
      875, '#f59e0b',
      900, '#10b981',
      925, '#06b6d4',
      955, '#6366f1',
    ];
  }
  if (layer === 'lst_summer_mean_c') {
    return [
      'interpolate',
      ['linear'],
      ['get', 'lst_summer_mean_c'],
      29.5, '#2ecc71',
      31.5, '#facc15',
      32.8, '#f97316',
      34.0, '#dc2626',
      35.5, '#7f1d1d',
    ];
  }
  if (layer.startsWith('heat')) {
    return [
      'step',
      ['get', layer],
      '#2ecc71',
      25, '#facc15',
      50, '#f97316',
      70, '#dc2626',
    ];
  }
  return [
    'step',
    ['get', layer],
    '#2ecc71',
    25, '#f1c40f',
    50, '#e67e22',
    70, '#e74c3c',
  ];
}

function getHeightExpression(layer: HazardLayer, scale: number): any {
  if (layer === 'compound') {
    return ['*', ['get', 'combined_score'], scale * 22];
  }
  if (layer === 'elevation_mean_m') {
    return ['*', ['-', ['get', 'elevation_mean_m'], 820], scale * 12];
  }
  if (layer === 'lst_summer_mean_c') {
    return ['*', ['-', ['get', 'lst_summer_mean_c'], 28], scale * 220];
  }
  return ['*', ['get', layer], scale * 22];
}

export const Map3D: React.FC<Map3DProps> = ({
  areasGeoJson,
  boundaryGeoJson,
  buildingsGeoJson,
  waterGeoJson,
  greenGeoJson,
  bcapGeoJson,
  activeLayer,
  viewMode,
  basemap,
  opacity,
  terrainExaggeration,
  prismScale,
  showBuildings,
  showWater,
  showGreen,
  showBcap,
  showBoundary,
  selectedAreaId,
  onSelectArea,
  flyToCoords,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const popupRef = useRef<maplibregl.Popup | null>(null);
  const loadedRef = useRef(false);
  const [mapLoaded, setMapLoaded] = useState(false);
  const latestDataRef = useRef({
    areasGeoJson,
    boundaryGeoJson,
    buildingsGeoJson,
    waterGeoJson,
    greenGeoJson,
    bcapGeoJson,
  });
  latestDataRef.current = {
    areasGeoJson,
    boundaryGeoJson,
    buildingsGeoJson,
    waterGeoJson,
    greenGeoJson,
    bcapGeoJson,
  };

  // Initialize MapLibre GL JS once
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      center: [77.5946, 12.9716],
      zoom: 11.2,
      pitch: 48,
      bearing: -12,
      maxPitch: 75,
      style: {
        version: 8,
        sources: {
          basemap: {
            type: 'raster',
            tiles: BASEMAP_TILES[basemap].tiles,
            tileSize: 256,
            attribution: BASEMAP_TILES[basemap].attribution,
          },
          terrainDem: {
            type: 'raster-dem',
            tiles: ['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'],
            encoding: 'terrarium',
            tileSize: 256,
            maxzoom: 14,
          },
        },
        layers: [
          { id: 'basemap-layer', type: 'raster', source: 'basemap' },
        ],
      },
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');
    map.addControl(new maplibregl.FullscreenControl(), 'top-right');

    const popup = new maplibregl.Popup({ closeButton: false, closeOnClick: false });
    popupRef.current = popup;

    map.on('load', () => {
      loadedRef.current = true;
      setMapLoaded(true);
      const d = latestDataRef.current;

      map.addSource('areas', { type: 'geojson', data: d.areasGeoJson || { type: 'FeatureCollection', features: [] } });
      map.addSource('boundary', { type: 'geojson', data: d.boundaryGeoJson || { type: 'FeatureCollection', features: [] } });
      map.addSource('buildings', { type: 'geojson', data: d.buildingsGeoJson || { type: 'FeatureCollection', features: [] } });
      map.addSource('water', { type: 'geojson', data: d.waterGeoJson || { type: 'FeatureCollection', features: [] } });
      map.addSource('green', { type: 'geojson', data: d.greenGeoJson || { type: 'FeatureCollection', features: [] } });
      map.addSource('bcap', { type: 'geojson', data: d.bcapGeoJson || { type: 'FeatureCollection', features: [] } });

      // 2D Fill layer
      map.addLayer({
        id: 'areas-fill',
        type: 'fill',
        source: 'areas',
        paint: {
          'fill-color': getColorExpression(activeLayer),
          'fill-opacity': opacity,
        },
      });

      // 3D Extruded Risk Prisms
      map.addLayer({
        id: 'areas-extrude',
        type: 'fill-extrusion',
        source: 'areas',
        layout: { visibility: 'none' },
        paint: {
          'fill-extrusion-color': getColorExpression(activeLayer),
          'fill-extrusion-height': getHeightExpression(activeLayer, prismScale),
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': Math.min(0.92, opacity + 0.1),
        },
      });

      // Grid borders & selected cell highlight
      map.addLayer({
        id: 'areas-outline',
        type: 'line',
        source: 'areas',
        paint: {
          'line-color': 'rgba(255,255,255,0.35)',
          'line-width': 0.8,
        },
      });

      map.addLayer({
        id: 'areas-selected',
        type: 'line',
        source: 'areas',
        filter: ['==', ['get', 'cell_id'], ''],
        paint: {
          'line-color': '#38bdf8',
          'line-width': 3,
        },
      });

      // Bengaluru Administrative Boundary
      map.addLayer({
        id: 'boundary-line',
        type: 'line',
        source: 'boundary',
        paint: {
          'line-color': '#f8fafc',
          'line-width': 2.2,
          'line-dasharray': [3, 1.5],
        },
      });

      // 3D OSM Buildings
      map.addLayer({
        id: 'buildings-3d',
        type: 'fill-extrusion',
        source: 'buildings',
        layout: { visibility: 'none' },
        paint: {
          'fill-extrusion-color': [
            'case',
            ['==', ['get', 'height_source'], 'estimated_default'],
            '#64748b',
            '#38bdf8',
          ],
          'fill-extrusion-height': ['get', 'height_m'],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.88,
        },
      });

      // Water & Green overlays
      map.addLayer({
        id: 'water-pts',
        type: 'circle',
        source: 'water',
        layout: { visibility: 'none' },
        paint: {
          'circle-radius': 4,
          'circle-color': '#0ea5e9',
          'circle-stroke-color': '#ffffff',
          'circle-stroke-width': 0.8,
          'circle-opacity': 0.85,
        },
      });

      map.addLayer({
        id: 'green-pts',
        type: 'circle',
        source: 'green',
        layout: { visibility: 'none' },
        paint: {
          'circle-radius': 3.8,
          'circle-color': '#10b981',
          'circle-stroke-color': '#ffffff',
          'circle-stroke-width': 0.7,
          'circle-opacity': 0.85,
        },
      });

      // BCAP Reference Pins
      map.addLayer({
        id: 'bcap-pts',
        type: 'circle',
        source: 'bcap',
        paint: {
          'circle-radius': 6.5,
          'circle-color': [
            'case',
            ['all', ['get', 'bcap_flood_ref'], ['get', 'bcap_heat_ref']], '#a855f7',
            ['get', 'bcap_flood_ref'], '#3b82f6',
            '#ef4444',
          ],
          'circle-stroke-color': '#ffffff',
          'circle-stroke-width': 1.8,
        },
      });

      // Hover & Click Interactions
      const interactiveLayers = ['areas-fill', 'areas-extrude'];
      interactiveLayers.forEach((lid) => {
        map.on('mousemove', lid, (e) => {
          map.getCanvas().style.cursor = 'pointer';
          const feat = e.features?.[0];
          if (!feat) return;
          const p = feat.properties || {};
          popup
            .setLngLat(e.lngLat)
            .setHTML(
              `<div style="font-weight:600;color:#38bdf8;margin-bottom:4px;">${p.cell_name}</div>
               <div style="font-size:11px;color:#cbd5e1;">Zone: ${p.zone} | ID: <span class="mono">${p.cell_id}</span></div>
               <div style="margin-top:4px;font-size:11px;">
                 Flood: <b>${Number(p.flood_R).toFixed(1)}</b> (${p.flood_category})<br/>
                 Heat: <b>${Number(p.heat_R).toFixed(1)}</b> (${p.heat_category}) | LST: <b>${Number(p.lst_summer_mean_c).toFixed(1)}°C</b><br/>
                 Elev: <b>${Number(p.elevation_mean_m).toFixed(0)} m</b> | Pop: <b>${Number(p.estimated_population).toLocaleString()}</b>
               </div>`
            )
            .addTo(map);
        });

        map.on('mouseleave', lid, () => {
          map.getCanvas().style.cursor = '';
          popup.remove();
        });

        map.on('click', lid, (e) => {
          const cid = e.features?.[0]?.properties?.cell_id;
          if (cid) onSelectArea(cid);
        });
      });

      map.on('click', 'bcap-pts', (e) => {
        const p = e.features?.[0]?.properties;
        if (!p) return;
        if (p.cell_id) onSelectArea(p.cell_id);
      });
    });

    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
      loadedRef.current = false;
    };
  }, []);

  // Update GeoJSON sources when fetched
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !loadedRef.current) return;
    if (areasGeoJson) (map.getSource('areas') as maplibregl.GeoJSONSource)?.setData(areasGeoJson);
    if (boundaryGeoJson) (map.getSource('boundary') as maplibregl.GeoJSONSource)?.setData(boundaryGeoJson);
    if (buildingsGeoJson) (map.getSource('buildings') as maplibregl.GeoJSONSource)?.setData(buildingsGeoJson);
    if (waterGeoJson) (map.getSource('water') as maplibregl.GeoJSONSource)?.setData(waterGeoJson);
    if (greenGeoJson) (map.getSource('green') as maplibregl.GeoJSONSource)?.setData(greenGeoJson);
    if (bcapGeoJson) (map.getSource('bcap') as maplibregl.GeoJSONSource)?.setData(bcapGeoJson);
  }, [mapLoaded, areasGeoJson, boundaryGeoJson, buildingsGeoJson, waterGeoJson, greenGeoJson, bcapGeoJson]);

  // Update basemap tiles
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !loadedRef.current) return;
    const src = map.getSource('basemap') as any;
    if (src && src.setTiles) {
      src.setTiles(BASEMAP_TILES[basemap].tiles);
    }
  }, [basemap]);

  // Update active layer, 2D/3D view mode, terrain exaggeration & prism scale
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !loadedRef.current) return;

    const colorExpr = getColorExpression(activeLayer);
    const heightExpr = getHeightExpression(activeLayer, prismScale);

    map.setPaintProperty('areas-fill', 'fill-color', colorExpr);
    map.setPaintProperty('areas-fill', 'fill-opacity', viewMode === 'buildings3d' ? Math.min(0.35, opacity) : opacity);

    map.setPaintProperty('areas-extrude', 'fill-extrusion-color', colorExpr);
    map.setPaintProperty('areas-extrude', 'fill-extrusion-height', heightExpr);
    map.setPaintProperty('areas-extrude', 'fill-extrusion-opacity', Math.min(0.92, opacity + 0.1));

    const isPrisms = viewMode === 'prisms3d';
    map.setLayoutProperty('areas-fill', 'visibility', isPrisms ? 'none' : 'visible');
    map.setLayoutProperty('areas-extrude', 'visibility', isPrisms ? 'visible' : 'none');

    // Terrain 3D (set safely)
    try {
      if (viewMode === 'terrain3d' || viewMode === 'prisms3d' || viewMode === 'buildings3d') {
        map.setTerrain({ source: 'terrainDem', exaggeration: terrainExaggeration });
      } else {
        map.setTerrain(null as any);
      }
    } catch {
      // Ignore terrain tile errors if offline
    }

    // Camera pitch adjustments
    if (viewMode === '2d') {
      map.easeTo({ pitch: 0, bearing: 0, duration: 500 });
    } else if (viewMode === 'buildings3d') {
      map.easeTo({ center: [77.5946, 12.974], zoom: 14.3, pitch: 58, bearing: -18, duration: 900 });
    } else {
      if (map.getPitch() < 20) {
        map.easeTo({ pitch: 50, bearing: -12, duration: 600 });
      }
    }

    // Overlays
    const bldVis = showBuildings || viewMode === 'buildings3d' ? 'visible' : 'none';
    map.setLayoutProperty('buildings-3d', 'visibility', bldVis);
    map.setLayoutProperty('water-pts', 'visibility', showWater ? 'visible' : 'none');
    map.setLayoutProperty('green-pts', 'visibility', showGreen ? 'visible' : 'none');
    map.setLayoutProperty('bcap-pts', 'visibility', showBcap ? 'visible' : 'none');
    map.setLayoutProperty('boundary-line', 'visibility', showBoundary ? 'visible' : 'none');

    if (selectedAreaId) {
      map.setFilter('areas-selected', ['==', ['get', 'cell_id'], selectedAreaId]);
    }
  }, [mapLoaded, activeLayer, viewMode, opacity, terrainExaggeration, prismScale, showBuildings, showWater, showGreen, showBcap, showBoundary, selectedAreaId]);

  // Fly to searched area
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !loadedRef.current || !flyToCoords) return;
    map.flyTo({ center: flyToCoords, zoom: 13.2, pitch: viewMode === '2d' ? 0 : 52, duration: 850 });
  }, [flyToCoords]);

  return <div ref={containerRef} className="w-full h-full relative" style={{ width: '100%', height: '100%', minHeight: '500px' }} />;
};
