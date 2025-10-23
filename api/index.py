"""
Vercel serverless function entry point for FastAPI app.

IMPORTANT LIMITATIONS ON VERCEL:
- No system packages (Tesseract, Poppler) → OCR/scanned PDFs won't work
- 50MB deployment size limit → may need to optimize dependencies
- 4.5MB request/response limit → large PDFs may fail
- Ephemeral filesystem → outputs are not persisted between requests
- 10s execution timeout (Hobby) / 60s (Pro) → complex PDFs may timeout

RECOMMENDED: Use Cloud Run for production (supports Docker, persistent storage, OCR).
Vercel is suitable only for small text-based PDF demos.
"""
import sys
import os

# Add project root to path so imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.main import app

# Vercel expects a variable named `app` or a handler function
# FastAPI app instance is already named `app`, so this works directly
handler = app
