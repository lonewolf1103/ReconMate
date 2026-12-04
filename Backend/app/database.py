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



def save_session(result,flagged):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO sessions (created_at) VALUES (?)",
            (datetime.now(timezone.utc).isoformat(),),
        )
        session_id = cursor.lastrowid

        for name,df in (("invoice_results", result), ("payment_results", flagged)):
            table = df.copy()
            for column in table.columns:
                if pd.api.types.is_datetime64_any_dtype(table[column]):
                    table[column] = table[column].dt.strftime("%Y-%m-%d")
                table.insert(0,"session_id", session_id)
                table.to_sql(name,conn,if_exists="append", index=False)

            conn.commit()
            return session_id
    finally:
        conn.close()
