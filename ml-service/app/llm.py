"""Turn raw invoice text into structured JSON using a local open LLM via Ollama."""
import json
import os
import httpx
from .schema import Invoice

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL = os.getenv("MODEL", "llama3.2:3b")

SYSTEM_PROMPT = (
    "You are an precise invoice data extractor. You are given the raw text of an "
    "invoice or receipt. Extract the fields and respond with ONLY a JSON object "
    "matching this shape (use null when a field is not present, numbers without "
    "currency symbols):\n"
    '{\n'
    '  "vendor": string|null,\n'
    '  "invoice_number": string|null,\n'
    '  "invoice_date": "YYYY-MM-DD"|null,\n'
    '  "currency": string|null,\n'
    '  "line_items": [{"description": string, "quantity": number, "unit_price": number, "amount": number}],\n'
    '  "subtotal": number|null,\n'
    '  "tax": number|null,\n'
    '  "total": number|null\n'
    '}\n'
    "Do not include any commentary, markdown, or code fences."
)


async def extract_invoice(text: str) -> Invoice:
    """Call Ollama with JSON mode and validate the result against the Invoice schema."""
    payload = {
        "model": MODEL,
        "format": "json",          # Ollama's structured-output mode
        "stream": False,
        "options": {"temperature": 0},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text[:12000]},  # keep prompt bounded
        ],
    }
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(f"{OLLAMA_URL}/api/chat", json=payload)
        resp.raise_for_status()
        content = resp.json()["message"]["content"]

    data = json.loads(content)
    return Invoice.model_validate(data)
