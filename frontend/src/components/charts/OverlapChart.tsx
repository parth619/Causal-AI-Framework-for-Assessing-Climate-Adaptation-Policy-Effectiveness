import React from 'react';
import { OverlapDiagnostics } from '../../types';
import { ShieldCheck, CheckCircle2, AlertTriangle, XCircle } from 'lucide-react';
import { formatNum, formatCI } from '../../utils/format';

interface OverlapChartProps {
  diagnostics?: OverlapDiagnostics;
}

export const OverlapChart: React.FC<OverlapChartProps> = ({ diagnostics }) => {
  if (!diagnostics) {
    return (
      <div className="p-6 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800">
        Overlap diagnostics not available.
      </div>
    );
  }

  const {
    common_support_min,
    common_support_max,
    treated_count,
    control_count,
    max_smd_before,
    max_smd_after,
    balance_status,
    warning_message,
    propensity_histogram,
  } = diagnostics;

  const getStatusBadge = () => {
    switch (balance_status) {
      case 'EXCELLENT':
        return (
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950/60 border border-emerald-300 dark:border-emerald-700/60 text-emerald-800 dark:text-emerald-400 text-xs font-semibold">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Excellent Positivity & Balance</span>
          </span>
        );
      case 'ACCEPTABLE':
        return (
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-sky-100 dark:bg-sky-950/60 border border-sky-300 dark:border-sky-700/60 text-sky-800 dark:text-sky-400 text-xs font-semibold">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Acceptable Overlap</span>
          </span>
        );
      case 'POOR':
        return (
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-100 dark:bg-amber-950/60 border border-amber-300 dark:border-amber-700/60 text-amber-800 dark:text-amber-400 text-xs font-semibold">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Poor Balance / High SMD</span>
          </span>
        );
      default:
        return (
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-rose-100 dark:bg-rose-950/60 border border-rose-300 dark:border-rose-700/60 text-rose-800 dark:text-rose-400 text-xs font-semibold">
            <XCircle className="w-3.5 h-3.5" />
            <span>Positivity Violation</span>
          </span>
        );
    }
  };

  return (
    <div className="bg-white dark:bg-slate-900/80 rounded-xl p-5 border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm dark:shadow-none transition-colors duration-200">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-200">
            Propensity Score Overlap & Positivity Diagnostics
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Evaluates Rosenbaum & Rubin common support: 0 &lt; P(T=1|X) &lt; 1
          </p>
        </div>
        <div>{getStatusBadge()}</div>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="p-3.5 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
          <div className="text-[11px] text-slate-500 dark:text-slate-400">Common Support Window</div>
          <div className="text-sm font-bold text-slate-900 dark:text-slate-200 font-mono mt-0.5">
            {formatCI(common_support_min, common_support_max, 2, false)}
          </div>
        </div>
        <div className="p-3.5 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
          <div className="text-[11px] text-slate-500 dark:text-slate-400">Sample Units</div>
          <div className="text-sm font-bold text-slate-900 dark:text-slate-200 mt-0.5">
            <span className="text-sky-600 dark:text-sky-400">{treated_count ?? 0} Treated</span> /{' '}
            <span className="text-slate-500 dark:text-slate-400">{control_count ?? 0} Control</span>
          </div>
        </div>
        <div className="p-3.5 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
          <div className="text-[11px] text-slate-500 dark:text-slate-400">Max SMD (Raw)</div>
          <div className={`text-sm font-bold font-mono mt-0.5 ${(max_smd_before ?? 0) > 0.25 ? 'text-amber-600 dark:text-amber-400' : 'text-slate-900 dark:text-slate-200'}`}>
            {formatNum(max_smd_before, 3)}
          </div>
        </div>
        <div className="p-3.5 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
          <div className="text-[11px] text-slate-500 dark:text-slate-400">Max SMD (Post-IPW)</div>
          <div className="text-sm font-bold text-emerald-600 dark:text-emerald-400 font-mono mt-0.5">
            {formatNum(max_smd_after, 3)}
          </div>
        </div>
      </div>

      {/* Visual Density Representation */}
      {propensity_histogram && (
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
            <span>Propensity Distribution P(T=1 | X)</span>
            <div className="flex items-center gap-4">
              <span className="flex items-center gap-1.5 text-sky-600 dark:text-sky-400 font-medium">
                <span className="w-2.5 h-2.5 rounded bg-sky-500"></span> Treated
              </span>
              <span className="flex items-center gap-1.5 text-slate-600 dark:text-slate-400 font-medium">
                <span className="w-2.5 h-2.5 rounded bg-slate-400 dark:bg-slate-600"></span> Control
              </span>
            </div>
          </div>

          <div className="h-28 flex items-end gap-1 bg-slate-100 dark:bg-slate-950 p-2 rounded-lg border border-slate-200 dark:border-slate-800">
            {propensity_histogram.treated_density.map((tDens, idx) => {
              const cDens = propensity_histogram.control_density[idx] || 0;
              const maxVal = Math.max(...propensity_histogram.treated_density, ...propensity_histogram.control_density, 1);
              const tHeight = Math.min(100, Math.max(4, (tDens / maxVal) * 100));
              const cHeight = Math.min(100, Math.max(4, (cDens / maxVal) * 100));

              return (
                <div key={idx} className="flex-1 flex flex-col justify-end gap-0.5 h-full group relative">
                  <div
                    style={{ height: `${tHeight}%` }}
                    className="w-full bg-sky-500/80 rounded-t-sm group-hover:bg-sky-400 transition-colors"
                  ></div>
                  <div
                    style={{ height: `${cHeight}%` }}
                    className="w-full bg-slate-400/80 dark:bg-slate-600/80 rounded-t-sm group-hover:bg-slate-500 transition-colors"
                  ></div>
                </div>
              );
            })}
          </div>
          <div className="flex justify-between text-[10px] text-slate-500 dark:text-slate-400 font-mono">
            <span>0.0 (Unlikely Treated)</span>
            <span>0.5</span>
            <span>1.0 (Highly Likely Treated)</span>
          </div>
        </div>
      )}

      {warning_message && (
        <div className="p-3 rounded-lg bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800/40 text-amber-800 dark:text-amber-300 text-xs flex items-start gap-2">
          <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
          <span>{warning_message}</span>
        </div>
      )}
    </div>
  );
};
