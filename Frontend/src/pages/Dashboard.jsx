import { useEffect, useState } from "react";
import RecentActivity from "../components/RecentActivity";
import ReconciliationChart from "../components/ReconciliationChart";
import SummaryCard from "../components/SummaryCard";
import { FileText, CheckCircle, Clock, AlertTriangle } from "lucide-react";
import api from "../Services/api";

const Dashboard = () => {
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await api.get("/summary");
        setSummary(response.data.summary);
      } catch (error) {
        setError(error.response?.data?.detail || "Failed to fetch summary");
      } finally {
        setLoading(false);
      }
    };

    fetchSummary();
  }, []);

  const totalInvoices = Object.values(summary).reduce(
    (total, count) => total + count,
    0,
  );

  return (
    <div>
      <div>
        <h1>Financial Overview</h1>
        <p>Monitor your reconciliation activity</p>
      </div>

      {loading && <p>Loading dashboard data...</p>}

      {error && <p className="text-red-400">{error}</p>}

      {/* Summary Cards Grid Container */}
      {!loading && !error && (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5 mt-8">
          <SummaryCard
            title="Total Invoices"
            value={totalInvoices}
            icon={<FileText size={22} />}
            color="bg-blue-500/15 text-blue-400"
          />

          <SummaryCard
            title="Matched Payments"
            value={summary.MATCHED || 0}
            icon={<CheckCircle size={22} />}
            color="bg-emerald-500/15 text-emerald-400"
          />

          <SummaryCard
            title="Unpaid Invoices"
            value={summary.UNPAID || 0}
            icon={<Clock size={22} />}
            color="bg-amber-500/15 text-amber-400"
          />

          <SummaryCard
            title="Mismatches"
            value={summary.MISMATCH || 0}
            icon={<AlertTriangle size={22} />}
            color="bg-red-500/15 text-red-400"
          />
        </div>
      )}

      <div className="mt-8">
        <ReconciliationChart summary = {summary} />
      </div>

      <div className="mt-8">
        <RecentActivity />
      </div>
    </div>
  );
};

export default Dashboard;
