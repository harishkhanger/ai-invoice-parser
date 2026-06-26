"""PDF text extraction with an OCR fallback for scanned documents.

Strategy:
1. Try to pull the embedded text layer with PyMuPDF (fast, accurate for digital PDFs).
2. If a page has little/no text, it's likely a scan -> rasterize it and run Tesseract OCR.
"""
import io
import fitz  # PyMuPDF
import pytesseract
from PIL import Image

# If a page yields fewer than this many characters from its text layer,
# we treat it as a scan and fall back to OCR.
MIN_TEXT_CHARS_PER_PAGE = 20


def extract_text(pdf_bytes: bytes) -> tuple[str, str]:
    """Return (text, method) where method is 'text' or 'ocr'."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    parts: list[str] = []
    used_ocr = False

    for page in doc:
        text = page.get_text("text").strip()
        if len(text) >= MIN_TEXT_CHARS_PER_PAGE:
            parts.append(text)
        else:
            used_ocr = True
            parts.append(_ocr_page(page))

    doc.close()
    method = "ocr" if used_ocr else "text"
    return "\n\n".join(p for p in parts if p), method


def _ocr_page(page: "fitz.Page") -> str:
    """Rasterize a page at 2x and OCR it."""
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    return pytesseract.image_to_string(img).strip()
