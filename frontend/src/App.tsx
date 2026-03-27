import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "./layout/AppShell";
import Landing from "./pages/Landing";
import CustomerCalcPage from "./pages/customer/CustomerCalcPage";
import MasterHubPage from "./pages/master/MasterHubPage";
import AdminHubPage from "./pages/admin/AdminHubPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route element={<AppShell />}>
          <Route path="/calc" element={<CustomerCalcPage />} />
          <Route path="/master" element={<MasterHubPage />} />
          <Route path="/admin" element={<AdminHubPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
