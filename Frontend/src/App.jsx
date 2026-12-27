import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import MainLayout from "./layouts/MainLayout";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import Invoices from "./pages/Invoices";
import Payments from "./pages/Payments";
import Assistant from "./pages/Assistant";
import SessionDetails from "./pages/SessionDetails";

const App = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/invoices" element={<Invoices />} />
          <Route path="/payments" element={<Payments />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/sessions/:sessionId" element={<SessionDetails />} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      `</Routes>
    </BrowserRouter>
  );
};

export default App;
