import RecentActivity from "../components/RecentActivity";
import ReconciliationChart from "../components/ReconciliationChart";
import SummaryCard from "../components/SummaryCard";
import { FileText, CheckCircle, Clock, AlertTriangle } from "lucide-react";

const Dashboard = () => {
  return (
    <div>
      <div>
        <h1>Financial Overview</h1>
        <p>Monitor your reconciliation activity</p>
      </div>
      {/* Summary Cards Grid Container */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5 mt-8">
        <SummaryCard
          title="Total Invoices"
          value="120"
          icon={<FileText size={22} />}
          color="bg-blue-500/15 text-blue-400"
        />

        <SummaryCard
          title="Matched Payments"
          value="85"
          icon={<CheckCircle size={22} />}
          color="bg-emerald-500/15 text-emerald-400"
        />

        <SummaryCard
          title="Unpaid Invoices"
          value="12"
          icon={<Clock size={22} />}
          color="bg-amber-500/15 text-amber-400"
        />

        <SummaryCard
          title="Mismatches"
          value="3"
          icon={<AlertTriangle size={22} />}
          color="bg-red-500/15 text-red-400"
        />
      </div>

      <div className="mt-8">
        <ReconciliationChart/>
      </div>

      <div className="mt-8">
        <RecentActivity/>
      </div>
    </div>
  );
};

export default Dashboard;
