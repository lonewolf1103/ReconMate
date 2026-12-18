import React from "react";

const SummaryCard = ({ title, value, icon, color }) => {
  return (
      <div className="glass-panel p-5 flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <p className="text-sm font-medium text-slate-400">{title}</p>
          <div className={`rounded-xl p-3 ${color}`}>{icon}</div>
        </div>
        <div>
            <h3 className="text-3xl font-bold text-white">
                {value}
            </h3>
        </div>
      </div>
  );
};

export default SummaryCard;
