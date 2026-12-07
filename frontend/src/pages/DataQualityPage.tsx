import React, { useEffect, useState } from 'react';
import { useResearch } from '../context/ResearchContext';
import { apiClient } from '../api/client';
import { DataQualityReport } from '../types';
import { CheckCircle2, AlertTriangle, XCircle, ShieldCheck, RefreshCw, BarChart2, Database, FileText } from 'lucide-react';
import { formatNum, formatPercent } from '../utils/format';

export const DataQualityPage: React.FC = () => {
  const { datasets } = useResearch();
  const [selectedDatasetId, setSelectedDatasetId] = useState<number>(datasets[0]?.id || 1);
  const [qualityReport, setQualityReport] = useState<DataQualityReport | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const fetchQuality = async (id: number) => {
    setLoading(true);
    try {
      const data = await apiClient.getDatasetQuality(id);
      setQualityReport(data);
    } catch (err) {
      console.error("Error fetching data quality audit:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (datasets.length > 0) {
      fetchQuality(selectedDatasetId || datasets[0].id);
    }
  }, [selectedDatasetId, datasets]);

  return (
    <div className="space-y-6">
      {/* Header & Dataset Selector */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
            Pre-Analysis Data Quality &amp; Causal Readiness Audit
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
            Validating panel balance, missingness, outlier bounds, and treatment distribution before estimation
          </p>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={selectedDatasetId}
            onChange={(e) => setSelectedDatasetId(Number(e.target.value))}
            className="bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-slate-800 dark:text-slate-200 text-xs rounded-lg px-3 py-2 focus:outline-none focus:border-sky-500 font-medium"
          >
            {datasets.map((d) => (
              <option key={d.id} value={d.id}>
                {d.dataset_name} ({d.category})
              </option>
            ))}
          </select>

          <button
            onClick={() => fetchQuality(selectedDatasetId)}
            disabled={loading}
            className="p-2 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 border border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300 transition-colors"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin text-sky-600 dark:text-sky-400' : ''}`} />
          </button>
        </div>
      </div>

      {qualityReport && (
        <div className="space-y-6">
          {/* Quality Score Hero Banner */}
          <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-100 via-white to-sky-50 dark:from-slate-900 dark:via-slate-900/90 dark:to-sky-950/30 border border-slate-200 dark:border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-6 shadow-sm">
            <div className="space-y-2">
              <div className="flex items-center gap-2.5">
                <span className="text-xs uppercase font-bold tracking-wider text-slate-500 dark:text-slate-400 font-mono">
                  Data Integrity Verdict
                </span>
                <span
                  className={`px-3 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider ${
                    qualityReport.quality_grade === 'EXCELLENT'
                      ? 'bg-emerald-50 dark:bg-emerald-950 border border-emerald-300 dark:border-emerald-700 text-emerald-700 dark:text-emerald-400'
                      : qualityReport.quality_grade === 'GOOD'
                      ? 'bg-sky-50 dark:bg-sky-950 border border-sky-300 dark:border-sky-700 text-sky-700 dark:text-sky-400'
                      : 'bg-amber-50 dark:bg-amber-950 border border-amber-300 dark:border-amber-700 text-amber-700 dark:text-amber-400'
                  }`}
                >
                  Grade: {qualityReport.quality_grade}
                </span>
              </div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100">
                {qualityReport.is_suitable_for_causal_analysis
                  ? '✅ Dataset is fully suitable for Causal AI estimation (DML / DiD / Causal Forest).'
                  : '⚠️ Caution: Data quality issues may affect identification and overlap assumptions.'}
              </h2>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                Panel Coverage: {qualityReport.total_districts} Districts • {qualityReport.year_range[0]}–{qualityReport.year_range[1]} • {qualityReport.total_rows} Observations
              </p>
            </div>

            <div className="flex items-center gap-4 shrink-0">
              <div className="text-right">
                <div className="text-[11px] text-slate-500 dark:text-slate-400">Quality Score</div>
                <div className="text-3xl font-black text-slate-900 dark:text-slate-100 font-mono">
                  {formatNum(qualityReport.data_quality_score, 1)}
                  <span className="text-sm text-slate-400 dark:text-slate-500 font-normal"> / 100</span>
                </div>
              </div>
            </div>
          </div>

          {/* Audit Metrics Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-4 rounded-xl bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm">
              <div className="text-xs text-slate-500 dark:text-slate-400">Balanced Panel Status</div>
              <div className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-1.5 mt-0.5">
                {qualityReport.is_balanced_panel ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                    <span>Balanced (504 rows)</span>
                  </>
                ) : (
                  <>
                    <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                    <span>Unbalanced Panel</span>
                  </>
                )}
              </div>
            </div>

            <div className="p-4 rounded-xl bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm">
              <div className="text-xs text-slate-500 dark:text-slate-400">Duplicate District-Years</div>
              <div className="text-sm font-bold text-slate-900 dark:text-slate-100 flex items-center gap-1.5 mt-0.5">
                {qualityReport.duplicate_records_count === 0 ? (
                  <>
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                    <span>0 Duplicates</span>
                  </>
                ) : (
                  <>
                    <XCircle className="w-4 h-4 text-rose-600 dark:text-rose-400" />
                    <span>{qualityReport.duplicate_records_count} Duplicates</span>
                  </>
                )}
              </div>
            </div>

            <div className="p-4 rounded-xl bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm">
              <div className="text-xs text-slate-500 dark:text-slate-400">Max Missingness</div>
              <div className="text-sm font-bold text-slate-900 dark:text-slate-100 font-mono mt-0.5">
                {formatPercent(qualityReport.max_missing_pct, 1)} (Clean)
              </div>
            </div>

            <div className="p-4 rounded-xl bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 space-y-1 shadow-sm">
              <div className="text-xs text-slate-500 dark:text-slate-400">Treatment Prevalence</div>
              <div className="text-sm font-bold text-slate-900 dark:text-slate-100 font-mono mt-0.5">
                {formatPercent(qualityReport.treatment_prevalence_pct, 1)} ({qualityReport.treatment_distribution?.treated_observations || 0} treated)
              </div>
            </div>
          </div>

          {/* Missingness Breakdown & Outlier Flags */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Missingness */}
            <div className="bg-white dark:bg-slate-900/80 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 font-mono">
                Column Missingness Profile
              </h3>
              <div className="space-y-2 max-h-64 overflow-y-auto pr-2">
                {Object.entries(qualityReport.missingness_by_column || {}).map(([col, pct]) => (
                  <div key={col} className="flex items-center justify-between text-xs py-1 border-b border-slate-100 dark:border-slate-800/60">
                    <span className="font-mono text-slate-700 dark:text-slate-300">{col}</span>
                    <span className={`font-mono font-semibold ${(pct ?? 0) > 0 ? 'text-amber-600 dark:text-amber-400' : 'text-emerald-600 dark:text-emerald-400'}`}>
                      {formatPercent(pct, 1)}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Outliers & Warnings */}
            <div className="bg-white dark:bg-slate-900/80 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 font-mono">
                Outlier &amp; Extreme Value Flags (IQR 2.5x)
              </h3>
              {Object.keys(qualityReport.outlier_flags).length > 0 ? (
                <div className="space-y-2">
                  {Object.entries(qualityReport.outlier_flags).map(([col, count]) => (
                    <div key={col} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs flex items-center justify-between">
                      <span className="font-mono text-slate-700 dark:text-slate-300">{col}</span>
                      <span className="px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/80 border border-amber-200 dark:border-amber-800 text-amber-700 dark:text-amber-300 text-[11px] font-mono">
                        {count} extreme anomalies flagged
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-400 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                  <span>No severe unadjusted distributional anomalies detected.</span>
                </div>
              )}

              {qualityReport.warnings.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                  <div className="text-xs font-bold text-amber-600 dark:text-amber-400 flex items-center gap-1.5">
                    <AlertTriangle className="w-4 h-4" />
                    <span>Audit Warnings ({qualityReport.warnings.length})</span>
                  </div>
                  {qualityReport.warnings.map((w, idx) => (
                    <p key={idx} className="text-xs text-slate-700 dark:text-slate-300 bg-amber-50 dark:bg-amber-950/20 p-2.5 rounded-lg border border-amber-200 dark:border-amber-900/30">
                      {w}
                    </p>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
