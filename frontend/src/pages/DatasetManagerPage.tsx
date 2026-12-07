import React, { useState } from 'react';
import { useResearch } from '../context/ResearchContext';
import { Database, ExternalLink, ShieldCheck, FileCheck, Layers, AlertTriangle } from 'lucide-react';
import { Link } from 'react-router-dom';

export const DatasetManagerPage: React.FC = () => {
  const { datasets } = useResearch();
  const [selectedDatasetId, setSelectedDatasetId] = useState<number | null>(datasets[0]?.id || 1);

  const selectedDs = datasets.find(d => d.id === selectedDatasetId) || datasets[0];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-black text-slate-900 dark:text-slate-100 tracking-tight">
            Dataset &amp; Provenance Management
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
            Authoritative public records, meteorological portals, and metadata tracking for Maharashtra 36 districts
          </p>
        </div>
        <Link
          to="/data-quality"
          className="px-3.5 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md shadow-sky-600/20"
        >
          <FileCheck className="w-4 h-4" />
          <span>Run Data Quality Audit</span>
        </Link>
      </div>

      {/* Dataset Cards Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 1 Col: Dataset List */}
        <div className="space-y-3">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 font-mono">
            Authoritative Catalogs ({datasets.length})
          </h2>
          <div className="space-y-2">
            {datasets.map((ds) => {
              const isSelected = (selectedDs?.id === ds.id) || (selectedDatasetId === ds.id);
              return (
                <div
                  key={ds.id}
                  onClick={() => setSelectedDatasetId(ds.id)}
                  className={`p-4 rounded-xl border text-left transition-all cursor-pointer space-y-2 shadow-sm ${
                    isSelected
                      ? 'bg-sky-50 dark:bg-sky-950/40 border-sky-400 dark:border-sky-500/60 ring-1 ring-sky-500/30'
                      : 'bg-white dark:bg-slate-900/80 border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/60'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-950 text-sky-700 dark:text-sky-400 border border-slate-200 dark:border-slate-800">
                      {ds.category}
                    </span>
                    {ds.is_synthetic ? (
                      <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-300 border border-amber-200 dark:border-amber-800/60">
                        SYNTHETIC
                      </span>
                    ) : (
                      <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800/60">
                        OFFICIAL
                      </span>
                    )}
                  </div>
                  <h3 className="text-xs font-bold text-slate-900 dark:text-slate-100 leading-snug line-clamp-2">
                    {ds.dataset_name}
                  </h3>
                  <div className="text-[11px] text-slate-500 dark:text-slate-400 flex items-center justify-between pt-1 border-t border-slate-200 dark:border-slate-800/60">
                    <span>{ds.temporal_coverage}</span>
                    <span className="font-mono text-slate-700 dark:text-slate-300">{ds.row_count} rows</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right 2 Cols: Provenance Metadata Inspector */}
        {selectedDs && (
          <div className="lg:col-span-2 bg-white dark:bg-slate-900/80 rounded-2xl p-6 border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm">
            <div className="flex items-start justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold text-sky-600 dark:text-sky-400">{selectedDs.dataset_id}</span>
                  {selectedDs.is_synthetic && (
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/80 border border-amber-200 dark:border-amber-800/60 text-amber-700 dark:text-amber-300">
                      Synthetic Test Demonstration
                    </span>
                  )}
                </div>
                <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">{selectedDs.dataset_name}</h2>
              </div>
              <a
                href={selectedDs.source_url.startsWith('http') ? selectedDs.source_url : '#'}
                target="_blank"
                rel="noreferrer"
                className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-medium border border-slate-300 dark:border-slate-700 flex items-center gap-1.5 transition-colors"
              >
                <span>Official Source</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>

            {/* Provenance Metadata Table */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">Publishing Authority</div>
                <div className="text-xs font-semibold text-slate-900 dark:text-slate-200">{selectedDs.publisher}</div>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">Official Repository / Portal</div>
                <div className="text-xs font-semibold text-slate-900 dark:text-slate-200">{selectedDs.official_source}</div>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">Temporal Span &amp; Granularity</div>
                <div className="text-xs font-semibold text-slate-900 dark:text-slate-200">
                  {selectedDs.temporal_coverage} • {selectedDs.resolution}
                </div>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1">
                <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">Data Licensing</div>
                <div className="text-xs font-semibold text-slate-900 dark:text-slate-200">{selectedDs.license}</div>
              </div>
            </div>

            {/* Description & Scientific Notes */}
            <div className="space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 font-mono">
                Scope &amp; Standardization Notes
              </h3>
              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800">
                {selectedDs.description || "Official panel dataset harmonized across all 36 Maharashtra districts. Standardized against IMD meteorological normals and 2011 Census administrative boundaries."}
              </p>
            </div>

            {/* File Immutability & Audit Details */}
            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
              <div className="flex items-center gap-2 text-slate-800 dark:text-slate-300 font-semibold">
                <ShieldCheck className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                <span>Data Immutability &amp; Traceability Guarantee</span>
              </div>
              <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
                Raw source data is versioned under <code>data/raw/</code> and never overwritten. Processed master panels are compiled deterministically via <code>data/generator.py</code>.
              </p>
              <div className="text-[10px] font-mono text-slate-500 dark:text-slate-400 pt-1">
                Storage Path: <span className="text-slate-700 dark:text-slate-300">{selectedDs.file_path}</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
