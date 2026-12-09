import React from 'react';
import { X, BarChart3, CheckCircle, Globe2, Database } from 'lucide-react';
import { NavSection, SummaryResponse } from '../types';

interface AnalyticsDrawerProps {
  section: NavSection;
  summary: SummaryResponse | null;
  trends: any[];
  drivers: any;
  provenance: Record<string, any>;
  onClose: () => void;
}

export const AnalyticsDrawer: React.FC<AnalyticsDrawerProps> = ({
  section,
  summary,
  trends,
  drivers,
  provenance,
  onClose,
}) => {
  if (!['overview', 'adaptation', 'data'].includes(section)) return null;

  return (
    <div className="absolute inset-x-4 bottom-4 top-16 z-30 bg-[#0f172a]/95 backdrop-blur-md border border-slate-700/70 rounded-xl shadow-2xl flex flex-col overflow-hidden">
      <div className="flex items-center justify-between px-5 py-3 border-b border-slate-700/60 bg-[#111927]">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
          {section === 'overview' && <><BarChart3 className="w-4 h-4 text-sky-400" /> Bengaluru Climate Overview & ERA5 Historical Trends (2015–2025)</>}
          {section === 'adaptation' && <><CheckCircle className="w-4 h-4 text-emerald-400" /> BCAP Validation & Weighting Sensitivity Analysis</>}
          {section === 'data' && <><Globe2 className="w-4 h-4 text-amber-400" /> Data Provenance & Separate Climate Drivers Monitor (ENSO / IOD / MJO)</>}
        </div>
        <button
          onClick={onClose}
          className="flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-slate-200"
        >
          <X className="w-3.5 h-3.5" /> Return to 3D GIS Map
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-5 text-xs space-y-5">
        {section === 'overview' && summary && (
          <>
            <div className="grid grid-cols-4 gap-3">
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">KSNDMC Flood Events (2013–20)</div>
                <div className="text-xl font-bold text-sky-300 mono mt-1">
                  {summary.bcap_reference.historical_flood_events_2013_2020?.toLocaleString()}
                </div>
              </div>
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">BCAP Flood-Vulnerable Spots</div>
                <div className="text-xl font-bold text-sky-300 mono mt-1">
                  {summary.bcap_reference.flood_vulnerable_locations_identified}
                </div>
              </div>
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">Warming Rate (since 1975)</div>
                <div className="text-xl font-bold text-orange-300 mono mt-1">
                  +{summary.bcap_reference.mean_temp_increase_per_decade_since_1975_c} °C/dec
                </div>
              </div>
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">Urban–Rural Night LST Delta</div>
                <div className="text-xl font-bold text-red-300 mono mt-1">
                  &gt;{summary.bcap_reference.urban_rural_nighttime_lst_diff_c} °C
                </div>
              </div>
            </div>

            <div className="bg-[#162032] p-4 rounded-lg border border-slate-700/50">
              <div className="font-semibold text-slate-200 mb-3">ERA5 Annual Climate Summary — Bengaluru (2015–2025)</div>
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-700 text-slate-400">
                      <th className="py-1.5 pr-3">Year</th>
                      <th className="py-1.5 pr-3">Mean Temp (°C)</th>
                      <th className="py-1.5 pr-3">Temp Anomaly (°C)</th>
                      <th className="py-1.5 pr-3">Total Rainfall (mm)</th>
                      <th className="py-1.5 pr-3">Rain Anomaly (%)</th>
                      <th className="py-1.5 pr-3">Hot Days (&ge;35°C)</th>
                      <th className="py-1.5">Heavy Rain Days (&ge;30mm)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {trends.map((t) => (
                      <tr key={t.year} className="border-b border-slate-800/70 mono">
                        <td className="py-1.5 pr-3 font-semibold text-slate-200">{t.year}</td>
                        <td className="py-1.5 pr-3">{t.mean_temp_c}</td>
                        <td className={`py-1.5 pr-3 ${t.temp_anom_c >= 0 ? 'text-orange-300' : 'text-sky-300'}`}>
                          {t.temp_anom_c >= 0 ? `+${t.temp_anom_c}` : t.temp_anom_c}
                        </td>
                        <td className="py-1.5 pr-3">{t.total_precip_mm}</td>
                        <td className={`py-1.5 pr-3 ${t.rain_anom_pct >= 0 ? 'text-emerald-300' : 'text-amber-300'}`}>
                          {t.rain_anom_pct >= 0 ? `+${t.rain_anom_pct}%` : `${t.rain_anom_pct}%`}
                        </td>
                        <td className="py-1.5 pr-3">{t.hot_days}</td>
                        <td className="py-1.5">{t.heavy_rain_days}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {section === 'adaptation' && summary && (
          <>
            <div className="grid grid-cols-4 gap-3">
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">BCAP Flood Ref Mean</div>
                <div className="text-xl font-bold text-sky-300 mono mt-1">
                  {summary.validation.bcap_validation.flood_ref_mean_score}
                </div>
                <div className="text-[10px] text-slate-400">vs {summary.validation.bcap_validation.flood_nonref_mean_score} non-ref</div>
              </div>
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">Flood Top-35% Overlap</div>
                <div className="text-xl font-bold text-emerald-300 mono mt-1">
                  {summary.validation.bcap_validation.flood_top35_overlap_pct}%
                </div>
              </div>
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">BCAP Heat Ref Mean</div>
                <div className="text-xl font-bold text-orange-300 mono mt-1">
                  {summary.validation.bcap_validation.heat_ref_mean_score}
                </div>
                <div className="text-[10px] text-slate-400">vs {summary.validation.bcap_validation.heat_nonref_mean_score} non-ref</div>
              </div>
              <div className="bg-[#162032] p-3 rounded-lg border border-slate-700/50">
                <div className="text-slate-400">Heat Top-35% Overlap</div>
                <div className="text-xl font-bold text-emerald-300 mono mt-1">
                  {summary.validation.bcap_validation.heat_top35_overlap_pct}%
                </div>
              </div>
            </div>

            <div className="bg-[#162032] p-4 rounded-lg border border-slate-700/50">
              <div className="font-semibold text-slate-200 mb-3">Weighting Sensitivity Analysis (Spearman Rank Correlation vs Baseline)</div>
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-700 text-slate-400">
                    <th className="py-1.5 pr-3">Weighting Scheme (H / E / V)</th>
                    <th className="py-1.5 pr-3">Flood Spearman ρ</th>
                    <th className="py-1.5 pr-3">Flood Top-20 Overlap</th>
                    <th className="py-1.5 pr-3">Heat Spearman ρ</th>
                    <th className="py-1.5">Heat Top-20 Overlap</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.validation.sensitivity_analysis.map((s) => (
                    <tr key={s.scheme} className="border-b border-slate-800/70 mono">
                      <td className="py-1.5 pr-3 font-sans font-medium text-slate-200">{s.scheme}</td>
                      <td className="py-1.5 pr-3 text-sky-300">{s.flood_spearman_r}</td>
                      <td className="py-1.5 pr-3">{s.flood_top20_overlap_pct}%</td>
                      <td className="py-1.5 pr-3 text-orange-300">{s.heat_spearman_r}</td>
                      <td className="py-1.5">{s.heat_top20_overlap_pct}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}

        {section === 'data' && (
          <>
            {drivers && (
              <div className="bg-[#162032] p-4 rounded-lg border border-amber-500/30">
                <div className="font-semibold text-amber-300 mb-2">
                  Separate Climate Drivers Monitor (ENSO, IOD, MJO — Contextual Only, Not in Local Score)
                </div>
                <div className="grid grid-cols-3 gap-3 mb-3">
                  <div className="bg-[#0b111a] p-2.5 rounded border border-slate-700/50">
                    <div className="text-slate-400">ENSO Niño 3.4 ({drivers.latest_nino_date})</div>
                    <div className="text-lg font-bold text-slate-100 mono">{drivers.latest_nino34} °C · {drivers.enso_state}</div>
                  </div>
                  <div className="bg-[#0b111a] p-2.5 rounded border border-slate-700/50">
                    <div className="text-slate-400">IOD DMI ({drivers.latest_dmi_date})</div>
                    <div className="text-lg font-bold text-slate-100 mono">{drivers.latest_dmi} °C · {drivers.iod_state}</div>
                  </div>
                  <div className="bg-[#0b111a] p-2.5 rounded border border-slate-700/50">
                    <div className="text-slate-400">Bengaluru JJAS Rain–Niño3.4 Corr</div>
                    <div className="text-lg font-bold text-sky-300 mono">{drivers.jjas_nino_corr}</div>
                  </div>
                </div>
                <p className="text-slate-300 leading-relaxed">{drivers.interpretation}</p>
              </div>
            )}

            <div className="bg-[#162032] p-4 rounded-lg border border-slate-700/50">
              <div className="font-semibold text-slate-200 mb-3 flex items-center gap-1.5">
                <Database className="w-4 h-4 text-sky-400" /> Dataset Provenance & Spatial Resolution Register
              </div>
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-700 text-slate-400">
                    <th className="py-1.5 pr-3">Dataset</th>
                    <th className="py-1.5 pr-3">Source</th>
                    <th className="py-1.5 pr-3">Resolution</th>
                    <th className="py-1.5 pr-3">Coverage</th>
                    <th className="py-1.5">Limitations</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.values(provenance).map((v: any) => (
                    <tr key={v.name} className="border-b border-slate-800/70">
                      <td className="py-2 pr-3 font-medium text-slate-200">{v.name}</td>
                      <td className="py-2 pr-3 text-slate-300">{v.source}</td>
                      <td className="py-2 pr-3 mono text-sky-300">{v.spatial_resolution}</td>
                      <td className="py-2 pr-3 text-slate-300">{v.temporal_coverage}</td>
                      <td className="py-2 text-slate-400">{v.limitations}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
};
