import React, { useState, useEffect } from 'react';
import { useResearch } from '../context/ResearchContext';
import { apiClient } from '../api/client';
import { CounterfactualResult } from '../types';
import {
  Binary,
  HelpCircle,
  TrendingDown,
  TrendingUp,
  Sliders,
  CheckCircle2,
  AlertTriangle,
  Info,
  ShieldCheck,
  RefreshCw,
  ArrowRight,
  Database,
  Calendar,
  Layers,
  MapPin,
  Scale,
  Sparkles
} from 'lucide-react';
import { formatNum, formatCI, formatPVal } from '../utils/format';

export const CounterfactualSimulatorPage: React.FC = () => {
  const { districts, selectedDistrictId, setSelectedDistrictId, isDemoMode } = useResearch();

  const [targetDistrictId, setTargetDistrictId] = useState<string>(selectedDistrictId || 'MH_KOL');
  const [targetYear, setTargetYear] = useState<number>(2024);
  const [selectedPolicy, setSelectedPolicy] = useState<string>('policy_treatment');
  const [selectedOutcome, setSelectedOutcome] = useState<string>(isDemoMode ? 'flood_damage_crore' : 'max_24h_rainfall_mm');
  const [simTreatment, setSimTreatment] = useState<number>(0); // 0 = counterfactual without policy, 1 = with policy
  const [customRainfallAnomaly, setCustomRainfallAnomaly] = useState<number>(15.0);
  const [customExtremeEvents, setCustomExtremeEvents] = useState<number>(4);
  const [simResult, setSimResult] = useState<CounterfactualResult | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const policyOptions = [
    { value: 'policy_treatment', label: 'All State Climate Adaptation Policies (Combined Portfolio)' },
    { value: 'jalyukta_shivar_active', label: 'Jalyukta Shivar Abhiyan (JSA 1.0 & 2.0)' },
    { value: 'atal_bhujal_active', label: 'Atal Bhujal Yojana (ABY Groundwater Management)' },
    { value: 'pmksy_wdc2_active', label: 'PMKSY Watershed Development Component 2.0' },
    { value: 'mumbai_stormwater_active', label: 'BRIMSTOWAD / Mumbai Stormwater Drainage' },
    { value: 'disaster_mitigation_active', label: 'Statewide Flood Disaster Mitigation Program' },
    { value: 'irrigation_infrastructure_high', label: 'Minor Irrigation Infrastructure Expansion' }
  ];

  const outcomeOptions = [
    { value: 'flood_damage_crore', label: 'Flood Damage (Demo Only — Unavailable in Real v2.0.0)', unit: 'units' },
    { value: 'groundwater_level_m', label: 'Groundwater Level (m)', unit: 'm' },
    { value: 'wris_actual_rainfall_mm', label: 'WRIS Actual Rainfall (mm)', unit: 'mm' },
    { value: 'max_24h_rainfall_mm', label: 'Peak 24-Hour Rainfall (mm)', unit: 'mm' },
    { value: 'extreme_rainfall_events', label: 'Extreme Rainfall Frequency (days)', unit: 'days' },
    { value: 'river_discharge_max_m3_s', label: 'Peak River Flood Discharge (m³/s)', unit: 'm³/s' },
    { value: 'annual_rainfall_mm', label: 'Annual Rainfall (mm)', unit: 'mm' }
  ];

  const runSimulation = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.runCounterfactual({
        district_id: targetDistrictId,
        target_year: targetYear,
        simulated_treatment: simTreatment,
        custom_rainfall_anomaly_pct: customRainfallAnomaly,
        custom_extreme_events: customExtremeEvents,
        treatment_variable: selectedPolicy,
        outcome_variable: selectedOutcome,
        is_demo_mode: isDemoMode
      });
      setSimResult(res);
    } catch (err: any) {
      console.error('Error running counterfactual simulation:', err);
      setError(err?.response?.data?.detail || err.message || 'Failed to simulate counterfactual scenario.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runSimulation();
  }, [targetDistrictId, targetYear, selectedPolicy, selectedOutcome, simTreatment, isDemoMode]);

  const selectedDistObj = districts.find(d => d.district_id === targetDistrictId);
  const currentOutcomeMeta = outcomeOptions.find(o => o.value === selectedOutcome) || outcomeOptions[0];
  const unitLabel = simResult?.outcome_unit || currentOutcomeMeta.unit;

  // Potential outcomes extraction
  const withPolicyVal = simResult?.outcome_with_policy ?? 0;
  const withoutPolicyVal = simResult?.outcome_without_policy ?? 0;
  const observedVal = simResult?.observed_outcome ?? 0;
  const wasActuallyTreated = simResult?.actual_policy_active ?? (simResult?.actual_treatment === 1);

  // Policy effect on potential outcome scale for the same district-year
  const policyEffect = withPolicyVal - withoutPolicyVal;
  const isReduction = policyEffect < 0;
  const isIncrease = policyEffect > 0;
  const isNeutral = Math.abs(policyEffect) < 1e-4;

  // Percentage change with verified denominator
  const pctChange = simResult?.percentage_change ?? (withoutPolicyVal > 0 ? (policyEffect / withoutPolicyVal) * 100 : null);

  return (
    <div className="space-y-8 max-w-6xl mx-auto pb-20 px-4 sm:px-6 transition-colors duration-200">
      {/* Page Header */}
      <div className="p-6 sm:p-8 rounded-3xl bg-gradient-to-r from-white via-sky-50/60 to-sky-100/50 dark:from-slate-900 dark:via-slate-900 dark:to-sky-950/40 border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-2xl space-y-3">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-50 dark:bg-sky-500/10 border border-sky-200 dark:border-sky-500/30 text-sky-700 dark:text-sky-400 text-xs font-bold font-mono uppercase tracking-wider">
            <Binary className="w-3.5 h-3.5" />
            <span>Counterfactual Decision Support</span>
          </div>
          <span className="text-xs font-mono px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400">
            {isDemoMode ? '🟡 Synthetic Demo Panel' : '🟢 Real Hydro-Meteorological Master Panel'}
          </span>
        </div>

        <h1 className="text-2xl sm:text-3xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          What would flood damage have been without the adaptation policy?
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
          In public policy, we only observe historical outcomes under the policy condition that actually occurred. 
          This module estimates the <em>unobserved potential outcome</em> under the counterfactual no-policy state for identical district characteristics and weather shocks.
        </p>
      </div>

      {/* Control & Scenario Parameters */}
      <div className="p-6 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-xl space-y-4">
        <div className="flex items-center justify-between flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
          <h2 className="text-xs font-black uppercase tracking-wider text-slate-800 dark:text-slate-200 font-mono flex items-center gap-2">
            <Sliders className="w-4 h-4 text-sky-600 dark:text-sky-400" />
            <span>Interactive Scenario Controls</span>
          </h2>
          <span className="text-xs text-slate-500 dark:text-slate-400 font-mono">
            District: {selectedDistObj?.district_name || targetDistrictId} ({targetYear})
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
          {/* Policy Selector */}
          <div className="space-y-1.5">
            <label className="text-slate-700 dark:text-slate-300 font-bold block">
              1. Evaluated Policy:
            </label>
            <select
              value={selectedPolicy}
              onChange={(e) => setSelectedPolicy(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              {policyOptions.map(p => (
                <option key={p.value} value={p.value}>{p.label}</option>
              ))}
            </select>
          </div>

          {/* Outcome Selector */}
          <div className="space-y-1.5">
            <label className="text-slate-700 dark:text-slate-300 font-bold block">
              2. Outcome Variable:
            </label>
            <select
              value={selectedOutcome}
              onChange={(e) => setSelectedOutcome(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              {outcomeOptions.map(o => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>

          {/* District Selector */}
          <div className="space-y-1.5">
            <label className="text-slate-700 dark:text-slate-300 font-bold block">
              3. Target District:
            </label>
            <select
              value={targetDistrictId}
              onChange={(e) => {
                setTargetDistrictId(e.target.value);
                setSelectedDistrictId(e.target.value);
              }}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              {districts.map((d) => (
                <option key={d.district_id} value={d.district_id}>
                  {d.district_name} ({d.division})
                </option>
              ))}
            </select>
          </div>

          {/* Year Selector */}
          <div className="space-y-1.5">
            <label className="text-slate-700 dark:text-slate-300 font-bold block">
              4. Target Year:
            </label>
            <select
              value={targetYear}
              onChange={(e) => setTargetYear(Number(e.target.value))}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-mono font-semibold"
            >
              {[2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016, 2015, 2014, 2013, 2012, 2011].map((yr) => (
                <option key={yr} value={yr}>{yr}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Environmental Shocks Stress Test */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-200 dark:border-slate-800 text-xs">
          <div className="space-y-1.5">
            <div className="flex justify-between">
              <span className="text-slate-600 dark:text-slate-400 font-medium">Monsoon Rainfall Anomaly Departure:</span>
              <span className="font-mono font-bold text-sky-600 dark:text-sky-400">+{customRainfallAnomaly}%</span>
            </div>
            <input
              type="range"
              min="-30"
              max="50"
              value={customRainfallAnomaly}
              onChange={(e) => setCustomRainfallAnomaly(Number(e.target.value))}
              className="w-full accent-sky-500 bg-slate-200 dark:bg-slate-950"
            />
            <span className="text-[10px] text-slate-400 block">Simulates surplus precipitation shock relative to district normal.</span>
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between">
              <span className="text-slate-600 dark:text-slate-400 font-medium">Cloudburst Days (&gt;64.5mm/24h):</span>
              <span className="font-mono font-bold text-sky-600 dark:text-sky-400">{customExtremeEvents} Days</span>
            </div>
            <input
              type="range"
              min="0"
              max="15"
              value={customExtremeEvents}
              onChange={(e) => setCustomExtremeEvents(Number(e.target.value))}
              className="w-full accent-sky-500 bg-slate-200 dark:bg-slate-950"
            />
            <span className="text-[10px] text-slate-400 block">High-intensity convective cloudburst events in the monsoon season.</span>
          </div>
        </div>
      </div>

      {loading && (
        <div className="p-12 text-center space-y-3 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800">
          <RefreshCw className="w-8 h-8 text-sky-600 dark:text-sky-400 animate-spin mx-auto" />
          <div className="text-sm font-bold text-slate-800 dark:text-slate-200">Fitting T-Learner potential outcome surfaces...</div>
          <p className="text-xs text-slate-500 dark:text-slate-400 font-mono">Evaluating conditional expectation functions E[Y|T=1,X] and E[Y|T=0,X] across 36 districts.</p>
        </div>
      )}

      {error && (
        <div className="p-5 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 rounded-2xl text-xs text-rose-700 dark:text-rose-300 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <strong className="block font-bold">Counterfactual Simulation Error:</strong>
            <div>{error}</div>
          </div>
        </div>
      )}

      {!loading && simResult && (
        <div className="space-y-8">
          {/* ========================================================= */}
          {/* SECTION 1: ANALYSIS CONFIGURATION                          */}
          {/* ========================================================= */}
          <section className="p-6 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
              <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <Layers className="w-4 h-4 text-sky-600 dark:text-sky-400" />
                <span>Section 1: Analysis Configuration</span>
              </h2>
              <span className="text-xs font-mono text-slate-500 dark:text-slate-400">Verified Backend Parameters</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
              <div className="p-3.5 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-mono block">Selected Policy</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 block leading-snug">{simResult.policy_name}</span>
                <span className="text-[10px] text-slate-400 font-mono block">Variable: {simResult.treatment_variable}</span>
              </div>

              <div className="p-3.5 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-mono block">Geographic Scope</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 block">{simResult.district_name}</span>
                <span className="text-[10px] text-slate-400 font-mono block">District ID: {simResult.district_id} ({simResult.target_year})</span>
              </div>

              <div className="p-3.5 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-mono block">Outcome Variable</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 block leading-snug">
                  {simResult.outcome_variable === 'flood_damage_crore' ? 'Flood Damage' : simResult.outcome_variable}
                </span>
                <span className="text-[10px] text-emerald-600 dark:text-emerald-400 font-mono font-bold block">
                  Scale: {unitLabel}
                </span>
              </div>

              <div className="p-3.5 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
                <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-mono block">Causal Model &amp; Dataset</span>
                <span className="font-bold text-slate-900 dark:text-slate-100 block truncate" title={simResult.causal_model}>
                  T-Learner Response Surfaces
                </span>
                <span className="text-[10px] text-slate-400 font-mono block truncate" title={simResult.dataset_name}>
                  {simResult.dataset_name || 'Master District-Year Panel'}
                </span>
              </div>
            </div>

            {simResult.outcome_variable === 'flood_damage' && (
              <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-800/40 text-[11px] text-amber-800 dark:text-amber-300">
                <strong>Outcome Variable Note:</strong> This analysis utilizes a normalized Flood Damage Index (0 to 100 scale), where 0 represents zero reported impact and 100 represents severe historical peak damage.
              </div>
            )}
          </section>

          {/* ========================================================= */}
          {/* SECTION 2: MAIN OUTCOME COMPARISON                         */}
          {/* ========================================================= */}
          <section className="space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-2">
              <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <Scale className="w-4 h-4 text-sky-600 dark:text-sky-400" />
                <span>Section 2: Main Outcome Comparison</span>
              </h2>
              <span className="text-xs font-mono text-slate-500 dark:text-slate-400">Potential Outcomes Framework</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {/* Card 1: Observed Outcome */}
              <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border-2 border-slate-200 dark:border-slate-800 shadow-md space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold uppercase font-mono text-slate-500 dark:text-slate-400">
                    Observed Outcome in Historical Data
                  </span>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold font-mono ${
                    wasActuallyTreated
                      ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300'
                      : 'bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-300'
                  }`}>
                    Historical Policy Status: {wasActuallyTreated ? 'ACTIVE (T=1)' : 'INACTIVE (T=0)'}
                  </span>
                </div>

                <div className="space-y-1">
                  <div className="text-4xl font-black text-slate-900 dark:text-slate-100 font-mono">
                    {observedVal.toFixed(2)} <span className="text-lg font-bold text-slate-500 dark:text-slate-400">{unitLabel}</span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Actual empirical historical outcome recorded for <strong>{simResult.district_name}</strong> in year <strong>{simResult.target_year}</strong>.
                  </p>
                </div>

                <div className="p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                  <strong>Data Provenance:</strong> {wasActuallyTreated ? (
                    <span>The district was under active policy intervention during this cycle. This value represents the <em>observed outcome under treatment</em>.</span>
                  ) : (
                    <span>The district was not exposed to this policy intervention in this cycle. This value represents the <em>observed outcome under control</em>.</span>
                  )}
                </div>
              </div>

              {/* Card 2: Estimated Counterfactual */}
              <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border-2 border-sky-400/50 dark:border-sky-500/40 shadow-md space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold uppercase font-mono text-sky-600 dark:text-sky-400">
                    Estimated Counterfactual Without Policy
                  </span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold font-mono bg-sky-50 text-sky-700 dark:bg-sky-500/20 dark:text-sky-300">
                    T-Learner Control Surface μ₀(X)
                  </span>
                </div>

                <div className="space-y-1">
                  <div className="text-4xl font-black text-sky-700 dark:text-sky-400 font-mono">
                    {withoutPolicyVal.toFixed(2)} <span className="text-lg font-bold text-slate-500 dark:text-slate-400">{unitLabel}</span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Model-estimated alternative outcome under the <strong>no-policy condition (T = 0)</strong> for identical covariates.
                  </p>
                </div>

                <div className="p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                  <strong>Estimation Procedure:</strong> Computed using Random Forest regression control response surfaces trained on unexposed units and evaluated at the exact covariate profile of {simResult.district_name}.
                </div>
              </div>
            </div>

            {/* Comparability Explanation */}
            {simResult.comparability_note && (
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-300 flex items-start gap-2.5">
                <Info className="w-4 h-4 text-sky-600 dark:text-sky-400 shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <strong className="text-slate-900 dark:text-slate-100 font-semibold">Comparability Audit:</strong>
                  <p className="leading-relaxed">{simResult.comparability_note}</p>
                </div>
              </div>
            )}
          </section>

          {/* ========================================================= */}
          {/* SECTION 3: ESTIMATED POLICY EFFECT                         */}
          {/* ========================================================= */}
          <section className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-xl space-y-6">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3 flex-wrap gap-2">
              <h2 className="text-base font-black text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-sky-600 dark:text-sky-400" />
                <span>Section 3: Estimated Policy Effect</span>
              </h2>
              <span className="text-xs font-mono text-slate-500 dark:text-slate-400">
                Formula: Policy Effect = Estimated Outcome (With Policy) − Estimated Outcome (Without Policy)
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              {/* Estimated Local Policy Effect */}
              <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <span className="text-xs text-slate-500 dark:text-slate-400 font-bold uppercase font-mono block">
                  Scenario Policy Effect (District)
                </span>
                <div className={`text-3xl font-black font-mono mt-1 ${isReduction ? 'text-emerald-600 dark:text-emerald-400' : (isIncrease ? 'text-rose-600 dark:text-rose-400' : 'text-slate-900 dark:text-slate-100')}`}>
                  {policyEffect > 0 ? '+' : ''}{policyEffect.toFixed(2)} <span className="text-sm font-semibold">{unitLabel}</span>
                </div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block">
                  {isReduction ? 'Estimated damage reduction' : (isIncrease ? 'Higher recorded damage' : 'No estimated difference')}
                </span>
              </div>

              {/* Verified Percentage Change */}
              <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-slate-500 dark:text-slate-400 font-bold uppercase font-mono">
                    Relative Change (%)
                  </span>
                  <span title="Denominator: Estimated outcome without policy baseline (Y(0)). Represents damages had no intervention occurred." className="cursor-help">
                    <HelpCircle className="w-3.5 h-3.5 text-slate-400" />
                  </span>
                </div>
                <div className={`text-3xl font-black font-mono mt-1 ${isReduction ? 'text-emerald-600 dark:text-emerald-400' : (isIncrease ? 'text-rose-600 dark:text-rose-400' : 'text-slate-900 dark:text-slate-100')}`}>
                  {pctChange !== null && pctChange !== undefined ? `${pctChange > 0 ? '+' : ''}${pctChange.toFixed(1)}%` : 'Not available'}
                </div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block">
                  Relative to without-policy baseline ({withoutPolicyVal.toFixed(1)} {unitLabel})
                </span>
              </div>

              {/* DML Population ATE Benchmark */}
              <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <span className="text-xs text-slate-500 dark:text-slate-400 font-bold uppercase font-mono block">
                  DML Benchmark ATE (Statewide)
                </span>
                <div className="text-3xl font-black text-indigo-600 dark:text-indigo-400 font-mono mt-1">
                  {simResult.dml_ate !== null && simResult.dml_ate !== undefined ? (
                    `${simResult.dml_ate > 0 ? '+' : ''}${simResult.dml_ate.toFixed(2)}`
                  ) : (
                    '–'
                  )} <span className="text-sm font-semibold">{unitLabel}</span>
                </div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block font-mono">
                  95% CI: [{simResult.dml_ci_lower?.toFixed(1) ?? '–'}, {simResult.dml_ci_upper?.toFixed(1) ?? '–'}]
                </span>
              </div>
            </div>

            {/* Plain-Language Interpretation Card */}
            <div className={`p-5 rounded-2xl border text-xs sm:text-sm leading-relaxed ${
              isReduction
                ? 'bg-emerald-50 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800/40 text-emerald-900 dark:text-emerald-200'
                : (isIncrease
                    ? 'bg-amber-50 dark:bg-amber-950/20 border-amber-200 dark:border-amber-800/40 text-amber-900 dark:text-amber-200'
                    : 'bg-slate-50 dark:bg-slate-950 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-200')
            }`}>
              <strong className="block mb-1 text-sm font-bold">Plain-Language Interpretation:</strong>
              {isReduction && (
                <p>
                  Estimated flood damage is <strong>{Math.abs(policyEffect).toFixed(2)} {unitLabel} lower</strong> under the adaptation policy condition ({withPolicyVal.toFixed(2)} {unitLabel} with policy vs {withoutPolicyVal.toFixed(2)} {unitLabel} without policy in {simResult.district_name}).
                  {pctChange !== null && ` This represents an estimated ${Math.abs(pctChange).toFixed(1)}% reduction relative to the counterfactual baseline of no intervention.`}
                </p>
              )}
              {isIncrease && (
                <p>
                  Estimated flood damage is <strong>{Math.abs(policyEffect).toFixed(2)} {unitLabel} higher</strong> under policy coverage in this specific configuration. This may reflect severe baseline vulnerability or saturation effects in extreme cloudburst scenarios.
                </p>
              )}
              {isNeutral && (
                <p>
                  Estimated flood damage is virtually identical under both scenarios ({withPolicyVal.toFixed(2)} {unitLabel}), indicating minimal marginal policy sensitivity for this specific district weather scenario.
                </p>
              )}
            </div>
          </section>

          {/* ========================================================= */}
          {/* SECTION 4: EXPLAIN THE COUNTERFACTUAL                      */}
          {/* ========================================================= */}
          <section className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-xl space-y-6">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
              <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <Info className="w-4 h-4 text-sky-600 dark:text-sky-400" />
                <span>Section 4: Understanding the Counterfactual Logic</span>
              </h2>
              <span className="text-xs font-mono text-slate-500 dark:text-slate-400">Causal Inference Pipeline</span>
            </div>

            {/* Simple Visual Comparison Pipeline */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
                <div className="flex items-center gap-2 text-xs font-bold text-slate-800 dark:text-slate-200 uppercase font-mono">
                  <span className="w-5 h-5 rounded-full bg-sky-100 text-sky-700 dark:bg-sky-900/60 dark:text-sky-300 flex items-center justify-center text-[10px]">1</span>
                  <span>Observed Policy Scenario</span>
                </div>
                <div className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  Actual empirical outcome data collected from state telemetry and meteorological observation records.
                </div>
                <div className="text-xs font-mono font-bold text-slate-800 dark:text-slate-200 pt-1">
                  Value: {observedVal.toFixed(2)} {unitLabel}
                </div>
              </div>

              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
                <div className="flex items-center gap-2 text-xs font-bold text-slate-800 dark:text-slate-200 uppercase font-mono">
                  <span className="w-5 h-5 rounded-full bg-indigo-100 text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-300 flex items-center justify-center text-[10px]">2</span>
                  <span>No-Policy Scenario</span>
                </div>
                <div className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  Model-estimated potential outcome predicting what would have transpired had the policy not been enacted.
                </div>
                <div className="text-xs font-mono font-bold text-slate-800 dark:text-slate-200 pt-1">
                  Value: {withoutPolicyVal.toFixed(2)} {unitLabel}
                </div>
              </div>

              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
                <div className="flex items-center gap-2 text-xs font-bold text-slate-800 dark:text-slate-200 uppercase font-mono">
                  <span className="w-5 h-5 rounded-full bg-emerald-100 text-emerald-700 dark:bg-emerald-900/60 dark:text-emerald-300 flex items-center justify-center text-[10px]">3</span>
                  <span>Estimated Difference</span>
                </div>
                <div className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  Policy effect estimate isolating the causal contribution after holding all confounding covariates fixed.
                </div>
                <div className={`text-xs font-mono font-bold pt-1 ${isReduction ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-800 dark:text-slate-200'}`}>
                  Delta: {policyEffect > 0 ? '+' : ''}{policyEffect.toFixed(2)} {unitLabel}
                </div>
              </div>
            </div>

            {/* Plain Text Core Statement */}
            <div className="p-4 rounded-2xl bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
              <p>
                <strong>Fundamental Causal Principle:</strong> We observe the outcome under the actual treatment condition. The counterfactual represents an estimated alternative outcome under the other treatment condition. It is <em>not a directly observed value for the same district-year</em>, but a mathematically identified expectation grounded in observed covariate profiles.
              </p>
            </div>
          </section>

          {/* ========================================================= */}
          {/* SECTION 5: ASSUMPTIONS AND LIMITATIONS                    */}
          {/* ========================================================= */}
          <section className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
              <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-sky-600 dark:text-sky-400" />
                <span>Section 5: Assumptions, Covariates &amp; Limitations</span>
              </h2>
              <span className="text-xs font-mono text-slate-500 dark:text-slate-400">Scientific Integrity Notice</span>
            </div>

            {/* Support Warning if out of distribution */}
            {simResult.support_warning && (
              <div className="p-4 rounded-2xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/40 text-xs text-amber-800 dark:text-amber-300 flex items-start gap-2.5">
                <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <strong className="font-bold">Extrapolation / Bounded Support Notice:</strong>
                  <p>{simResult.support_warning}</p>
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              {/* Covariates Controlled */}
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
                <span className="font-bold text-slate-800 dark:text-slate-200 block">Covariates Adjusted in Surface Fitting:</span>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {simResult.adjustment_variables && simResult.adjustment_variables.length > 0 ? (
                    simResult.adjustment_variables.map((v, i) => (
                      <span key={i} className="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 font-mono text-[10px] text-slate-700 dark:text-slate-300">
                        {v}
                      </span>
                    ))
                  ) : (
                    <span className="text-slate-500">Standard DAG Backdoor Set (Rainfall, River Discharge, Elevation, Infrastructure)</span>
                  )}
                </div>
              </div>

              {/* Core Assumptions */}
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
                <span className="font-bold text-slate-800 dark:text-slate-200 block">Identification Assumptions:</span>
                <ul className="space-y-1 text-slate-600 dark:text-slate-400 list-disc list-inside text-[11px] leading-relaxed">
                  <li><strong>Conditional Unconfoundedness:</strong> No unmeasured confounding conditional on the backdoor set.</li>
                  <li><strong>Positivity (Common Support):</strong> Every district profile has non-zero probability of treatment.</li>
                  <li><strong>SUTVA:</strong> District policy interventions do not create unmodeled spatial spillovers across borders.</li>
                </ul>
              </div>
            </div>

            {/* Cautionary Callout */}
            <div className="p-4 rounded-2xl bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              <strong className="text-slate-800 dark:text-slate-200 block mb-1">Scientific Limitation:</strong>
              Do not claim a policy definitely caused a reduction solely because two displayed numbers differ. Causal claims remain subject to the validity of the underlying econometric model, data completeness, and the absence of unmeasured confounders.
            </div>
          </section>
        </div>
      )}
    </div>
  );
};
