import pandas as pd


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
