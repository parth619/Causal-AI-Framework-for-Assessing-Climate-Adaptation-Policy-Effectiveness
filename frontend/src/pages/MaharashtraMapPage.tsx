import React, { useEffect, useState, useMemo } from 'react';
import { Link } from 'react-router-dom';
import { useResearch } from '../context/ResearchContext';
import { MaharashtraMap, MapLayerMode } from '../components/map/MaharashtraMap';
import { apiClient } from '../api/client';
import {
  MapPin, Layers, AlertTriangle, RefreshCw, ArrowRight, ShieldCheck, Calendar, RotateCcw
} from 'lucide-react';

const LAYER_OPTIONS: { id: MapLayerMode; label: string }[] = [
  { id: 'rainfall', label: 'Rainfall (WRIS)' },
  { id: 'groundwater', label: 'Groundwater' },
  { id: 'river_discharge', label: 'River Discharge' },
  { id: 'flooded_area', label: 'Flooded Area (Static)' },
  { id: 'flood_damage', label: 'Flood Damage' },
  { id: 'policy_coverage', label: 'Policy Coverage' },
  { id: 'vulnerability', label: 'Vulnerability (Qualitative)' },
];

const YEARS = Array.from({ length: 2025 - 2007 + 1 }, (_, i) => 2007 + i);

const LEGEND_ITEMS: Record<string, { color: string; label: string }[]> = {
  rainfall: [
    { color: '#0f766e', label: '>= 2,500 mm' },
    { color: '#0284c7', label: '1,500 – 2,499 mm' },
    { color: '#38bdf8', label: '800 – 1,499 mm' },
    { color: '#bae6fd', label: '< 800 mm' },
    { color: '#cbd5e1', label: 'Not available' },
  ],
  groundwater: [
    { color: '#10b981', label: '< 3 m (Shallow)' },
    { color: '#0ea5e9', label: '3 – 5.9 m' },
    { color: '#f59e0b', label: '6 – 8.9 m' },
    { color: '#b45309', label: '>= 9 m (Deep)' },
    { color: '#cbd5e1', label: 'Not available' },
  ],
  river_discharge: [
    { color: '#1d4ed8', label: '>= 200 m³/s' },
    { color: '#0284c7', label: '50 – 199 m³/s' },
    { color: '#38bdf8', label: '10 – 49 m³/s' },
    { color: '#7dd3fc', label: '< 10 m³/s' },
    { color: '#cbd5e1', label: 'Not available (17 dists)' },
  ],
  flooded_area: [
    { color: '#be123c', label: '>= 1.50% (Static)' },
    { color: '#ea580c', label: '0.75 – 1.49% (Static)' },
    { color: '#f59e0b', label: '0.25 – 0.74% (Static)' },
    { color: '#10b981', label: '< 0.25% (Static)' },
  ],
  flood_damage: [
    { color: '#cbd5e1', label: 'DATA NOT AVAILABLE (0/720 verified)' },
  ],
  policy_coverage: [
    { color: '#065f46', label: '6+ Verified Implemented/Completed' },
    { color: '#059669', label: '4 – 5 Verified Implemented/Completed' },
    { color: '#34d399', label: '1 – 3 Verified Implemented/Completed' },
    { color: '#94a3b8', label: '0 Verified Implemented' },
  ],
  vulnerability: [
    { color: '#e11d48', label: 'Very High (Qualitative)' },
    { color: '#ea580c', label: 'High (Qualitative)' },
    { color: '#f59e0b', label: 'Moderate-High (Qualitative)' },
    { color: '#0284c7', label: 'Moderate (Qualitative)' },
    { color: '#10b981', label: 'Low (Qualitative)' },
  ],
};

