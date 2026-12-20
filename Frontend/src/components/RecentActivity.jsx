import React from "react";

const RecentActivity = () => {
  const activities = [
    {
      id: "REC-001",
      date: "Dec 18, 2026",
      invoices: 9,
      payments: 9,
      matched: 6,
      status: "Completed",
    },
    {
      id: "REC-002",
      date: "Dec 17, 2026",
      invoices: 15,
      payments: 14,
      matched: 12,
      status: "Completed",
    },
  ];

  return (
    <div className="glass-panel p-6 mt-8">
      {/* heading section */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-white">Recent Activity</h3>
        <p className="text-sm text-slate-400">
          Your latest reconciliation sessions
        </p>
      </div>

      {/* table header */}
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
            {activities.map((activity)=>(
                <tr key={activity.id} className="text-slate-300 hover:bg-white/5 transition-colors">
                    <td className="py-4 font-medium text-blue-400">{activity.id}</td>
                    <td className="py-4">{activity.date}</td>
                    <td className="py-4">{activity.invoices}</td>
                    <td className="py-4">{activity.payments}</td>
                    <td className="py-4 text-emerald-400">{activity.matched}</td>
                    <td className="py-4">
                        <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-xs text-emerald-400">
                            {activity.status}
                        </span>
                    </td>
                </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default RecentActivity;
