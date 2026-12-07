import React from 'react';
import { Outlet } from 'react-router-dom';
import { Navbar } from './Navbar';
import { Sidebar } from './Sidebar';
import { useResearch } from '../../context/ResearchContext';
import { AlertTriangle } from 'lucide-react';
import { ErrorBoundary } from '../common/ErrorBoundary';

export const AppLayout: React.FC = () => {
  const { isDemoMode } = useResearch();

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col transition-colors duration-200">
      {/* Prominent Demo Mode Banner */}
      {isDemoMode && (
        <div className="bg-amber-500/15 border-b border-amber-500/30 text-amber-800 dark:text-amber-300 px-4 py-1.5 text-xs font-semibold flex items-center justify-center gap-2 sticky top-0 z-50 backdrop-blur-md">
          <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400 shrink-0 animate-pulse" />
          <span>
            SYNTHETIC DEMONSTRATION MODE – NOT FOR FORMAL RESEARCH CONCLUSIONS. Results generated from structural simulation.
          </span>
        </div>
      )}

      {/* Main Navigation */}
      <Navbar />

      {/* Workspace Body */}
      <div className="flex flex-1">
        <Sidebar />
        <main className="flex-1 bg-slate-50 dark:bg-slate-950 overflow-y-auto p-6 md:p-8 transition-colors duration-200">
          <div className="max-w-7xl mx-auto space-y-6">
            <ErrorBoundary>
              <Outlet />
            </ErrorBoundary>
          </div>
        </main>
      </div>
    </div>
  );
};
