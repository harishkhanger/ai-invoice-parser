# AI Invoice Parser

Extract structured JSON from invoice/receipt PDFs using **open-source AI models**, served as a small **two-service distributed system** and runnable with a single `docker compose up`.

```
                  ┌──────────────────────────┐        ┌────────────────────────────┐        ┌─────────────────┐
  Client  ──PDF──▶│  Gateway (Java/Spring)   │ ─HTTP─▶│  ML Service (Python/FastAPI)│ ─HTTP─▶│  Ollama (LLM)   │
  (curl/UI)       │  • upload + validation   │        │  • PDF text extraction      │        │  llama3.2 (open)│
                  │  • orchestration         │◀─JSON──│  • OCR fallback (Tesseract) │◀─JSON──│                 │
                  └──────────────────────────┘        │  • LLM → structured JSON    │        └─────────────────┘
                                                       └────────────────────────────┘
```

## Why this design

- **Polyglot microservices** — a Java/Spring Boot REST gateway in front of a Python ML worker, communicating over HTTP. Mirrors real production splits (the API tier shouldn't carry the ML runtime).
- **Open-source, no API keys** — the LLM runs locally via [Ollama](https://ollama.com) inside Docker, so anyone can run it on a laptop (no GPU required for the small model).
- **One command to run** — `docker compose up` builds both services and pulls the model.

## What it extracts

Running the bundled [`samples/sample-invoice.pdf`](samples/sample-invoice.pdf) through the pipeline yields:

```json
{
  "vendor": "ACME Corp",
  "invoice_number": "INV-2024-0042",
  "invoice_date": "2024-03-15",
  "currency": "USD",
  "line_items": [
    { "description": "Widget A", "quantity": 2, "unit_price": 19.99, "amount": 39.98 },
    { "description": "Widget B - premium finish", "quantity": 1, "unit_price": 49.50, "amount": 49.50 },
    { "description": "On-site installation (hourly)", "quantity": 3, "unit_price": 35.00, "amount": 105.00 }
  ],
  "subtotal": 194.48,
  "tax": 16.05,
  "total": 210.53
}
```

The gateway wraps this in `{ "invoice": …, "extraction_method": "text", "model": "…", "char_count": … }`. Exact field values depend on the local model — small models may occasionally miss or misread a field.

## Quick start

```bash
docker compose up --build          # first run pulls the model (a few minutes)
```

Then open **http://localhost:8080** in a browser — a small web app welcomes you, lets you
**upload a PDF** (or download the bundled sample), and renders the extracted fields, line
items and totals. No terminal required.

Prefer the command line?

```bash
curl -F "file=@samples/sample-invoice.pdf" http://localhost:8080/api/invoices | jq
```

- Web UI: http://localhost:8080  (upload & parse in the browser)
- Gateway API: `POST /api/invoices`  (Swagger UI at `/swagger-ui.html`)
- ML service: http://localhost:8000  (docs at `/docs`)

## Tech stack

| Layer | Tech |
|-------|------|
| API gateway | Java 17, Spring Boot 3, Spring Web |
| ML service | Python 3.11, FastAPI, PyMuPDF, Tesseract (OCR), httpx |
| Model | Ollama + Llama 3.2 (3B) — open-source, local |
| Packaging | Docker, Docker Compose |

## Project layout

```
ai-invoice-parser/
├── docker-compose.yml
├── gateway/        # Spring Boot REST API + static web UI (served at /)
├── ml-service/     # FastAPI extraction pipeline
└── samples/        # sample-invoice.pdf for the quick-start demo
```

## Status

Working end-to-end — upload a PDF via the web UI or API and get structured JSON back.
Extraction quality depends on the local 3B model and is still being refined.

---
Built by Harish Gola.
