import React, { useState } from 'react';
import { Recommendation } from '../types';
import { X, ListChecks, Image as ImageIcon, BookOpen, CheckCircle2, ArrowRight } from 'lucide-react';

interface InterventionDetailModalProps {
  recommendation: Recommendation | null;
  cellName: string;
  onClose: () => void;
}

const ProcedureDiagram: React.FC<{ diagramKey: string }> = ({ diagramKey }) => {
  switch (diagramKey) {
    case 'rajakaluve_cross_section':
      return (
        <svg viewBox="0 0 640 260" className="w-full h-auto rounded-lg bg-[#09111d] border border-slate-700/60">
          <text x="20" y="24" fill="#38bdf8" fontSize="13" fontWeight="bold">Rajakaluve Desilting &amp; 30m Riparian Buffer Cross-Section</text>
          {/* Buffer zone */}
          <rect x="20" y="130" width="150" height="80" fill="#14532d" opacity="0.55" />
          <text x="30" y="122" fill="#86efac" fontSize="10">30m Vegetated Setback</text>
          <circle cx="60" cy="105" r="18" fill="#22c55e" opacity="0.7" />
          <rect x="57" y="118" width="6" height="16" fill="#78350f" />
          <circle cx="120" cy="110" r="14" fill="#16a34a" opacity="0.7" />
          <rect x="117" y="120" width="6" height="14" fill="#78350f" />
          {/* Trapezoidal Channel */}
          <polygon points="170,130 220,210 420,210 470,130" fill="#0c4a6e" opacity="0.75" stroke="#38bdf8" strokeWidth="2" />
          {/* Desilted zone */}
          <polygon points="210,192 220,210 420,210 430,192" fill="#92400e" opacity="0.75" stroke="#f59e0b" strokeDasharray="4 3" />
          <text x="245" y="205" fill="#fde68a" fontSize="10">Dredged Silt Layer (0.1–0.3% slope)</text>
          <text x="255" y="165" fill="#bae6fd" fontSize="11" fontWeight="bold">Design Storm Conveyance</text>
          {/* Gabion & Silt Trap */}
          <rect x="470" y="130" width="150" height="80" fill="#1e293b" />
          <rect x="472" y="130" width="24" height="45" fill="#475569" stroke="#94a3b8" />
          <text x="502" y="148" fill="#cbd5e1" fontSize="10">Gabion Toe-Wall</text>
          <text x="502" y="165" fill="#94a3b8" fontSize="10">+ 1.5m Upstream</text>
          <text x="502" y="178" fill="#94a3b8" fontSize="10">Silt Trap Chamber</text>
          <line x1="20" y1="232" x2="620" y2="232" stroke="#334155" />
          <text x="20" y="248" fill="#94a3b8" fontSize="10">Specs: 100m DGPS bathymetric spacing · 30–50m no-build lake-chain buffer · Vetiver bank stabilization</text>
        </svg>
      );

    case 'bioswale_layers':
      return (
        <svg viewBox="0 0 640 260" className="w-full h-auto rounded-lg bg-[#09111d] border border-slate-700/60">
          <text x="20" y="24" fill="#34d399" fontSize="13" fontWeight="bold">Curb-Cut Bioswale &amp; Permeable Pavement Vertical Profile</text>
          {/* Road + Curb cut */}
          <rect x="20" y="85" width="160" height="25" fill="#334155" />
          <text x="35" y="102" fill="#e2e8f0" fontSize="10">Asphalt / Permeable Pavers</text>
          <path d="M 120 75 L 210 75 L 225 95" fill="none" stroke="#38bdf8" strokeWidth="2.5" />
          <text x="125" y="68" fill="#7dd3fc" fontSize="10">300mm Curb-Cut Runoff</text>
          {/* Bioswale Layers */}
          <rect x="210" y="95" width="320" height="20" fill="#78350f" />
          <text x="540" y="109" fill="#fde68a" fontSize="10">75mm Mulch</text>
          <rect x="210" y="115" width="320" height="45" fill="#92400e" opacity="0.85" />
          <text x="540" y="140" fill="#fed7aa" fontSize="10">450mm Sandy-Loam</text>
          <rect x="210" y="160" width="320" height="40" fill="#475569" />
          <text x="540" y="184" fill="#cbd5e1" fontSize="10">300mm Gravel (20–40mm)</text>
          {/* Underdrain pipe */}
          <circle cx="370" cy="182" r="11" fill="#0ea5e9" opacity="0.85" stroke="#e0f2fe" strokeWidth="1.5" />
          <text x="235" y="186" fill="#bae6fd" fontSize="10">150mm Perforated PVC Underdrain</text>
          {/* Native plants */}
          <path d="M 270 95 Q 260 60 280 50 M 270 95 Q 285 65 295 55 M 350 95 Q 340 55 360 45 M 440 95 Q 430 60 455 50" stroke="#22c55e" strokeWidth="2.5" fill="none" />
          <text x="305" y="55" fill="#86efac" fontSize="10">Native Sedges / Vetiver</text>
          <text x="20" y="238" fill="#94a3b8" fontSize="10">Specs: Infiltration target &gt;=15 mm/hr · Geotextile trench liner · 30–55% peak runoff reduction</text>
        </svg>
      );

    case 'urban_canopy':
      return (
        <svg viewBox="0 0 640 260" className="w-full h-auto rounded-lg bg-[#09111d] border border-slate-700/60">
          <text x="20" y="24" fill="#fb923c" fontSize="13" fontWeight="bold">Street Canopy Cooling &amp; 1.5m Structural Tree-Pit Detail</text>
          {/* Left: Unshaded */}
          <rect x="25" y="150" width="240" height="28" fill="#475569" />
          <text x="55" y="168" fill="#fca5a5" fontSize="11" fontWeight="bold">Unshaded Asphalt: ~52°C</text>
          <circle cx="145" cy="70" r="20" fill="#f59e0b" opacity="0.85" />
          <line x1="145" y1="95" x2="145" y2="145" stroke="#fbbf24" strokeWidth="2" strokeDasharray="3 3" />
          {/* Right: Shaded */}
          <rect x="330" y="150" width="280" height="28" fill="#1e293b" stroke="#38bdf8" strokeWidth="1" />
          <text x="355" y="168" fill="#86efac" fontSize="11" fontWeight="bold">40% Canopy Shade: ~34°C (-2 to -5°C LST)</text>
          <circle cx="470" cy="88" r="44" fill="#16a34a" opacity="0.75" />
          <rect x="464" y="112" width="12" height="38" fill="#78350f" />
          {/* Tree Pit */}
          <rect x="430" y="178" width="80" height="35" fill="#78350f" opacity="0.75" stroke="#22c55e" strokeDasharray="3 2" />
          <text x="412" y="228" fill="#cbd5e1" fontSize="10">1.5m × 1.5m × 1.2m Structural Soil Pit</text>
          <text x="20" y="248" fill="#94a3b8" fontSize="10">Species: Pongamia, Rain Tree, Neem, Jamun (8–10m spacing) · Tertiary greywater drip irrigation</text>
        </svg>
      );

    case 'cool_roof_albedo':
      return (
        <svg viewBox="0 0 640 260" className="w-full h-auto rounded-lg bg-[#09111d] border border-slate-700/60">
          <text x="20" y="24" fill="#fbbf24" fontSize="13" fontWeight="bold">High-SRI Cool-Roof Reflective Stack (SRI &gt;= 78)</text>
          {/* Dark Roof */}
          <rect x="30" y="135" width="240" height="25" fill="#334155" />
          <text x="50" y="152" fill="#fca5a5" fontSize="11">Uncoated Roof: ~65°C (Albedo 0.15)</text>
          <line x1="120" y1="60" x2="140" y2="130" stroke="#f87171" strokeWidth="3" />
          <text x="55" y="85" fill="#fca5a5" fontSize="10">85% Heat Absorbed</text>
          {/* Cool Roof */}
          <rect x="350" y="143" width="250" height="22" fill="#475569" />
          <rect x="350" y="136" width="250" height="7" fill="#cbd5e1" />
          <rect x="350" y="128" width="250" height="8" fill="#f8fafc" />
          <text x="365" y="185" fill="#bae6fd" fontSize="11" fontWeight="bold">Cool-Coated Roof: ~38°C (Albedo 0.75)</text>
          <line x1="430" y1="60" x2="465" y2="124" stroke="#fbbf24" strokeWidth="2.5" />
          <line x1="465" y1="124" x2="515" y2="60" stroke="#e0f2fe" strokeWidth="2.5" />
          <text x="480" y="90" fill="#bae6fd" fontSize="10">75–85% Reflected</text>
          <text x="20" y="220" fill="#cbd5e1" fontSize="10">Layer Stack: Cleaned RCC/Metal Deck -&gt; Elastomeric Crack-Seal Primer -&gt; 2× White Acrylic Topcoat (300 µm)</text>
          <text x="20" y="242" fill="#94a3b8" fontSize="10">Impact: -10 to -20°C roof surface temperature · -2 to -4°C indoor peak temperature</text>
        </svg>
      );

    case 'blue_green_infra':
      return (
        <svg viewBox="0 0 640 260" className="w-full h-auto rounded-lg bg-[#09111d] border border-slate-700/60">
          <text x="20" y="24" fill="#c084fc" fontSize="13" fontWeight="bold">Integrated Blue-Green Infrastructure (Lake + Urban Forest)</text>
          {/* Treatment train */}
          <rect x="20" y="105" width="90" height="50" rx="6" fill="#334155" stroke="#94a3b8" />
          <text x="30" y="134" fill="#e2e8f0" fontSize="10">Sewage Diversion</text>
          <line x1="110" y1="130" x2="140" y2="130" stroke="#38bdf8" strokeWidth="2" />
          <rect x="140" y="105" width="110" height="50" rx="6" fill="#14532d" stroke="#22c55e" />
          <text x="152" y="134" fill="#86efac" fontSize="10">Reed-Bed Wetland</text>
          <line x1="250" y1="130" x2="280" y2="130" stroke="#38bdf8" strokeWidth="2" />
          <ellipse cx="375" cy="130" rx="95" ry="42" fill="#0369a1" opacity="0.8" stroke="#38bdf8" strokeWidth="2" />
          <text x="325" y="128" fill="#e0f2fe" fontSize="11" fontWeight="bold">Rejuvenated Lake</text>
          <text x="330" y="143" fill="#bae6fd" fontSize="10">Flood Detention</text>
          <line x1="470" y1="130" x2="500" y2="130" stroke="#38bdf8" strokeWidth="2" />
          <rect x="500" y="95" width="115" height="70" rx="8" fill="#166534" opacity="0.75" stroke="#4ade80" />
          <text x="512" y="126" fill="#dcfce7" fontSize="10" fontWeight="bold">Riparian Forest</text>
          <text x="515" y="142" fill="#bbf7d0" fontSize="10">2–4°C Cooling</text>
          <text x="20" y="220" fill="#cbd5e1" fontSize="10">Dual Co-Benefits: Attenuates extreme storm surges while creating downwind evaporative cooling corridors.</text>
        </svg>
      );

    default:
      return (
        <svg viewBox="0 0 640 240" className="w-full h-auto rounded-lg bg-[#09111d] border border-slate-700/60">
          <text x="20" y="26" fill="#38bdf8" fontSize="13" fontWeight="bold">Operational Implementation &amp; Monitoring Workflow</text>
          <rect x="25" y="75" width="170" height="70" rx="8" fill="#162032" stroke="#38bdf8" />
          <text x="42" y="105" fill="#e0f2fe" fontSize="11" fontWeight="bold">1. Site Audit &amp; Threshold</text>
          <text x="42" y="124" fill="#94a3b8" fontSize="10">Telemetry / Risk Trigger</text>
          <line x1="195" y1="110" x2="235" y2="110" stroke="#38bdf8" strokeWidth="2" />
          <rect x="235" y="75" width="170" height="70" rx="8" fill="#162032" stroke="#34d399" />
          <text x="252" y="105" fill="#dcfce7" fontSize="11" fontWeight="bold">2. Field Deployment</text>
          <text x="252" y="124" fill="#94a3b8" fontSize="10">Engineering / Facility Prep</text>
          <line x1="405" y1="110" x2="445" y2="110" stroke="#34d399" strokeWidth="2" />
          <rect x="445" y="75" width="170" height="70" rx="8" fill="#162032" stroke="#a855f7" />
          <text x="462" y="105" fill="#f3e8ff" fontSize="11" fontWeight="bold">3. Verification &amp; SOP</text>
          <text x="462" y="124" fill="#94a3b8" fontSize="10">Post-event / Seasonal Audit</text>
          <text x="25" y="195" fill="#94a3b8" fontSize="10">Refer to the Procedure Steps tab for exact dimensions, equipment specs, and ward-level execution details.</text>
        </svg>
      );
  }
};

