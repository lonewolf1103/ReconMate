from fastapi import FastAPI,UploadFile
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


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/upload/invoices")
def upload_invoices(file: UploadFile):
    df = pd.read_csv(file.file)
    return{
        "columns": df.columns.tolist(),
        "rows": len(df)
    }
