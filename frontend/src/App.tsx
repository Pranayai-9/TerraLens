import React, { useEffect, useMemo, useState } from 'react';
import {
  Globe,
  Layers,
  Droplets,
  Flame,
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  Database,
  Search,
  Box,
  Sliders,
} from 'lucide-react';
import {
  AreaDetail,
  BasemapId,
  HazardLayer,
  NavSection,
  SummaryResponse,
  ViewMode3D,
} from './types';
import { Map3D } from './components/Map3D';
import { LocationPanel } from './components/LocationPanel';
import { AnalyticsDrawer } from './components/AnalyticsDrawer';

const LAYER_OPTIONS: Array<{ id: HazardLayer; label: string }> = [
  { id: 'flood_R', label: 'Flood Risk Index (R)' },
  { id: 'flood_H', label: 'Flood Hazard (H)' },
  { id: 'flood_E', label: 'Flood Exposure (E)' },
  { id: 'flood_V', label: 'Flood Vulnerability (V)' },
  { id: 'heat_R', label: 'Heat Risk Index (R)' },
  { id: 'lst_summer_mean_c', label: 'Summer LST Proxy (°C)' },
  { id: 'heat_H', label: 'Heat Hazard (H)' },
  { id: 'heat_E', label: 'Heat Exposure (E)' },
  { id: 'heat_V', label: 'Heat Vulnerability (V)' },
  { id: 'compound', label: 'Compound Multi-Hazard' },
  { id: 'elevation_mean_m', label: 'SRTM Elevation (m)' },
];

