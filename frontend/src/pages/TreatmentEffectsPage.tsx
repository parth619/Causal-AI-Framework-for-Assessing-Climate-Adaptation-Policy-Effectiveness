import React from 'react';
import { useResearch } from '../context/ResearchContext';
import { BarChart3, ArrowRight, BookOpen } from 'lucide-react';
import { Link } from 'react-router-dom';
import { formatNum, formatPVal, formatCI } from '../utils/format';

export const TreatmentEffectsPage: React.FC = () => {
  const { activeAnalysis } = useResearch();
  const effects = activeAnalysis?.treatment_effects || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <BarChart3 className="w-7 h-7 text-sky-600 dark:text-sky-400" />
            <span>Average Treatment Effects (ATE) Comparison</span>
          </h1>
          <p className="text-slate-600 dark:text-slate-400 text-sm mt-1">
            Triangulated estimates across 6 distinct causal identification strategies.
          </p>
        </div>
        <Link
          to="/heterogeneity"
          className="px-4 py-2 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 border border-slate-200 dark:border-slate-700 transition shadow-sm"
        >
          <span>District Heterogeneity (CATE)</span>
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="text-slate-600 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800 pb-3 font-semibold">
                <th className="pb-3">Estimator Name</th>
                <th className="pb-3">Estimate</th>
                <th className="pb-3">Std Error</th>
                <th className="pb-3">95% CI</th>
                <th className="pb-3">p-value</th>
                <th className="pb-3">Sample N</th>
                <th className="pb-3">Key Theoretical Assumption</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60 font-mono">
              {effects.map((eff) => (
                <tr key={eff.estimator_name} className="hover:bg-slate-50 dark:hover:bg-slate-800/30 transition-colors">
                  <td className="py-3 font-bold text-slate-900 dark:text-slate-200">{eff.estimator_name}</td>
                  <td className="py-3 font-bold text-sky-600 dark:text-sky-400">{formatNum(eff.estimate, 3)}</td>
                  <td className="py-3 text-slate-700 dark:text-slate-300">{formatNum(eff.standard_error, 3)}</td>
                  <td className="py-3 text-slate-700 dark:text-slate-300">
                    {formatCI(eff.ci_lower, eff.ci_upper, 2, false)}
                  </td>
                  <td className="py-3">
                    <span
                      className={`px-1.5 py-0.5 rounded text-[10px] ${
                        (eff.p_value ?? 1) < 0.05
                          ? 'bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-800/50'
                          : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400'
                      }`}
                    >
                      {formatPVal(eff.p_value)}
                    </span>
                  </td>
                  <td className="py-3 text-slate-500 dark:text-slate-400">{eff.sample_size}</td>
                  <td className="py-3 font-sans text-slate-600 dark:text-slate-300 text-[11px] max-w-xs truncate">
                    {eff.summary_text || 'Conditional independence and common support.'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Methodological Guidance Note */}
      <div className="p-4 rounded-xl bg-white dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-400 space-y-1.5 shadow-sm">
        <div className="flex items-center gap-1.5 font-bold text-slate-800 dark:text-slate-200">
          <BookOpen className="w-4 h-4 text-sky-600 dark:text-sky-400" />
          <span>Why No Single Estimator "Proves" Causality</span>
        </div>
        <p className="leading-relaxed">
          Each algorithm makes different identification trade-offs. While <strong>Double Machine Learning</strong> protects against regularizer plug-in bias via Neyman orthogonality, <strong>Difference-in-Differences</strong> relies on parallel time trajectories, and <strong>IPW</strong> requires strict common support. Concordance across methods provides confidence that findings are not model artifacts.
        </p>
      </div>
    </div>
  );
};
