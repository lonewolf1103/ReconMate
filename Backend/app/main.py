from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from app.reconciliation import reconcile
from app.database import (
    init_db,
    save_session,
    get_latest_session_id,
    get_summary,
    get_unmatched_invoices,
    get_all_results,
    get_session_history,
    session_exists
)
from app.utils import to_json_records
from pydantic import Field, BaseModel
from app.agent import ask_agent
from app.agent import ollama_is_running

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
init_db()


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    session_id: int | None = None


def validate_dataframe(df, required_columns, id_column, date_columns):
    missing = set(required_columns) - set(df.columns)
    if missing:
        raise HTTPException(
            status_code=400, detail=f"missing columns: {sorted(missing)}"
        )

    for column in [id_column, "customer_name"]:
        blank_mask = df[column].fillna("").astype(str).str.strip() == ""
        if blank_mask.any():
            rows = (df.index[blank_mask] + 2).tolist()
            raise HTTPException(
                status_code=400,
                detail=f"blank values in '{column}' at CSV lines: {rows}",
            )

    ids = df[id_column]
    if ids.duplicated().any():
        repeated = ids[ids.duplicated()].unique().tolist()
        raise HTTPException(
            status_code=400, detail=f"repeated IDs in: '{id_column}': {repeated}"
        )

    amounts = pd.to_numeric(df["amount"], errors="coerce")
    bad_mask = amounts.isna()

    if bad_mask.any():
        bad_ids = df.loc[bad_mask, id_column].tolist()
        raise HTTPException(
            status_code=400,
            detail=f"{int(bad_mask.sum())} rows have invalid amounts: {bad_ids}",
        )

    for column in date_columns:
        dates = pd.to_datetime(df[column], errors="coerce")
        bad_mask = dates.isna()

        if bad_mask.any():
            bad_ids = df.loc[bad_mask, id_column].tolist()
            raise HTTPException(
                status_code=400,
                detail=f"{int(bad_mask.sum())} invalid dates in: '{column}': {bad_ids}",
            )
        df[column] = dates

    df["amount"] = amounts
    df["customer_key"] = (
        df["customer_name"].str.strip().str.lower().str.replace(r"\s+", " ", regex=True)
    )
    return df


def read_csv_file(file):
    try:
        df = pd.read_csv(file.file)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
        raise HTTPException(status_code=400, detail="Could not read file as csv")

    return df


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/upload/invoices")
def upload_invoices(file: UploadFile):
    df = read_csv_file(file)
    df = validate_dataframe(
        df,
        ["invoice_id", "customer_name", "invoice_date", "due_date", "amount"],
        "invoice_id",
        ["invoice_date", "due_date"],
    )
    return {"columns": df.columns.tolist(), "rows": len(df)}


@app.post("/upload/payments")
def upload_payment(file: UploadFile):
    df = read_csv_file(file)
    df = validate_dataframe(
        df,
        ["payment_id", "invoice_ref", "customer_name", "payment_date", "amount"],
        "payment_id",
        ["payment_date"],
    )
    return {"columns": df.columns.tolist(), "rows": len(df)}


@app.post("/reconcile")
def reconcile_files(invoices_file: UploadFile, payments_file: UploadFile):
    invoices = read_csv_file(invoices_file)
    invoices = validate_dataframe(
        invoices,
        ["invoice_id", "customer_name", "invoice_date", "due_date", "amount"],
        "invoice_id",
        ["invoice_date", "due_date"],
    )

    payments = read_csv_file(payments_file)
    payments = validate_dataframe(
        payments,
        ["payment_id", "invoice_ref", "customer_name", "payment_date", "amount"],
        "payment_id",
        ["payment_date"],
    )

    result, flagged = reconcile(invoices, payments)
    session_id = save_session(result, flagged)

    return {
        "session_id": session_id,
        "summary": result["status"].value_counts().to_dict(),
        "invoices": to_json_records(result),
        "payments": to_json_records(flagged),
    }


@app.get("/summary")
def summary():
    session_id = get_latest_session_id()
    if session_id is None:
        raise HTTPException(status_code=404, detail="No reconciliation run yet")
    return {"session_id": session_id, "summary": get_summary(session_id)}


@app.get("/invoices/unmatched")
def unmatched():
    session_id = get_latest_session_id()
    if session_id is None:
        raise HTTPException(status_code=404, detail="No reconciliation run yet")
    return {
        "session_id": session_id,
        "invoices": to_json_records(get_unmatched_invoices(session_id)),
    }


@app.post("/ask")
def ask(request: AskRequest):
    if not ollama_is_running():
        raise HTTPException(
            status_code=503,
            detail="The AI model is not available. Start Ollama and try again",
        )

    if request.session_id is not None and not session_exists(request.session_id):
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )
    return ask_agent(request.question, request.session_id)


@app.get("/results")
def results(session_id: int | None = None):
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        raise HTTPException(status_code=404, detail="No reconciliation run yet")
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )
    invoices, payments = get_all_results(session_id)
    return {
        "session_id": session_id,
        "summary": get_summary(session_id),
        "invoices": to_json_records(invoices),
        "payments": to_json_records(payments),
    }


@app.get("/sessions")
def sessions():
    history = get_session_history()

    return {
        "sessions": [
            {
                "session_id": row[0],
                "created_at": row[1],
                "invoice_count": row[2],
                "payment_count": row[3],
                "matched_count": row[4],
            }
            for row in history
        ]
    }
