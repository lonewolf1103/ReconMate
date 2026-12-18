import { useEffect, useState } from "react";
import api from "../Services/api";
import { useLocation } from "react-router-dom";

const Header = () => {
  const location = useLocation();
  const currentPath = location.pathname;

  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    const checkBackend = async () => {
      try {
        await api.get("/health");
        setIsConnected(true);
      } catch {
        setIsConnected(false);
      }
    };

    checkBackend();
  }, []);

  const pageTitles = {
    "/": "Financial Overview",
    "/upload": "Upload Files",
    "/invoices": "Invoices",
    "/payments": "Payments",
    "/assistant": "AI Assistant",
  };

  const pageDescriptions = {
  "/": "Monitor your reconciliation activity.",
  "/upload": "Upload your invoice and payment files.",
  "/invoices": "Review and manage your invoices.",
  "/payments": "Track and inspect payment records.",
  "/assistant": "Ask questions about your reconciliation data.",
};

  const pageTitle = pageTitles[currentPath] || "ReconMate"
  const pageDescription = pageDescriptions[currentPath] || "Welcome to ReconMate"
  return (
    <header className="sticky top-0 z-20 bg-[#071426]/80 backdrop-blur-xl">
      <div className="flex items-center justify-between px-8 py-5 border-b border-slate-700/40">
        {/* left side */}
        <div>
          <h2 className="text-xl font-semibold text-white">
            {pageTitle}
          </h2>
          <p className="text-sm text-slate-400">
            {pageDescription}
          </p>
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span
              className={`h-2.5 w-2.5 rounded-full ${
                isConnected ? "bg-emerald-400" : "bg-red-400"
              }`}
            />

            <span className="text-sm text-slate-400">
              {isConnected ? "Backend Connected" : "Backend Disconnected"}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
