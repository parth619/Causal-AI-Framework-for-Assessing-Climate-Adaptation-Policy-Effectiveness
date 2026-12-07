import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ResearchProvider } from './context/ResearchContext';
import { ThemeProvider } from './context/ThemeContext';
import { AppLayout } from './components/layout/AppLayout';
import { ProtectedRoute } from './components/auth/ProtectedRoute';

// Authentication Pages
import { LoginPage } from './pages/LoginPage';
import { SignUpPage } from './pages/SignUpPage';

// Main Application Pages (18 Research & Intelligence Modules)
import { DashboardPage } from './pages/DashboardPage';
import { DataPage } from './pages/DataPage';
import { DatasetManagerPage } from './pages/DatasetManagerPage';
import { DataQualityPage } from './pages/DataQualityPage';
import { MaharashtraMapPage } from './pages/MaharashtraMapPage';
import { DistrictsPage } from './pages/DistrictsPage';
import { PolicyManagerPage } from './pages/PolicyManagerPage';
import { PolicyRecommendationsPage } from './pages/PolicyRecommendationsPage';
import { AnalysisConfigPage } from './pages/AnalysisConfigPage';
import { AnalysisResultsPage } from './pages/AnalysisResultsPage';
import { TreatmentEffectsPage } from './pages/TreatmentEffectsPage';
import { HeterogeneousEffectsPage } from './pages/HeterogeneousEffectsPage';
import { DAGBuilderPage } from './pages/DAGBuilderPage';
import { CounterfactualSimulatorPage } from './pages/CounterfactualSimulatorPage';
import { RobustnessRefutationPage } from './pages/RobustnessRefutationPage';
import { WhyFactorsPage } from './pages/WhyFactorsPage';
import { ReportsPage } from './pages/ReportsPage';
import { SettingsPage } from './pages/SettingsPage';
import { ErrorBoundary } from './components/common/ErrorBoundary';

export const App: React.FC = () => {
  return (
    <ErrorBoundary
      fallbackTitle="CAFE-MH Application Error"
      fallbackMessage="The application encountered an unexpected runtime state."
    >
      <ThemeProvider>
        <Router>
          <AuthProvider>
            <ResearchProvider>
              <Routes>
                {/* Public Authentication Routes */}
                <Route path="/login" element={<LoginPage />} />
                <Route path="/signup" element={<SignUpPage />} />

                {/* Protected Research Platform Routes */}
                <Route element={<ProtectedRoute />}>
                  <Route element={<AppLayout />}>
                    {/* 1. OVERVIEW */}
                    <Route path="/" element={<DashboardPage />} />
                    <Route path="/dashboard" element={<Navigate to="/" replace />} />

                    {/* 2. DATA MANAGEMENT */}
                    <Route path="/data" element={<DataPage />} />
                    <Route path="/datasets" element={<DatasetManagerPage />} />
                    <Route path="/data-quality" element={<DataQualityPage />} />

                    {/* 3. GEOSPATIAL INTELLIGENCE */}
                    <Route path="/map" element={<MaharashtraMapPage />} />
                    <Route path="/districts" element={<DistrictsPage />} />

                    {/* 4. POLICY INTELLIGENCE */}
                    <Route path="/policies" element={<PolicyManagerPage />} />
                    <Route path="/recommendations" element={<PolicyRecommendationsPage />} />

                    {/* 5. CAUSAL RESEARCH */}
                    <Route path="/analysis" element={<AnalysisConfigPage />} />
                    <Route path="/analysis-config" element={<Navigate to="/analysis" replace />} />
                    <Route path="/results" element={<AnalysisResultsPage />} />
                    <Route path="/effects" element={<TreatmentEffectsPage />} />
                    <Route path="/heterogeneity" element={<HeterogeneousEffectsPage />} />
                    <Route path="/dag" element={<DAGBuilderPage />} />
                    <Route path="/counterfactual" element={<CounterfactualSimulatorPage />} />
                    <Route path="/robustness" element={<RobustnessRefutationPage />} />
                    <Route path="/why" element={<WhyFactorsPage />} />
                    <Route path="/factors" element={<Navigate to="/why" replace />} />

                    {/* 6. REPORTING */}
                    <Route path="/report" element={<ReportsPage />} />
                    <Route path="/reports" element={<Navigate to="/report" replace />} />

                    {/* 7. SYSTEM */}
                    <Route path="/settings" element={<SettingsPage />} />

                    {/* Fallback */}
                    <Route path="*" element={<Navigate to="/" replace />} />
                  </Route>
                </Route>
              </Routes>
            </ResearchProvider>
          </AuthProvider>
        </Router>
      </ThemeProvider>
    </ErrorBoundary>
  );
};

export default App;
