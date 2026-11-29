from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
