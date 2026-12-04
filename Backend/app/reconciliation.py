from rapidfuzz import fuzz
import pandas as pd
TOLERANCE = 1
MISMATCH_LIMIT = 0.10
NAME_THRESHOLD = 85


def add_paid_column(invoices, payments):
    linked = payments[payments["linked_invoice"].notna()]
    totals = linked.groupby("linked_invoice")["amount"].sum()

    result = invoices.copy()
    result["paid"] = result["invoice_id"].map(totals).fillna(0)
    return result




def flag_duplicates(payments):
    result = payments.copy()
    result = result.sort_values("payment_date")
    result["is_duplicate"] = (
    result.duplicated(subset=["linked_invoice", "amount"])
    & result["linked_invoice"].notna()
    )
    return result




def get_status(amount,paid):
    if paid == 0:
        return "UNPAID"
    if abs(amount - paid) <= TOLERANCE:
        return "MATCHED"
    if paid > amount:
        return "MISMATCH"
    shortfall = (amount - paid) / amount
    if shortfall <=  MISMATCH_LIMIT:
        return "MISMATCH"
    return "PARTIAL"




def add_status_column(invoices_with_paid):
    result = invoices_with_paid.copy()
    result["difference"] = result["amount"] - result["paid"]
    result["status"] = [
        get_status(a,p) for a, p in zip(result["amount"],result["paid"])
    ]
    return result




def clean_name(name):
    return " ".join(str(name).lower().split())



def link_payments(invoices,payments):
    result = payments.copy()
    known_ids = set(invoices["invoice_id"])

    result["linked_invoice"] = result["invoice_ref"].where(
        result["invoice_ref"].isin(known_ids)
    )
    result["needs_review"] = False

    for i,payment in result.iterrows():
        if pd.notna(result.loc[i,"linked_invoice"]):
            continue

        result.loc[i, "needs_review"] = True
        matches = []
        for _,invoice in invoices.iterrows():
            same_amount = abs(invoice["amount"] - payment["amount"]) <= TOLERANCE
            score = fuzz.ratio(
                clean_name(payment["customer_name"]),
                clean_name(invoice["customer_name"]),
            )
            if same_amount and score >= NAME_THRESHOLD:
                matches.append(invoice["invoice_id"])

        if len(matches) == 1:
            result.loc[i,"linked_invoice"] = matches[0]

    return result



def reconcile(invoices,payments):
    linked = link_payments(invoices,payments)
    flagged = flag_duplicates(linked)
    clean_payments = flagged[~flagged["is_duplicate"]]
    result = add_paid_column(invoices,clean_payments)
    result = add_status_column(result)
    return result,flagged