export function App() {
  const [section, setSection] = useState<NavSection>('explorer3d');
  const [activeLayer, setActiveLayer] = useState<HazardLayer>('flood_R');
  const [viewMode, setViewMode] = useState<ViewMode3D>('prisms3d');
  const [basemap, setBasemap] = useState<BasemapId>('satellite');
  const [opacity, setOpacity] = useState(0.75);
  const [terrainExaggeration, setTerrainExaggeration] = useState(1.8);
  const [prismScale, setPrismScale] = useState(1.0);

  const [showBuildings, setShowBuildings] = useState(false);
  const [showWater, setShowWater] = useState(true);
  const [showGreen, setShowGreen] = useState(false);
  const [showBcap, setShowBcap] = useState(true);
  const [showBoundary, setShowBoundary] = useState(true);

  // Live H-E-V weights (Barcelona-style interactive reweighting)
  const [wH, setWH] = useState(0.5);
  const [wE, setWE] = useState(0.3);
  const [wV, setWV] = useState(0.2);

  const [areasGeoJson, setAreasGeoJson] = useState<any>(null);
  const [boundaryGeoJson, setBoundaryGeoJson] = useState<any>(null);
  const [buildingsGeoJson, setBuildingsGeoJson] = useState<any>(null);
  const [waterGeoJson, setWaterGeoJson] = useState<any>(null);
  const [greenGeoJson, setGreenGeoJson] = useState<any>(null);
  const [bcapGeoJson, setBcapGeoJson] = useState<any>(null);
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [trends, setTrends] = useState<any[]>([]);
  const [drivers, setDrivers] = useState<any>(null);
  const [provenance, setProvenance] = useState<Record<string, any>>({});

  const [selectedAreaId, setSelectedAreaId] = useState<string | null>(null);
  const [areaDetail, setAreaDetail] = useState<AreaDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [flyToCoords, setFlyToCoords] = useState<[number, number] | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  // Load initial geospatial & analytical datasets from FastAPI
  useEffect(() => {
    Promise.all([
      fetch('/api/areas').then((r) => r.json()),
      fetch('/api/overlays/boundary').then((r) => r.json()),
      fetch('/api/overlays/buildings').then((r) => r.json()),
      fetch('/api/overlays/water-green').then((r) => r.json()),
      fetch('/api/overlays/bcap-anchors').then((r) => r.json()),
      fetch('/api/summary').then((r) => r.json()),
      fetch('/api/analysis/trends').then((r) => r.json()),
      fetch('/api/drivers').then((r) => r.json()),
      fetch('/api/metadata').then((r) => r.json()),
    ]).then(([areas, bnd, bld, wg, bcap, sum, tr, drv, meta]) => {
      setAreasGeoJson(areas);
      setBoundaryGeoJson(bnd);
      setBuildingsGeoJson(bld);
      setWaterGeoJson(wg.water);
      setGreenGeoJson(wg.green);
      setBcapGeoJson(bcap);
      setSummary(sum);
      setTrends(tr.annual || []);
      setDrivers(drv);
      setProvenance(meta.provenance || {});

      // Select top flood hotspot initially
      if (areas?.features?.length) {
        const sorted = [...areas.features].sort(
          (a: any, b: any) => (b.properties?.flood_R || 0) - (a.properties?.flood_R || 0)
        );
        setSelectedAreaId(sorted[0].properties.cell_id);
      }
    });
  }, []);

  // Reweight GeoJSON client-side when H/E/V sliders move
  const weightedAreasGeoJson = useMemo(() => {
    if (!areasGeoJson?.features) return areasGeoJson;
    const total = Math.max(0.001, wH + wE + wV);
    const nh = wH / total;
    const ne = wE / total;
    const nv = wV / total;
    const classify = (s: number) => (s >= 70 ? 'High' : s >= 50 ? 'Moderate-High' : s >= 25 ? 'Moderate' : 'Lower');

    return {
      ...areasGeoJson,
      features: areasGeoJson.features.map((f: any) => {
        const p = f.properties;
        const fr = Number((nh * p.flood_H + ne * p.flood_E + nv * p.flood_V).toFixed(2));
        const hr = Number((nh * p.heat_H + ne * p.heat_E + nv * p.heat_V).toFixed(2));
        const compCat =
          fr >= 50 && hr >= 50
            ? 'Compound High Risk'
            : fr >= 50
            ? 'Flood-Dominant'
            : hr >= 50
            ? 'Heat-Dominant'
            : 'Lower Combined Risk';
        const compColor =
          compCat === 'Compound High Risk'
            ? '#8e44ad'
            : compCat === 'Flood-Dominant'
            ? '#2980b9'
            : compCat === 'Heat-Dominant'
            ? '#d35400'
            : '#475569';
        return {
          ...f,
          properties: {
            ...p,
            flood_R: fr,
            heat_R: hr,
            flood_category: classify(fr),
            heat_category: classify(hr),
            combined_score: Number(((fr + hr) / 2).toFixed(2)),
            compound_category: compCat,
            compound_color: compColor,
          },
        };
      }),
    };
  }, [areasGeoJson, wH, wE, wV]);

  // Fetch location details when selectedAreaId changes
  useEffect(() => {
    if (!selectedAreaId) return;
    setDetailLoading(true);
    fetch(`/api/areas/${selectedAreaId}`)
      .then((r) => r.json())
      .then((d) => setAreaDetail(d))
      .finally(() => setDetailLoading(false));
  }, [selectedAreaId]);

  const handleNavClick = (nav: NavSection) => {
    setSection(nav);
    if (nav === 'flood') setActiveLayer('flood_R');
    if (nav === 'heat') setActiveLayer('heat_R');
    if (nav === 'multihazard') setActiveLayer('compound');
    if (nav === 'explorer3d') setViewMode('buildings3d');
  };

  const areaSearchMatches = useMemo(() => {
    if (!weightedAreasGeoJson?.features || !searchQuery.trim()) return [];
    const q = searchQuery.toLowerCase();
    return weightedAreasGeoJson.features
      .filter((f: any) => f.properties.cell_name.toLowerCase().includes(q) || f.properties.cell_id.toLowerCase().includes(q))
      .slice(0, 6);
  }, [weightedAreasGeoJson, searchQuery]);

  const dist = summary?.validation?.distributions;
  const dq = summary?.validation?.data_quality;

  return (
    <div className="flex flex-col w-screen h-screen bg-[#0b111a] text-slate-100 select-none">
      {/* ZONE 1: TOP GLOBAL OPERATIONS BAR */}
      <header className="h-12 px-4 border-b border-slate-800 bg-[#0f172a] flex items-center justify-between gap-3 shrink-0 z-40">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-md bg-sky-500/20 border border-sky-400/40 flex items-center justify-center">
            <Globe className="w-4 h-4 text-sky-400" />
          </div>
          <div>
            <div className="text-sm font-bold tracking-tight text-slate-100 leading-none">
              TerraLens <span className="text-sky-400 font-normal">3D Digital Atlas</span>
            </div>
            <div className="text-[10px] text-slate-400">Greater Bengaluru · Climate Risk Intelligence</div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex items-center gap-1">
          {[
            { id: 'overview', label: 'Overview', icon: BarChart3 },
            { id: 'explorer3d', label: '3D City Explorer', icon: Box },
            { id: 'flood', label: 'Flood Risk', icon: Droplets },
            { id: 'heat', label: 'Heat Risk', icon: Flame },
            { id: 'multihazard', label: 'Multi-Hazard', icon: AlertTriangle },
            { id: 'adaptation', label: 'Validation', icon: CheckCircle2 },
            { id: 'data', label: 'Data & Drivers', icon: Database },
          ].map((item) => {
            const Icon = item.icon;
            const active = section === item.id;
            return (
              <button
                key={item.id}
                onClick={() => handleNavClick(item.id as NavSection)}
                className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-[11px] font-medium transition ${
                  active
                    ? 'bg-sky-500/20 text-sky-300 border border-sky-500/40'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* Search Location */}
        <div className="relative w-56">
          <div className="flex items-center bg-[#162032] border border-slate-700/60 rounded-md px-2 py-1">
            <Search className="w-3.5 h-3.5 text-slate-400 mr-1.5" />
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search Bengaluru area..."
              className="bg-transparent text-xs text-slate-100 placeholder-slate-500 focus:outline-none w-full"
            />
          </div>
          {areaSearchMatches.length > 0 && (
            <div className="absolute right-0 mt-1 w-64 bg-[#111927] border border-slate-700 rounded-md shadow-xl z-50 overflow-hidden">
              {areaSearchMatches.map((f: any) => (
                <button
                  key={f.properties.cell_id}
                  onClick={() => {
                    setSelectedAreaId(f.properties.cell_id);
                    setFlyToCoords([f.properties.center_lon, f.properties.center_lat]);
                    setSearchQuery('');
                  }}
                  className="w-full text-left px-3 py-1.5 text-xs hover:bg-sky-500/20 border-b border-slate-800/70 last:border-0"
                >
                  <div className="font-medium text-slate-200">{f.properties.cell_name}</div>
                  <div className="text-[10px] text-slate-400">
                    Flood: {f.properties.flood_R} · Heat: {f.properties.heat_R}
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      </header>

      {/* ZONE 2: COMPACT SUMMARY STRIP */}
      <div className="h-9 px-4 border-b border-slate-800/80 bg-[#111927] flex items-center justify-between text-[11px] shrink-0">
        <div className="flex items-center gap-5">
          <span>Units Analysed: <b className="mono text-slate-100">{dq?.total_spatial_units ?? 100}</b></span>
          <span>Flood Hotspots (&ge;50): <b className="mono text-sky-300">{dist?.flood_hotspot_cells ?? 8}</b> <span className="text-slate-400">({dist ? (dist.flood_hotspot_population / 1e6).toFixed(2) : '1.55'}M pop)</span></span>
          <span>Heat Hotspots (&ge;50): <b className="mono text-orange-300">{dist?.heat_hotspot_cells ?? 19}</b> <span className="text-slate-400">({dist ? (dist.heat_hotspot_population / 1e6).toFixed(2) : '3.46'}M pop)</span></span>
          <span>Dual-Hazard Overlap: <b className="mono text-purple-300">{dist?.dual_hotspot_cells ?? 8}</b></span>
          <span>Completeness: <b className="mono text-emerald-300">{dq?.completeness_pct ?? 100}%</b></span>
        </div>
        <div className="text-slate-400 text-[10px]">
          Screening Index (0–100) · Not a flood-depth or emergency forecast
        </div>
      </div>

      {/* MAIN WORKSPACE: ZONE 3 (3D MAP HERO ~70%) + ZONE 4 (LOCATION INTELLIGENCE ~30%) */}
      <div className="flex-1 flex min-h-0 relative">
        {/* ZONE 3: 3D GIS MAP CANVAS */}
        <div className="flex-1 relative min-w-0">
          <Map3D
            areasGeoJson={weightedAreasGeoJson}
            boundaryGeoJson={boundaryGeoJson}
            buildingsGeoJson={buildingsGeoJson}
            waterGeoJson={waterGeoJson}
            greenGeoJson={greenGeoJson}
            bcapGeoJson={bcapGeoJson}
            activeLayer={activeLayer}
            viewMode={viewMode}
            basemap={basemap}
            opacity={opacity}
            terrainExaggeration={terrainExaggeration}
            prismScale={prismScale}
            showBuildings={showBuildings}
            showWater={showWater}
            showGreen={showGreen}
            showBcap={showBcap}
            showBoundary={showBoundary}
            selectedAreaId={selectedAreaId}
            onSelectArea={(cid) => setSelectedAreaId(cid)}
            flyToCoords={flyToCoords}
          />

          {/* Floating Left GIS Layer & 3D Control Panel */}
          <div className="absolute top-3 left-3 z-20 w-64 bg-[#0f172a]/90 backdrop-blur-md border border-slate-700/70 rounded-lg p-3 shadow-xl space-y-2.5 text-[11px] max-h-[calc(100%-24px)] overflow-y-auto">
            <div className="flex items-center justify-between font-semibold text-slate-200 border-b border-slate-700/60 pb-1.5">
              <span className="flex items-center gap-1.5"><Layers className="w-3.5 h-3.5 text-sky-400" /> 3D GIS Layer Manager</span>
            </div>

            <div>
              <label className="text-[10px] text-slate-400 block mb-1">Active Analytical Layer</label>
              <select
                value={activeLayer}
                onChange={(e) => setActiveLayer(e.target.value as HazardLayer)}
                className="w-full bg-[#162032] border border-slate-700 rounded px-2 py-1 text-slate-100"
              >
                {LAYER_OPTIONS.map((o) => (
                  <option key={o.id} value={o.id}>{o.label}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-[10px] text-slate-400 block mb-1">3D Visualization Mode</label>
              <div className="grid grid-cols-2 gap-1">
                {[
                  { id: '2d', label: '2D Flat' },
                  { id: 'terrain3d', label: '3D Terrain' },
                  { id: 'buildings3d', label: '3D Buildings' },
                  { id: 'prisms3d', label: '3D Prisms' },
                ].map((m) => (
                  <button
                    key={m.id}
                    onClick={() => setViewMode(m.id as ViewMode3D)}
                    className={`py-1 px-1.5 rounded text-[10px] font-medium border ${
                      viewMode === m.id
                        ? 'bg-sky-500/25 border-sky-400 text-sky-200'
                        : 'bg-[#162032] border-slate-700/60 text-slate-300 hover:bg-slate-800'
                    }`}
                  >
                    {m.label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="text-[10px] text-slate-400 block mb-1">Base Map Canvas</label>
              <div className="grid grid-cols-3 gap-1">
                {(['dark', 'satellite', 'light'] as BasemapId[]).map((b) => (
                  <button
                    key={b}
                    onClick={() => setBasemap(b)}
                    className={`py-1 rounded text-[10px] capitalize border ${
                      basemap === b
                        ? 'bg-sky-500/25 border-sky-400 text-sky-200'
                        : 'bg-[#162032] border-slate-700/60 text-slate-300'
                    }`}
                  >
                    {b}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-1.5 pt-1 border-t border-slate-800">
              <div className="flex justify-between text-[10px] text-slate-400">
                <span>Layer Opacity</span><span className="mono">{Math.round(opacity * 100)}%</span>
              </div>
              <input type="range" min={0.2} max={1} step={0.05} value={opacity} onChange={(e) => setOpacity(Number(e.target.value))} className="w-full accent-sky-400" />

              {viewMode !== '2d' && (
                <>
                  <div className="flex justify-between text-[10px] text-slate-400">
                    <span>Terrain Exaggeration</span><span className="mono">{terrainExaggeration.toFixed(1)}x</span>
                  </div>
                  <input type="range" min={1} max={4} step={0.2} value={terrainExaggeration} onChange={(e) => setTerrainExaggeration(Number(e.target.value))} className="w-full accent-sky-400" />
                </>
              )}

              {viewMode === 'prisms3d' && (
                <>
                  <div className="flex justify-between text-[10px] text-slate-400">
                    <span>Risk Prism Scale</span><span className="mono">{prismScale.toFixed(1)}x</span>
                  </div>
                  <input type="range" min={0.4} max={2.5} step={0.1} value={prismScale} onChange={(e) => setPrismScale(Number(e.target.value))} className="w-full accent-sky-400" />
                </>
              )}
            </div>

            <div className="space-y-1 pt-1 border-t border-slate-800">
              <div className="text-[10px] text-slate-400 font-semibold">GIS Overlays</div>
              {[
                { label: 'Bengaluru Boundary', checked: showBoundary, set: setShowBoundary },
                { label: '3D OSM Buildings (Central)', checked: showBuildings, set: setShowBuildings },
                { label: 'OSM Lakes & Waterways', checked: showWater, set: setShowWater },
                { label: 'OSM Parks & Green Cover', checked: showGreen, set: setShowGreen },
                { label: 'BCAP Reference Pins', checked: showBcap, set: setShowBcap },
              ].map((ov) => (
                <label key={ov.label} className="flex items-center gap-2 text-[11px] text-slate-300 cursor-pointer">
                  <input type="checkbox" checked={ov.checked} onChange={(e) => ov.set(e.target.checked)} className="accent-sky-400" />
                  {ov.label}
                </label>
              ))}
            </div>

            {/* Live H-E-V Weights */}
            <div className="space-y-1 pt-1.5 border-t border-slate-800">
              <div className="flex items-center gap-1 text-[10px] text-slate-300 font-semibold">
                <Sliders className="w-3 h-3 text-sky-400" /> Live H–E–V Weights
              </div>
              <div className="flex justify-between text-[10px] text-slate-400"><span>Hazard (H)</span><span className="mono">{wH.toFixed(2)}</span></div>
              <input type="range" min={0} max={1} step={0.05} value={wH} onChange={(e) => setWH(Number(e.target.value))} className="w-full accent-red-400" />
              <div className="flex justify-between text-[10px] text-slate-400"><span>Exposure (E)</span><span className="mono">{wE.toFixed(2)}</span></div>
              <input type="range" min={0} max={1} step={0.05} value={wE} onChange={(e) => setWE(Number(e.target.value))} className="w-full accent-amber-400" />
              <div className="flex justify-between text-[10px] text-slate-400"><span>Vulnerability (V)</span><span className="mono">{wV.toFixed(2)}</span></div>
              <input type="range" min={0} max={1} step={0.05} value={wV} onChange={(e) => setWV(Number(e.target.value))} className="w-full accent-purple-400" />
            </div>
          </div>

          {/* Floating Bottom-Right Legend */}
          <div className="absolute bottom-6 right-3 z-20 bg-[#0f172a]/90 backdrop-blur-md border border-slate-700/70 rounded-lg px-3 py-2 text-[11px] shadow-xl">
            <div className="font-semibold text-slate-200 mb-1">
              {LAYER_OPTIONS.find((l) => l.id === activeLayer)?.label}
            </div>
            {activeLayer === 'compound' ? (
              <div className="space-y-1">
                {[
                  ['#8e44ad', 'Compound High (Flood & Heat ≥ 50)'],
                  ['#2980b9', 'Flood-Dominant (≥ 50)'],
                  ['#d35400', 'Heat-Dominant (≥ 50)'],
                  ['#475569', 'Lower Combined (< 50)'],
                ].map(([c, lbl]) => (
                  <div key={lbl} className="flex items-center gap-2"><span className="w-3 h-3 rounded-sm inline-block" style={{ background: c }} />{lbl}</div>
                ))}
              </div>
            ) : (
              <div className="space-y-1">
                {[
                  ['#e74c3c', '70 – 100 (High)'],
                  ['#e67e22', '50 – 69 (Moderate-High)'],
                  ['#f1c40f', '25 – 49 (Moderate)'],
                  ['#2ecc71', '0 – 24 (Lower)'],
                ].map(([c, lbl]) => (
                  <div key={lbl} className="flex items-center gap-2"><span className="w-3 h-3 rounded-sm inline-block" style={{ background: c }} />{lbl}</div>
                ))}
              </div>
            )}
            {viewMode === 'prisms3d' && (
              <div className="text-[9px] text-amber-300/90 mt-1.5 border-t border-slate-700/60 pt-1">
                3D height = screening score (not flood depth)
              </div>
            )}
          </div>
        </div>

        {/* ZONE 4: RIGHT-HAND LOCATION INTELLIGENCE PANEL */}
        <aside className="w-80 xl:w-96 border-l border-slate-800 bg-[#111927] shrink-0 flex flex-col min-h-0">
          <LocationPanel
            detail={areaDetail}
            loading={detailLoading}
            defaultTab={activeLayer.startsWith('heat') || activeLayer === 'lst_summer_mean_c' ? 'heat' : 'flood'}
          />
        </aside>

        {/* ZONE 5: COLLAPSIBLE ANALYTICAL INSIGHTS DRAWER */}
        <AnalyticsDrawer
          section={section}
          summary={summary}
          trends={trends}
          drivers={drivers}
          provenance={provenance}
          onClose={() => setSection('explorer3d')}
        />
      </div>
    </div>
  );
}

export default App;
