import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { AnalysisDetail, District, Policy, Dataset } from '../types';
import { apiClient } from '../api/client';

export interface AnalysisTriggerOptions {
  dataset_id?: number;
  policy?: string;
  outcome?: string;
  estimator?: string;
  adjustment_set?: string[];
}

export interface DatasetVariableInfo {
  name: string;
  data_type: string;
  role: string;
  source: string;
  unique_values: number;
  missing_pct: number;
  is_treatment_candidate: boolean;
  is_outcome_candidate: boolean;
}

export interface DatasetInspection {
  dataset_id: number;
  dataset_name: string;
  is_synthetic: boolean;
  total_rows: number;
  district_count: number;
  year_min: number | null;
  year_max: number | null;
  has_district_year: boolean;
  has_genuine_policy_treatment: boolean;
  has_genuine_flood_outcome: boolean;
  is_causal_ready: boolean;
  variables: DatasetVariableInfo[];
}

export interface CentralAnalysisStatus {
  mode: 'real' | 'demo';
  status: 'ready' | 'not_ready' | 'completed' | 'error';
  message: string;
  hasTreatment: boolean;
  hasOutcome: boolean;
  missingVariables: string[];
  availableVariables: string[];
  requiredNext: string[];
}

interface ResearchContextType {
  isDemoMode: boolean;
  setDemoMode: (val: boolean) => void;
  activeAnalysis: AnalysisDetail | null;
  setActiveAnalysis: (analysis: AnalysisDetail | null) => void;
  selectedDistrictId: string;
  setSelectedDistrictId: (id: string) => void;
  districts: District[];
  policies: Policy[];
  datasets: Dataset[];
  selectedDataset: Dataset | null;
  setSelectedDatasetId: (id: number) => void;
  datasetInspection: DatasetInspection | null;
  analysisStatus: CentralAnalysisStatus;
  loading: boolean;
  analysisLoading: boolean;
  analysisStage: string;
  analysisError: string | null;
  triggerAnalysis: (options?: AnalysisTriggerOptions | string) => Promise<AnalysisDetail>;
  refreshContextData: () => Promise<void>;
  inspectDataset: (datasetId: number) => Promise<DatasetInspection | null>;
  clearAnalysis: () => void;
}

const ResearchContext = createContext<ResearchContextType | undefined>(undefined);

