import React, { useState, useEffect, useMemo } from 'react';
import { apiClient } from '../api/client';
import { Policy } from '../types';
import {
  Search, ShieldCheck, Calendar, IndianRupee, MapPin, Building2,
  ExternalLink, CheckCircle2, AlertTriangle, Clock, Layers, X, FileText
} from 'lucide-react';

const STATUS_BADGE: Record<string, string> = {
  Completed: 'bg-emerald-100 text-emerald-800 border-emerald-300 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-700',
  Implemented: 'bg-teal-100 text-teal-800 border-teal-300 dark:bg-teal-950/60 dark:text-teal-300 dark:border-teal-700',
  Approved: 'bg-sky-100 text-sky-800 border-sky-300 dark:bg-sky-950/60 dark:text-sky-300 dark:border-sky-700',
  Announced: 'bg-amber-100 text-amber-800 border-amber-300 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-700',
  Proposed: 'bg-slate-100 text-slate-700 border-slate-300 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700',
  Discontinued: 'bg-rose-100 text-rose-800 border-rose-300 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-700',
  'Unknown / Unverified': 'bg-slate-100 text-slate-600 border-slate-300 dark:bg-slate-800 dark:text-slate-400 dark:border-slate-700',
};

export const PolicyManagerPage: React.FC = () => {
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [tab, setTab] = useState<'registry' | 'timeline'>('registry');
  const [searchQ, setSearchQ] = useState<string>('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [verificationFilter, setVerificationFilter] = useState<string>('');
  const [selectedPolicy, setSelectedPolicy] = useState<Policy | null>(null);
  const [readiness, setReadiness] = useState<any | null>(null);

  useEffect(() => {
    setLoading(true);
    apiClient.getPolicies({
      q: searchQ || undefined,
      status: statusFilter || undefined,
      verification_status: verificationFilter || undefined,
    })
      .then((data) => setPolicies(data || []))
      .catch((err) => console.error('Failed to load policies:', err))
      .finally(() => setLoading(false));
  }, [searchQ, statusFilter, verificationFilter]);

  useEffect(() => {
    if (!selectedPolicy) {
      setReadiness(null);
      return;
    }
    apiClient.getPolicyCausalReadiness(selectedPolicy.id)
      .then((r) => setReadiness(r))
      .catch(() => setReadiness(null));
  }, [selectedPolicy]);

  const timelineGroups = useMemo(() => {
    const groups: Record<string, Policy[]> = {
      Announced: [],
      Approved: [],
      Implemented: [],
      Completed: [],
    };
    policies.forEach((p) => {
      if (groups[p.lifecycle_status]) {
        groups[p.lifecycle_status].push(p);
      }
    });
    return groups;
  }, [policies]);

  return (
    <div className="space-y-6 transition-colors duration-200">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
            Maharashtra Climate Adaptation Policy Registry
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Verified lifecycle tracking, budget separation, district exposure, and causal treatment readiness
          </p>
        </div>
        <div className="flex items-center bg-white dark:bg-slate-900 p-1 rounded-xl border border-slate-200 dark:border-slate-800 text-xs">
          <button
            onClick={() => setTab('registry')}
            className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${tab === 'registry' ? 'bg-emerald-700 text-white' : 'text-slate-600 dark:text-slate-400'}`}
          >
            Registry ({policies.length})
          </button>
          <button
            onClick={() => setTab('timeline')}
            className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${tab === 'timeline' ? 'bg-emerald-700 text-white' : 'text-slate-600 dark:text-slate-400'}`}
          >
            Lifecycle Timeline
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-white dark:bg-slate-900/80 p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={searchQ}
            onChange={(e) => setSearchQ(e.target.value)}
            placeholder="Search policy name, code, department..."
            className="w-full pl-9 pr-3 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100"
        >
          <option value="">All Lifecycle Statuses</option>
          <option value="Announced">Announced</option>
          <option value="Approved">Approved</option>
          <option value="Implemented">Implemented</option>
          <option value="Completed">Completed</option>
          <option value="Discontinued">Discontinued</option>
          <option value="Unknown / Unverified">Unknown / Unverified</option>
        </select>
        <select
          value={verificationFilter}
          onChange={(e) => setVerificationFilter(e.target.value)}
          className="px-3 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100"
        >
          <option value="">All Verification Levels</option>
          <option value="Verified">Verified</option>
          <option value="Partially Verified">Partially Verified</option>
          <option value="Unverified">Unverified</option>
        </select>
      </div>

      {/* Main Content */}
      {loading ? (
        <div className="p-8 text-center text-xs text-slate-500">Loading verified policy registry...</div>
      ) : tab === 'registry' ? (
        <div className="bg-white dark:bg-slate-900/80 rounded-2xl border border-slate-200 dark:border-slate-800 overflow-x-auto shadow-sm">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-slate-950 text-slate-500 dark:text-slate-400 uppercase font-mono text-[10px] border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="px-4 py-3">Policy</th>
                <th className="px-4 py-3">Department / Agency</th>
                <th className="px-4 py-3">Lifecycle</th>
                <th className="px-4 py-3">Start / Impl.</th>
                <th className="px-4 py-3">Approved Budget</th>
                <th className="px-4 py-3">Verification</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {policies.map((pol) => (
                <tr
                  key={pol.id}
                  onClick={() => setSelectedPolicy(pol)}
                  className="hover:bg-slate-50 dark:hover:bg-slate-800/40 cursor-pointer transition-colors"
                >
                  <td className="px-4 py-3">
                    <div className="font-bold text-slate-900 dark:text-slate-100">{pol.policy_name}</div>
                    <div className="text-[10px] font-mono text-slate-500">{pol.policy_code || `POL-${pol.id}`} • {pol.intervention_type || pol.policy_type}</div>
                  </td>
                  <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{pol.government_department || pol.lead_agency}</td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${STATUS_BADGE[pol.lifecycle_status] || STATUS_BADGE['Unknown / Unverified']}`}>
                      {pol.lifecycle_status}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-mono text-slate-700 dark:text-slate-300">
                    {pol.start_year} {pol.implementation_date ? `(Impl: ${pol.implementation_date})` : '(Impl: Unconfirmed)'}
                  </td>
                  <td className="px-4 py-3 font-mono font-semibold text-slate-800 dark:text-slate-200">
                    {pol.approved_budget_crore != null ? `${pol.approved_budget_crore.toLocaleString()} units` : 'Not reported'}
                  </td>
                  <td className="px-4 py-3">
                    <span className={`text-[11px] font-semibold ${pol.verification_status === 'Verified' ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-400'}`}>
                      {pol.verification_status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {Object.entries(timelineGroups).map(([stage, items]) => (
            <div key={stage} className="bg-white dark:bg-slate-900/80 rounded-2xl p-4 border border-slate-200 dark:border-slate-800 space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-2">
                <span className="text-xs font-bold text-slate-900 dark:text-slate-100">{stage}</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">{items.length}</span>
              </div>
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {items.map((p) => (
                  <div
                    key={p.id}
                    onClick={() => setSelectedPolicy(p)}
                    className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 cursor-pointer hover:border-emerald-500/50 text-xs space-y-1"
                  >
                    <div className="font-semibold text-slate-800 dark:text-slate-200 line-clamp-2">{p.policy_name}</div>
                    <div className="text-[10px] font-mono text-slate-500">{p.policy_code} • {p.start_year}</div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Detail Modal / Panel */}
      {selectedPolicy && (
        <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl max-w-2xl w-full max-h-[85vh] overflow-y-auto border border-slate-200 dark:border-slate-800 p-6 space-y-5 shadow-xl">
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="text-[11px] font-mono text-emerald-700 dark:text-emerald-400 font-bold">
                  {selectedPolicy.policy_code || `POL-${selectedPolicy.id}`} • {selectedPolicy.lifecycle_status}
                </div>
                <h2 className="text-lg font-black text-slate-900 dark:text-slate-100 mt-1">{selectedPolicy.policy_name}</h2>
              </div>
              <button onClick={() => setSelectedPolicy(null)} className="p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
                <X className="w-4 h-4" />
              </button>
            </div>

            <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">{selectedPolicy.objectives || selectedPolicy.description}</p>

            {/* Budgets */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <div className="text-[10px] text-slate-500">Approved Budget</div>
                <div className="font-mono font-bold mt-0.5">{selectedPolicy.approved_budget_crore != null ? `${selectedPolicy.approved_budget_crore} units` : 'N/A'}</div>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <div className="text-[10px] text-slate-500">Allocated</div>
                <div className="font-mono font-bold mt-0.5">{selectedPolicy.allocated_budget_crore != null ? `${selectedPolicy.allocated_budget_crore} units` : 'Not reported'}</div>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <div className="text-[10px] text-slate-500">Released</div>
                <div className="font-mono font-bold mt-0.5">{selectedPolicy.released_funds_crore != null ? `${selectedPolicy.released_funds_crore} units` : 'Not reported'}</div>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <div className="text-[10px] text-slate-500">Actual Expenditure</div>
                <div className="font-mono font-bold mt-0.5">{selectedPolicy.actual_expenditure_crore != null ? `${selectedPolicy.actual_expenditure_crore} units` : 'Not reported'}</div>
              </div>
            </div>

            {/* District Coverage */}
            <div className="space-y-2">
              <div className="text-xs font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
                <MapPin className="w-3.5 h-3.5 text-teal-600" />
                <span>Verified District &amp; Geographic Coverage</span>
              </div>
              <div className="text-[11px] text-slate-600 dark:text-slate-400">{selectedPolicy.geographic_coverage}</div>
              <div className="flex flex-wrap gap-1.5">
                {(selectedPolicy.district_coverage || []).map((d) => (
                  <span key={d} className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 border border-teal-200 dark:border-teal-800 text-[11px]">
                    {d}
                  </span>
                ))}
              </div>
            </div>

            {/* Causal Treatment Readiness */}
            {readiness && (
              <div className={`p-3.5 rounded-xl border text-xs space-y-1 ${readiness.causal_treatment_ready ? 'bg-emerald-50 border-emerald-200 text-emerald-900 dark:bg-emerald-950/40 dark:border-emerald-800 dark:text-emerald-200' : 'bg-amber-50 border-amber-200 text-amber-900 dark:bg-amber-950/40 dark:border-amber-800 dark:text-amber-200'}`}>
                <div className="font-bold">Causal Treatment Status: {readiness.status}</div>
                {readiness.reasons?.length > 0 && (
                  <ul className="list-disc list-inside text-[11px]">
                    {readiness.reasons.map((r: string, i: number) => <li key={i}>{r}</li>)}
                  </ul>
                )}
              </div>
            )}

            {/* Evidence & Provenance */}
            <div className="text-[11px] text-slate-500 dark:text-slate-400 border-t border-slate-200 dark:border-slate-800 pt-3 space-y-1">
              <div><strong>Provenance:</strong> {selectedPolicy.data_provenance || 'Policy Inventory'} ({selectedPolicy.evidence_category})</div>
              {selectedPolicy.research_notes && <div><strong>Notes:</strong> {selectedPolicy.research_notes}</div>}
              {selectedPolicy.source_url && (
                <a href={selectedPolicy.source_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-sky-600 hover:underline">
                  <span>Official Source</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
