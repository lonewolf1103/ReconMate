import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../Services/api";

const SessionDetails = () => {
  const { sessionId } = useParams();

  const [sessionData, setSessionData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchSession = async () => {
      try {
        const response = await api.get(`/results?session_id=${sessionId}`);
        setSessionData(response.data);
      } catch (error) {
        setError(
          error.response?.data?.detail || "Failed to fetch the session data",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchSession();
  }, [sessionId]);

  if (loading) {
    return <div className="text-slate-400">Loading session details...</div>;
  }

  if (error) {
    return <div className="text-red-400">{error}</div>;
  }

  if (!sessionData) {
    return <div className="text-slate-400">No session data found.</div>;
  }

  const summary = sessionData.summary;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-white">
          Session #{sessionData.session_id}
        </h1>
        <p className="text-slate-400 mt-2">Historical reconciliation report</p>
      </div>
      {/* summary cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mt-6">
        {Object.entries(summary).map(([status, count]) => (
          <div key={status} className="glass-card p-5 rounded-xl">
            <p className="text-slate-400">{status}</p>
            <h2 className="text-2xl font-bold text-white mt-2">{count}</h2>
          </div>
        ))}
      </div>
      {/* rendering invoices */}
      <div className="mt-8">
        <h2 className="mb-4">Invoice Details</h2>
        <div className="overflow-x-auto">
          <table className="w-full min-w-200 text-left border-collapse">
            <thead className="text-slate-400 text-sm uppercase border-b border-slate-700">
              <tr>
                <th className="px-4 py-3">Invoice ID</th>
                <th className="px-4 py-3">Customer</th>
                <th className="px-4 py-3">Amount</th>
                <th className="px-4 py-3">Paid</th>
                <th className="px-4 py-3">Difference</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-800 text-slate-200">
              {sessionData.invoices.map((invoice) => (
                <tr
                  className="hover:bg-white/5 transition-colors"
                  key={invoice.invoice_id}
                >
                  <td>{invoice.invoice_id}</td>
                  <td>{invoice.customer_name}</td>
                  <td>{invoice.amount}</td>
                  <td>{invoice.paid}</td>
                  <td>{invoice.difference}</td>
                  <td>
                    <span
                      className={`px-3 py-0.5 rounded-full text-xs font-semibold ${
                        invoice.status === "MATCHED"
                          ? "bg-emerald-500/15 text-emerald-400"
                          : invoice.status === "UPAID"
                            ? "bg-amber-500/15 text-amber-400"
                            : invoice.status === "PARTIAL"
                              ? "bg-blue-500/15 text-blue-400"
                              : "bg-red-500/15 text-red-400"
                      }`}
                    >
                      {invoice.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {/* rendering payments */}
      <div className="mt-8">
        <h2 className="text-xl font-semibold text-white mb-4 ">
          Payment Details
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full min-w-225 text-left border-collapse">
            <thead className="text-slate-400 text-sm uppercase border-b border-slate-700">
              <tr>
                <th className="px-4 py-3">Payment ID</th>
                <th className="px-4 py-3">Customer</th>
                <th className="px-4 py-3">Amount</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Linked Invoice</th>
                <th className="px-4 py-3">Review</th>
                <th className="px-4 py-3">Duplicate</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 text-slate-200">
              {sessionData.payments.map((payment) => (
                <tr
                  className="hover:bg-white/5 transition-colors"
                  key={payment.payment_id}
                >
                  <td>{payment.payment_id}</td>
                  <td>{payment.customer_name}</td>
                  <td>{payment.amount}</td>
                  <td>{payment.payment_date}</td>
                  <td>{payment.linked_invoice}</td>
                  <td>
                    {payment.needs_review === 1 ? (
                      <span className="px-3 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-400">
                        Review Required
                      </span>
                    ) : (
                      <span className="text-slate-400">Clear</span>
                    )}
                  </td>
                  <td>{payment.is_duplicate === 1 ? (
                  <span className="px-3 py-0.5 rounded-full text-xs font-semibold bg-red-500/15 text-red-400">
                    Duplicate
                  </span>
                  ) :(
                    <span className="text-slate-400">No</span>
                  )
                  }</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default SessionDetails;
