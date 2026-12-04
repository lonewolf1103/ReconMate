from pathlib import Path

import pandas as pd

from app.reconciliation import reconcile

DATA = Path(__file__).resolve().parents[2] / "Sample_Data"


def load_sample():
    invoices = pd.read_csv(DATA / "invoices.csv")
    payments = pd.read_csv(DATA / "payments.csv")
    return reconcile(invoices, payments)


def test_invoice_statuses_match_answer_key():
    result, _ = load_sample()
    statuses = dict(zip(result["invoice_id"], result["status"]))
    assert statuses == {
        "INV-1001": "MATCHED",
        "INV-1002": "MATCHED",
        "INV-1003": "MATCHED",
        "INV-1004": "MATCHED",
        "INV-1005": "UNPAID",
        "INV-1006": "PARTIAL",
        "INV-1007": "MISMATCH",
        "INV-1008": "MATCHED",
        "INV-1009": "MATCHED",
    }


def test_only_pay_5008_is_duplicate():
    _, flagged = load_sample()
    duplicates = flagged.loc[flagged["is_duplicate"], "payment_id"].tolist()
    assert duplicates == ["PAY-5008"]


def test_only_pay_5009_needs_review():
    _, flagged = load_sample()
    review = flagged.loc[flagged["needs_review"], "payment_id"].tolist()
    assert review == ["PAY-5009"]


def test_blank_reference_payments_are_not_duplicates():
    invoices = pd.read_csv(DATA / "invoices.csv")
    payments = pd.DataFrame({
        "payment_id": ["X1", "X2"],
        "invoice_ref": [None, None],
        "customer_name": ["Nobody Ltd", "Nobody Ltd"],
        "payment_date": ["2026-11-01", "2026-11-02"],
        "amount": [500, 500],
    })
    _, flagged = reconcile(invoices, payments)
    assert not flagged["is_duplicate"].any()


def test_overpayment_is_mismatch():
    invoices = pd.read_csv(DATA / "invoices.csv")
    payments = pd.DataFrame({
        "payment_id": ["P1"],
        "invoice_ref": ["INV-1001"],
        "customer_name": ["Acme Ltd"],
        "payment_date": ["2026-11-01"],
        "amount": [26000],
    })
    result, _ = reconcile(invoices, payments)
    status = result.loc[result["invoice_id"] == "INV-1001", "status"].iloc[0]
    assert status == "MISMATCH"