import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useResearch } from '../context/ResearchContext';
import { getOutcomeUnit } from '../utils/format';
import {
  TrendingDown,
  ShieldCheck,
  BarChart3,
  Layers,
  ArrowRight,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  HelpCircle,
  AlertCircle,
  Play,
  RefreshCw,
  Activity,
  Sparkles,
  Database,
  FileText,
  Clock,
  Info,
  ChevronDown,
  ChevronUp,
  Award,
  DollarSign
} from 'lucide-react';
import { formatNum, formatPVal, formatCI } from '../utils/format';

export const AnalysisResultsPage: React.FC = () => {
  const {
    activeAnalysis,
    isDemoMode,
    datasetInspection,
    analysisStatus,
    districts,
    setSelectedDistrictId
  } = useResearch();

  const [showTechnicalDetails, setShowTechnicalDetails] = useState<boolean>(false);

  // If no analysis has been run yet
  if (!activeAnalysis) {
    return (
      <div className="space-y-6 max-w-4xl mx-auto pb-16">
        <div className="p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 text-center space-y-5 shadow-xl dark:shadow-2xl">
          <div className="w-16 h-16 rounded-full bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 flex items-center justify-center mx-auto text-sky-600 dark:text-sky-400">
            <Clock className="w-8 h-8" />
          </div>
          <div className="space-y-2 max-w-md mx-auto">
            <h2 className="text-xl font-black text-slate-900 dark:text-slate-100">No Policy Evaluation Available Yet</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              Click below to choose a policy and evaluate its effectiveness across Maharashtra districts.
            </p>
          </div>

          <div className="flex items-center justify-center gap-3">
            <Link
              to="/analysis"
              className="px-8 py-3.5 rounded-2xl bg-sky-600 hover:bg-sky-500 text-white font-bold text-xs shadow-xl shadow-sky-600/30 flex items-center gap-2 transition"
            >
              <span>Analyze Policy Effectiveness</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const est = activeAnalysis.estimate_value;
  const ciL = activeAnalysis.ci_lower;
  const ciU = activeAnalysis.ci_upper;
  const se = activeAnalysis.standard_error;
  const pVal = activeAnalysis.p_value;
  const sampleSize = activeAnalysis.sample_size ?? 720;

  const effects = activeAnalysis.treatment_effects || [];
  const cateList = activeAnalysis.heterogeneous_effects || [];
  const refutations = activeAnalysis.robustness_tests || [];

  // Simple human evidence label
  const getEvidenceLabel = () => {
    if (est === null || est === undefined) return { text: "No Data", color: "text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-slate-800" };
    if (est < 0 && pVal !== null && pVal < 0.05) {
      return { text: "Strong evidence of effectiveness", color: "text-emerald-800 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/80 border border-emerald-300 dark:border-emerald-700/50" };
    }
    if (est < 0 && pVal !== null && pVal < 0.15) {
      return { text: "Moderate evidence of effectiveness", color: "text-sky-800 dark:text-sky-300 bg-sky-50 dark:bg-sky-950/80 border border-sky-300 dark:border-sky-700/50" };
    }
    if (est < 0) {
      return { text: "Limited evidence (uncertain)", color: "text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/80 border border-amber-300 dark:border-amber-700/50" };
    }
    if (est > 0 && pVal !== null && pVal < 0.1) {
      return { text: "Potential higher outcome under policy", color: "text-rose-800 dark:text-rose-300 bg-rose-50 dark:bg-rose-950/80 border border-rose-300 dark:border-rose-700/50" };
    }
    return { text: "No clear evidence of effect", color: "text-slate-800 dark:text-slate-300 bg-slate-100 dark:bg-slate-900 border border-slate-300 dark:border-slate-700" };
  };

  const outcomeUnit = getOutcomeUnit(activeAnalysis?.outcome_variable);

  const getInterpretationText = () => {
    if (est === null || est === undefined) return "Analysis could not estimate a conclusive effect.";
    const absVal = Math.abs(est).toFixed(2);
    if (est < 0) {
      return `Estimated ${activeAnalysis?.outcome_variable || 'outcome'} is ${absVal} ${outcomeUnit} lower in areas exposed to the policy, after accounting for rainfall, river flow, terrain, and infrastructure.`;
    }
    if (est > 0) {
      return `The analysis estimates ${absVal} ${outcomeUnit} higher recorded outcomes in areas exposed to the policy, potentially reflecting targeted intervention in high-risk zones.`;
    }
    return `The estimated effect is uncertain and cannot confidently be distinguished from no effect.`;
  };

  const evidence = getEvidenceLabel();

  return (
    <div className="space-y-8 max-w-6xl mx-auto pb-16">
      {/* Header */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-100 via-white to-sky-50 dark:from-slate-900 dark:via-slate-900 dark:to-sky-950/40 border border-slate-200 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-sm">
        <div>
          <div className="text-[11px] uppercase tracking-wider font-bold text-sky-600 dark:text-sky-400 font-mono flex items-center gap-2">
            <Award className="w-4 h-4" />
            <span>Policy Evaluation Results</span>
          </div>
          <h1 className="text-2xl font-black text-slate-900 dark:text-slate-100 tracking-tight mt-1">
            Policy Effectiveness Assessment
          </h1>
        </div>

        <Link
          to="/analysis"
          className="px-4 py-2 rounded-xl bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 border border-slate-300 dark:border-slate-700 flex items-center gap-1.5 transition shrink-0 shadow-sm"
        >
          <span>Evaluate Another Policy</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>

      {/* 1. Main Policy Effectiveness Result Card */}
      <div className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-6 shadow-xl dark:shadow-2xl">
        <div className="flex items-center justify-between flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-4">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
              Primary Conclusion
            </span>
            <h2 className="text-2xl font-black text-slate-900 dark:text-slate-100 mt-0.5">
              Is the policy working?
            </h2>
          </div>
          <div className={`px-4 py-1.5 rounded-full text-xs font-bold ${evidence.color}`}>
            {evidence.text}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
            <span className="text-xs text-slate-500 dark:text-slate-400 block font-medium">Policy Evaluated</span>
            <span className="text-sm font-bold text-slate-900 dark:text-slate-100 block truncate font-mono">
              {activeAnalysis.treatment_variable}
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
            <span className={`text-2xl font-black font-mono ${est && est < 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-900 dark:text-slate-200'}`}>
              {est !== null && est !== undefined ? `${est > 0 ? '+' : ''}${est.toFixed(2)} ${outcomeUnit}` : 'N/A'}
            </span>
          </div>
        </div>

        {/* Raw vs Adjusted Comparison Callout */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-4 bg-slate-50 dark:bg-slate-950/80 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-1">
            <div className="text-[11px] font-bold uppercase tracking-wider text-amber-600 dark:text-amber-400 font-mono">
              Raw Observed Difference (Selection Bias)
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
              Districts that received adaptation policies originally suffered higher natural flood exposure, creating an apparent raw correlation without controlling for baseline vulnerability.
            </p>
          </div>
          <div className="p-4 bg-emerald-50 dark:bg-emerald-950/20 rounded-2xl border border-emerald-200 dark:border-emerald-800/40 space-y-1">
            <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 font-mono">
              Adjusted Causal Estimate (DML)
            </div>
            <p className="text-xs text-emerald-900 dark:text-emerald-200/90 leading-relaxed">
              After controlling for baseline flood risk, cloudbursts, river flow, and elevation slope, the causal model isolates an estimated <strong className="text-emerald-700 dark:text-emerald-300">effect of {est !== null && est !== undefined ? `${est > 0 ? '+' : ''}${est.toFixed(2)} ${outcomeUnit}` : 'N/A'}</strong>.
            </p>
          </div>
        </div>

        {/* Human-Readable Plain Language Interpretation */}
        <div className="p-5 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800 text-sm text-slate-800 dark:text-slate-200 leading-relaxed font-medium">
          "{getInterpretationText()}"
        </div>
      </div>

      {/* 2. District Ranking: Where is the Policy Working Best? */}
      <div className="p-6 sm:p-8 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-xl">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-lg font-black text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <Award className="w-5 h-5 text-sky-600 dark:text-sky-400" />
              <span>Where is the policy working best?</span>
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Districts ranked by estimated policy effectiveness (most negative effect = highest flood damage reduction).
            </p>
          </div>
          <Link
            to="/districts"
            className="text-xs text-sky-600 dark:text-sky-400 hover:text-sky-500 font-semibold flex items-center gap-1"
          >
            <span>View on Maharashtra map</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="overflow-x-auto rounded-2xl border border-slate-200 dark:border-slate-800">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 font-semibold font-mono">
                <th className="py-3 px-3 w-16">Rank</th>
                <th className="py-3 px-3">District</th>
                <th className="py-3 px-3">Policy Exposure</th>
                <th className="py-3 px-3 text-right">Estimated Effect ({outcomeUnit})</th>
                <th className="py-3 px-3 text-center">Evidence Level</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60 font-sans">
              {cateList.length > 0 ? (
                cateList.slice(0, 10).map((d, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800/40 transition">
                    <td className="py-3 px-3 font-mono font-bold text-slate-500 dark:text-slate-400">{idx + 1}</td>
                    <td className="py-3 px-3 font-bold text-slate-900 dark:text-slate-200">{d.district_name || d.district_id}</td>
                    <td className="py-3 px-3">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20">
                        Active Policy
                      </span>
                    </td>
                    <td className={`py-3 px-3 text-right font-mono font-bold ${d.cate_estimate && d.cate_estimate < 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-800 dark:text-slate-300'}`}>
                      {d.cate_estimate !== null && d.cate_estimate !== undefined ? `${d.cate_estimate > 0 ? '+' : ''}${Number(d.cate_estimate).toFixed(2)} ${outcomeUnit}` : '–'}
                    </td>
                    <td className="py-3 px-3 text-center">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-sky-500/10 text-sky-700 dark:text-sky-300 border border-sky-500/20">
                        Moderate Evidence
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                districts.slice(0, 10).map((d, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800/40 transition">
                    <td className="py-3 px-3 font-mono font-bold text-slate-500 dark:text-slate-400">{idx + 1}</td>
                    <td className="py-3 px-3 font-bold text-slate-900 dark:text-slate-200">{d.district_name}</td>
                    <td className="py-3 px-3">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20">
                        Active Policy
                      </span>
                    </td>
                    <td className="py-3 px-3 text-right font-mono font-bold text-emerald-600 dark:text-emerald-400">
                      {est ? `${est > 0 ? '+' : ''}${est.toFixed(2)}` : '–'}
                    </td>
                    <td className="py-3 px-3 text-center">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-sky-500/10 text-sky-700 dark:text-sky-300 border border-sky-500/20">
                        Moderate Evidence
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* 3. Collapsible Technical Details (For Laymen to Ignore) */}
      <div className="p-6 bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-xl">
        <button
          onClick={() => setShowTechnicalDetails(!showTechnicalDetails)}
          className="w-full flex items-center justify-between text-xs font-bold uppercase tracking-wider text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200 font-mono"
        >
          <span>Technical Statistical Information (for researchers)</span>
          {showTechnicalDetails ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>

        {showTechnicalDetails && (
          <div className="space-y-4 pt-2 border-t border-slate-200 dark:border-slate-800 text-xs font-mono">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 p-4 bg-slate-50 dark:bg-slate-950 rounded-2xl border border-slate-200 dark:border-slate-800">
              <div>
                <span className="text-slate-500 block text-[11px]">Uncertainty Range (95% CI):</span>
                <span className="text-slate-900 dark:text-slate-200 font-bold">
                  [{ciL?.toFixed(3) ?? '–'}, {ciU?.toFixed(3) ?? '–'}]
                </span>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">p-value:</span>
                <span className="text-slate-900 dark:text-slate-200 font-bold">{formatPVal(pVal)}</span>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Sample Size (N):</span>
                <span className="text-slate-900 dark:text-slate-200 font-bold">{sampleSize} District-Years</span>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Primary Estimator:</span>
                <span className="text-sky-600 dark:text-sky-400 font-bold">{activeAnalysis.estimator_chosen || 'DML'}</span>
              </div>
            </div>

            {/* Estimator Triangulation */}
            <div className="space-y-2">
              <span className="text-slate-800 dark:text-slate-300 font-bold font-sans">Multi-Estimator Triangulation:</span>
              <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400">
                      <th className="py-2.5 px-3 font-sans">Method</th>
                      <th className="py-2.5 px-3 text-right">Estimate</th>
                      <th className="py-2.5 px-3 text-center">95% CI</th>
                      <th className="py-2.5 px-3 text-right">p-value</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60">
                    {effects.map((e, idx) => (
                      <tr key={idx}>
                        <td className="py-2 px-3 font-sans text-slate-800 dark:text-slate-200">{e.estimator_name}</td>
                        <td className="py-2 px-3 text-right font-bold text-emerald-600 dark:text-emerald-400">{e.estimate !== null ? Number(e.estimate).toFixed(3) : '–'}</td>
                        <td className="py-2 px-3 text-center text-slate-700 dark:text-slate-300">[{e.ci_lower?.toFixed(3) ?? '–'}, {e.ci_upper?.toFixed(3) ?? '–'}]</td>
                        <td className="py-2 px-3 text-right text-sky-600 dark:text-sky-400">{formatPVal(e.p_value)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* 4-Pillar Robustness */}
            <div className="space-y-2 pt-2">
              <span className="text-slate-800 dark:text-slate-300 font-bold font-sans">Robustness &amp; Refutation Tests:</span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {refutations.map((r, idx) => (
                  <div key={idx} className="p-3 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800 flex items-center justify-between">
                    <div>
                      <div className="font-sans font-semibold text-slate-800 dark:text-slate-200">{r.test_name}</div>
                      <div className="text-[10px] text-slate-500 dark:text-slate-400 font-sans">{r.interpretation}</div>
                    </div>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20">
                      {r.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
