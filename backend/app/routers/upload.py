# app/routers/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import tempfile
import asyncio
from typing import Tuple

from app.services.pdf_parser import extract_text_from_pdf
from app.services.analyzer import analyze_text

router = APIRouter()

# Configuration
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
BLOCKING_TIMEOUT_SECONDS = 30  # how long we'll wait for extraction

async def _run_blocking(fn, *args):
    """
    Helper to run blocking function in a threadpool and return its result.
    """
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: fn(*args))

@router.post("/analyze")
async def analyze_upload(file: UploadFile = File(...)):
    """
    Accept PDF or .txt upload, extract text, analyze, return JSON.
    Uses a timeout to avoid hanging on bad files.
    """
    # basic validation
    filename = (file.filename or "").strip()
    if not filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    lower = filename.lower()
    if not (lower.endswith(".pdf") or lower.endswith(".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported.")

    # read header to check size (prevent huge files)
    file_contents = await file.read()
    if len(file_contents) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 10MB).")

    # Save to temp file (synchronously) — use suffix so PDF reader recognizes type
    suffix = Path(filename).suffix or ".bin"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp_path = Path(tmp.name)
    try:
        tmp.write(file_contents)
        tmp.flush()
        tmp.close()

        # Extract text in thread with timeout
        try:
            if lower.endswith(".pdf"):
                # run pdf extraction in thread, with timeout
                text = await asyncio.wait_for(_run_blocking(extract_text_from_pdf, tmp_path), timeout=BLOCKING_TIMEOUT_SECONDS)
            else:
                # read txt file (fast) but still run in thread to avoid blocking loop
                text = await asyncio.wait_for(_run_blocking(lambda p: p.read_text(encoding="utf-8", errors="ignore"), tmp_path), timeout=BLOCKING_TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            raise HTTPException(status_code=504, detail="Text extraction timed out (file may be large or corrupted).")
        except Exception as e:
            # bubble up as 500 with message
            raise HTTPException(status_code=500, detail=f"Failed to extract text: {e}")

        if not text or not text.strip():
            raise HTTPException(status_code=400, detail="No readable text found in file.")

        # Analyze text (fast; run in thread to be safe)
        try:
            suggestions, meta = await asyncio.wait_for(_run_blocking(analyze_text, text), timeout=10)
        except asyncio.TimeoutError:
            raise HTTPException(status_code=504, detail="Analysis timed out.")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")

        # Return consistent structure expected by frontend
        return {
            "filename": filename,
            "extracted_text": text,
            "suggestions": suggestions,
            "meta": meta
        }

    finally:
        # ensure temp file cleaned up
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
