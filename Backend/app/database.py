import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).resolve().parents[1] / "reconmate.db"

def get_connection():
    return sqlite3.connect(DB_PATH)



def init_db():
    conn = get_connection()
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "created_at TEXT NOT NULL)"
        )
        conn.commit()
    finally:
        conn.close()



def save_session(result, flagged):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO sessions (created_at) VALUES (?)",
            (datetime.now(timezone.utc).isoformat(),),
        )
        session_id = cursor.lastrowid

        for name, df in (("invoice_results", result), ("payment_results", flagged)):
            table = df.copy()
            for column in table.columns:
                if pd.api.types.is_datetime64_any_dtype(table[column]):
                    table[column] = table[column].dt.strftime("%Y-%m-%d")
            table.insert(0, "session_id", session_id)
            table.to_sql(name, conn, if_exists="append", index=False)

        conn.commit()
        return session_id
    finally:
        conn.close()



def get_latest_session_id():
    conn = get_connection()
    try:
        row = conn.execute("SELECT MAX(id) FROM sessions").fetchone()
        return row[0]
    finally:
        conn.close()


def get_session_history():
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                s.id,
                s.created_at,
                (SELECT COUNT(*) FROM invoice_results
                 WHERE session_id = s.id) AS invoice_count,
                (SELECT COUNT(*) FROM payment_results
                 WHERE session_id = s.id) AS payment_count,
                (SELECT COUNT(*) FROM invoice_results
                 WHERE session_id = s.id AND status = 'MATCHED')
                 AS matched_count
            FROM sessions s
            ORDER BY s.id DESC
            """
        ).fetchall()

        return rows
    finally:
        conn.close()


def get_summary(session_id):
    conn = get_connection()
    try:
        rows = conn.execute(
             "SELECT status, COUNT(*) FROM invoice_results "
            "WHERE session_id = ? GROUP BY status",
            (session_id,),
        ).fetchall()
        return dict(rows)
    finally:
        conn.close()



def session_exists(session_id):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT 1 FROM sessions WHERE id = ?",
            (session_id,)
        ).fetchone()
        if rows:
            return True
        else:
            return False
    finally:
        conn.close()



def get_unmatched_invoices(session_id):
    conn = get_connection()
    try:
        return pd.read_sql_query(
             "SELECT * FROM invoice_results "
            "WHERE session_id = ? AND status != 'MATCHED' "
            "ORDER BY invoice_id",
            conn,
            params=(session_id,),
        )
    finally:
        conn.close()



def get_duplicate_payments(session_id):
    conn = get_connection()
    try:
        return pd.read_sql_query(
             "SELECT * FROM payment_results "
            "WHERE session_id = ? AND is_duplicate = 1 "
            "ORDER BY payment_id",
            conn,
            params=(session_id,),
        )
    finally:
        conn.close()



def get_transaction(session_id, transaction_id):
    conn = get_connection()
    try:
        direct = pd.read_sql_query(
            "SELECT linked_invoice FROM payment_results "
            "WHERE session_id = ? AND payment_id = ?",
            conn,
            params=(session_id, transaction_id),
        )
        invoice_ids = [transaction_id] + direct["linked_invoice"].dropna().tolist()
        marks = ",".join("?" * len(invoice_ids))

        invoice = pd.read_sql_query(
            f"SELECT * FROM invoice_results "
            f"WHERE session_id = ? AND invoice_id IN ({marks})",
            conn,
            params=[session_id, *invoice_ids],
        )
        payments = pd.read_sql_query(
            f"SELECT * FROM payment_results "
            f"WHERE session_id = ? AND (payment_id = ? OR linked_invoice IN ({marks}))",
            conn,
            params=[session_id, transaction_id, *invoice_ids],
        )
        return invoice, payments
    finally:
        conn.close()



def get_outstanding_totals(session_id):
    conn = get_connection()
    try:
        row = conn.execute(
             "SELECT "
            "COALESCE(SUM(CASE WHEN difference > 0 THEN difference ELSE 0 END), 0), "
            "COALESCE(SUM(CASE WHEN difference < 0 THEN -difference ELSE 0 END), 0) "
            "FROM invoice_results "
            "WHERE session_id = ? AND status != 'MATCHED'",
            (session_id,),
        ).fetchone()
        return {"total_still_owed": row[0], "total_overpaid": row[1]}
    finally:
        conn.close()




def get_all_results(session_id):
    conn = get_connection()
    try:
        invoices = pd.read_sql_query(
             "SELECT * FROM invoice_results WHERE session_id = ? ORDER BY invoice_id",
             conn,
             params=(session_id,)
        )
        payments = pd.read_sql_query(
             "SELECT * FROM payment_results WHERE session_id = ? ORDER BY payment_id",
             conn,
             params=(session_id,)
        )
        return invoices,payments
    finally:
        conn.close()




