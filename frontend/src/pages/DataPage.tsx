import React, { useState, useEffect } from 'react';
import { Database, ShieldCheck, FileSpreadsheet, CheckCircle2, AlertTriangle, ExternalLink, Search, RefreshCw, Layers, Upload, Play, Check } from 'lucide-react';
import { apiClient } from '../api/client';
import { useResearch } from '../context/ResearchContext';
import { Dataset, DataQualityReport } from '../types';

export const DataPage: React.FC = () => {
  const { isDemoMode, setDemoMode, datasets, refreshContextData } = useResearch();
  const [activeTab, setActiveTab] = useState<'inventory' | 'mapping' | 'quality' | 'preview' | 'upload'>('inventory');
  
  const [realInventory, setRealInventory] = useState<any[]>([]);
  const [districtMapping, setDistrictMapping] = useState<any[]>([]);
  const [qualityReport, setQualityReport] = useState<DataQualityReport | null>(null);
  const [previewData, setPreviewData] = useState<{ columns: string[]; data: any[]; total_rows: number } | null>(null);
  const [selectedDatasetId, setSelectedDatasetId] = useState<number | null>(null);
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploadStatus, setUploadStatus] = useState<string | null>(null);
  const [processingPipeline, setProcessingPipeline] = useState<boolean>(false);
  const [pipelineMessage, setPipelineMessage] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, [isDemoMode]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [inv, mapping, dsets] = await Promise.all([
        apiClient.getRealDataInventory().catch(() => []),
        apiClient.getDistrictMapping().catch(() => []),
        apiClient.getDatasets().catch(() => [])
      ]);
      setRealInventory(inv);
      setDistrictMapping(mapping);
      
      if (dsets && dsets.length > 0) {
        const defaultDs = dsets.find((d: Dataset) => d.is_synthetic === isDemoMode) || dsets[0];
        setSelectedDatasetId(defaultDs.id);
        
        const [q, prev] = await Promise.all([
          apiClient.getDatasetQuality(defaultDs.id).catch(() => null),
          apiClient.getDatasetPreview(defaultDs.id, 15).catch(() => null)
        ]);
        setQualityReport(q);
        setPreviewData(prev);
      }
    } catch (err) {
      console.error("Error loading data tab:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDatasetChange = async (id: number) => {
    setSelectedDatasetId(id);
    try {
      const [q, prev] = await Promise.all([
        apiClient.getDatasetQuality(id).catch(() => null),
        apiClient.getDatasetPreview(id, 15).catch(() => null)
      ]);
      setQualityReport(q);
      setPreviewData(prev);
    } catch (e) {
      console.error(e);
    }
  };

  const handleFileUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;
    setUploadStatus("Uploading dataset and executing pipeline...");
    try {
      const formData = new FormData();
      formData.append('file', uploadFile);
      const res = await apiClient.uploadDataset(formData);
      setUploadStatus(`Success: ${res.message}`);
      setUploadFile(null);
      await loadData();
      await refreshContextData();
    } catch (err: any) {
      setUploadStatus(`Error: ${err.response?.data?.detail || err.message || "Upload failed"}`);
    }
  };

  const handleTriggerPipeline = async () => {
    setProcessingPipeline(true);
    setPipelineMessage("Running data pipeline on real observations (rainfall, rivers, DES DSA, policies)...");
    try {
      const res = await apiClient.processDataPipeline();
      setPipelineMessage(`Pipeline Completed: Master panel updated with ${res.master_panel_rows} district-year rows across 36 districts.`);
      await loadData();
      await refreshContextData();
    } catch (err: any) {
      setPipelineMessage(`Pipeline error: ${err.message || "Pipeline run failed"}`);
    } finally {
      setProcessingPipeline(false);
    }
  };

  const filteredInventory = realInventory.filter(item => 
    (item.dataset_name?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
    (item.filename?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
    (item.source?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
    (item.description?.toLowerCase() || '').includes(searchTerm.toLowerCase())
  );

  const filteredMapping = districtMapping.filter(item => 
    (item.source_name?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
    (item.canonical_district_name?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
    (item.district_id?.toLowerCase() || '').includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-bold text-slate-900 dark:text-slate-100">1. Data Catalog, Provenance & Ingestion Pipeline</h1>
            <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${!isDemoMode ? 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30' : 'bg-amber-500/10 text-amber-700 dark:text-amber-300 border border-amber-500/30'}`}>
              {!isDemoMode ? '🟢 Research Mode (Real Verified Government Data)' : '🟡 Demo Mode (Synthetic Validation Data)'}
            </span>
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
            Standardized 36-district × 20-year (2006–2025) panel constructed from 17 datasets: India-WRIS telemetry/manual rainfall, CWC river discharge, DES Maharashtra statistical tables, and flood adaptation policy inventory.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleTriggerPipeline}
            disabled={processingPipeline}
            className="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-xs font-bold text-white transition flex items-center gap-1.5 shrink-0 disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${processingPipeline ? 'animate-spin' : ''}`} />
            <span>{processingPipeline ? 'Processing Pipeline...' : 'Run / Rebuild Pipeline'}</span>
          </button>
          <button
            onClick={() => setDemoMode(!isDemoMode)}
            className="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 transition shrink-0"
          >
            Switch to {isDemoMode ? 'Research Mode' : 'Demo Mode'}
          </button>
        </div>
      </div>

      {pipelineMessage && (
        <div className="p-3 bg-sky-50 dark:bg-sky-950/40 border border-sky-200 dark:border-sky-800/60 rounded-xl text-xs text-sky-800 dark:text-sky-300 flex items-center gap-2 font-mono">
          <Check className="w-4 h-4 text-sky-600 dark:text-sky-400 shrink-0" />
          <span>{pipelineMessage}</span>
        </div>
      )}

      {/* Tabs */}
      <div className="flex border-b border-slate-200 dark:border-slate-800 space-x-2 overflow-x-auto">
        <button
          onClick={() => setActiveTab('inventory')}
          className={`pb-3 px-4 text-xs font-semibold transition border-b-2 flex items-center gap-2 whitespace-nowrap ${
            activeTab === 'inventory'
              ? 'border-sky-500 text-sky-600 dark:text-sky-400'
              : 'border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          <Database className="w-4 h-4" />
          <span>Real Data Inventory ({realInventory.length})</span>
        </button>
        <button
          onClick={() => setActiveTab('mapping')}
          className={`pb-3 px-4 text-xs font-semibold transition border-b-2 flex items-center gap-2 whitespace-nowrap ${
            activeTab === 'mapping'
              ? 'border-sky-500 text-sky-600 dark:text-sky-400'
              : 'border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          <FileSpreadsheet className="w-4 h-4" />
          <span>District Standardization ({districtMapping.length})</span>
        </button>
        <button
          onClick={() => setActiveTab('quality')}
          className={`pb-3 px-4 text-xs font-semibold transition border-b-2 flex items-center gap-2 whitespace-nowrap ${
            activeTab === 'quality'
              ? 'border-sky-500 text-sky-600 dark:text-sky-400'
              : 'border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          <CheckCircle2 className="w-4 h-4" />
          <span>Data Quality & Missingness</span>
        </button>
        <button
          onClick={() => setActiveTab('preview')}
          className={`pb-3 px-4 text-xs font-semibold transition border-b-2 flex items-center gap-2 whitespace-nowrap ${
            activeTab === 'preview'
              ? 'border-sky-500 text-sky-600 dark:text-sky-400'
              : 'border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          <Layers className="w-4 h-4" />
          <span>Master Panel Preview</span>
        </button>
        <button
          onClick={() => setActiveTab('upload')}
          className={`pb-3 px-4 text-xs font-semibold transition border-b-2 flex items-center gap-2 whitespace-nowrap ${
            activeTab === 'upload'
              ? 'border-sky-500 text-sky-600 dark:text-sky-400'
              : 'border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          <Upload className="w-4 h-4" />
          <span>Upload Dataset</span>
        </button>
      </div>

      {/* Search Filter */}
      {(activeTab === 'inventory' || activeTab === 'mapping') && (
        <div className="flex items-center gap-2 max-w-md bg-white dark:bg-slate-900 px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-800 shadow-sm">
          <Search className="w-4 h-4 text-slate-400 shrink-0" />
          <input
            type="text"
            placeholder={activeTab === 'inventory' ? 'Filter datasets by name, source, or description...' : 'Search source district or canonical name...'}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="bg-transparent text-xs text-slate-800 dark:text-slate-200 placeholder-slate-400 dark:placeholder-slate-500 focus:outline-none w-full"
          />
        </div>
      )}

      {/* Tab 1: Real Data Inventory */}
      {activeTab === 'inventory' && (
        <div className="space-y-4">
          <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 shadow-sm">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 dark:bg-slate-950/80 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 font-semibold">
                  <th className="py-3 px-3">Dataset Name / File</th>
                  <th className="py-3 px-3">Authority / Source</th>
                  <th className="py-3 px-3">Format</th>
                  <th className="py-3 px-3 text-right">Size</th>
                  <th className="py-3 px-3 text-right">Rows × Cols</th>
                  <th className="py-3 px-3">Provenance Category</th>
                  <th className="py-3 px-3">SHA-256 Hash</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60">
                {filteredInventory.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800/30 transition">
                    <td className="py-3 px-3">
                      <div className="font-semibold text-slate-900 dark:text-slate-200">{item.dataset_name}</div>
                      <div className="text-[11px] font-mono text-sky-600 dark:text-sky-400 mt-0.5">{item.filename}</div>
                      <div className="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5">{item.description}</div>
                    </td>
                    <td className="py-3 px-3 text-slate-700 dark:text-slate-300">{item.source || 'India-WRIS / DES'}</td>
                    <td className="py-3 px-3 font-mono text-slate-700 dark:text-slate-300">{item.format}</td>
                    <td className="py-3 px-3 text-right font-mono text-slate-700 dark:text-slate-300">{item.size_mb} MB</td>
                    <td className="py-3 px-3 text-right font-mono text-slate-700 dark:text-slate-300">
                      {Number(item.row_count || 0).toLocaleString()} × {item.col_count || 0}
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${item.is_synthetic ? 'bg-amber-500/10 text-amber-700 dark:text-amber-300 border-amber-500/20' : 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/20'}`}>
                        {item.provenance_status}
                      </span>
                    </td>
                    <td className="py-3 px-3 font-mono text-[10px] text-slate-400 dark:text-slate-500">
                      {item.file_hash_sha256 ? `${item.file_hash_sha256.slice(0, 10)}...` : '–'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 2: District Standardization */}
      {activeTab === 'mapping' && (
        <div className="space-y-4">
          <div className="p-3 bg-white dark:bg-slate-900 rounded-lg border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-300 shadow-sm">
            <span className="font-semibold text-slate-900 dark:text-slate-100">Canonical Spatial Registry:</span> All raw source spellings (e.g. <code>Ahmadnagar</code>, <code>Raigarh</code>, <code>Sindudurg</code>, <code>Buldana</code>) are mapped deterministically to the 36 official Maharashtra districts with standardized Local Government Directory (LGD) and Census codes.
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 max-h-[600px] overflow-y-auto shadow-sm">
            <table className="w-full text-left text-xs border-collapse">
              <thead className="sticky top-0 bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800">
                <tr className="text-slate-600 dark:text-slate-400 font-semibold">
                  <th className="py-2.5 px-3">Raw Source Name</th>
                  <th className="py-2.5 px-3">Canonical District</th>
                  <th className="py-2.5 px-3">District ID</th>
                  <th className="py-2.5 px-3">LGD Code</th>
                  <th className="py-2.5 px-3">Mapping Notes</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60 font-mono">
                {filteredMapping.map((m, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800/30 transition">
                    <td className="py-2 px-3 text-amber-700 dark:text-amber-300">{m.source_name}</td>
                    <td className="py-2 px-3 text-emerald-600 dark:text-emerald-400 font-sans font-semibold">{m.canonical_district_name}</td>
                    <td className="py-2 px-3 text-sky-600 dark:text-sky-400">{m.district_id}</td>
                    <td className="py-2 px-3 text-slate-500 dark:text-slate-400">{m.lgd_code || '–'}</td>
                    <td className="py-2 px-3 text-slate-500 dark:text-slate-400 font-sans text-[11px]">{m.notes}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 3: Data Quality & Missingness */}
      {activeTab === 'quality' && (
        <div className="space-y-6">
          {qualityReport ? (
            <>
              {/* Quality Metric Cards */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="p-4 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase">Quality Score</div>
                  <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">{qualityReport.data_quality_score}/100</div>
                  <div className="text-[11px] text-slate-500 mt-1">Grade: <span className="text-emerald-600 dark:text-emerald-300 font-semibold">{qualityReport.quality_grade}</span></div>
                </div>
                <div className="p-4 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase">Panel Balance</div>
                  <div className="text-2xl font-bold text-sky-600 dark:text-sky-400 mt-1">{qualityReport.is_balanced_panel ? 'Balanced' : 'Unbalanced'}</div>
                  <div className="text-[11px] text-slate-500 mt-1">{qualityReport.total_rows} rows ({qualityReport.total_districts} districts × {qualityReport.year_range?.length} yrs)</div>
                </div>
                <div className="p-4 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase">Duplicate Records</div>
                  <div className="text-2xl font-bold text-slate-900 dark:text-slate-200 mt-1">{qualityReport.duplicate_records_count}</div>
                  <div className="text-[11px] text-emerald-600 dark:text-emerald-400 mt-1">0 duplicate keys found</div>
                </div>
                <div className="p-4 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase">Causal Suitability</div>
                  <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">{qualityReport.is_suitable_for_causal_analysis ? 'Verified' : 'Caution'}</div>
                  <div className="text-[11px] text-slate-500 mt-1">Prevalence: {qualityReport.treatment_prevalence_pct}%</div>
                </div>
              </div>

              {/* Missingness Breakdown */}
              <div className="p-5 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 space-y-3 shadow-sm">
                <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">Variable-Level Missingness Audit</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                  {Object.entries(qualityReport.missingness_by_column || {}).map(([col, pct]) => (
                    <div key={col} className="p-2.5 bg-slate-50 dark:bg-slate-950/60 rounded-lg border border-slate-200 dark:border-slate-800 flex items-center justify-between">
                      <span className="text-xs font-mono text-slate-700 dark:text-slate-300">{col}</span>
                      <span className={`text-xs font-bold font-mono px-2 py-0.5 rounded ${Number(pct) === 0 ? 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-400' : Number(pct) < 5 ? 'bg-amber-500/10 text-amber-700 dark:text-amber-400' : 'bg-rose-500/10 text-rose-700 dark:text-rose-400'}`}>
                        {String(pct)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </>
          ) : (
            <div className="p-8 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800">
              Select a dataset to view quality audit report.
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Master Panel Preview */}
      {activeTab === 'preview' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-600 dark:text-slate-400">Viewing Dataset:</span>
              <select
                value={selectedDatasetId || ''}
                onChange={(e) => handleDatasetChange(Number(e.target.value))}
                className="bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 text-xs text-slate-900 dark:text-slate-200 rounded px-2.5 py-1"
              >
                {datasets.map(d => (
                  <option key={d.id} value={d.id}>
                    {d.dataset_name} {d.is_synthetic ? '(Demo)' : '(Real)'}
                  </option>
                ))}
              </select>
            </div>
            <span className="text-xs text-slate-500 dark:text-slate-400 font-mono">Showing first 15 records</span>
          </div>

          {previewData && (
            <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 shadow-sm">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 font-semibold font-mono">
                    {previewData.columns.map(c => (
                      <th key={c} className="py-2.5 px-3 whitespace-nowrap">{c}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800/60 font-mono">
                  {previewData.data.map((row, idx) => (
                    <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800/30 transition">
                      {previewData.columns.map(c => (
                        <td key={c} className="py-2 px-3 whitespace-nowrap text-slate-700 dark:text-slate-300">
                          {String(row[c] !== null && row[c] !== undefined ? row[c] : '–')}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Tab 5: Upload Dataset */}
      {activeTab === 'upload' && (
        <div className="max-w-2xl mx-auto p-6 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm">
          <div className="space-y-1">
            <h3 className="text-base font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <Upload className="w-5 h-5 text-sky-600 dark:text-sky-400" />
              <span>Upload Additional Maharashtra Dataset</span>
            </h3>
            <p className="text-xs text-slate-600 dark:text-slate-400">
              Upload newly acquired official datasets (CSV, XLS, XLSX) into <code>data/real/</code>. The ingestion pipeline will automatically process, harmonize district spellings, and incorporate variables into the master panel.
            </p>
          </div>

          <form onSubmit={handleFileUpload} className="space-y-4 pt-2">
            <div className="border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-xl p-6 text-center hover:border-sky-500/50 transition">
              <input
                type="file"
                accept=".csv,.xls,.xlsx"
                onChange={(e) => setUploadFile(e.target.files ? e.target.files[0] : null)}
                className="hidden"
                id="dataset-upload-input"
              />
              <label htmlFor="dataset-upload-input" className="cursor-pointer space-y-2 block">
                <Database className="w-8 h-8 text-slate-400 dark:text-slate-500 mx-auto" />
                <div className="text-xs font-semibold text-slate-800 dark:text-slate-200">
                  {uploadFile ? uploadFile.name : "Click to select CSV or Excel file"}
                </div>
                <div className="text-[11px] text-slate-500">
                  Supports CSV, XLS, XLSX (Max 100MB)
                </div>
              </label>
            </div>

            {uploadStatus && (
              <div className="p-3 bg-slate-50 dark:bg-slate-950 rounded-lg border border-slate-200 dark:border-slate-800 text-xs font-mono text-sky-700 dark:text-sky-300">
                {uploadStatus}
              </div>
            )}

            <button
              type="submit"
              disabled={!uploadFile}
              className="w-full py-2.5 rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-white text-xs font-bold transition flex items-center justify-center gap-2"
            >
              <Upload className="w-4 h-4" />
              <span>Upload and Run Ingestion Pipeline</span>
            </button>
          </form>
        </div>
      )}
    </div>
  );
};
