"""FastAPI ML service: PDF -> structured invoice JSON."""
import os
from fastapi import FastAPI, UploadFile, File, HTTPException

from .extract import extract_text
from .llm import extract_invoice, MODEL
from .schema import ParseResponse

app = FastAPI(title="Invoice ML Service", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.post("/parse", response_model=ParseResponse)
async def parse(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Empty file.")

    text, method = extract_text(pdf_bytes)
    if not text.strip():
        raise HTTPException(status_code=422, detail="Could not extract any text from the PDF.")

    try:
        invoice = await extract_invoice(text)
    except Exception as e:  # noqa: BLE001 - surface model/parse errors to the caller
        raise HTTPException(status_code=502, detail=f"Model extraction failed: {e}")

    return ParseResponse(
        invoice=invoice,
        extraction_method=method,
        model=MODEL,
        char_count=len(text),
    )
