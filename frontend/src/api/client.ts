import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cafe_mh_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const apiClient = {
  // Auth
  login: async (email: string, password: string) => {
    const res = await api.post('/auth/login', { email, password });
    return res.data;
  },
  signup: async (full_name: string, email: string, password: string, role: string = 'researcher') => {
    const res = await api.post('/auth/signup', { full_name, email, password, role });
    return res.data;
  },
  getCurrentUser: async () => {
    const res = await api.get('/auth/me');
    return res.data;
  },

  // Districts & GIS
  getDistricts: async () => {
    const res = await api.get('/districts');
    return res.data;
  },
  getDistrict: async (districtId: string) => {
    const res = await api.get(`/districts/${districtId}`);
    return res.data;
  },
  getDistrictTimeseries: async (districtId: string, isDemoMode: boolean = false) => {
    const res = await api.get(`/districts/${districtId}/timeseries?is_demo_mode=${isDemoMode}`);
    return res.data;
  },
  getGeoJSON: async () => {
    const res = await api.get('/districts/geojson');
    return res.data;
  },
  getMapLayers: async (year?: number) => {
    const res = await api.get('/districts/map-layers', { params: year ? { year } : undefined });
    return res.data;
  },

  // Datasets & Real Data Inventory
  getDatasets: async () => {
    const res = await api.get('/datasets');
    return res.data;
  },
  getRealDataInventory: async () => {
    const res = await api.get('/datasets/real_inventory');
    return res.data;
  },
  getDistrictMapping: async () => {
    const res = await api.get('/datasets/district_mapping');
    return res.data;
  },
  getDataset: async (datasetId: number) => {
    const res = await api.get(`/datasets/${datasetId}`);
    return res.data;
  },
  getDatasetVariables: async (datasetId: number) => {
    const res = await api.get(`/datasets/${datasetId}/variables`);
    return res.data;
  },
  getDatasetQuality: async (datasetId: number) => {
    const res = await api.get(`/datasets/${datasetId}/quality`);
    return res.data;
  },
  getDatasetPreview: async (datasetId: number, limit: number = 20) => {
    const res = await api.get(`/datasets/${datasetId}/preview?limit=${limit}`);
    return res.data;
  },
  uploadDataset: async (formData: FormData) => {
    const res = await axios.post('/api/v1/datasets/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return res.data;
  },
  processDataPipeline: async () => {
    const res = await api.post('/datasets/process');
    return res.data;
  },

  // Policies
  getPolicies: async (filters?: {
    q?: string;
    status?: string;
    department?: string;
    year?: number;
    district?: string;
    intervention_type?: string;
    verification_status?: string;
  }) => {
    const res = await api.get('/policies', { params: filters });
    return res.data;
  },
  getPolicy: async (policyId: number) => {
    const res = await api.get(`/policies/${policyId}`);
    return res.data;
  },
  getPolicyTimeline: async () => {
    const res = await api.get('/policies/timeline');
    return res.data;
  },
  getPolicyEvidence: async (policyId: number) => {
    const res = await api.get(`/policies/${policyId}/evidence`);
    return res.data;
  },
  getPolicyBudgets: async (policyId: number) => {
    const res = await api.get(`/policies/${policyId}/budgets`);
    return res.data;
  },
  getPolicyCoverage: async (policyId: number) => {
    const res = await api.get(`/policies/${policyId}/coverage`);
    return res.data;
  },
  getPolicyCausalReadiness: async (policyId: number) => {
    const res = await api.get(`/policies/${policyId}/causal-readiness`);
    return res.data;
  },

  // Causal Analysis
  getDAG: async (treatment?: string, outcome?: string) => {
    const params = new URLSearchParams();
    if (treatment) params.append('treatment', treatment);
    if (outcome) params.append('outcome', outcome);
    const query = params.toString() ? `?${params.toString()}` : '';
    const res = await api.get(`/analysis/dag${query}`);
    return res.data;
  },
  getAnalysisReadiness: async (params?: {
    dataset_id?: number;
    treatment_variable?: string;
    outcome_variable?: string;
    is_demo_mode?: boolean;
  }) => {
    const queryParams = new URLSearchParams();
    if (params?.dataset_id) queryParams.append('dataset_id', String(params.dataset_id));
    if (params?.treatment_variable) queryParams.append('treatment_variable', params.treatment_variable);
    if (params?.outcome_variable) queryParams.append('outcome_variable', params.outcome_variable);
    if (params?.is_demo_mode !== undefined) queryParams.append('is_demo_mode', String(params.is_demo_mode));
    const res = await api.get(`/analysis/readiness?${queryParams.toString()}`);
    return res.data;
  },
  runAnalysis: async (payload: {
    dataset_id?: number;
    treatment_variable?: string;
    outcome_variable?: string;
    adjustment_set?: string[];
    estimator?: string;
    run_refutations?: boolean;
    is_demo_mode?: boolean;
  }) => {
    const res = await api.post('/analysis/run', payload);
    return res.data;
  },
  getLatestAnalysisRun: async (isDemoMode?: boolean) => {
    const query = isDemoMode !== undefined ? `?is_demo_mode=${isDemoMode}` : '';
    const res = await api.get(`/analysis/latest${query}`);
    return res.data;
  },
  getAnalysisRuns: async (limit: number = 10, isDemoMode?: boolean) => {
    const query = isDemoMode !== undefined ? `?limit=${limit}&is_demo_mode=${isDemoMode}` : `?limit=${limit}`;
    const res = await api.get(`/analysis/runs${query}`);
    return res.data;
  },
  getAnalysisRun: async (runId: string) => {
    const res = await api.get(`/analysis/${runId}`);
    return res.data;
  },
  getDistrictEffects: async (runId: string) => {
    const res = await api.get(`/analysis/${runId}/district-effects`);
    return res.data;
  },
  getDynamicFactors: async (params?: {
    dataset_id?: number;
    treatment_variable?: string;
    outcome_variable?: string;
    district_id?: string;
    year?: number;
    is_demo_mode?: boolean;
  }) => {
    const queryParams = new URLSearchParams();
    if (params?.dataset_id) queryParams.append('dataset_id', String(params.dataset_id));
    if (params?.treatment_variable) queryParams.append('treatment_variable', params.treatment_variable);
    if (params?.outcome_variable) queryParams.append('outcome_variable', params.outcome_variable);
    if (params?.district_id) queryParams.append('district_id', params.district_id);
    if (params?.year) queryParams.append('year', String(params.year));
    if (params?.is_demo_mode !== undefined) queryParams.append('is_demo_mode', String(params.is_demo_mode));
    const res = await api.get(`/analysis/factors?${queryParams.toString()}`);
    return res.data;
  },

  // Counterfactuals
  runCounterfactual: async (payload: {
    analysis_run_id?: number;
    district_id: string;
    target_year?: number;
    simulated_treatment: number;
    custom_rainfall_anomaly_pct?: number;
    custom_extreme_events?: number;
    treatment_variable?: string;
    outcome_variable?: string;
    dataset_id?: number;
    is_demo_mode?: boolean;
  }) => {
    const res = await api.post('/counterfactual/run', payload);
    return res.data;
  },

  // Policy Recommendations
  getRecommendations: async (analysisId: number) => {
    const res = await api.get(`/recommendations/${analysisId}`);
    return res.data;
  },

  // Reports
  generateReport: async (payload: {
    analysis_run_id: number;
    format?: string;
    include_raw_data_summary?: boolean;
    include_did_checks?: boolean;
    include_refutations?: boolean;
  }) => {
    const res = await api.post('/reports/generate', payload);
    return res.data;
  },

  // System Health
  getHealth: async () => {
    const res = await axios.get('/api/health');
    return res.data;
  }
};
