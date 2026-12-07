import React, { useEffect, useState } from 'react';
import { useResearch } from '../context/ResearchContext';
import { apiClient } from '../api/client';
import { Settings, ShieldCheck, Database, Server, RefreshCw, CheckCircle2 } from 'lucide-react';

export const SettingsPage: React.FC = () => {
  const { isDemoMode, setDemoMode } = useResearch();
  const [healthStatus, setHealthStatus] = useState<any>(null);
  const [loadingHealth, setLoadingHealth] = useState(false);

  const checkHealth = async () => {
    setLoadingHealth(true);
    try {
      const data = await apiClient.getHealth();
      setHealthStatus(data);
    } catch (err) {
      setHealthStatus({ status: 'offline', error: 'Cannot connect to backend API.' });
    } finally {
      setLoadingHealth(false);
    }
  };

  useEffect(() => {
    checkHealth();
  }, []);

  return (
    <div className="space-y-6 max-w-4xl transition-colors duration-200">
      <div>
        <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
          System &amp; Research Configuration
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
          Configure reproducibility seeds, cross-fitting settings, and execution environment
        </p>
      </div>

      <div className="bg-white dark:bg-slate-900/80 rounded-2xl p-6 sm:p-8 border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm dark:shadow-none">
        {/* Research Mode */}
        <div className="space-y-3">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-slate-300 font-mono">
            Research &amp; Dataset Mode
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div
              onClick={() => setDemoMode(false)}
              className={`p-4 rounded-xl border transition-all cursor-pointer space-y-1.5 ${
                !isDemoMode
                  ? 'bg-sky-50 dark:bg-sky-950/60 border-sky-400 dark:border-sky-500/60 ring-1 ring-sky-500/30'
                  : 'bg-slate-50 dark:bg-slate-950 border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800/40'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs text-slate-900 dark:text-slate-100">Authoritative Real Data Mode</span>
                {!isDemoMode && <CheckCircle2 className="w-4 h-4 text-sky-600 dark:text-sky-400" />}
              </div>
              <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
                Uses official IMD precipitation, SDMA damage metrics, and DES socioeconomic panels.
              </p>
            </div>

            <div
              onClick={() => setDemoMode(true)}
              className={`p-4 rounded-xl border transition-all cursor-pointer space-y-1.5 ${
                isDemoMode
                  ? 'bg-amber-50 dark:bg-amber-950/60 border-amber-400 dark:border-amber-500/60 ring-1 ring-amber-500/30'
                  : 'bg-slate-50 dark:bg-slate-950 border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800/40'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-xs text-slate-900 dark:text-slate-100">Synthetic Demo Mode</span>
                {isDemoMode && <CheckCircle2 className="w-4 h-4 text-amber-600 dark:text-amber-400" />}
              </div>
              <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
                Uses clearly labeled synthetic data with known ATE = -18.5 for system verification and unit testing.
              </p>
            </div>
          </div>
        </div>

        {/* Reproducibility Parameters */}
        <div className="space-y-3 pt-4 border-t border-slate-100 dark:border-slate-800">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-slate-300 font-mono">
            Reproducibility &amp; Cross-Fitting Defaults
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-500 dark:text-slate-400">Random Seed</span>
              <div className="font-mono font-bold text-slate-800 dark:text-slate-200">42 (Fixed Deterministic)</div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-500 dark:text-slate-400">Cross-Fitting Folds</span>
              <div className="font-mono font-bold text-slate-800 dark:text-slate-200">5-Fold Disjoint Splits</div>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-500 dark:text-slate-400">Significance Level ($\alpha$)</span>
              <div className="font-mono font-bold text-slate-800 dark:text-slate-200">0.05 (95% CI)</div>
            </div>
          </div>
        </div>

        {/* Backend Health Check */}
        <div className="space-y-3 pt-4 border-t border-slate-100 dark:border-slate-800">
          <div className="flex items-center justify-between">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-slate-300 font-mono flex items-center gap-2">
              <Server className="w-4 h-4 text-sky-600 dark:text-sky-400" />
              <span>Backend API Status</span>
            </h2>
            <button
              onClick={checkHealth}
              disabled={loadingHealth}
              className="text-xs text-sky-600 dark:text-sky-400 hover:text-sky-500 font-medium flex items-center gap-1"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loadingHealth ? 'animate-spin' : ''}`} />
              <span>Ping Health</span>
            </button>
          </div>

          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 font-mono text-xs text-slate-700 dark:text-slate-300 space-y-1">
            <div>Status: <span className="text-emerald-600 dark:text-emerald-400 font-bold">{healthStatus?.status || 'Online'}</span></div>
            <div>Jurisdiction: <span className="text-slate-800 dark:text-slate-200">{healthStatus?.jurisdiction || 'Maharashtra, India (36 Districts)'}</span></div>
            <div>Version: <span className="text-slate-800 dark:text-slate-200">{healthStatus?.version || '1.0.0'}</span></div>
            <div>SDG Alignment: <span className="text-emerald-700 dark:text-emerald-300">{healthStatus?.sdg || 'SDG 13.1 Climate Action'}</span></div>
          </div>
        </div>
      </div>
    </div>
  );
};
