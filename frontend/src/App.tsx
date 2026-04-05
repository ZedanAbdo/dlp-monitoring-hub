import { Navigate, Route, Routes } from "react-router-dom";
import { CurrentUserProvider } from "./auth/CurrentUserContext";
import AppShell from "./components/AppShell";
import AlertsPage from "./pages/AlertsPage";
import CasesPage from "./pages/CasesPage";
import DashboardPage from "./pages/DashboardPage";

function App() {
  return (
    <CurrentUserProvider>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/alerts" element={<AlertsPage />} />
          <Route path="/cases" element={<CasesPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </CurrentUserProvider>
  );
}

export default App;
