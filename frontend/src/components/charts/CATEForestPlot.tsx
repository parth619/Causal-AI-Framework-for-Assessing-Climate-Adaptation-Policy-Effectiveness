import React from 'react';
import { CATEObservation } from '../../types';
import { formatNum, formatCI, getOutcomeUnit } from '../../utils/format';
import { useResearch } from '../../context/ResearchContext';

interface CATEForestPlotProps {
  observations: CATEObservation[];
  onSelectDistrict?: (districtId: string) => void;
  selectedDistrictId?: string;
}

export const CATEForestPlot: React.FC<CATEForestPlotProps> = ({
  observations,
  onSelectDistrict,
  selectedDistrictId,
}) => {
  const { activeAnalysis } = useResearch();
  const unit = getOutcomeUnit(activeAnalysis?.outcome_variable);
  if (!observations || observations.length === 0) {
    return (
      <div className="p-6 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800">
        No CATE heterogeneity records available.
      </div>
    );
  }

  const allLowers = observations.map(o => o.ci_lower);
  const allUppers = observations.map(o => o.ci_upper);
  const minVal = Math.min(...allLowers, -35);
  const maxVal = Math.max(...allUppers, 10);
  const range = maxVal - minVal;

  const getPositionPct = (val: number) => {
    return Math.max(0, Math.min(100, ((val - minVal) / range) * 100));
  };

  const zeroPosPct = getPositionPct(0);

  return (
    <div className="bg-white dark:bg-slate-900/80 rounded-xl p-5 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm dark:shadow-none transition-colors duration-200">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-200">
            District-Level CATE Heterogeneity (Causal Forest)
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Conditional Average Treatment Effect $\tau(x)$ per district with 95% confidence intervals
          </p>
        </div>
        <span className="text-xs font-mono text-slate-500 dark:text-slate-400">{observations.length} Districts</span>
      </div>

      <div className="space-y-2 max-h-[500px] overflow-y-auto pr-2">
        {observations.map((obs) => {
          const leftPct = getPositionPct(obs.ci_lower);
          const rightPct = getPositionPct(obs.ci_upper);
          const ptPct = getPositionPct(obs.cate_estimate);
          const widthPct = Math.max(1.5, rightPct - leftPct);
          const isSelected = obs.district_id === selectedDistrictId;

          return (
            <div
              key={obs.district_id}
              onClick={() => onSelectDistrict && onSelectDistrict(obs.district_id)}
              className={`p-2 rounded-lg border transition-all cursor-pointer ${
                isSelected
                  ? 'bg-sky-50 dark:bg-sky-950/40 border-sky-400 dark:border-sky-500/50 ring-1 ring-sky-400 dark:ring-sky-500/30'
                  : 'bg-slate-50 dark:bg-slate-950/60 border-slate-200 dark:border-slate-800/80 hover:bg-slate-100 dark:hover:bg-slate-800/60'
              }`}
            >
              <div className="flex items-center justify-between text-xs mb-1.5">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-slate-800 dark:text-slate-200">{obs.district_name}</span>
                  <span className="text-[10px] font-mono text-slate-500 dark:text-slate-400">({obs.district_id})</span>
                  <span
                    className={`text-[9px] px-1.5 py-0.5 rounded font-semibold uppercase ${
                      obs.treatment_status === 1
                        ? 'bg-sky-100 text-sky-800 dark:bg-sky-900/60 dark:text-sky-300'
                        : 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-400'
                    }`}
                  >
                    {obs.treatment_status === 1 ? 'Treated' : 'Control'}
                  </span>
                </div>
                <div className="flex items-center gap-2 font-mono text-xs">
                  <span className="font-semibold text-slate-900 dark:text-slate-100">
                    {obs.cate_estimate !== null && obs.cate_estimate !== undefined ? `${obs.cate_estimate > 0 ? '+' : ''}${formatNum(obs.cate_estimate, 2)} ${unit}` : 'N/A'}
                  </span>
                  <span className="text-[10px] text-slate-500 dark:text-slate-400">
                    {formatCI(obs.ci_lower, obs.ci_upper, 1, false)}
                  </span>
                </div>
              </div>

              {/* CI Forest Bar */}
              <div className="h-4 w-full bg-slate-200 dark:bg-slate-900 rounded relative overflow-hidden border border-slate-200 dark:border-slate-800/80 flex items-center">
                {/* Zero Reference Line */}
                <div
                  style={{ left: `${zeroPosPct}%` }}
                  className="absolute top-0 bottom-0 w-[1px] bg-rose-500/70 z-10"
                ></div>

                {/* CI Segment */}
                <div
                  style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                  className={`absolute h-1.5 rounded-full ${
                    (obs.cate_estimate ?? 0) < 0 ? 'bg-teal-500/80' : 'bg-rose-500/80'
                  }`}
                ></div>

                {/* Point Estimate */}
                <div
                  style={{ left: `calc(${ptPct}% - 4px)` }}
                  className="absolute w-2 h-2 rounded-full bg-slate-900 dark:bg-white border border-white dark:border-slate-950 z-20 shadow-sm"
                ></div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Axis Reference */}
      <div className="flex justify-between text-[10px] text-slate-500 dark:text-slate-400 font-mono pt-2 border-t border-slate-200 dark:border-slate-800">
        <span>{formatNum(minVal, 0)} (Strongest Flood Mitigation)</span>
        <span className="text-rose-600 dark:text-rose-400 font-semibold">0.0 (Null)</span>
        <span>+{formatNum(maxVal, 0)} (Weak / Uncertain)</span>
      </div>
    </div>
  );
};
