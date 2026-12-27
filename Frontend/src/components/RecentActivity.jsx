import React, { useEffect, useState } from "react";
import api from "../Services/api";
import {useNavigate} from "react-router-dom"

const RecentActivity = () => {

  const navigate = useNavigate()

  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const response = await api.get("/sessions");
        setActivities(response.data.sessions);
      } catch (error) {
        setError(
          error.response?.data?.detail || "Failed to fetch the activities",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  return (
    <div className="glass-panel p-6 mt-8">
      {/* heading section */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-white">Recent Activity</h3>
        <p className="text-sm text-slate-400">
          Your latest reconciliation sessions
        </p>
      </div>

      {loading && <p className="text-slate-400">Loading recent activity...</p>}

      {error && <p className="text-red-400">{error}</p>}

      {!loading && !error && activities.length === 0 && (
        <p className="text-slate-400">No reconciliation history found</p>
      )}

      {/* table header */}
      {!loading && !error && activities.length > 0 && (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-slate-400 border-b border-slate-700/50">
              <tr>
                <th> Session ID</th>
                <th> Date </th>
                <th> Invoices </th>
                <th> Payments </th>
                <th> Matched </th>
                <th> Status </th>
              </tr>
            </thead>

            {/* render activities */}
            <tbody className="divide-y divide-slate-700/40">
              {activities.map((activity) => (
                <tr
                onClick={()=> navigate(`/sessions/${activity.session_id}`)}
                  key={activity.session_id}
                  className="text-slate-300 hover:bg-white/5 transition-colors cursor-pointer"
                >
                  <td className="py-4 font-medium text-blue-400">
                    {activity.session_id}
                  </td>
                  <td className="py-4">
                    {new Date(activity.created_at).toLocaleDateString()}
                  </td>
                  <td className="py-4">{activity.invoice_count}</td>
                  <td className="py-4">{activity.payment_count}</td>
                  <td className="py-4 text-emerald-400">
                    {activity.matched_count}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default RecentActivity;
