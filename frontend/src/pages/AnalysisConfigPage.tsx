import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useResearch } from '../context/ResearchContext';
import { apiClient } from '../api/client';
import {
  Sliders,
  Play,
  CheckCircle2,
  XCircle,
  ShieldCheck,
  Database,
  Layers,
  ArrowRight,
  GitFork,
  AlertCircle,
  RefreshCw,
  Info,
  Calendar,
  MapPin,
  HelpCircle,
  Sparkles
} from 'lucide-react';

export const AnalysisConfigPage: React.FC = () => {
  const {
    datasets,
    selectedDataset,
    datasetInspection,
    isDemoMode,
    triggerAnalysis,
    analysisLoading,
    analysisStage,
    analysisError,
    districts
  } = useResearch();

  const navigate = useNavigate();

  // Simple 4-Step Form State
  const [selectedPolicy, setSelectedPolicy] = useState<string>('policy_treatment');
  const [selectedImpact, setSelectedImpact] = useState<string>('flood_damage_crore');
  const [selectedDistrictScope, setSelectedDistrictScope] = useState<string>('ALL');
  const [startYear, setStartYear] = useState<number>(2006);
  const [endYear, setEndYear] = useState<number>(2025);
  const [localError, setLocalError] = useState<string | null>(null);

  // Set default impact based on available dataset variables
  useEffect(() => {
    if (datasetInspection?.variables) {
      const vars = datasetInspection.variables.map(v => v.name);
      if (isDemoMode && vars.includes('flood_damage')) {
        setSelectedImpact('flood_damage');
      } else if (vars.includes('flood_damage_crore')) {
        setSelectedImpact('flood_damage_crore');
      } else if (vars.includes('max_24h_rainfall_mm')) {
        setSelectedImpact('max_24h_rainfall_mm');
      }
    }
  }, [datasetInspection, isDemoMode]);

  const policyOptions = [
    { value: 'policy_treatment', label: 'All State Climate Adaptation Policies (Combined)' },
    { value: 'jalyukta_shivar_active', label: 'Jalyukta Shivar Abhiyan (1.0 & 2.0 Water Conservation)' },
    { value: 'atal_bhujal_active', label: 'Atal Bhujal Yojana (Groundwater Management)' },
    { value: 'pmksy_wdc2_active', label: 'PMKSY Watershed Development 2.0' },
    { value: 'mumbai_stormwater_active', label: 'BRIMSTOWAD / Stormwater Drainage Scheme' },
    { value: 'disaster_mitigation_active', label: 'Statewide Disaster Mitigation Program' },
    { value: 'irrigation_infrastructure_high', label: 'Minor Irrigation Infrastructure (High Capacity)' }
  ];

  const impactOptions = [
    { value: isDemoMode ? 'flood_damage' : 'flood_damage_crore', label: 'Flood Damage (Economic Impact)' },
    { value: 'max_24h_rainfall_mm', label: 'Peak 24-Hour Rainfall Impact (mm)' },
    { value: 'extreme_rainfall_events', label: 'Extreme Rainfall Event Frequency (Days >64.5mm)' },
    { value: 'river_discharge_max_m3_s', label: 'Peak River Flood Discharge (m³/s)' },
    { value: 'annual_rainfall_mm', label: 'Annual Rainfall Outcome (mm)' }
  ];

  const factorsConsidered = [
    'Seasonal Monsoon Rainfall (mm)',
    'Extreme Rainfall Events (>64.5mm/day)',
    'Peak River Discharge & Water Level',
    'Mean Elevation & Topography (m)',
    'Coastal Exposure & Proximity (km)',
    'Baseline Flood Vulnerability Index',
    'Minor Irrigation Storage Capacity (ha)'
  ];

  const handleAnalyze = async () => {
    setLocalError(null);
    try {
      await triggerAnalysis({
        policy: selectedPolicy,
        outcome: selectedImpact,
        estimator: 'all',
      });
      navigate('/results');
    } catch (err: any) {
      setLocalError(err.message || 'Analysis could not be completed.');
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto pb-16">
      {/* Header */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-100 via-white to-sky-50 dark:from-slate-900 dark:via-slate-900 dark:to-sky-950/40 border border-slate-200 dark:border-slate-800 space-y-2 shadow-sm">
        <div className="text-[11px] uppercase tracking-wider font-bold text-sky-600 dark:text-sky-400 font-mono flex items-center gap-2">
          <Sliders className="w-4 h-4" />
          <span>Step-by-Step Policy Evaluation Setup</span>
        </div>
        <h1 className="text-2xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          Analyze Policy Effectiveness
        </h1>
        <p className="text-xs text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
          Choose which climate adaptation policy you want to evaluate and what impact to measure. The causal engine automatically adjusts for confounding weather, river, and terrain factors.
        </p>
      </div>

      {/* Main 4-Step Card */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 sm:p-8 border border-slate-200 dark:border-slate-800 space-y-6 shadow-xl dark:shadow-2xl">
        {/* STEP 1: Choose Policy */}
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <span className="w-6 h-6 rounded-full bg-sky-600 text-white font-bold text-xs flex items-center justify-center">
              1
            </span>
            <label className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Choose Policy to Evaluate
            </label>
          </div>
          <select
            value={selectedPolicy}
            onChange={(e) => setSelectedPolicy(e.target.value)}
            className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-3.5 focus:border-sky-500 focus:outline-none font-semibold"
          >
            {policyOptions.map(p => (
              <option key={p.value} value={p.value}>{p.label}</option>
            ))}
          </select>
        </div>

        {/* STEP 2: Choose Impact */}
        <div className="space-y-2 pt-3 border-t border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <span className="w-6 h-6 rounded-full bg-sky-600 text-white font-bold text-xs flex items-center justify-center">
              2
            </span>
            <label className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Choose What Impact to Measure
            </label>
          </div>
          <select
            value={selectedImpact}
            onChange={(e) => setSelectedImpact(e.target.value)}
            className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-3.5 focus:border-sky-500 focus:outline-none font-semibold"
          >
            {impactOptions.map(imp => (
              <option key={imp.value} value={imp.value}>{imp.label}</option>
            ))}
          </select>
        </div>

        {/* STEP 3: Choose Districts */}
        <div className="space-y-2 pt-3 border-t border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <span className="w-6 h-6 rounded-full bg-sky-600 text-white font-bold text-xs flex items-center justify-center">
              3
            </span>
            <label className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Choose District Scope
            </label>
          </div>
          <select
            value={selectedDistrictScope}
            onChange={(e) => setSelectedDistrictScope(e.target.value)}
            className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-3.5 focus:border-sky-500 focus:outline-none font-semibold"
          >
            <option value="ALL">All 36 Maharashtra Districts (Recommended for State Evaluation)</option>
            {districts.map(d => (
              <option key={d.district_id} value={d.district_id}>{d.district_name} ({d.division} Division)</option>
            ))}
          </select>
        </div>

        {/* STEP 4: Choose Time Period */}
        <div className="space-y-2 pt-3 border-t border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <span className="w-6 h-6 rounded-full bg-sky-600 text-white font-bold text-xs flex items-center justify-center">
              4
            </span>
            <label className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Choose Time Period
            </label>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <span className="text-[11px] text-slate-500 dark:text-slate-400 block mb-1">Start Year</span>
              <select
                value={startYear}
                onChange={(e) => setStartYear(Number(e.target.value))}
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-3 focus:border-sky-500 focus:outline-none font-mono"
              >
                {[2006, 2010, 2015, 2020].map(yr => (
                  <option key={yr} value={yr}>{yr}</option>
                ))}
              </select>
            </div>
            <div>
              <span className="text-[11px] text-slate-500 dark:text-slate-400 block mb-1">End Year</span>
              <select
                value={endYear}
                onChange={(e) => setEndYear(Number(e.target.value))}
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-3 focus:border-sky-500 focus:outline-none font-mono"
              >
                {[2025, 2024, 2023, 2020].map(yr => (
                  <option key={yr} value={yr}>{yr}</option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Automatic Factor Selection Banner */}
        <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-2">
          <div className="flex items-center gap-2 text-xs font-bold text-emerald-600 dark:text-emerald-400 font-mono">
            <ShieldCheck className="w-4 h-4" />
            <span>Factors Automatically Considered by the Causal Engine:</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-xs text-slate-700 dark:text-slate-300">
            {factorsConsidered.map((f, i) => (
              <div key={i} className="flex items-center gap-2">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 dark:text-emerald-400 shrink-0" />
                <span>{f}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Live Loading Bar */}
        {analysisLoading && (
          <div className="p-4 bg-sky-50 dark:bg-slate-950 rounded-xl border border-sky-300 dark:border-sky-500/40 text-xs font-mono text-sky-800 dark:text-sky-300 flex items-center gap-3">
            <RefreshCw className="w-4 h-4 animate-spin shrink-0 text-sky-600 dark:text-sky-400" />
            <div>
              <div className="font-bold">Evaluating Policy Effectiveness...</div>
              <div className="text-[11px] text-slate-600 dark:text-slate-400 mt-0.5">{analysisStage}</div>
            </div>
          </div>
        )}

        {/* Error Alert */}
        {(localError || analysisError) && (
          <div className="p-5 bg-rose-50 dark:bg-rose-950/40 border border-rose-300 dark:border-rose-800/60 rounded-2xl text-xs text-rose-800 dark:text-rose-300 space-y-2">
            <div className="flex items-center gap-2 font-bold text-sm text-rose-900 dark:text-rose-200">
              <AlertCircle className="w-5 h-5 text-rose-600 dark:text-rose-400 shrink-0" />
              <span>Analysis could not be completed</span>
            </div>
            <div className="text-rose-800 dark:text-rose-200 leading-relaxed whitespace-pre-line pl-7">
              {localError || analysisError}
            </div>
            <div className="pt-2 pl-7 text-[11px] text-slate-600 dark:text-slate-400">
              <strong>What you can do:</strong> Choose another available policy or impact outcome from the dropdowns above.
            </div>
          </div>
        )}

        {/* Big Action Button */}
        <div className="pt-4 border-t border-slate-200 dark:border-slate-800 flex justify-end">
          <button
            onClick={handleAnalyze}
            disabled={analysisLoading}
            className="w-full sm:w-auto px-10 py-4 rounded-2xl bg-sky-600 hover:bg-sky-500 text-white font-black text-sm shadow-xl shadow-sky-600/30 flex items-center justify-center gap-2.5 transition-all disabled:opacity-50"
          >
            {analysisLoading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Running Causal Analysis...</span>
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-white" />
                <span>ANALYZE POLICY EFFECTIVENESS</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};
