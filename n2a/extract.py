"""Text extraction from PDFs, images and text files."""
import io
import re

import pymupdf as fitz
from PIL import Image

from . import ai

MAX_PAGES = 15
MIN_TEXT_CHARS = 40


class ExtractionError(Exception):
    pass


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
    return text.strip()


def _ocr_image_bytes(img_bytes: bytes, mime: str = "image/png") -> tuple[str, str]:
    """OCR an image. Prefers Groq vision model; falls back to local Tesseract if installed."""
    if ai.is_configured():
        return ai.ocr_image(img_bytes, mime), "Groq vision OCR"
    try:
        import pytesseract
        return pytesseract.image_to_string(Image.open(io.BytesIO(img_bytes))), "Tesseract OCR"
    except Exception:
        raise ExtractionError(
            "Image OCR needs either a GROQ_API_KEY (vision model) or Tesseract installed. "
            "Upload a text-based PDF, or paste the notice text instead."
        )


def extract(file_bytes: bytes, filename: str) -> tuple[str, str]:
    """Return (text, method). Raises ExtractionError with a user-friendly message."""
    name = filename.lower()
    if not file_bytes:
        raise ExtractionError("The file is empty.")

    if name.endswith(".pdf"):
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
        except Exception:
            raise ExtractionError("This file could not be opened as a PDF. It may be corrupted or password protected.")
        if doc.needs_pass:
            raise ExtractionError("This PDF is password protected. Please upload an unlocked copy.")
        pages = [doc[i] for i in range(min(len(doc), MAX_PAGES))]
        text = clean_text("\n\n".join(p.get_text("text") for p in pages))
        if len(text) >= MIN_TEXT_CHARS:
            return text, f"PyMuPDF text layer ({len(pages)} page{'s' if len(pages) != 1 else ''})"
        # Scanned PDF: render pages and OCR them
        parts, method = [], "OCR"
        for p in pages[:5]:
            png = p.get_pixmap(dpi=170).tobytes("png")
            t, method = _ocr_image_bytes(png)
            parts.append(t)
        text = clean_text("\n\n".join(parts))
        if len(text) < MIN_TEXT_CHARS:
            raise ExtractionError("No readable text was found in this PDF.")
        return text, f"Scanned PDF → {method}"

    if name.endswith((".png", ".jpg", ".jpeg", ".webp")):
        try:
            img = Image.open(io.BytesIO(file_bytes))
            img.verify()
            img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        except Exception:
            raise ExtractionError("This image could not be read. Please upload a valid PNG or JPG.")
        img.thumbnail((2000, 2000))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        text, method = _ocr_image_bytes(buf.getvalue(), "image/jpeg")
        text = clean_text(text)
        if len(text) < MIN_TEXT_CHARS:
            raise ExtractionError("No readable text was found in this image.")
        return text, method

    if name.endswith((".txt", ".md")):
        try:
            text = clean_text(file_bytes.decode("utf-8"))
        except UnicodeDecodeError:
            text = clean_text(file_bytes.decode("latin-1", errors="ignore"))
        if len(text) < MIN_TEXT_CHARS:
            raise ExtractionError("The text file is too short to be a notice.")
        return text, "Plain text"

    raise ExtractionError("Unsupported file type. Please upload a PDF, PNG, JPG or TXT file.")


def make_sample_pdf(text: str) -> bytes:
    """Render notice text into a simple PDF (used for the downloadable sample notice)."""
    for a, b in {"–": "-", "—": "-", "’": "'", "‘": "'", "“": '"', "”": '"', "₹": "Rs."}.items():
        text = text.replace(a, b)
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    rect = fitz.Rect(56, 56, 539, 800)
    page.insert_textbox(rect, text, fontsize=10.5, fontname="helv", lineheight=1.35)
    out = doc.tobytes()
    doc.close()
    return out