export const MaharashtraMapPage: React.FC = () => {
  const { selectedDistrictId, setSelectedDistrictId, districts } = useResearch();
  const [activeLayer, setActiveLayer] = useState<MapLayerMode>('rainfall');
  const [selectedYear, setSelectedYear] = useState<number>(2021);
  const [mapPayload, setMapPayload] = useState<any | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    apiClient.getMapLayers(selectedYear)
      .then((res) => setMapPayload(res))
      .catch((err) => setError(err?.message || 'Failed to load verified map layers'))
      .finally(() => setLoading(false));
  }, [selectedYear]);

  const layerDataById = useMemo(() => {
    const map: Record<string, any> = {};
    (mapPayload?.districts || []).forEach((d: any) => {
      map[d.district_id] = d;
    });
    return map;
  }, [mapPayload]);

  const layerMeta = mapPayload?.layers_metadata?.[activeLayer];
  const selectedDist = districts.find((d) => d.district_id === selectedDistrictId);
  const selectedLayerRec = selectedDistrictId ? layerDataById[selectedDistrictId] : null;

  const fmtVal = (v: number | null | undefined, unit: string) =>
    v === null || v === undefined ? 'Not available' : `${v.toLocaleString()} ${unit}`;

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
            Maharashtra 36-District Geospatial Intelligence
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
            Verified hydro-meteorological layers, static flooded-area baseline, and Phase 6 policy coverage (Mumbai City &amp; Suburban separate)
          </p>
        </div>

        {/* Year Filter & Reset */}
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-2 bg-white dark:bg-slate-900 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-800 text-xs">
            <Calendar className="w-3.5 h-3.5 text-teal-600" />
            <span className="text-slate-500 font-medium">Year:</span>
            <select
              value={selectedYear}
              disabled={layerMeta?.is_static}
              onChange={(e) => setSelectedYear(Number(e.target.value))}
              className="bg-transparent font-mono font-bold text-slate-900 dark:text-slate-100 disabled:opacity-50"
            >
              {YEARS.map((y) => (
                <option key={y} value={y} className="bg-white dark:bg-slate-900">{y}</option>
              ))}
            </select>
            {layerMeta?.is_static && (
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                Static (Not Year-Dependent)
              </span>
            )}
          </div>

          <button
            onClick={() => { setActiveLayer('rainfall'); setSelectedYear(2021); setSelectedDistrictId(''); }}
            className="flex items-center gap-1 px-3 py-1.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Clear Filters</span>
          </button>
        </div>
      </div>

      {/* Layer Selector */}
      <div className="flex flex-wrap items-center gap-1.5 bg-white dark:bg-slate-900 p-1.5 rounded-2xl border border-slate-200 dark:border-slate-800 text-xs shadow-sm">
        {LAYER_OPTIONS.map((opt) => (
          <button
            key={opt.id}
            onClick={() => setActiveLayer(opt.id)}
            className={`px-3 py-1.5 rounded-xl font-semibold transition-all ${
              activeLayer === opt.id
                ? 'bg-emerald-700 text-white shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800'
            }`}
          >
            {opt.label}
          </button>
        ))}
      </div>

      {/* Explicit DATA NOT AVAILABLE Banner for Flood Damage */}
      {activeLayer === 'flood_damage' && (
        <div className="p-4 rounded-2xl bg-amber-50 dark:bg-amber-950/40 border border-amber-300 dark:border-amber-800 flex items-start gap-3 text-xs text-amber-900 dark:text-amber-200">
          <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <div>
            <div className="font-bold">DATA NOT AVAILABLE — Flood Damage (`flood_damage_crore`)</div>
            <div className="mt-0.5">
              Analytical Panel v2.0.0 contains 0 / 720 verified numeric flood-damage observations. Missing values are preserved as unavailable rather than fabricated.
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800">{error}</div>
      )}

      {/* Map + Info Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-3">
          <div className="h-[540px] rounded-2xl overflow-hidden border border-slate-200 dark:border-slate-800 shadow-sm relative">
            {loading && (
              <div className="absolute top-3 right-3 z-[500] bg-white/90 dark:bg-slate-900/90 px-2.5 py-1 rounded-lg text-[11px] flex items-center gap-1.5 border border-slate-200 dark:border-slate-700">
                <RefreshCw className="w-3 h-3 animate-spin text-teal-600" />
                <span>Updating layer...</span>
              </div>
            )}
            <MaharashtraMap
              onDistrictSelect={(id) => setSelectedDistrictId(id)}
              selectedDistrictId={selectedDistrictId}
              colorMode={activeLayer}
              layerDataById={layerDataById}
            />
          </div>

          {/* Legend & Provenance Strip */}
          <div className="bg-white dark:bg-slate-900/80 rounded-2xl p-4 border border-slate-200 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
            <div className="flex flex-wrap items-center gap-3">
              {(LEGEND_ITEMS[activeLayer] || []).map((item) => (
                <div key={item.label} className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-sm border border-slate-300 dark:border-slate-700" style={{ backgroundColor: item.color }} />
                  <span className="text-[11px] text-slate-700 dark:text-slate-300">{item.label}</span>
                </div>
              ))}
            </div>
            {layerMeta && (
              <div className="text-[10px] font-mono text-slate-500 dark:text-slate-400">
                Source: {layerMeta.source}
              </div>
            )}
          </div>
        </div>

        {/* District Information Panel */}
        <div className="space-y-4">
          {selectedDist && selectedLayerRec ? (
            <div className="bg-white dark:bg-slate-900/80 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
              <div>
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono font-bold uppercase text-teal-700 dark:text-teal-400">
                    {selectedDist.district_id} • Year {selectedYear}
                  </span>
                  <span className="text-[10px] px-2 py-0.5 rounded font-mono bg-slate-100 dark:bg-slate-950 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800">
                    {selectedDist.division} Division
                  </span>
                </div>
                <h2 className="text-lg font-black text-slate-900 dark:text-slate-100 mt-1">{selectedDist.district_name}</h2>
              </div>

              <div className="space-y-1.5 divide-y divide-slate-100 dark:divide-slate-800 text-xs">
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500">Rainfall (WRIS)</span>
                  <span className="font-mono font-semibold">{fmtVal(selectedLayerRec.wris_actual_rainfall_mm, 'mm')}</span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500">Groundwater Level</span>
                  <span className="font-mono font-semibold">{fmtVal(selectedLayerRec.groundwater_level_m, 'm')}</span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500">River Discharge</span>
                  <span className="font-mono font-semibold">{fmtVal(selectedLayerRec.river_discharge_mean_m3s_v2, 'm³/s')}</span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500">Flooded Area (Static)</span>
                  <span className="font-mono font-semibold">{fmtVal(selectedLayerRec.corrected_pct_flooded_area, '%')}</span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500">Flood Damage</span>
                  <span className="font-mono text-amber-600 dark:text-amber-400 font-semibold">Not available</span>
                </div>
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-500">Risk (Qualitative)</span>
                  <span className="font-semibold">{selectedLayerRec.historical_flood_risk}</span>
                </div>
              </div>

              {/* Verified Policies Covering District */}
              <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 font-mono flex items-center gap-1.5">
                  <ShieldCheck className="w-3.5 h-3.5" />
                  <span>Verified Implemented/Completed ({selectedLayerRec.verified_implemented_policy_count})</span>
                </div>
                <div className="max-h-36 overflow-y-auto space-y-1.5">
                  {(selectedLayerRec.verified_policies || []).map((p: any) => (
                    <div key={p.id} className="p-2 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-[11px]">
                      <div className="font-semibold text-slate-800 dark:text-slate-200">{p.policy_name}</div>
                      <div className="text-[10px] text-slate-500 font-mono">
                        {p.lifecycle_status} • {p.verification_status} {p.implementation_date ? `• Impl: ${p.implementation_date}` : ''}
                      </div>
                    </div>
                  ))}
                </div>
                {selectedLayerRec.approved_announced_policy_count > 0 && (
                  <div className="text-[10px] text-amber-700 dark:text-amber-400 font-mono">
                    + {selectedLayerRec.approved_announced_policy_count} Approved/Announced (not yet implemented)
                  </div>
                )}
              </div>

              <Link
                to="/policies"
                className="w-full py-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-semibold flex items-center justify-center gap-1.5"
              >
                <span>Open Policy Registry</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          ) : (
            <div className="p-6 text-center text-xs text-slate-500 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800">
              <MapPin className="w-5 h-5 mx-auto mb-2 text-teal-600" />
              Click any of the 36 Maharashtra districts on the map to inspect verified indicators and policy coverage.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
