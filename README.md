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

```json
{
  "vendor": "ACME Corp",
  "invoice_number": "INV-2024-0042",
  "invoice_date": "2024-03-15",
  "currency": "USD",
  "line_items": [
    { "description": "Widget A", "quantity": 2, "unit_price": 19.99, "amount": 39.98 }
  ],
  "subtotal": 39.98,
  "tax": 3.20,
  "total": 43.18
}
```

## Quick start

```bash
docker compose up --build          # first run pulls the model (a few minutes)

# in another terminal:
curl -F "file=@samples/sample-invoice.pdf" http://localhost:8080/api/invoices | jq
```

- Gateway: http://localhost:8080  (Swagger UI at `/swagger-ui.html`)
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
├── gateway/        # Spring Boot REST API
└── ml-service/     # FastAPI extraction pipeline
```

## Status

Scaffold complete — services wired end-to-end. Extraction pipeline being refined.

---
Built by Harish Gola.
