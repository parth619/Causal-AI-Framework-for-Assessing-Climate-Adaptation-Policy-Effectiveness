import React from 'react';
import { useResearch } from '../context/ResearchContext';
import { CATEForestPlot } from '../components/charts/CATEForestPlot';
import { Layers, HelpCircle, MapPin, Sparkles, ArrowRight } from 'lucide-react';
import { formatNum, formatCI, getOutcomeUnit } from '../utils/format';
import { Link } from 'react-router-dom';

export const HeterogeneousEffectsPage: React.FC = () => {
  const { activeAnalysis, selectedDistrictId, setSelectedDistrictId } = useResearch();
  const cateObs = activeAnalysis?.heterogeneous_effects || [];

  const selectedDist = cateObs.find(c => c.district_id === selectedDistrictId) || cateObs[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
            Heterogeneous Treatment Effects (CATE) by District
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
            Analyzing spatial and climatic policy effect variations across Maharashtra's 36 districts via Causal Forest
          </p>
        </div>

        <Link
          to="/counterfactual"
          className="px-3.5 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md shadow-sky-600/20"
        >
          <span>Run District Counterfactual</span>
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 2 Cols: Forest Plot */}
        <div className="lg:col-span-2">
          <CATEForestPlot
            observations={cateObs}
            onSelectDistrict={(id) => setSelectedDistrictId(id)}
            selectedDistrictId={selectedDistrictId}
          />
        </div>

        {/* 1 Col: Selected District Profile Drawer */}
        <div className="space-y-4">
          {selectedDist ? (
            <div className="bg-white dark:bg-slate-900/80 rounded-2xl p-6 border border-slate-200 dark:border-slate-800 space-y-5 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <span className="text-[10px] font-mono font-bold uppercase text-sky-600 dark:text-sky-400">
                    {selectedDist.district_id}
                  </span>
                  <h2 className="text-base font-bold text-slate-900 dark:text-slate-100 mt-0.5">
                    {selectedDist.district_name}
                  </h2>
                </div>
                <span
                  className={`text-[10px] px-2 py-0.5 rounded font-semibold uppercase ${
                    selectedDist.treatment_status === 1
                      ? 'bg-sky-50 dark:bg-sky-950 text-sky-700 dark:text-sky-400 border border-sky-200 dark:border-sky-800'
                      : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400'
                  }`}
                >
                  {selectedDist.treatment_status === 1 ? 'Policy Active' : 'Control'}
                </span>
              </div>

              {/* CATE Value */}
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400">Estimated CATE Effect (&tau;(x))</div>
                <div className="text-2xl font-black font-mono text-emerald-600 dark:text-emerald-400">
                  {selectedDist.cate_estimate !== null && selectedDist.cate_estimate !== undefined ? `${selectedDist.cate_estimate > 0 ? '+' : ''}${formatNum(selectedDist.cate_estimate, 2)} ${getOutcomeUnit(activeAnalysis?.outcome_variable)}` : 'N/A'}
                </div>
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">
                  95% CI: {formatCI(selectedDist.ci_lower, selectedDist.ci_upper, 2, false)} {getOutcomeUnit(activeAnalysis?.outcome_variable)}
                </div>
              </div>

              {/* Observed vs Counterfactual Comparison */}
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                  <div className="text-[10px] text-slate-500 dark:text-slate-400">Observed Damage</div>
                  <div className="text-sm font-bold text-slate-900 dark:text-slate-200 font-mono">
                    {formatNum(selectedDist.observed_outcome, 1)}
                  </div>
                </div>
                <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                  <div className="text-[10px] text-slate-500 dark:text-slate-400">Estimated Counterfactual</div>
                  <div className="text-sm font-bold text-sky-600 dark:text-sky-400 font-mono">
                    {formatNum(selectedDist.counterfactual_outcome, 1)}
                  </div>
                </div>
              </div>

              {/* Key Drivers */}
              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 font-mono">
                  Key Contextual Drivers
                </h3>
                <div className="space-y-1.5 text-xs">
                  {Object.entries(selectedDist.key_drivers).map(([k, v]) => (
                    <div key={k} className="flex justify-between py-1 border-b border-slate-100 dark:border-slate-800/60 font-mono">
                      <span className="text-slate-500 dark:text-slate-400">{k}</span>
                      <span className="text-slate-800 dark:text-slate-200">{v}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="p-6 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
              Select a district to view its CATE profile.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
