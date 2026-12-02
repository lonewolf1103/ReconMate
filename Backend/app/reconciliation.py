import pandas as pd
TOLERANCE = 1
MISMATCH_LIMIT = 0.10


def add_paid_column(invoices, payments):
    linked = payments[payments["invoice_ref"].notna()]
    totals = linked.groupby("invoice_ref")["amount"].sum()

    result = invoices.copy()
    result["paid"] = result["invoice_id"].map(totals).fillna(0)
    return result


def flag_duplicates(payments):
    result = payments.copy()
    result = result.sort_values("payment_date")
    result["is_duplicate"] = (
    result.duplicated(subset=["invoice_ref", "amount"])
    & result["invoice_ref"].notna()
    )
    return result




def get_status(amount,paid):
    if paid == 0:
        return "UNPAID"
    if abs(amount - paid) <= TOLERANCE:
        return "MATCHED"
    if paid > amount:
        return "MISTMATCH"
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


