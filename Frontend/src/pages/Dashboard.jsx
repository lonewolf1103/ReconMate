import SummaryCard from "../components/SummaryCard";
import {
  FileText,
  CheckCircle,
  Clock,
  AlertTriangle
} from "lucide-react"

const Dashboard = () => {
  return (
    <div>
      <div>
        <h1>Financial Overview</h1>
        <p>Monitor your reconciliation activity</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5 mt-8">
        <SummaryCard
          title= "Total Invoices"
          value= "120"
          icon={<FileText size={22} />}
          color= "bg-blue-500/15 text-blue-400"
        />
      </div>
    </div>
  );
};

export default Dashboard;
