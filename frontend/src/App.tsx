import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import AppLayout from "./components/layout/AppLayout";
import Dashboard from "./pages/Dashboard";
import LandStudio from "./pages/LandStudio";
import QuantumLab from "./pages/QuantumLab";
import IntelligenceCommandCenterPage from "./pages/IntelligenceCommandCenter";
import DataManagementPage from "./pages/DataManagementPage";
import InfrastructurePage from "./pages/InfrastructurePage";
import DevelopmentStudioPage from "./pages/DevelopmentStudioPage";
import ConstructionEstimationPage from "./pages/ConstructionEstimationPage";
import ProjectPlanningPage from "./pages/ProjectPlanningPage";
import UnifiedFeasibilityPage from "./pages/UnifiedFeasibilityPage";
import QuantumAssetDecisionCenter from "./pages/QuantumAssetDecisionCenter";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route index element={<Dashboard />} />
            <Route path="infrastructure" element={<InfrastructurePage />} />
            <Route path="development" element={<DevelopmentStudioPage />} />
            <Route path="development/scenarios" element={<DevelopmentStudioPage />} />
            <Route path="development/cost-estimation" element={<ConstructionEstimationPage />} />
            <Route path="development/cost" element={<ConstructionEstimationPage />} />
            <Route path="cost" element={<ConstructionEstimationPage />} />
            <Route path="development/project-planning" element={<ProjectPlanningPage />} />
            <Route path="development/planning" element={<ProjectPlanningPage />} />
            <Route path="planning" element={<ProjectPlanningPage />} />
            <Route path="development/feasibility" element={<UnifiedFeasibilityPage />} />
            <Route path="development/sustainability" element={<UnifiedFeasibilityPage />} />
            <Route path="feasibility" element={<UnifiedFeasibilityPage />} />
            <Route path="intelligence" element={<IntelligenceCommandCenterPage />} />
            <Route path="data" element={<DataManagementPage />} />
            <Route path="land" element={<LandStudio />} />
            <Route path="quantum" element={<QuantumLab />} />
            <Route path="qaoa" element={<QuantumLab />} />
            <Route path="benchmarks" element={<QuantumLab />} />
            <Route path="workspace" element={<QuantumAssetDecisionCenter />} />
            <Route path="builder" element={<LandStudio />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
