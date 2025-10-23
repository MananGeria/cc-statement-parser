import io
import shutil
import logging
from typing import List, Dict

import pdfplumber
from pdfplumber.page import Page

# Optional imports - OCR and rendering may not be available on all systems.
try:
    from PIL import Image
except Exception:  # pragma: no cover - best-effort
    Image = None

try:
    import pytesseract
except Exception:  # pragma: no cover - best-effort
    pytesseract = None

try:
    import fitz
except Exception:  # pragma: no cover - best-effort
    fitz = None

LOG = logging.getLogger(__name__)


def _tesseract_available() -> bool:
    """Return True if we have both the python wrapper and the tesseract binary."""
    return pytesseract is not None and shutil.which("tesseract") is not None


def is_scanned_pdf(path: str) -> bool:
    """Rudimentary check: if pdfplumber can't extract text from first page, treat as scanned.

    This check is intentionally lightweight and conservative.
    """
    try:
        with pdfplumber.open(path) as pdf:
            if len(pdf.pages) == 0:
                return True
            txt = pdf.pages[0].extract_text() or ""
            return len(txt.strip()) < 20
    except Exception:
        return True


def extract_pages(path: str, use_ocr: bool = True) -> List[Dict]:
    """Return list of page dicts: {page_number, text, width, height, tables}.

    tables: list of raw table (list of rows)
    """
    pages = []
    try:
        with pdfplumber.open(path) as pdf:
            for i, p in enumerate(pdf.pages, start=1):
                txt = p.extract_text() or ""
                tables = []
                try:
                    tables = [t.extract() for t in p.find_tables()]
                except Exception:
                    # older pdfplumber versions may use extract_table
                    try:
                        tables = [p.extract_table(t) for t in p.find_tables()]
                    except Exception:
                        tables = []
                # If text is empty and OCR requested, attempt OCR only if available.
                if not txt.strip() and use_ocr and _tesseract_available():
                    try:
                        # pdfplumber's to_image may require additional system deps; guard against failures.
                        im = None
                        try:
                            img_wrapper = p.to_image(resolution=200)
                            # pdfplumber 0.6+ exposes .original image
                            im = getattr(img_wrapper, "original", None)
                        except Exception:
                            im = None

                        if im is not None and pytesseract is not None:
                            txt = pytesseract.image_to_string(im)
                        else:
                            # Try PyMuPDF (fitz) rendering if installed
                            if fitz is not None and Image is not None:
                                try:
                                    doc = fitz.open(path)
                                    page = doc.load_page(i - 1)
                                    pix = page.get_pixmap(dpi=200)
                                    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                                    txt = pytesseract.image_to_string(im)
                                except Exception:
                                    LOG.debug("fitz render or pytesseract failed for %s page %d", path, i)
                            else:
                                LOG.debug("No image renderer available for OCR on %s", path)
                    except Exception:
                        LOG.debug("OCR attempt failed for %s page %d", path, i)
                pages.append({
                    "page_number": i,
                    "text": txt,
                    "width": p.width,
                    "height": p.height,
                    "tables": tables,
                })
    except Exception:
        # non-pdfplumber fallback to fitz rendering + OCR (only if fitz available)
        try:
            if fitz is None:
                return pages
            doc = fitz.open(path)
            for i in range(len(doc)):
                page = doc.load_page(i)
                pix = page.get_pixmap(dpi=200)
                if Image is not None:
                    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    txt = pytesseract.image_to_string(im) if (use_ocr and _tesseract_available()) else ""
                else:
                    txt = ""
                pages.append({
                    "page_number": i + 1,
                    "text": txt,
                    "width": pix.width,
                    "height": pix.height,
                    "tables": [],
                })
        except Exception:
            return pages
    return pages


def extract_text_from_pdf(path: str, use_ocr: bool = True) -> List[str]:
    """Compatibility wrapper returning per-page text list."""
    pages = extract_pages(path, use_ocr=use_ocr)
    return [p.get("text", "") for p in pages]
