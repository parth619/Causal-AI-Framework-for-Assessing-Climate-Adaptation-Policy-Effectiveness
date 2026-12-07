import React from 'react';
import { DAGViewer } from '../components/dag/DAGViewer';
import { GitFork, BookOpen, ShieldAlert, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';

export const DAGBuilderPage: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
            Directed Acyclic Graph (DAG) &amp; Causal Identification
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
            Grounded structural causal model defining hydrological confounders, mediators, colliders, and adjustment sets
          </p>
        </div>

        <Link
          to="/analysis-config"
          className="px-3.5 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md shadow-sky-600/20"
        >
          <span>Configure Causal Estimation</span>
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      {/* DAG Interactive Viewer Component */}
      <DAGViewer />

      {/* Theoretical Grounding & Structural Notes */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 space-y-3 shadow-sm">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-sky-600 dark:text-sky-400 font-mono">
            <BookOpen className="w-4 h-4" />
            <span>Pearlian Backdoor Criterion</span>
          </div>
          <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
            A set of variables <span className="font-mono text-amber-700 dark:text-amber-300">Z</span> satisfies the Backdoor Criterion relative to an ordered pair of variables <span className="font-mono text-blue-700 dark:text-blue-300">(T, Y)</span> in a DAG if:
          </p>
          <ul className="text-xs text-slate-700 dark:text-slate-300 space-y-2 list-disc list-inside">
            <li>No node in <span className="font-mono text-amber-700 dark:text-amber-300">Z</span> is a causal descendant of <span className="font-mono text-blue-700 dark:text-blue-300">T</span>.</li>
            <li><span className="font-mono text-amber-700 dark:text-amber-300">Z</span> blocks every path between <span className="font-mono text-blue-700 dark:text-blue-300">T</span> and <span className="font-mono text-rose-700 dark:text-rose-300">Y</span> that contains an arrow into <span className="font-mono text-blue-700 dark:text-blue-300">T</span> (backdoor paths).</li>
          </ul>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 space-y-3 shadow-sm">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-purple-600 dark:text-purple-400 font-mono">
            <ShieldAlert className="w-4 h-4" />
            <span>Collider Stratification Bias Prevention</span>
          </div>
          <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
            Variables such as <span className="font-mono text-purple-700 dark:text-purple-300">disaster_relief_allocation</span> are common effects (colliders) influenced by both policy intervention and damage severity. Conditioning on colliders would induce artificial selection bias and corrupt the true causal effect estimate.
          </p>
        </div>
      </div>
    </div>
  );
};
