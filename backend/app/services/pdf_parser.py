# app/services/pdf_parser.py
from pathlib import Path
import fitz  # PyMuPDF
from typing import Optional

def extract_text_from_pdf(path: Path) -> str:
    """
    Synchronously extract text from a PDF file using PyMuPDF (fitz).
    Returns an empty string if extraction fails.
    """
    text_parts = []
    try:
        with fitz.open(str(path)) as doc:
            for page in doc:
                try:
                    # prefer plain text extraction
                    ptext = page.get_text("text")
                except Exception:
                    ptext = page.get_text() or ""
                if ptext:
                    text_parts.append(ptext)
    except Exception:
        # don't raise here; caller will handle empty text
        return ""
    return "\n".join(text_parts).strip()
