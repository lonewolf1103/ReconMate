import React from "react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";

const ReconciliationChart = ({summary}) => {
  const data = [
    { name: "Matched", value: summary.MATCHED || 0, color: "#34d399" },
    { name: "Unpaid", value: summary.UNPAID || 0, color: "#fbbf24" },
    { name: "Partial", value: summary.PARTIAL || 0, color: "#60a5fa" },
    { name: "Mismatch", value: summary.MISMATCH || 0, color: "#f87171" },
  ];

const totalTransactions = data.reduce((total,item)=> total + item.value, 0)

  return (
    <div className="glass-panel p-6">
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-white">
          Reconciliation Status
        </h3>
        <p className="text-sm text-slate-400">
          Breakdown of your latest reconciliation
        </p>
      </div>
      <div className="h-72 w-full relative">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              innerRadius={70}
              outerRadius={105}
              paddingAngle={4}
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
              ))}
            </Pie>

            <Tooltip
              contentStyle={{
                backgroundColor: "#0B1B32",
                border: "1px solid rgba(148,163,184,0.2)",
                borderRadius: "12px",
                color: "#f1f5f9",
              }}
              itemStyle={{ color: "#f1f5f9" }}
            />
          </PieChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
            <span className="text-3xl font-bold text-white">
                {totalTransactions}
            </span>
            <span className="text-xs text-slate-400">
                Total Records
            </span>
        </div>
      </div>
    </div>
  );
};

export default ReconciliationChart;
