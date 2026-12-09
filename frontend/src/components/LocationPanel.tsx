import React, { useState } from 'react';
import { AreaDetail, Recommendation } from '../types';
import { ShieldAlert, Droplets, Flame, Info, CheckCircle2, Layers, Maximize2 } from 'lucide-react';
import { InterventionDetailModal } from './InterventionDetailModal';

interface LocationPanelProps {
  detail: AreaDetail | null;
  loading: boolean;
  defaultTab: 'flood' | 'heat';
}

export const LocationPanel: React.FC<LocationPanelProps> = ({ detail, loading, defaultTab }) => {
  const [tab, setTab] = useState<'flood' | 'heat'>(defaultTab);
  const [showProv, setShowProv] = useState(false);
  const [selectedRec, setSelectedRec] = useState<Recommendation | null>(null);

  if (loading) {
    return (
      <div className="p-4 text-xs text-slate-400 animate-pulse">
        Loading Bengaluru location intelligence...
      </div>
    );
  }

  if (!detail) {
    return (
      <div className="p-5 text-xs text-slate-400 flex flex-col gap-2">
        <div className="text-sm font-semibold text-slate-200">Select a Location on the 3D Map</div>
        <p>Click any Bengaluru spatial cell or BCAP reference pin to inspect Hazard (H), Exposure (E), Vulnerability (V), contributing indicators, and rule-based adaptation interventions.</p>
      </div>
    );
  }

  const p = detail.properties;
  const active = tab === 'flood' ? detail.flood : detail.heat;

  const tierBadge = (cat: string) => {
    if (cat === 'High') return 'bg-red-500/20 text-red-300 border-red-500/40';
    if (cat === 'Moderate-High') return 'bg-orange-500/20 text-orange-300 border-orange-500/40';
    if (cat === 'Moderate') return 'bg-yellow-500/20 text-yellow-300 border-yellow-500/40';
    return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40';
  };

  return (
    <div className="flex flex-col h-full overflow-y-auto p-3.5 gap-3 text-xs">
      {/* Header */}
      <div className="border-b border-slate-700/60 pb-2.5">
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="text-sm font-semibold text-slate-100 leading-tight">{p.cell_name}</div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              Zone: <span className="text-slate-300">{p.zone}</span> · <span className="mono">{p.cell_id}</span>
            </div>
          </div>
          <span className={`px-2 py-0.5 rounded border text-[10px] font-semibold uppercase ${tierBadge(active.category)}`}>
            {active.category}
          </span>
        </div>

        <div className="grid grid-cols-3 gap-1.5 mt-2.5 text-[11px]">
          <div className="bg-[#162032] rounded p-1.5 border border-slate-700/40">
            <div className="text-slate-400 text-[10px]">Est. Pop</div>
            <div className="font-semibold text-slate-100 mono">{Number(p.estimated_population).toLocaleString()}</div>
          </div>
          <div className="bg-[#162032] rounded p-1.5 border border-slate-700/40">
            <div className="text-slate-400 text-[10px]">Elevation</div>
            <div className="font-semibold text-slate-100 mono">{Number(p.elevation_mean_m).toFixed(0)} m</div>
          </div>
          <div className="bg-[#162032] rounded p-1.5 border border-slate-700/40">
            <div className="text-slate-400 text-[10px]">LST Proxy</div>
            <div className="font-semibold text-orange-300 mono">{Number(p.lst_summer_mean_c).toFixed(1)} °C</div>
          </div>
        </div>
      </div>

      {/* Flood / Heat Switch */}
      <div className="grid grid-cols-2 gap-1 bg-[#0b111a] p-1 rounded-md border border-slate-700/50">
        <button
          onClick={() => setTab('flood')}
          className={`flex items-center justify-center gap-1.5 py-1.5 rounded text-[11px] font-medium transition ${
            tab === 'flood' ? 'bg-sky-500/20 text-sky-300 border border-sky-500/40' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Droplets className="w-3.5 h-3.5" /> Flood ({detail.flood.score.toFixed(1)})
        </button>
        <button
          onClick={() => setTab('heat')}
          className={`flex items-center justify-center gap-1.5 py-1.5 rounded text-[11px] font-medium transition ${
            tab === 'heat' ? 'bg-orange-500/20 text-orange-300 border border-orange-500/40' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Flame className="w-3.5 h-3.5" /> Heat ({detail.heat.score.toFixed(1)})
        </button>
      </div>

      {/* H-E-V Decomposition */}
      <div className="bg-[#162032] rounded-lg p-2.5 border border-slate-700/50">
        <div className="flex items-center justify-between mb-2">
          <span className="font-semibold text-slate-200">IPCC H–E–V Breakdown</span>
          <span className="mono font-bold text-sky-300">{active.score.toFixed(1)} / 100</span>
        </div>
        {[
          { label: 'Hazard (H)', val: active.H, color: 'bg-red-400' },
          { label: 'Exposure (E)', val: active.E, color: 'bg-amber-400' },
          { label: 'Vulnerability (V)', val: active.V, color: 'bg-purple-400' },
        ].map((c) => (
          <div key={c.label} className="mb-1.5 last:mb-0">
            <div className="flex justify-between text-[11px] text-slate-300 mb-0.5">
              <span>{c.label}</span>
              <span className="mono">{c.val.toFixed(1)}</span>
            </div>
            <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
              <div className={`h-full ${c.color}`} style={{ width: `${Math.min(100, c.val)}%` }} />
            </div>
          </div>
        ))}
      </div>

      {/* Why at Risk */}
      <div className="bg-sky-950/30 border border-sky-500/25 rounded-lg p-2.5 text-[11px] text-slate-200 leading-relaxed">
        <div className="flex items-center gap-1.5 font-semibold text-sky-300 mb-1">
          <ShieldAlert className="w-3.5 h-3.5" /> Why This Location Is At Risk
        </div>
        {active.explanation}
      </div>

      {/* Top Indicators */}
      <div>
        <div className="font-semibold text-slate-200 mb-1.5">Top Contributing Indicators (0–100)</div>
        <div className="flex flex-col gap-1.5">
          {active.top_factors.map((f) => (
            <div key={f.indicator} className="bg-[#162032] px-2.5 py-1.5 rounded border border-slate-700/40">
              <div className="flex justify-between text-[11px]">
                <span className="text-slate-300 truncate pr-2">{f.label}</span>
                <span className="mono font-semibold text-slate-100">{f.score.toFixed(1)}</span>
              </div>
              <div className="w-full h-1 bg-slate-800 rounded-full mt-1">
                <div className="h-full bg-sky-400 rounded-full" style={{ width: `${Math.min(100, f.score)}%` }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Rule-Based Adaptation Recommendations */}
      <div>
        <div className="font-semibold text-slate-200 mb-1.5 flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Recommended Interventions
        </div>
        <div className="flex flex-col gap-1.5">
          {active.recommendations.map((r, i) => (
            <div key={r.id || i} className="bg-emerald-950/25 border border-emerald-500/25 rounded p-2.5 text-[11px]">
              <div className="font-semibold text-emerald-200">{r.title}</div>
              <div className="text-emerald-400/90 text-[10px] mt-0.5">Trigger: {r.trigger}</div>
              <div className="text-slate-200 mt-1">{r.action}</div>
              <button
                onClick={() => setSelectedRec(r)}
                className="mt-2 inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300 border border-emerald-500/30 text-[10px] font-medium transition"
              >
                <Maximize2 className="w-3 h-3" /> Expand Steps, Diagram &amp; Research ({r.steps?.length || 0})
              </button>
            </div>
          ))}
        </div>
      </div>

      <InterventionDetailModal
        recommendation={selectedRec}
        cellName={p.cell_name}
        onClose={() => setSelectedRec(null)}
      />

      {/* Data Provenance */}
      <button
        onClick={() => setShowProv(!showProv)}
        className="flex items-center justify-between bg-[#162032] px-2.5 py-1.5 rounded border border-slate-700/50 text-[11px] text-slate-300 hover:text-white"
      >
        <span className="flex items-center gap-1.5"><Layers className="w-3.5 h-3.5 text-sky-400" /> Data Provenance & Resolution</span>
        <Info className="w-3.5 h-3.5" />
      </button>
      {showProv && (
        <div className="bg-[#0b111a] border border-slate-700/50 rounded p-2 text-[10px] text-slate-400 space-y-1">
          <div>• <b>Climate:</b> ERA5 / Open-Meteo (~9–25 km, 2015–2025, Modelled)</div>
          <div>• <b>Elevation:</b> Copernicus DEM / SRTM (~90 m sampled, Observed)</div>
          <div>• <b>Urban/Infra:</b> OpenStreetMap (Vector, 2026 snapshot)</div>
          <div>• <b>Imperviousness:</b> {p.impervious_pct}% | <b>NDVI Proxy:</b> {p.ndvi_proxy}</div>
          <div className="text-amber-300/90 pt-1">Note: Screening index (0–100) only; not a flood-depth or disaster forecast.</div>
        </div>
      )}
    </div>
  );
};
