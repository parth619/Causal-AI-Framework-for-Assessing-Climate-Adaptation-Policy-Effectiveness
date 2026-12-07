import React from 'react';
import { useResearch } from '../context/ResearchContext';
import { ShieldCheck, CheckCircle2, AlertTriangle, XCircle, Info, BookOpen } from 'lucide-react';
import { formatNum } from '../utils/format';

export const RobustnessRefutationPage: React.FC = () => {
  const { activeAnalysis } = useResearch();
  const refutations = activeAnalysis?.robustness_tests || [];

  const getBadge = (status: string, passed: boolean) => {
    if (status === 'PASS' || passed) {
      return (
        <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/80 border border-emerald-300 dark:border-emerald-700/60 text-emerald-700 dark:text-emerald-400 text-xs font-bold font-mono">
          <CheckCircle2 className="w-3.5 h-3.5" />
          <span>PASS</span>
        </span>
      );
    } else if (status === 'WARNING') {
      return (
        <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 dark:bg-amber-950/80 border border-amber-300 dark:border-amber-700/60 text-amber-700 dark:text-amber-400 text-xs font-bold font-mono">
          <AlertTriangle className="w-3.5 h-3.5" />
          <span>WARNING</span>
        </span>
      );
    } else {
      return (
        <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-rose-50 dark:bg-rose-950/80 border border-rose-300 dark:border-rose-700/60 text-rose-700 dark:text-rose-400 text-xs font-bold font-mono">
          <XCircle className="w-3.5 h-3.5" />
          <span>FAIL</span>
        </span>
      );
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          Causal Robustness &amp; Refutation Test Battery
        </h1>
        <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
          Stress-testing causal identification through DoWhy-inspired refutations and VanderWeele E-Value sensitivity
        </p>
      </div>

      {/* Refutation Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {refutations.map((ref) => (
          <div
            key={ref.test_name}
            className="bg-white dark:bg-slate-900/80 rounded-2xl p-6 border border-slate-200 dark:border-slate-800 space-y-4 flex flex-col justify-between shadow-sm"
          >
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono font-bold uppercase text-slate-500 dark:text-slate-400">
                  {ref.test_type}
                </span>
                {getBadge(ref.status, ref.passed)}
              </div>

              <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100">{ref.test_name}</h2>

              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800">
                {ref.interpretation}
              </p>
            </div>

            {/* Numerical Diagnostics */}
            <div className="pt-3 border-t border-slate-200 dark:border-slate-800/80 grid grid-cols-2 gap-3 text-xs font-mono">
              <div className="space-y-0.5">
                <div className="text-[10px] text-slate-500 dark:text-slate-400">Original Estimate</div>
                <div className="font-bold text-slate-900 dark:text-slate-200">{formatNum(ref.original_effect, 3)}</div>
              </div>

              {ref.refuted_effect !== undefined && ref.refuted_effect !== null ? (
                <div className="space-y-0.5">
                  <div className="text-[10px] text-slate-500 dark:text-slate-400">Refuted Estimate</div>
                  <div className="font-bold text-sky-600 dark:text-sky-400">{formatNum(ref.refuted_effect, 3)}</div>
                </div>
              ) : ref.e_value ? (
                <div className="space-y-0.5">
                  <div className="text-[10px] text-slate-500 dark:text-slate-400">VanderWeele E-Value</div>
                  <div className="font-bold text-emerald-600 dark:text-emerald-400">{formatNum(ref.e_value, 2)}</div>
                </div>
              ) : null}
            </div>
          </div>
        ))}
      </div>

      {/* Scientific Explanation Box */}
      <div className="p-5 rounded-2xl bg-white dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-3 shadow-sm">
        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
          <BookOpen className="w-4 h-4" />
          <span>Understanding the 4-Pillar Robustness Criteria</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs text-slate-700 dark:text-slate-300">
          <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800/80 space-y-1">
            <div className="font-semibold text-slate-900 dark:text-slate-200">1. Placebo Treatment Refutation</div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Randomly permutes policy assignments. Under a valid causal model, the estimated treatment effect on outcome must drop to zero.
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800/80 space-y-1">
            <div className="font-semibold text-slate-900 dark:text-slate-200">2. Random Common Cause Addition</div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Injects synthetic independent white-noise confounders. The estimated effect should remain stable within 20% relative tolerance.
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800/80 space-y-1">
            <div className="font-semibold text-slate-900 dark:text-slate-200">3. Data Subset Sensitivity</div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Evaluates stability across 80% bootstrap subsets, verifying that results are not driven by single influential district outliers.
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800/80 space-y-1">
            <div className="font-semibold text-slate-900 dark:text-slate-200">4. VanderWeele E-Value Analysis</div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Quantifies minimum association strength an unmeasured confounder must have with both treatment and outcome to explain away the observed effect.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
