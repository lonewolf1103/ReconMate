from langchain_core.tools import tool
from app.database import (
    get_latest_session_id,
    get_summary,
    get_unmatched_invoices,
    get_duplicate_payments,
    get_transaction,
    get_outstanding_totals
)
from app.utils import to_json_records
from app.rag import search_policies


NO_RUN = {"error":"No reconciliation run yet"}

INVOICE_COLUMNS = ["invoice_id", "customer_name", "amount", "paid", "difference", "status"]
PAYMENT_COLUMNS = [
    "payment_id", "invoice_ref", "linked_invoice", "customer_name",
    "amount", "payment_date", "is_duplicate", "needs_review",
]


@tool
def get_reconciliation_summary(session_id: int | None = None) -> dict:
    """Get how many invoices are in each status (MATCHED, UNPAID, PARTIAL,
    MISMATCH) for the latest reconciliation run.Returns counts of invoices only, never money amounts."""
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        return NO_RUN
    return {"session_id": session_id, "summary": get_summary(session_id)}


@tool
def get_unmatched_invoices_tool(session_id: int | None = None) -> dict:
    """List every invoice that is NOT fully matched (UNPAID, PARTIAL or MISMATCH)
    with its amount, amount paid, difference and status. Use this to see which
    invoices have problems."""
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        return NO_RUN
    df = get_unmatched_invoices(session_id)
    return {"invoices": to_json_records(df[INVOICE_COLUMNS])}


@tool
def find_duplicate_payments(session_id: int | None = None) -> dict:
    """List payments that were flagged as duplicates, meaning the same invoice was paid more than once with the same account."""
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        return NO_RUN
    df = get_duplicate_payments(session_id)
    return {"duplicate_payments": to_json_records(df[PAYMENT_COLUMNS])}



@tool
def inspect_transaction(transaction_id: str, session_id: int | None = None) -> dict:
    """Show full evidence for ONE invoice or payment. Give an invoice ID like
    INV-1008 or a payment ID like PAY-5009. Returns the invoice (if any) and
    every related payment, including duplicate and needs-review flags."""
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        return NO_RUN
    invoice, payments = get_transaction(session_id, transaction_id.strip().upper())
    if invoice.empty and payments.empty:
        return {"error": f"No transaction found with id {transaction_id}"}
    return {
        "invoice": to_json_records(invoice[INVOICE_COLUMNS]),
        "payments": to_json_records(payments[PAYMENT_COLUMNS]),
    }


@tool
def get_outstanding_amounts(session_id: int | None = None) -> dict:
    """Get the total money still owed across all unpaid, partially paid and
    mismatched invoices (in rupees), and the total overpaid. Use this for any
    question about how much money is owed or outstanding."""
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        return NO_RUN
    return get_outstanding_totals(session_id)



@tool
def search_reconciliation_rules(query: str) -> dict:
    """Search the company's written reconciliation policies and procedures.
    Use this when asked what to do about a case, what the policy or rule is,
    what a threshold or deadline is, or who must approve something. Returns
    policy excerpts with their source file names. It does not return invoice
    or payment data."""
    results = search_policies(query, k=3)
    if not results:
        return {
            "policy_excerpts": [],
            "note": "No relevant policy was found for this question.",
        }
    return {
        "policy_excerpts": [
            {"source": r["source"], "text": r["text"]} for r in results
        ]
    }


ALL_TOOLS = [
    get_reconciliation_summary,
    get_unmatched_invoices_tool,
    find_duplicate_payments,
    inspect_transaction,
    get_outstanding_amounts,
    search_reconciliation_rules
]