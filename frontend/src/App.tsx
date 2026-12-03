import { NavLink, Navigate, Route, Routes } from "react-router-dom";
import BatchesPage from "./pages/admin/BatchesPage";
import AnnotatePage from "./pages/annotator/AnnotatePage";
import ReviewPage from "./pages/reviewer/ReviewPage";
import DashboardPage from "./pages/dashboard/DashboardPage";

const NAV = [
  { to: "/admin", label: "Admin · Batch" },
  { to: "/annotate", label: "Annotator" },
  { to: "/review", label: "Reviewer · Cổng D" },
  { to: "/dashboard", label: "Dashboard" },
];

export default function App() {
  return (
    <div className="layout">
      <nav className="nav">
        <strong>M26</strong>
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to}>
            {n.label}
          </NavLink>
        ))}
      </nav>
      <main className="main">
        <Routes>
          <Route path="/" element={<Navigate to="/admin" replace />} />
          <Route path="/admin" element={<BatchesPage />} />
          <Route path="/annotate" element={<AnnotatePage />} />
          <Route path="/review" element={<ReviewPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
        </Routes>
      </main>
    </div>
  );
}