export const InterventionDetailModal: React.FC<InterventionDetailModalProps> = ({
  recommendation,
  cellName,
  onClose,
}) => {
  const [activeTab, setActiveTab] = useState<'steps' | 'diagram' | 'research'>('steps');

  if (!recommendation) return null;

  const steps = recommendation.steps ?? [];
  const research = recommendation.research_basis ?? [];
  const title = recommendation.title || 'Adaptation Intervention';
  const expectedImpact = recommendation.expected_impact || recommendation.action;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 backdrop-blur-sm p-4">
      <div className="w-full max-w-3xl max-h-[88vh] flex flex-col bg-[#0f1724] border border-slate-700/80 rounded-xl shadow-2xl overflow-hidden text-xs">
        {/* Header */}
        <div className="flex items-start justify-between gap-3 px-5 py-4 border-b border-slate-700/70 bg-[#131d2e]">
          <div>
            <div className="text-[11px] text-emerald-400 font-semibold uppercase tracking-wide flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5" /> Adaptation Playbook · {cellName}
            </div>
            <h2 className="text-base font-bold text-slate-100 mt-0.5">{title}</h2>
            <p className="text-[11px] text-slate-300 mt-1">{recommendation.action}</p>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
            aria-label="Close intervention details"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Trigger & Expected Impact Banner */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2 px-5 py-2.5 bg-[#0b111a] border-b border-slate-800 text-[11px]">
          <div className="text-slate-300">
            <span className="text-emerald-400 font-semibold">Trigger: </span>
            {recommendation.trigger}
          </div>
          <div className="text-slate-300">
            <span className="text-sky-400 font-semibold">Expected Impact: </span>
            {expectedImpact}
          </div>
        </div>

        {/* Sub-Tabs */}
        <div className="flex gap-1 px-5 pt-3 border-b border-slate-800 bg-[#0f1724]">
          <button
            onClick={() => setActiveTab('steps')}
            className={`flex items-center gap-1.5 px-3 py-2 text-xs font-medium border-b-2 transition ${
              activeTab === 'steps'
                ? 'border-emerald-400 text-emerald-300'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <ListChecks className="w-3.5 h-3.5" /> Procedure Steps ({steps.length})
          </button>
          <button
            onClick={() => setActiveTab('diagram')}
            className={`flex items-center gap-1.5 px-3 py-2 text-xs font-medium border-b-2 transition ${
              activeTab === 'diagram'
                ? 'border-sky-400 text-sky-300'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <ImageIcon className="w-3.5 h-3.5" /> Technical Diagram
          </button>
          <button
            onClick={() => setActiveTab('research')}
            className={`flex items-center gap-1.5 px-3 py-2 text-xs font-medium border-b-2 transition ${
              activeTab === 'research'
                ? 'border-purple-400 text-purple-300'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" /> Research Basis ({research.length})
          </button>
        </div>

        {/* Body */}
        <div className="p-5 overflow-y-auto flex-1 space-y-3">
          {activeTab === 'steps' && (
            <div className="space-y-3">
              {steps.map((s) => (
                <div key={s.step} className="bg-[#162032] border border-slate-700/60 rounded-lg p-3.5">
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold mono text-[11px]">
                        Step {s.step}
                      </span>
                      <span className="font-semibold text-slate-100 text-xs">{s.phase}</span>
                    </div>
                  </div>
                  <p className="text-slate-200 leading-relaxed text-[11px]">{s.detail}</p>
                  <div className="mt-2 pt-2 border-t border-slate-700/50 flex items-center justify-between gap-2 text-[10px] text-sky-300">
                    <span>
                      <b>Visual / Image Spec:</b> {s.image_detail}
                    </span>
                    <button
                      onClick={() => setActiveTab('diagram')}
                      className="shrink-0 inline-flex items-center gap-1 text-sky-400 hover:text-sky-200 underline"
                    >
                      View Diagram <ArrowRight className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'diagram' && (
            <div className="space-y-3">
              <ProcedureDiagram diagramKey={recommendation.diagram_key} />
              <div className="bg-[#162032] border border-slate-700/50 rounded-lg p-3 space-y-1.5 text-[11px]">
                <div className="font-semibold text-slate-200">Procedure Image Callouts</div>
                {steps.map((s) => (
                  <div key={s.step} className="text-slate-300">
                    <span className="text-sky-300 font-semibold">Step {s.step} ({s.phase}):</span> {s.image_detail}
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'research' && (
            <div className="space-y-2.5">
              {research.map((cit, idx) => (
                <div key={idx} className="bg-[#162032] border border-purple-500/30 rounded-lg p-3.5">
                  <div className="font-semibold text-purple-300 text-xs">{cit.source}</div>
                  <p className="text-slate-200 mt-1 leading-relaxed text-[11px]">{cit.finding}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
