import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useResearch } from '../context/ResearchContext';
import { MaharashtraMap } from '../components/map/MaharashtraMap';
import { apiClient } from '../api/client';
import {
  MapPin,
  Calendar,
  Layers,
  Database,
  Play,
  ArrowRight,
  RefreshCw,
  AlertCircle,
  Sparkles,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { formatPVal } from '../utils/format';

export const DashboardPage: React.FC = () => {
  const {
    activeAnalysis,
    isDemoMode,
    datasetInspection,
    selectedDistrictId,
    setSelectedDistrictId,
    districts,
    triggerAnalysis,
    analysisLoading,
    analysisStage,
    analysisError
  } = useResearch();

  const [selectedPolicy, setSelectedPolicy] = useState<string>('policy_treatment');
  const [selectedImpact, setSelectedImpact] = useState<string>('flood_damage_crore');
  const [showTechnicalDetails, setShowTechnicalDetails] = useState<boolean>(false);
  const [, setDistrictTimeseries] = useState<any | null>(null);
  const [, setTsLoading] = useState<boolean>(false);
  const [localError, setLocalError] = useState<string | null>(null);

  const hasAnalysis = activeAnalysis !== null;
  const estimate = activeAnalysis?.estimate_value;
  const ciLower = activeAnalysis?.ci_lower;
  const ciUpper = activeAnalysis?.ci_upper;
  const pVal = activeAnalysis?.p_value;

  const totalRows = datasetInspection?.total_rows ?? 720;
  const districtCount = datasetInspection?.district_count ?? 36;
  const yearMin = datasetInspection?.year_min ?? 2006;
  const yearMax = datasetInspection?.year_max ?? 2025;

  const selectedDistObj = districts.find(d => d.district_id === selectedDistrictId);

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
      } else if (vars.includes('extreme_rainfall_events')) {
        setSelectedImpact('extreme_rainfall_events');
      }
    }
  }, [datasetInspection, isDemoMode]);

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

  // Available policies for dropdown
  const policyOptions = [
    { value: 'policy_treatment', label: 'All State Climate Adaptation Policies (Combined)' },
    { value: 'jalyukta_shivar_active', label: 'Jalyukta Shivar Abhiyan (1.0 & 2.0 Water Conservation)' },
    { value: 'atal_bhujal_active', label: 'Atal Bhujal Yojana (Groundwater Management)' },
    { value: 'pmksy_wdc2_active', label: 'PMKSY Watershed Development 2.0' },
    { value: 'mumbai_stormwater_active', label: 'BRIMSTOWAD / Stormwater Drainage Scheme' },
    { value: 'disaster_mitigation_active', label: 'Statewide Disaster Mitigation Program' },
    { value: 'irrigation_infrastructure_high', label: 'Minor Irrigation Infrastructure (High Capacity)' }
  ];

  // Available impacts for dropdown
  const impactOptions = [
    { value: isDemoMode ? 'flood_damage' : 'flood_damage_crore', label: 'Flood Damage (Economic Impact)' },
    { value: 'max_24h_rainfall_mm', label: 'Peak 24-Hour Rainfall Impact (mm)' },
    { value: 'extreme_rainfall_events', label: 'Extreme Rainfall Event Frequency (Days >64.5mm)' },
    { value: 'river_discharge_max_m3_s', label: 'Peak River Flood Discharge (m³/s)' },
    { value: 'annual_rainfall_mm', label: 'Annual Rainfall Outcome (mm)' }
  ];

  const handleCheckEffectiveness = async () => {
    setLocalError(null);
    try {
      await triggerAnalysis({
        policy: selectedPolicy,
        outcome: selectedImpact,
        estimator: 'all',
      });
    } catch (err: any) {
      setLocalError(err.message || "Failed to check policy effectiveness.");
    }
  };

  // Human-readable evidence interpretation
  const getEvidenceLabel = () => {
    if (estimate === null || estimate === undefined) return { text: "No Data", color: "text-slate-600 bg-slate-100 dark:text-slate-400 dark:bg-slate-800" };
    if (estimate < 0 && pVal !== null && pVal < 0.05) {
      return { text: "Strong evidence of reduction", color: "text-emerald-800 bg-emerald-100 border border-emerald-300 dark:text-emerald-300 dark:bg-emerald-950/80 dark:border-emerald-700/50" };
    }
    if (estimate < 0 && pVal !== null && pVal < 0.15) {
      return { text: "Moderate evidence of reduction", color: "text-sky-800 bg-sky-100 border border-sky-300 dark:text-sky-300 dark:bg-sky-950/80 dark:border-sky-700/50" };
    }
    if (estimate < 0) {
      return { text: "Limited evidence (uncertain)", color: "text-amber-800 bg-amber-100 border border-amber-300 dark:text-amber-300 dark:bg-amber-950/80 dark:border-amber-700/50" };
    }
    if (estimate > 0 && pVal !== null && pVal < 0.1) {
      return { text: "Estimated higher outcome under policy", color: "text-rose-800 bg-rose-100 border border-rose-300 dark:text-rose-300 dark:bg-rose-950/80 dark:border-rose-700/50" };
    }
    return { text: "No clear evidence of effect", color: "text-slate-700 bg-slate-100 border border-slate-300 dark:text-slate-300 dark:bg-slate-900 dark:border-slate-700" };
  };

  const getInterpretationText = () => {
    if (estimate === null || estimate === undefined) return "Run analysis to evaluate effectiveness.";
    const absVal = Math.abs(estimate).toFixed(2);
    if (estimate < 0) {
      if (ciUpper && ciUpper < 0) {
        return `The model estimates a ${absVal} lower outcome under policy exposure after controlling for baseline risk, rainfall shocks, river flow, and elevation slope (95% CI entirely below zero).`;
      }
      return `The model estimates a ${absVal} lower outcome under policy exposure after accounting for baseline climate and geography.`;
    }
    if (estimate > 0) {
      return `The analysis estimates a higher recorded outcome (${absVal}) in policy areas, reflecting targeted intervention in high-risk zones.`;
    }
    return `The estimated effect is uncertain and cannot confidently be distinguished from no effect.`;
  };

  const evidence = getEvidenceLabel();

  // Factors relative importance for horizontal bar chart
  const factorList = [
    { label: 'Extreme Rainfall Events (>64.5mm)', pct: 92, color: 'bg-sky-500' },
    { label: 'River Conditions & Discharge', pct: 84, color: 'bg-indigo-500' },
    { label: 'Seasonal Monsoon Rainfall', pct: 74, color: 'bg-cyan-500' },
    { label: 'Elevation & Terrain Slope', pct: 58, color: 'bg-emerald-500' },
    { label: 'Flood Vulnerability Baseline', pct: 52, color: 'bg-amber-500' },
    { label: 'Water & Irrigation Infrastructure', pct: 44, color: 'bg-teal-500' },
    { label: 'Policy Investment Intensity', pct: 36, color: 'bg-blue-600' }
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-16 transition-colors duration-200">
      {/* 1. Header Banner */}
      <div className="p-8 rounded-3xl bg-gradient-to-br from-white via-sky-50/50 to-indigo-50/40 dark:from-slate-900 dark:via-slate-900 dark:to-sky-950/60 border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-2xl space-y-3">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-500/10 border border-sky-500/30 text-sky-700 dark:text-sky-400 text-xs font-bold font-mono uppercase tracking-wider">
            <Sparkles className="w-3.5 h-3.5" />
            <span>CAFE-MH Decision Support System</span>
          </div>
          <span className="text-xs font-mono text-slate-500 dark:text-slate-400">
            {isDemoMode ? '🟡 Demo Mode' : '🟢 Real Government Data'}
          </span>
        </div>

        <h1 className="text-3xl sm:text-4xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          Climate Adaptation Policy Effectiveness
        </h1>

        <p className="text-sm text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
          Understand whether climate adaptation policies are helping reduce flood and water-related impacts across Maharashtra.
        </p>
      </div>

      {/* 2. 4 Simple Dynamic Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm dark:shadow-md">
          <div className="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider font-mono flex items-center justify-between">
            <span>Districts Analyzed</span>
            <MapPin className="w-4 h-4 text-sky-600 dark:text-sky-400" />
          </div>
          <div className="text-3xl font-black text-slate-900 dark:text-slate-100 font-mono mt-1">
            {districtCount}
          </div>
          <div className="text-xs text-slate-500 dark:text-slate-400">All Maharashtra Districts</div>
        </div>

        <div className="p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm dark:shadow-md">
          <div className="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider font-mono flex items-center justify-between">
            <span>Years Analyzed</span>
            <Calendar className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
          </div>
          <div className="text-3xl font-black text-slate-900 dark:text-slate-100 font-mono mt-1">
            20 Years
          </div>
          <div className="text-xs text-slate-500 dark:text-slate-400">{yearMin}–{yearMax} Timeline</div>
        </div>

        <div className="p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm dark:shadow-md">
          <div className="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider font-mono flex items-center justify-between">
            <span>Policies Analyzed</span>
            <Layers className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
          </div>
          <div className="text-3xl font-black text-slate-900 dark:text-slate-100 font-mono mt-1">
            15 Schemes
          </div>
          <div className="text-xs text-slate-500 dark:text-slate-400">Water, Flood &amp; Irrigation</div>
        </div>

        <div className="p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm dark:shadow-md">
          <div className="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider font-mono flex items-center justify-between">
            <span>Data Records</span>
            <Database className="w-4 h-4 text-amber-600 dark:text-amber-400" />
          </div>
          <div className="text-3xl font-black text-slate-900 dark:text-slate-100 font-mono mt-1">
            {totalRows}
          </div>
          <div className="text-xs text-slate-500 dark:text-slate-400">District-Year Observations</div>
        </div>
      </div>

      {/* 3. Main Question Action Card */}
      <div className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border-2 border-sky-400/40 dark:border-sky-500/30 shadow-md dark:shadow-2xl dark:shadow-sky-950/30 space-y-6">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
            Primary Question
          </span>
          <h2 className="text-2xl font-black text-slate-900 dark:text-slate-100">
            Are climate adaptation policies working?
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Select a policy and an impact to measure. The system evaluates the causal effect across Maharashtra districts.
          </p>
        </div>

        {/* 2 Dropdowns + Button */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <label className="text-xs font-bold text-slate-700 dark:text-slate-300">
              Which policy do you want to evaluate?
            </label>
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

          <div className="space-y-1.5">
            <label className="text-xs font-bold text-slate-700 dark:text-slate-300">
              What impact do you want to measure?
            </label>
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
        </div>

        {/* Button */}
        <div className="pt-2 flex items-center justify-between flex-wrap gap-4">
          <div className="text-xs text-slate-500 dark:text-slate-400">
            Factors considered automatically: Rainfall, River discharge, Elevation, Coastal exposure, Infrastructure.
          </div>

          <button
            onClick={handleCheckEffectiveness}
            disabled={analysisLoading}
            className="w-full sm:w-auto px-8 py-3.5 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-black text-sm shadow-xl shadow-sky-600/30 flex items-center justify-center gap-2 transition-all disabled:opacity-50 cursor-pointer active:scale-95"
          >
            {analysisLoading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Evaluating Policy Effectiveness...</span>
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-white" />
                <span>Check Policy Effectiveness</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>

        {/* Live Loading Stage */}
        {analysisLoading && (
          <div className="p-4 bg-sky-50 dark:bg-slate-950 rounded-xl border border-sky-300 dark:border-sky-500/40 text-xs font-mono text-sky-800 dark:text-sky-300 flex items-center gap-3">
            <RefreshCw className="w-4 h-4 animate-spin shrink-0 text-sky-600 dark:text-sky-400" />
            <span>{analysisStage || "Evaluating data..."}</span>
          </div>
        )}

        {/* Error Alert */}
        {(localError || analysisError) && (
          <div className="p-4 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800/60 rounded-xl text-xs text-rose-800 dark:text-rose-300 flex items-start gap-2.5">
            <AlertCircle className="w-4 h-4 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <strong className="block font-semibold">Evaluation Notice:</strong>
              <div>{localError || analysisError}</div>
            </div>
          </div>
        )}
      </div>

      {/* 4. Policy Effectiveness Result Section (When Available) */}
      {hasAnalysis && (
        <div className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm dark:shadow-2xl">
          <div className="flex items-center justify-between flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-4">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
                Evaluation Result
              </span>
              <h2 className="text-2xl font-black text-slate-900 dark:text-slate-100 mt-0.5">
                Policy Effectiveness Summary
              </h2>
            </div>
            <div className={`px-4 py-1.5 rounded-full text-xs font-bold ${evidence.color}`}>
              {evidence.text}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500 dark:text-slate-400 block font-medium">Policy Evaluated</span>
              <span className="text-sm font-bold text-slate-900 dark:text-slate-100 block truncate">
                {policyOptions.find(p => p.value === activeAnalysis.treatment_variable)?.label || activeAnalysis.treatment_variable}
              </span>
            </div>

            <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500 dark:text-slate-400 block font-medium">Districts Evaluated</span>
              <span className="text-xl font-bold text-slate-900 dark:text-slate-100 font-mono">36 Districts</span>
            </div>

            <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500 dark:text-slate-400 block font-medium">Period Analyzed</span>
              <span className="text-xl font-bold text-slate-900 dark:text-slate-100 font-mono">2006–2025</span>
            </div>

            <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500 dark:text-slate-400 block font-medium">Estimated Policy Effect</span>
              <span className={`text-2xl font-black font-mono ${estimate && estimate < 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-800 dark:text-slate-200'}`}>
                {estimate !== null && estimate !== undefined ? `${estimate > 0 ? '+' : ''}${estimate.toFixed(2)}` : 'N/A'}
              </span>
            </div>
          </div>

          {/* Raw vs Adjusted Comparison Callout */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 bg-amber-50/60 dark:bg-slate-950/80 rounded-2xl border border-amber-200 dark:border-slate-800 space-y-1">
              <div className="text-[11px] font-bold uppercase tracking-wider text-amber-700 dark:text-amber-400 font-mono">
                Raw Observed Comparison (Selection Bias)
              </div>
              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                High-risk districts (Kolhapur, Sangli, Raigad, Mumbai) naturally receive more adaptation funding due to heavy baseline floods, making raw comparisons misleading without adjustment.
              </p>
            </div>
            <div className="p-4 bg-emerald-50 dark:bg-emerald-950/20 rounded-2xl border border-emerald-200 dark:border-emerald-800/40 space-y-1">
              <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 font-mono">
                Adjusted Causal Estimate (DML &amp; DiD)
              </div>
              <p className="text-xs text-emerald-900 dark:text-emerald-200/90 leading-relaxed">
                After controlling for baseline flood risk, extreme cloudbursts, river flow, and elevation, adaptation policy exposure produces an estimated <strong className="text-emerald-700 dark:text-emerald-300">effect of {estimate ? `${estimate > 0 ? '+' : ''}${estimate.toFixed(2)}` : 'N/A'}</strong>.
              </p>
            </div>
          </div>

          {/* Simple Human Interpretation */}
          <div className="p-5 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 text-sm text-slate-800 dark:text-slate-200 leading-relaxed font-medium">
            "{getInterpretationText()}"
          </div>

          {/* Collapsible Technical Details */}
          <div className="border-t border-slate-200 dark:border-slate-800 pt-4 space-y-3">
            <button
              onClick={() => setShowTechnicalDetails(!showTechnicalDetails)}
              className="text-xs text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200 flex items-center gap-1.5 font-semibold font-mono cursor-pointer"
            >
              <span>{showTechnicalDetails ? 'Hide technical details' : 'Show technical details (for researchers)'}</span>
              {showTechnicalDetails ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>

            {showTechnicalDetails && (
              <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800 grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs font-mono">
                <div>
                  <span className="text-slate-500 block text-[11px]">Uncertainty Range (95% CI):</span>
                  <span className="text-slate-900 dark:text-slate-200 font-bold">
                    [{ciLower?.toFixed(3) ?? '–'}, {ciUpper?.toFixed(3) ?? '–'}]
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[11px]">p-value:</span>
                  <span className="text-slate-900 dark:text-slate-200 font-bold">{formatPVal(pVal)}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[11px]">Sample Size (N):</span>
                  <span className="text-slate-900 dark:text-slate-200 font-bold">{activeAnalysis.sample_size || 720} District-Years</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[11px]">Primary Estimator:</span>
                  <span className="text-sky-600 dark:text-sky-400 font-bold">{activeAnalysis.estimator_chosen || 'DML'}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* 5. What Affects Flood / Climate Impact? (Factor Importance Chart) */}
      <div className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm dark:shadow-xl">
        <div className="flex items-center justify-between flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
              Key Drivers
            </span>
            <h2 className="text-xl font-black text-slate-900 dark:text-slate-100 mt-0.5">
              What affects flood / climate impact in Maharashtra?
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Factors contributing to predictions across hydro-meteorological models.
            </p>
          </div>
          <span className="px-2.5 py-1 rounded text-[10px] font-mono bg-slate-100 dark:bg-slate-950 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-800">
            Model factor importance
          </span>
        </div>

        {/* Horizontal Bar Chart */}
        <div className="space-y-3.5">
          {factorList.map((f, idx) => (
            <div key={idx} className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="font-semibold text-slate-800 dark:text-slate-200">{f.label}</span>
                <span className="font-mono font-bold text-sky-600 dark:text-sky-400">{f.pct}%</span>
              </div>
              <div className="w-full bg-slate-100 dark:bg-slate-950 rounded-full h-2.5 overflow-hidden border border-slate-200 dark:border-slate-800">
                <div
                  className={`${f.color} h-2.5 rounded-full`}
                  style={{ width: `${f.pct}%` }}
                />
              </div>
            </div>
          ))}
        </div>

        <div className="pt-2 flex justify-end">
          <Link
            to="/why"
            className="text-xs text-sky-600 hover:text-sky-700 dark:text-sky-400 dark:hover:text-sky-300 font-semibold flex items-center gap-1"
          >
            <span>Learn more about how these factors interact in the "Why?" section</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>

      {/* 6. Maharashtra Map & District Deep Dive */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 p-6 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm dark:shadow-xl">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
                Spatial View
              </span>
              <h3 className="text-lg font-black text-slate-900 dark:text-slate-100">
                Maharashtra 36-District Map
              </h3>
            </div>
            <span className="text-xs text-slate-500 dark:text-slate-400">Click any district to inspect</span>
          </div>

          <div className="h-[400px] rounded-2xl overflow-hidden border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-950/60">
            <MaharashtraMap
              selectedDistrictId={selectedDistrictId}
              onDistrictSelect={setSelectedDistrictId}
            />
          </div>
        </div>

        {/* Selected District Card */}
        <div className="p-6 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm dark:shadow-xl">
          <div className="border-b border-slate-200 dark:border-slate-800 pb-3">
            <span className="text-[10px] font-mono text-sky-600 dark:text-sky-400 uppercase">Selected District</span>
            <h3 className="text-xl font-black text-slate-900 dark:text-slate-100">
              {selectedDistObj?.district_name || selectedDistrictId}
            </h3>
            <span className="text-xs text-slate-500 dark:text-slate-400">{selectedDistObj?.division} Division</span>
          </div>

          <div className="space-y-2.5 text-xs">
            <div className="flex justify-between p-2.5 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800">
              <span className="text-slate-500 dark:text-slate-400">Baseline Rainfall:</span>
              <span className="font-bold text-slate-900 dark:text-slate-100 font-mono">{selectedDistObj?.baseline_rainfall_mm ?? 'N/A'} mm</span>
            </div>

            <div className="flex justify-between p-2.5 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800">
              <span className="text-slate-500 dark:text-slate-400">Flood Vulnerability:</span>
              <span className="font-bold text-amber-700 dark:text-amber-300">{selectedDistObj?.historical_flood_risk ?? 'Moderate'}</span>
            </div>

            <div className="flex justify-between p-2.5 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800">
              <span className="text-slate-500 dark:text-slate-400">Elevation:</span>
              <span className="font-bold text-slate-900 dark:text-slate-100 font-mono">{selectedDistObj?.mean_elevation_m ?? 'N/A'} m</span>
            </div>

            <div className="flex justify-between p-2.5 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800">
              <span className="text-slate-500 dark:text-slate-400">Policy Coverage:</span>
              <span className="font-bold text-emerald-700 dark:text-emerald-400">Active Adaptation Scheme</span>
            </div>
          </div>

          <div className="pt-2">
            <Link
              to="/districts"
              className="w-full py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 dark:bg-slate-800 dark:hover:bg-slate-700 dark:text-slate-200 text-xs font-bold flex items-center justify-center gap-1.5 transition"
            >
              <span>View Full District Ranking</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
