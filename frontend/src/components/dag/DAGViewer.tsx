import React, { useEffect, useState } from 'react';
import { apiClient } from '../../api/client';
import { DAGInfo, VariableRole } from '../../types';
import { Info, GitFork, ArrowRight, ShieldCheck, AlertOctagon } from 'lucide-react';

export const DAGViewer: React.FC = () => {
  const [dag, setDag] = useState<DAGInfo | null>(null);
  const [selectedNode, setSelectedNode] = useState<VariableRole | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const fetchDAG = async () => {
      try {
        const data = await apiClient.getDAG();
        setDag(data);
        if (data.nodes?.length > 0) {
          setSelectedNode(data.nodes[0]);
        }
      } catch (err) {
        console.error("Error loading DAG:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchDAG();
  }, []);

  if (loading || !dag) {
    return (
      <div className="p-8 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800">
        Loading Pearlian Causal Graph...
      </div>
    );
  }

  const getNodeColor = (role: string) => {
    switch (role) {
      case 'treatment':
        return 'bg-blue-50 dark:bg-blue-500/20 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-500/40 hover:border-blue-400';
      case 'outcome':
        return 'bg-rose-50 dark:bg-rose-500/20 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-500/40 hover:border-rose-400';
      case 'confounder':
        return 'bg-amber-50 dark:bg-amber-500/20 text-amber-800 dark:text-amber-300 border-amber-200 dark:border-amber-500/40 hover:border-amber-400';
      case 'mediator':
        return 'bg-indigo-50 dark:bg-indigo-500/20 text-indigo-700 dark:text-indigo-300 border-indigo-200 dark:border-indigo-500/40 hover:border-indigo-400';
      case 'collider':
        return 'bg-purple-50 dark:bg-purple-500/20 text-purple-700 dark:text-purple-300 border-purple-200 dark:border-purple-500/40 hover:border-purple-400';
      case 'effect_modifier':
        return 'bg-emerald-50 dark:bg-emerald-500/20 text-emerald-800 dark:text-emerald-300 border-emerald-200 dark:border-emerald-500/40 hover:border-emerald-400';
      default:
        return 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:border-slate-400';
    }
  };

  return (
    <div className="space-y-6">
      {/* Structural Legend */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <div className="p-3 rounded-lg bg-blue-50/70 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800/40">
          <span className="text-[10px] uppercase font-bold text-blue-600 dark:text-blue-400">Treatment (T)</span>
          <div className="text-xs font-semibold text-blue-900 dark:text-blue-200 mt-0.5">Policy Intervention</div>
        </div>
        <div className="p-3 rounded-lg bg-rose-50/70 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800/40">
          <span className="text-[10px] uppercase font-bold text-rose-600 dark:text-rose-400">Outcome (Y)</span>
          <div className="text-xs font-semibold text-rose-900 dark:text-rose-200 mt-0.5">Flood Damage Index</div>
        </div>
        <div className="p-3 rounded-lg bg-amber-50/70 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800/40">
          <span className="text-[10px] uppercase font-bold text-amber-600 dark:text-amber-400">Confounders (W)</span>
          <div className="text-xs font-semibold text-amber-900 dark:text-amber-200 mt-0.5">Backdoor Adjustment</div>
        </div>
        <div className="p-3 rounded-lg bg-indigo-50/70 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-800/40">
          <span className="text-[10px] uppercase font-bold text-indigo-600 dark:text-indigo-400">Mediators (M)</span>
          <div className="text-xs font-semibold text-indigo-900 dark:text-indigo-200 mt-0.5">Drainage Works</div>
        </div>
        <div className="p-3 rounded-lg bg-purple-50/70 dark:bg-purple-950/40 border border-purple-200 dark:border-purple-800/40">
          <span className="text-[10px] uppercase font-bold text-purple-600 dark:text-purple-400">Colliders (C)</span>
          <div className="text-xs font-semibold text-purple-900 dark:text-purple-200 mt-0.5">Do NOT Condition</div>
        </div>
        <div className="p-3 rounded-lg bg-emerald-50/70 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800/40">
          <span className="text-[10px] uppercase font-bold text-emerald-600 dark:text-emerald-400">Modifiers (X)</span>
          <div className="text-xs font-semibold text-emerald-900 dark:text-emerald-200 mt-0.5">Heterogeneity</div>
        </div>
      </div>

      {/* Main DAG Node Grid & Edge Explorer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Node Roster */}
        <div className="lg:col-span-2 bg-white dark:bg-slate-900/80 rounded-xl p-5 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200 flex items-center gap-2">
              <GitFork className="w-4 h-4 text-sky-500 dark:text-sky-400" />
              <span>Causal Variables ({dag.nodes.length} Nodes)</span>
            </h3>
            <span className="text-xs text-slate-500 dark:text-slate-400 font-mono">Pearl Backdoor Identified</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {dag.nodes.map((node) => (
              <button
                key={node.name}
                onClick={() => setSelectedNode(node)}
                className={`p-3 rounded-lg border text-left transition-all flex flex-col justify-between ${getNodeColor(
                  node.role
                )} ${selectedNode?.name === node.name ? 'ring-2 ring-sky-500 dark:ring-sky-400 scale-[1.01]' : ''}`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-xs">{node.name}</span>
                  <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-white/70 dark:bg-slate-900/60 border border-black/5 dark:border-white/10">
                    {node.role}
                  </span>
                </div>
                <p className="text-[11px] opacity-80 line-clamp-1 mt-1">{node.description}</p>
              </button>
            ))}
          </div>

          {/* Causal Edges Map */}
          <div className="pt-4 border-t border-slate-200 dark:border-slate-800">
            <h4 className="text-xs font-bold text-slate-600 dark:text-slate-300 uppercase tracking-wider mb-2">
              Directed Causal Paths ({dag.edges.length} Edges)
            </h4>
            <div className="flex flex-wrap gap-2">
              {dag.edges.map(([src, dst], idx) => (
                <div
                  key={idx}
                  className="px-2.5 py-1 rounded bg-slate-100 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 text-[11px] text-slate-700 dark:text-slate-300 flex items-center gap-1.5"
                >
                  <span className="font-medium text-slate-900 dark:text-slate-200">{src}</span>
                  <ArrowRight className="w-3 h-3 text-sky-500 dark:text-sky-400" />
                  <span className="font-medium text-slate-900 dark:text-slate-200">{dst}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Node Inspector Drawer */}
        <div className="bg-white dark:bg-slate-900/80 rounded-xl p-5 border border-slate-200 dark:border-slate-800 flex flex-col justify-between space-y-4 shadow-sm">
          <div>
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-3">
              <Info className="w-4 h-4 text-sky-500 dark:text-sky-400" />
              <span>Variable Inspector</span>
            </div>

            {selectedNode ? (
              <div className="space-y-4">
                <div>
                  <div className="text-xs text-slate-500 dark:text-slate-400">Variable Identifier</div>
                  <div className="text-base font-bold text-slate-900 dark:text-slate-100 font-mono mt-0.5">
                    {selectedNode.name}
                  </div>
                </div>

                <div>
                  <div className="text-xs text-slate-500 dark:text-slate-400">Causal Classification</div>
                  <span
                    className={`inline-block mt-1 px-2.5 py-0.5 rounded text-xs font-semibold uppercase border ${getNodeColor(
                      selectedNode.role
                    )}`}
                  >
                    {selectedNode.role}
                  </span>
                </div>

                <div>
                  <div className="text-xs text-slate-500 dark:text-slate-400">Scientific Description</div>
                  <p className="text-xs text-slate-600 dark:text-slate-300 mt-1 leading-relaxed">
                    {selectedNode.description}
                  </p>
                </div>

                {selectedNode.unit && (
                  <div>
                    <div className="text-xs text-slate-500 dark:text-slate-400">Measurement Unit</div>
                    <div className="text-xs text-slate-700 dark:text-slate-200 font-mono mt-0.5">
                      {selectedNode.unit}
                    </div>
                  </div>
                )}

                {selectedNode.role === 'collider' && (
                  <div className="p-3 rounded-lg bg-purple-50 dark:bg-purple-950/40 border border-purple-200 dark:border-purple-800/40 text-purple-800 dark:text-purple-300 text-xs space-y-1">
                    <div className="font-bold flex items-center gap-1.5">
                      <AlertOctagon className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                      <span>Collider Warning</span>
                    </div>
                    <p className="text-[11px] opacity-90">
                      Conditioning on this variable opens a non-causal spurious pathway between treatment and outcome. Excluded from adjustment.
                    </p>
                  </div>
                )}
              </div>
            ) : (
              <div className="text-xs text-slate-500 dark:text-slate-400">Select a variable node to inspect.</div>
            )}
          </div>

          {/* Identification Summary */}
          <div className="p-3.5 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
            <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-600 dark:text-emerald-400">
              <ShieldCheck className="w-4 h-4" />
              <span>Backdoor Identification Validated</span>
            </div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Conditioning on the {dag.adjustment_set.length} identified confounders satisfies Pearl's Backdoor Criterion, unblocking unconfounded causal effect estimation.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
