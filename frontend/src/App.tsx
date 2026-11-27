import React from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { DashboardLayout } from "./layouts/DashboardLayout";
import { CommodityMarketPage } from "./pages/CommodityMarketPage";
import { ForecastingCentrePage } from "./pages/ForecastingCentrePage";
import { FreightMarketPage } from "./pages/FreightMarketPage";
import { ModelPerformancePage } from "./pages/ModelPerformancePage";
import { OverviewPage } from "./pages/OverviewPage";
import { ProcurementPlannerPage } from "./pages/ProcurementPlannerPage";
import { ReportsPage } from "./pages/ReportsPage";

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<DashboardLayout />}>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/freight" element={<FreightMarketPage />} />
            <Route path="/commodities" element={<CommodityMarketPage />} />
            <Route path="/forecasting" element={<ForecastingCentrePage />} />
            <Route path="/procurement" element={<ProcurementPlannerPage />} />
            <Route path="/models" element={<ModelPerformancePage />} />
            <Route path="/reports" element={<ReportsPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