export const ResearchProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isDemoMode, setIsDemoMode] = useState<boolean>(() => {
    return localStorage.getItem('cafe_mh_demo_mode') === 'true';
  });
  
  const [activeAnalysis, setActiveAnalysisState] = useState<AnalysisDetail | null>(() => {
    const saved = localStorage.getItem('cafe_mh_active_analysis');
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        if (parsed.is_synthetic === (localStorage.getItem('cafe_mh_demo_mode') === 'true')) {
          return parsed;
        }
      } catch (e) {
        console.error("Error parsing cached analysis:", e);
      }
    }
    return null;
  });

  const [selectedDistrictId, setSelectedDistrictId] = useState<string>('MH_KOL');
  const [districts, setDistricts] = useState<District[]>([]);
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDatasetIdState, setSelectedDatasetIdState] = useState<number | null>(null);
  const [datasetInspection, setDatasetInspection] = useState<DatasetInspection | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [analysisLoading, setAnalysisLoading] = useState<boolean>(false);
  const [analysisStage, setAnalysisStage] = useState<string>('');
  const [analysisError, setAnalysisError] = useState<string | null>(null);

  const setActiveAnalysis = (analysis: AnalysisDetail | null) => {
    setActiveAnalysisState(analysis);
    if (analysis) {
      localStorage.setItem('cafe_mh_active_analysis', JSON.stringify(analysis));
    } else {
      localStorage.removeItem('cafe_mh_active_analysis');
    }
  };

  const clearAnalysis = () => {
    setActiveAnalysis(null);
    setAnalysisError(null);
  };

  const setDemoMode = (val: boolean) => {
    setIsDemoMode(val);
    localStorage.setItem('cafe_mh_demo_mode', String(val));
    clearAnalysis();
  };

  const inspectDataset = useCallback(async (datasetId: number): Promise<DatasetInspection | null> => {
    try {
      const res = await apiClient.getDatasetVariables(datasetId);
      setDatasetInspection(res);
      return res;
    } catch (e) {
      console.error("Error inspecting dataset variables:", e);
      return null;
    }
  }, []);

  const refreshContextData = async () => {
    setLoading(true);
    try {
      const [dists, pols, dsets] = await Promise.all([
        apiClient.getDistricts(),
        apiClient.getPolicies(),
        apiClient.getDatasets(),
      ]);
      setDistricts(dists);
      setPolicies(pols);
      setDatasets(dsets);

      // Select default dataset based on mode, prioritizing the Master Analytical Panel
      const defaultDs = dsets.find(d => d.is_synthetic === isDemoMode && (d.category === 'MASTER_PANEL' || d.dataset_id?.includes('PANEL') || d.dataset_name?.includes('Master Panel'))) ||
                        dsets.find(d => d.is_synthetic === isDemoMode) ||
                        dsets[0];
      if (defaultDs) {
        setSelectedDatasetIdState(defaultDs.id);
        await inspectDataset(defaultDs.id);
      }
    } catch (err) {
      console.error("Error loading baseline metadata:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshContextData();
  }, [isDemoMode]);

  const setSelectedDatasetId = (id: number) => {
    setSelectedDatasetIdState(id);
    inspectDataset(id);
  };

  const selectedDataset = datasets.find(d => d.id === selectedDatasetIdState) || null;

  // Build centralized analysis status
  const analysisStatus: CentralAnalysisStatus = {
    mode: isDemoMode ? 'demo' : 'real',
    status: activeAnalysis ? 'completed' : (isDemoMode ? 'ready' : (datasetInspection?.is_causal_ready ? 'ready' : 'not_ready')),
    message: activeAnalysis
      ? "Causal analysis executed."
      : (isDemoMode
          ? "Demonstration mode: Synthetic panel ready for causal testing."
          : (datasetInspection?.is_causal_ready
              ? "Real dataset is ready for causal analysis."
              : "Real causal analysis cannot be estimated yet because required policy treatment and flood outcome datasets are missing.")),
    hasTreatment: isDemoMode ? true : !!datasetInspection?.has_genuine_policy_treatment,
    hasOutcome: isDemoMode ? true : !!datasetInspection?.has_genuine_flood_outcome,
    missingVariables: isDemoMode ? [] : [
      ...(!datasetInspection?.has_genuine_policy_treatment ? ['policy_implemented / policy_intensity (Treatment)'] : []),
      ...(!datasetInspection?.has_genuine_flood_outcome ? ['flood_damage / economic_loss (Outcome)'] : [])
    ],
    availableVariables: datasetInspection?.variables.map(v => v.name) || [],
    requiredNext: [
      "1. District-year policy implementation / intensity dataset",
      "2. District-year flood damage / economic loss outcome dataset"
    ]
  };

  const triggerAnalysis = async (options?: AnalysisTriggerOptions | string): Promise<AnalysisDetail> => {
    setAnalysisLoading(true);
    setAnalysisError(null);

    let estimatorChoice = "all";
    let policyVar: string | undefined = undefined;
    let outcomeVar: string | undefined = undefined;
    let targetDatasetId: number | undefined = (selectedDataset?.category === 'MASTER_PANEL' || selectedDataset?.dataset_id?.includes('PANEL')) ? selectedDataset?.id : undefined;
    let adjustmentSet: string[] | undefined = undefined;

    if (typeof options === "string") {
      estimatorChoice = options;
    } else if (options && typeof options === "object") {
      estimatorChoice = options.estimator || "all";
      policyVar = options.policy;
      outcomeVar = options.outcome;
      if (options.dataset_id) {
        targetDatasetId = options.dataset_id;
      }
      adjustmentSet = options.adjustment_set;
    }

    if (!policyVar || !outcomeVar) {
      if (isDemoMode) {
        policyVar = policyVar || "policy_treatment";
        outcomeVar = outcomeVar || "flood_damage";
      } else {
        const errorMsg = "Please select both a Treatment variable (T) and an Outcome variable (Y) from the available dataset columns before running.";
        setAnalysisError(errorMsg);
        setAnalysisLoading(false);
        throw new Error(errorMsg);
      }
    }

    try {
      setAnalysisStage("1/5: Validating data readiness & treatment variation...");
      await new Promise(r => setTimeout(r, 200));

      setAnalysisStage("2/5: Checking common support & positivity diagnostics...");
      await new Promise(r => setTimeout(r, 200));

      setAnalysisStage("3/5: Estimating causal effects across estimator suite...");

      const res = await apiClient.runAnalysis({
        dataset_id: targetDatasetId,
        is_demo_mode: isDemoMode,
        treatment_variable: policyVar,
        outcome_variable: outcomeVar,
        estimator: estimatorChoice,
        adjustment_set: adjustmentSet,
        run_refutations: true
      });

      setAnalysisStage("4/5: Running 4-pillar robustness & sensitivity battery...");
      await new Promise(r => setTimeout(r, 200));

      setAnalysisStage("5/5: Finalizing district CATE and recommendations...");
      await new Promise(r => setTimeout(r, 100));

      setActiveAnalysis(res);
      return res;
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || err.message || "Failed to execute causal analysis";
      setAnalysisError(errorMsg);
      console.error("Causal analysis execution failed:", err);
      throw new Error(errorMsg);
    } finally {
      setAnalysisLoading(false);
      setAnalysisStage('');
    }
  };

  return (
    <ResearchContext.Provider
      value={{
        isDemoMode,
        setDemoMode,
        activeAnalysis,
        setActiveAnalysis,
        selectedDistrictId,
        setSelectedDistrictId,
        districts,
        policies,
        datasets,
        selectedDataset,
        setSelectedDatasetId,
        datasetInspection,
        analysisStatus,
        loading,
        analysisLoading,
        analysisStage,
        analysisError,
        triggerAnalysis,
        refreshContextData,
        inspectDataset,
        clearAnalysis,
      }}
    >
      {children}
    </ResearchContext.Provider>
  );
};

export const useResearch = () => {
  const ctx = useContext(ResearchContext);
  if (!ctx) throw new Error('useResearch must be used within a ResearchProvider');
  return ctx;
};
