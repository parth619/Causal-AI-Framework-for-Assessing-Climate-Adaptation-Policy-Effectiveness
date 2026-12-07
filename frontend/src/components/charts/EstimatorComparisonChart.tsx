import React from 'react';
import { TreatmentEffect } from '../../types';
import { formatNum, formatPVal, formatCI } from '../../utils/format';

interface EstimatorComparisonChartProps {
  effects: TreatmentEffect[];
}

export const EstimatorComparisonChart: React.FC<EstimatorComparisonChartProps> = ({ effects }) => {
  if (!effects || effects.length === 0) {
    return (
      <div className="p-6 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800">
        No estimator comparison records available.
      </div>
    );
  }

  // Calculate global min/max for scale
  const allLowers = effects.map(e => e.ci_lower);
  const allUppers = effects.map(e => e.ci_upper);
  const minVal = Math.min(...allLowers, -30);
  const maxVal = Math.max(...allUppers, 10);
  const range = maxVal - minVal;

  const getPositionPct = (val: number) => {
    return Math.max(0, Math.min(100, ((val - minVal) / range) * 100));
  };

  const zeroPosPct = getPositionPct(0);

  return (
    <div className="bg-white dark:bg-slate-900/80 rounded-xl p-5 border border-slate-200 dark:border-slate-800 space-y-5 shadow-sm dark:shadow-none transition-colors duration-200">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-200">
            Multi-Estimator Causal Triangulation
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Compares baseline econometric and machine learning causal estimates with 95% CIs
          </p>
        </div>
        <span className="text-xs font-mono text-slate-500 dark:text-slate-400">Outcome: Flood Damage</span>
      </div>

      <div className="space-y-4 pt-2">
        {effects.map((eff) => {
          const leftPct = getPositionPct(eff.ci_lower);
          const rightPct = getPositionPct(eff.ci_upper);
          const ptPct = getPositionPct(eff.estimate);
          const widthPct = Math.max(1.5, rightPct - leftPct);

          const isFavorable = eff.estimate < 0 && eff.ci_upper < 0;

          return (
            <div key={eff.estimator_name} className="space-y-1.5 group">
              <div className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-slate-800 dark:text-slate-200 font-mono">{eff.estimator_name}</span>
                  <span className="text-[10px] text-slate-500 dark:text-slate-400">N={eff.sample_size}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs font-mono font-semibold text-slate-900 dark:text-slate-100">
                    {(eff.estimate ?? 0) > 0 ? '+' : ''}
                    {formatNum(eff.estimate, 3)}
                  </span>
                  <span className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">
                    {formatCI(eff.ci_lower, eff.ci_upper, 2, false)}
                  </span>
                  <span
                    className={`text-[10px] font-mono px-1.5 py-0.5 rounded font-semibold ${
                      (eff.p_value ?? 1) < 0.05
                        ? 'bg-emerald-100 text-emerald-800 border border-emerald-300 dark:bg-emerald-950/80 dark:text-emerald-400 dark:border-emerald-800/40'
                        : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400'
                    }`}
                  >
                    {formatPVal(eff.p_value)}
                  </span>
                </div>
              </div>

              {/* CI Line Bar */}
              <div className="h-6 w-full bg-slate-100 dark:bg-slate-950 rounded-lg relative overflow-hidden border border-slate-200 dark:border-slate-800 flex items-center">
                {/* Zero Reference Line (Null effect) */}
                <div
                  style={{ left: `${zeroPosPct}%` }}
                  className="absolute top-0 bottom-0 w-[1.5px] bg-rose-500/70 z-10"
                  title="Null Effect (0)"
                ></div>

                {/* Confidence Interval Segment */}
                <div
                  style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                  className={`absolute h-2 rounded-full transition-all ${
                    isFavorable
                      ? 'bg-sky-500/80 group-hover:bg-sky-400'
                      : 'bg-slate-400/80 group-hover:bg-slate-500 dark:bg-slate-600/70 dark:group-hover:bg-slate-500'
                  }`}
                ></div>

                {/* Point Estimate Marker */}
                <div
                  style={{ left: `calc(${ptPct}% - 5px)` }}
                  className={`absolute w-2.5 h-2.5 rounded-full border-2 border-white dark:border-slate-950 z-20 ${
                    isFavorable ? 'bg-sky-600 dark:bg-white shadow-md shadow-sky-500' : 'bg-slate-600 dark:bg-slate-300'
                  }`}
                ></div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Axis Reference */}
      <div className="flex justify-between text-[10px] text-slate-500 dark:text-slate-400 font-mono pt-2 border-t border-slate-200 dark:border-slate-800">
        <span>{formatNum(minVal, 0)} (Strong Damage Reduction)</span>
        <span className="text-rose-600 dark:text-rose-400 font-semibold">0.0 (Null Baseline)</span>
        <span>+{formatNum(maxVal, 0)} (Damage Increase)</span>
      </div>
    </div>
  );
};
