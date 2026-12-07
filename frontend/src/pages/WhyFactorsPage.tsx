import React, { useState, useEffect } from 'react';
import { useResearch } from '../context/ResearchContext';
import { apiClient } from '../api/client';
import {
  HelpCircle,
  BarChart3,
  Droplets,
  Mountain,
  Waves,
  Building2,
  Users,
  ShieldCheck,
  Info,
  Layers,
  ArrowRight,
  RefreshCw,
  AlertCircle,
  Sliders,
  Sparkles,
  Target,
  Activity,
  CheckCircle2
} from 'lucide-react';
import { Link } from 'react-router-dom';

export const WhyFactorsPage: React.FC = () => {
  const { districts, isDemoMode } = useResearch();

  const [selectedPolicy, setSelectedPolicy] = useState<string>('policy_treatment');
  const [selectedOutcome, setSelectedOutcome] = useState<string>('flood_damage_crore');
  const [selectedDistrict, setSelectedDistrict] = useState<string>('ALL');
  const [selectedYear, setSelectedYear] = useState<string>('ALL');

  const [factorData, setFactorData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTooltip, setActiveTooltip] = useState<string | null>(null);

  const policyOptions = [
    { value: 'policy_treatment', label: 'All State Climate Adaptation Policies (Combined)' },
    { value: 'jalyukta_shivar_active', label: 'Jalyukta Shivar Abhiyan (JSA 1.0 & 2.0)' },
    { value: 'atal_bhujal_active', label: 'Atal Bhujal Yojana (ABY Groundwater Management)' },
    { value: 'pmksy_wdc2_active', label: 'PMKSY Watershed Development Component 2.0' },
    { value: 'mumbai_stormwater_active', label: 'BRIMSTOWAD / Mumbai Stormwater Drainage' },
    { value: 'disaster_mitigation_active', label: 'Statewide Disaster Mitigation Program' },
    { value: 'irrigation_infrastructure_high', label: 'Minor Irrigation Infrastructure (High Capacity)' }
  ];

  const outcomeOptions = [
    { value: 'flood_damage_crore', label: 'Flood Damage' },
    { value: 'max_24h_rainfall_mm', label: 'Peak 24-Hour Rainfall (mm)' },
    { value: 'extreme_rainfall_events', label: 'Extreme Rainfall Events Frequency (Days >64.5mm)' },
    { value: 'river_discharge_max_m3_s', label: 'Peak River Flood Discharge (m³/s)' },
    { value: 'annual_rainfall_mm', label: 'Annual Rainfall Outcome (mm)' }
  ];

  const years = [
    'ALL', 2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017,
    2016, 2015, 2014, 2013, 2012, 2011, 2010, 2009, 2008, 2007, 2006
  ];

  const fetchFactors = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.getDynamicFactors({
        treatment_variable: selectedPolicy,
        outcome_variable: selectedOutcome,
        district_id: selectedDistrict !== 'ALL' ? selectedDistrict : undefined,
        year: selectedYear !== 'ALL' ? Number(selectedYear) : undefined,
        is_demo_mode: isDemoMode
      });
      setFactorData(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Failed to calculate dynamic factor importance.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchFactors();
  }, [selectedPolicy, selectedOutcome, selectedDistrict, selectedYear, isDemoMode]);

  const getIcon = (iconType: string) => {
    switch (iconType) {
      case 'droplets':
        return Droplets;
      case 'waves':
        return Waves;
      case 'mountain':
        return Mountain;
      case 'building':
        return Building2;
      case 'users':
        return Users;
      case 'shield':
        return ShieldCheck;
      default:
        return Activity;
    }
  };

  const factors = factorData?.factors || [];
  const isInsufficient = factorData?.status === 'insufficient_data' || factors.length === 0;

  return (
    <div className="space-y-6 max-w-5xl mx-auto pb-12 transition-colors duration-200">
      {/* 1. Header Banner */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-white via-sky-50/50 to-sky-100/40 dark:from-slate-900 dark:via-slate-900 dark:to-sky-950/40 border border-slate-200 dark:border-slate-800 space-y-2 shadow-sm dark:shadow-none">
        <div className="text-[11px] uppercase tracking-wider font-bold text-sky-600 dark:text-sky-400 font-mono flex items-center gap-2">
          <HelpCircle className="w-4 h-4" />
          <span>Dynamic Factor Analysis — CAFE-MH</span>
        </div>
        <h1 className="text-2xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          What factors affect flood and climate outcomes in Maharashtra?
        </h1>
        <p className="text-xs text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
          Dynamic machine-learning feature importance calculated directly from the processed dataset for your specific policy, outcome, district, and year selection.
        </p>
      </div>

      {/* 2. Interactive Selection Controls */}
      <div className="p-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm dark:shadow-xl">
        <div className="flex items-center justify-between flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
          <h2 className="text-xs font-black uppercase tracking-wider text-slate-800 dark:text-slate-200 font-mono flex items-center gap-2">
            <Sliders className="w-4 h-4 text-sky-600 dark:text-sky-400" />
            <span>Factor Analysis Parameters</span>
          </h2>
          <span className="text-xs text-slate-500 dark:text-slate-400 font-mono">
            {factorData ? `Sample Size: N = ${factorData.sample_size}` : 'Analyzing dataset...'}
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {/* Policy Dropdown */}
          <div className="space-y-1">
            <label className="text-[11px] font-bold text-slate-700 dark:text-slate-300">Policy / Scheme:</label>
            <select
              value={selectedPolicy}
              onChange={(e) => setSelectedPolicy(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              {policyOptions.map(p => (
                <option key={p.value} value={p.value}>{p.label}</option>
              ))}
            </select>
          </div>

          {/* Outcome Dropdown */}
          <div className="space-y-1">
            <label className="text-[11px] font-bold text-slate-700 dark:text-slate-300">Target Outcome:</label>
            <select
              value={selectedOutcome}
              onChange={(e) => setSelectedOutcome(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              {outcomeOptions.map(o => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>

          {/* District Dropdown */}
          <div className="space-y-1">
            <label className="text-[11px] font-bold text-slate-700 dark:text-slate-300">District Scope:</label>
            <select
              value={selectedDistrict}
              onChange={(e) => setSelectedDistrict(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              <option value="ALL">All Maharashtra (36 Districts)</option>
              {districts.map(d => (
                <option key={d.district_id} value={d.district_id}>{d.district_name}</option>
              ))}
            </select>
          </div>

          {/* Year Dropdown */}
          <div className="space-y-1">
            <label className="text-[11px] font-bold text-slate-700 dark:text-slate-300">Year Scope:</label>
            <select
              value={selectedYear}
              onChange={(e) => setSelectedYear(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-100 rounded-xl p-2.5 focus:outline-none focus:border-sky-500 font-semibold"
            >
              {years.map(y => (
                <option key={String(y)} value={String(y)}>
                  {y === 'ALL' ? 'All Years (2006–2025)' : y}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="pt-2 flex items-center justify-between flex-wrap gap-2 text-xs">
          <span className="text-sky-600 dark:text-sky-400 font-mono text-[11px] font-semibold">
            Relative predictive importance for the selected policy/outcome
          </span>
          <button
            onClick={fetchFactors}
            disabled={loading}
            className="px-3.5 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 border border-slate-300 dark:border-slate-700 font-bold text-xs flex items-center gap-1.5 transition disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Recalculate Factors</span>
          </button>
        </div>
      </div>

      {/* 3. Scientific Methodology Distinction Notice */}
      <div className="p-4 bg-white/90 dark:bg-slate-900/90 rounded-2xl border border-slate-200 dark:border-slate-800 text-xs space-y-2 shadow-sm dark:shadow-none">
        <div className="flex items-center gap-2 text-slate-800 dark:text-slate-200 font-bold">
          <Info className="w-4 h-4 text-sky-600 dark:text-sky-400" />
          <span>Predictive Feature Importance vs Causal Policy Effect</span>
        </div>
        <p className="text-slate-600 dark:text-slate-300 leading-relaxed">
          The percentages below represent <strong>predictive feature importance</strong> (how much variance in the outcome is explained by each covariate in the fitted tree model). This is <strong>not</strong> the causal policy effect. Causal policy effectiveness is estimated separately via Double Machine Learning and Difference-in-Differences after adjusting for these confounders.
        </p>
      </div>

      {/* Loading State */}
      {loading && (
        <div className="p-12 text-center space-y-3 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800">
          <RefreshCw className="w-7 h-7 text-sky-600 dark:text-sky-400 animate-spin mx-auto" />
          <div className="text-sm font-semibold text-slate-800 dark:text-slate-200">Recalculating factor importance for selected policy &amp; scope...</div>
          <div className="text-xs text-slate-500 dark:text-slate-400 font-mono">Fitting Random Forest regressor and normalizing feature weights to 100%</div>
        </div>
      )}

      {/* Error State */}
      {error && !loading && (
        <div className="p-4 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 rounded-xl text-xs text-rose-700 dark:text-rose-300 flex items-start gap-2.5">
          <AlertCircle className="w-4 h-4 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
          <div>
            <strong>Calculation Notice:</strong> {error}
          </div>
        </div>
      )}

      {/* Insufficient Data State */}
      {!loading && isInsufficient && !error && (
        <div className="p-8 text-center space-y-3 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800">
          <AlertCircle className="w-8 h-8 text-amber-500 dark:text-amber-400 mx-auto" />
          <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">Insufficient Data</h3>
          <p className="text-xs text-slate-600 dark:text-slate-400 max-w-md mx-auto leading-relaxed">
            {factorData?.message || "There are not enough observations in this specific single-year district slice to compute stable factor importances. Please choose 'All Years' or 'All Maharashtra' for a statistically meaningful analysis."}
          </p>
        </div>
      )}

      {/* Dynamic Factors List */}
      {!loading && !isInsufficient && (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 font-mono px-1">
            <span>Evaluated Scope: {factorData?.district_evaluated} • {factorData?.year_evaluated}</span>
            <span>Total Factors: {factors.length} (Normalized Sum: 100.0%)</span>
          </div>

          <div className="space-y-3">
            {factors.map((factor: any, index: number) => {
              const Icon = getIcon(factor.icon_type);
              const isTop = index === 0;

              return (
                <div
                  key={factor.feature_code || index}
                  className={`p-5 rounded-2xl border transition-all relative group cursor-pointer ${
                    isTop
                      ? 'bg-white dark:bg-slate-900 border-sky-400 dark:border-sky-500/40 shadow-md dark:shadow-lg dark:shadow-sky-950/30'
                      : 'bg-white/90 dark:bg-slate-900/90 border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700 shadow-sm dark:shadow-none'
                  }`}
                  onMouseEnter={() => setActiveTooltip(factor.feature_code)}
                  onMouseLeave={() => setActiveTooltip(null)}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3.5 flex-1 min-w-0">
                      <div className={`p-2.5 rounded-xl ${factor.color}/10 border border-slate-200 dark:border-slate-700/50 shrink-0 mt-0.5`}>
                        <Icon className={`w-5 h-5 ${factor.text_color || 'text-sky-600 dark:text-sky-400'}`} />
                      </div>

                      <div className="space-y-1 flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-sm font-bold text-slate-900 dark:text-slate-100 tracking-tight">
                            {factor.name}
                          </span>
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700">
                            {factor.category}
                          </span>
                          {isTop && (
                            <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-full bg-sky-50 dark:bg-sky-500/10 text-sky-700 dark:text-sky-400 border border-sky-200 dark:border-sky-500/30">
                              Top Predictive Driver
                            </span>
                          )}
                        </div>

                        <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                          {factor.description}
                        </p>
                      </div>
                    </div>

                    {/* Percentage Readout */}
                    <div className="text-right shrink-0">
                      <span className="text-2xl font-black font-mono text-slate-900 dark:text-slate-100">
                        {factor.importance_pct.toFixed(2)}%
                      </span>
                      <span className="text-[10px] block text-slate-500 dark:text-slate-400 font-mono">Relative Weight</span>
                    </div>
                  </div>

                  {/* Normalized Visual Bar */}
                  <div className="mt-3.5 pt-3 border-t border-slate-100 dark:border-slate-800/80">
                    <div className="w-full bg-slate-100 dark:bg-slate-950 h-3 rounded-full overflow-hidden p-0.5 border border-slate-200 dark:border-slate-800">
                      <div
                        className={`${factor.color} h-full rounded-full transition-all duration-700`}
                        style={{ width: `${Math.min(100, Math.max(2, factor.importance_pct))}%` }}
                      />
                    </div>
                  </div>

                  {activeTooltip === factor.feature_code && (
                    <div className="absolute right-4 bottom-2 text-[10px] font-mono text-slate-700 dark:text-slate-400 bg-white dark:bg-slate-950 px-2.5 py-1 rounded-md border border-slate-300 dark:border-slate-800 shadow-md">
                      Raw Tree Gini Weight: {factor.raw_importance}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Dynamic Interpretation Box */}
          <div className="p-5 rounded-2xl bg-gradient-to-br from-slate-50 to-sky-50 dark:from-slate-900 dark:to-sky-950/30 border border-slate-200 dark:border-slate-800 space-y-3 shadow-sm dark:shadow-none">
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-sky-600 dark:text-sky-400" />
              <span>Key Insight for Selected Scope</span>
            </h3>
            <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
              When analyzing <strong>{policyOptions.find(p => p.value === selectedPolicy)?.label}</strong> against <strong>{outcomeOptions.find(o => o.value === selectedOutcome)?.label}</strong> in <strong>{factorData?.district_evaluated}</strong>, the dominant predictive factor is <strong className="text-sky-600 dark:text-sky-300">{factorData?.top_factor}</strong> ({factors[0]?.importance_pct?.toFixed(2)}% relative weight). This shows how environmental and geographic conditions interact specifically with policy rollout.
            </p>
          </div>

          {/* Navigation to Policy Report */}
          <div className="p-4 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 flex items-center justify-between flex-wrap gap-3 shadow-sm dark:shadow-none">
            <div className="text-xs text-slate-700 dark:text-slate-300">
              Want to see how the policy performs causally after adjusting for these factors?
            </div>
            <Link
              to="/report"
              className="px-4 py-2 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-bold text-xs flex items-center gap-2 transition shadow-sm"
            >
              <span>View Policy Report</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      )}
    </div>
  );
};
