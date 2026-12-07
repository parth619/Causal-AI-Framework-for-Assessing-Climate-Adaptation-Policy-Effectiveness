import React, { useState, useEffect } from 'react';
import { useResearch } from '../context/ResearchContext';
import { MaharashtraMap } from '../components/map/MaharashtraMap';
import { apiClient } from '../api/client';
import { getOutcomeUnit } from '../utils/format';
import {
  MapPin,
  TrendingDown,
  Layers,
  Award,
  BarChart3,
  DollarSign,
  Droplets,
  CloudRain,
  ShieldCheck,
  Info,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react';

export const DistrictsPage: React.FC = () => {
  const {
    districts,
    selectedDistrictId,
    setSelectedDistrictId,
    activeAnalysis,
    isDemoMode
  } = useResearch();

  const [districtTimeseries, setDistrictTimeseries] = useState<any | null>(null);
  const [tsLoading, setTsLoading] = useState<boolean>(false);
  const [filterDivision, setFilterDivision] = useState<string>('ALL');

  const selectedDistObj = districts.find(d => d.district_id === selectedDistrictId);

  // Fetch district historical timeseries on selection
  useEffect(() => {
    if (selectedDistrictId) {
      setTsLoading(true);
      apiClient.getDistrictTimeseries(selectedDistrictId, isDemoMode)
        .then(res => setDistrictTimeseries(res))
        .catch(err => {
          console.warn("Could not load district timeseries:", err);
          setDistrictTimeseries(null);
        })
        .finally(() => setTsLoading(false));
    }
  }, [selectedDistrictId, isDemoMode]);

  const cateList = activeAnalysis?.heterogeneous_effects || [];

  const divisions = ['ALL', 'Konkan', 'Pune', 'Nashik', 'Chhatrapati Sambhajinagar', 'Amravati', 'Nagpur'];

  // 1. Map all districts with their validated CATE causal estimate
  // 2. Sort in ascending order (most negative effect = highest damage reduction = Rank 1)
  const rankedDistricts = [...districts]
    .map(d => {
      const cateMatch = cateList.find((c: any) => c.district_id === d.district_id || c.district_name === d.district_name);
      const effectVal = cateMatch && typeof cateMatch.cate_estimate === 'number' ? cateMatch.cate_estimate : null;
      return {
        ...d,
        cateMatch,
        effectVal,
      };
    })
    .sort((a, b) => {
      if (a.effectVal === null && b.effectVal === null) return 0;
      if (a.effectVal === null) return 1;
      if (b.effectVal === null) return -1;
      return a.effectVal - b.effectVal;
    })
    .map((d, globalIndex) => ({
      ...d,
      globalRank: globalIndex + 1
    }));

  const filteredDistricts = filterDivision === 'ALL'
    ? rankedDistricts
    : rankedDistricts.filter(d => d.division === filterDivision);

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-100 via-white to-sky-50 dark:from-slate-900 dark:via-slate-900 dark:to-sky-950/40 border border-slate-200 dark:border-slate-800 space-y-2 shadow-sm">
        <div className="text-[11px] uppercase tracking-wider font-bold text-sky-600 dark:text-sky-400 font-mono flex items-center gap-2">
          <MapPin className="w-4 h-4" />
          <span>District Spatial Analysis — Maharashtra</span>
        </div>
        <h1 className="text-2xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          Where is the policy working best across Maharashtra?
        </h1>
        <p className="text-xs text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
          Explore policy exposure, government investment, climate factors, and estimated effectiveness district-by-district across all 36 districts.
        </p>
      </div>

      {/* Main Map + District Card */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Map Column */}
        <div className="lg:col-span-2 p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <MapPin className="w-4 h-4 text-sky-600 dark:text-sky-400" />
              <span>Maharashtra 36-District Spatial Map</span>
            </h2>
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-500 dark:text-slate-400">Division:</span>
              <select
                value={filterDivision}
                onChange={(e) => setFilterDivision(e.target.value)}
                className="bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-200 rounded px-2.5 py-1 font-medium"
              >
                {divisions.map(div => (
                  <option key={div} value={div}>{div}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="h-[440px] rounded-xl overflow-hidden border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-950/60 shadow-inner">
            <MaharashtraMap
              selectedDistrictId={selectedDistrictId}
              onDistrictSelect={setSelectedDistrictId}
            />
          </div>
          <div className="text-[11px] text-slate-500 dark:text-slate-400 text-center">
            Click any district above to view detailed climate factors, policy exposure, and estimated effect.
          </div>
        </div>

        {/* Selected District Detail Card */}
        <div className="space-y-4">
          <div className="p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
            <div className="border-b border-slate-200 dark:border-slate-800 pb-3">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono text-sky-700 dark:text-sky-400 bg-sky-50 dark:bg-sky-500/10 px-2 py-0.5 rounded border border-sky-200 dark:border-sky-500/20">
                  {selectedDistObj?.division || 'Maharashtra'} Division
                </span>
                <span className="text-xs font-mono text-slate-500 dark:text-slate-400">{selectedDistObj?.district_id}</span>
              </div>
              <h3 className="text-lg font-black text-slate-900 dark:text-slate-100 mt-1">
                {selectedDistObj?.district_name || selectedDistrictId}
              </h3>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              <div className="p-3 bg-slate-50 dark:bg-slate-950/80 rounded-xl border border-slate-200 dark:border-slate-800">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Baseline Rainfall</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 font-mono text-sm">{selectedDistObj?.baseline_rainfall_mm ?? 'N/A'} mm</span>
              </div>
              <div className="p-3 bg-slate-50 dark:bg-slate-950/80 rounded-xl border border-slate-200 dark:border-slate-800">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Flood Vulnerability</span>
                <span className="font-bold text-amber-700 dark:text-amber-300 text-sm">{selectedDistObj?.historical_flood_risk ?? 'Moderate'}</span>
              </div>
              <div className="p-3 bg-slate-50 dark:bg-slate-950/80 rounded-xl border border-slate-200 dark:border-slate-800">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Elevation</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 font-mono text-sm">{selectedDistObj?.mean_elevation_m ?? 'N/A'} m</span>
              </div>
              <div className="p-3 bg-slate-50 dark:bg-slate-950/80 rounded-xl border border-slate-200 dark:border-slate-800">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 block">River Basin</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 text-sm">{selectedDistObj?.river_basin ?? 'Godavari'}</span>
              </div>
            </div>

            {/* Visual Factor Intensity Bars for Selected District */}
            <div className="space-y-2 pt-2 border-t border-slate-200 dark:border-slate-800">
              <div className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase font-mono">
                District Climate & Exposure Profile:
              </div>
              
              <div className="space-y-1.5 text-xs">
                <div>
                  <div className="flex justify-between text-[11px] text-slate-500 dark:text-slate-400 mb-0.5">
                    <span>Heavy Rainfall Exposure</span>
                    <span className="text-sky-600 dark:text-sky-400 font-bold">{selectedDistObj?.baseline_rainfall_mm ? (selectedDistObj.baseline_rainfall_mm > 1500 ? 'High' : selectedDistObj.baseline_rainfall_mm > 800 ? 'Moderate' : 'Low') : 'N/A'}</span>
                  </div>
                  <div className="w-full bg-slate-100 dark:bg-slate-950 rounded-full h-2 overflow-hidden border border-slate-200 dark:border-slate-800">
                    <div
                      className="bg-sky-500 h-2 rounded-full"
                      style={{ width: `${Math.min(100, Math.max(15, (selectedDistObj?.baseline_rainfall_mm || 800) / 30))}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-[11px] text-slate-500 dark:text-slate-400 mb-0.5">
                    <span>Flood Risk Level</span>
                    <span className="text-amber-600 dark:text-amber-400 font-bold">{selectedDistObj?.historical_flood_risk || 'Moderate'}</span>
                  </div>
                  <div className="w-full bg-slate-100 dark:bg-slate-950 rounded-full h-2 overflow-hidden border border-slate-200 dark:border-slate-800">
                    <div
                      className="bg-amber-500 h-2 rounded-full"
                      style={{
                        width: selectedDistObj?.historical_flood_risk === 'Very High' ? '90%' : selectedDistObj?.historical_flood_risk === 'High' ? '70%' : selectedDistObj?.historical_flood_risk === 'Moderate' ? '45%' : '25%'
                      }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-[11px] text-slate-500 dark:text-slate-400 mb-0.5">
                    <span>Adaptation Policy Coverage</span>
                    <span className="text-emerald-600 dark:text-emerald-400 font-bold">Active</span>
                  </div>
                  <div className="w-full bg-slate-100 dark:bg-slate-950 rounded-full h-2 overflow-hidden border border-slate-200 dark:border-slate-800">
                    <div className="bg-emerald-500 h-2 rounded-full" style={{ width: '80%' }} />
                  </div>
                </div>
              </div>
            </div>

            {/* Historical Series */}
            <div className="space-y-1.5 pt-2 border-t border-slate-200 dark:border-slate-800">
              <span className="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase font-mono">
                Recent Years Timeline (WRIS Observations):
              </span>
              {tsLoading ? (
                <div className="text-xs text-slate-500 py-3 text-center">Loading timeseries...</div>
              ) : districtTimeseries && districtTimeseries.timeline ? (
                <div className="max-h-40 overflow-y-auto space-y-1 pr-1">
                  {districtTimeseries.timeline.slice(-6).map((row: any) => (
                    <div key={row.year} className="p-2 bg-slate-50 dark:bg-slate-950/80 rounded-lg border border-slate-200 dark:border-slate-800/80 text-[11px] flex items-center justify-between font-mono">
                      <span className="font-bold text-sky-600 dark:text-sky-400">{row.year}</span>
                      <span className="text-slate-700 dark:text-slate-300">{row.annual_rainfall_mm || row.observed_annual_rainfall_mm || '–'} mm</span>
                      <span className="text-amber-700 dark:text-amber-400">{row.extreme_rainfall_events ?? 0} ext days</span>
                      <span className={row.policy_treatment ? "text-emerald-600 dark:text-emerald-400 font-bold" : "text-slate-400 dark:text-slate-500"}>
                        {row.policy_treatment ? "Treated" : "Control"}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-xs text-slate-500 py-2">Select a district to view timeline.</div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* District Ranking Section */}
      <div className="p-6 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <Award className="w-5 h-5 text-amber-500 dark:text-amber-400" />
              <span>District Ranking: Where is the Policy Working Best?</span>
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Districts ordered by estimated adaptation impact and flood damage reduction (most negative effect = highest damage mitigation).
            </p>
          </div>
          <span className="text-xs font-mono text-slate-500 dark:text-slate-400">{filteredDistricts.length} Districts listed</span>
        </div>

        <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 font-semibold font-mono">
                <th className="py-3 px-3 w-16">Rank</th>
                <th className="py-3 px-3">District</th>
                <th className="py-3 px-3">Division</th>
                <th className="py-3 px-3">Policy Status</th>
                <th className="py-3 px-3 text-right">Baseline Rain</th>
                <th className="py-3 px-3">Flood Risk</th>
                <th className="py-3 px-3 text-right">Estimated Effect ({getOutcomeUnit(activeAnalysis?.outcome_variable)})</th>
                <th className="py-3 px-3 text-center">Evidence</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60 font-sans">
              {filteredDistricts.map((d) => {
                const effectVal = d.effectVal;
                const isSelected = d.district_id === selectedDistrictId;

                return (
                  <tr
                    key={d.district_id}
                    onClick={() => setSelectedDistrictId(d.district_id)}
                    className={`cursor-pointer transition ${isSelected ? 'bg-sky-50 dark:bg-sky-950/40 border-l-4 border-sky-500' : 'hover:bg-slate-50 dark:hover:bg-slate-800/40'}`}
                  >
                    <td className="py-3 px-3 font-mono font-bold text-slate-500 dark:text-slate-400">{d.globalRank}</td>
                    <td className="py-3 px-3">
                      <div className="font-bold text-slate-900 dark:text-slate-200">{d.district_name}</div>
                      <div className="text-[10px] font-mono text-slate-400 dark:text-slate-500">{d.district_id}</div>
                    </td>
                    <td className="py-3 px-3 text-slate-600 dark:text-slate-400">{d.division}</td>
                    <td className="py-3 px-3">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20">
                        Active Policy
                      </span>
                    </td>
                    <td className="py-3 px-3 text-right font-mono text-slate-700 dark:text-slate-300">
                      {d.baseline_rainfall_mm ?? 'N/A'} mm
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${d.historical_flood_risk === 'Very High' || d.historical_flood_risk === 'High' ? 'bg-rose-500/10 text-rose-700 dark:text-rose-300' : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300'}`}>
                        {d.historical_flood_risk}
                      </span>
                    </td>
                    <td className={`py-3 px-3 text-right font-mono font-bold ${effectVal && effectVal < 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-700 dark:text-slate-300'}`}>
                      {effectVal !== null && effectVal !== undefined
                        ? `${effectVal > 0 ? '+' : ''}${Number(effectVal).toFixed(2)} ${getOutcomeUnit(activeAnalysis?.outcome_variable)}`
                        : '–'}
                    </td>
                    <td className="py-3 px-3 text-center">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-sky-500/10 text-sky-700 dark:text-sky-300 border border-sky-500/20">
                        Moderate Evidence
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
