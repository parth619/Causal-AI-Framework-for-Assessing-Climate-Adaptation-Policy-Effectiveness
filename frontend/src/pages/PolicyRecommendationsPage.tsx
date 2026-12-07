import React from 'react';
import { useResearch } from '../context/ResearchContext';
import { Lightbulb, ShieldCheck, AlertCircle, CheckCircle2, AlertTriangle, Layers, BookOpen } from 'lucide-react';

export const PolicyRecommendationsPage: React.FC = () => {
  const { activeAnalysis } = useResearch();
  const recs = activeAnalysis?.recommendations || [];

  return (
    <div className="space-y-6 transition-colors duration-200">
      <div>
        <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          Evidence-Based Policy Recommendations
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
          Rule-based, transparent decision guidance directly linked to causal estimates, overlap health, and refutation tests
        </p>
      </div>

      <div className="space-y-6">
        {recs.map((rec) => (
          <div
            key={rec.recommendation_id}
            className="bg-white dark:bg-slate-900/80 rounded-2xl p-6 sm:p-8 border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm dark:shadow-none"
          >
            {/* Header Badge */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold font-mono uppercase tracking-wider ${
                    rec.action_type === 'SUPPORT'
                      ? 'bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-400 border border-emerald-300 dark:border-emerald-700'
                      : rec.action_type === 'TARGETED_MODIFICATION'
                      ? 'bg-rose-100 dark:bg-rose-950 text-rose-800 dark:text-rose-400 border border-rose-300 dark:border-rose-700'
                      : 'bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-400 border border-amber-300 dark:border-amber-700'
                  }`}
                >
                  Action: {rec.action_type}
                </span>
                <span className="text-xs text-slate-500 dark:text-slate-400 font-mono">
                  Priority: <strong className="text-slate-800 dark:text-slate-200">{rec.priority_level}</strong>
                </span>
              </div>

              <span className="text-xs text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4" />
                <span>{rec.sdg_alignment}</span>
              </span>
            </div>

            {/* Headline */}
            <div className="space-y-2">
              <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100">{rec.headline}</h2>
              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800">
                {rec.evidence_summary}
              </p>
            </div>

            {/* Metrics Breakdown */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">Estimated Causal Magnitude</div>
                <div className="text-sm font-bold text-sky-600 dark:text-sky-400 font-mono">{rec.causal_effect_magnitude}</div>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">Robustness &amp; Refutation Status</div>
                <div className="text-sm font-bold text-emerald-600 dark:text-emerald-400 font-mono">{rec.statistical_robustness}</div>
              </div>
            </div>

            {/* Targeted Districts */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 pt-2">
              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400 font-mono flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Top Priority Beneficiary Districts</span>
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {rec.top_beneficiary_districts.map((d) => (
                    <span
                      key={d}
                      className="px-2.5 py-1 rounded-md bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800/60 text-emerald-700 dark:text-emerald-300 text-xs font-medium"
                    >
                      {d}
                    </span>
                  ))}
                </div>
              </div>

              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-amber-600 dark:text-amber-400 font-mono flex items-center gap-1.5">
                  <AlertTriangle className="w-4 h-4" />
                  <span>Districts with Uncertain / Null Effects</span>
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {rec.districts_with_uncertain_effects.length > 0 ? (
                    rec.districts_with_uncertain_effects.map((d) => (
                      <span
                        key={d}
                        className="px-2.5 py-1 rounded-md bg-amber-50 dark:bg-amber-950/60 border border-amber-200 dark:border-amber-800/60 text-amber-700 dark:text-amber-300 text-xs font-medium"
                      >
                        {d}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500 dark:text-slate-400">None flagged</span>
                  )}
                </div>
              </div>
            </div>

            {/* Caveats */}
            {rec.policy_caveats.length > 0 && (
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
                <div className="font-bold text-slate-800 dark:text-slate-300 flex items-center gap-1.5">
                  <AlertCircle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                  <span>Policy &amp; Empirical Caveats</span>
                </div>
                <ul className="list-disc list-inside space-y-1 text-slate-600 dark:text-slate-400 text-[11px]">
                  {rec.policy_caveats.map((c, idx) => (
                    <li key={idx}>{c}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
