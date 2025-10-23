FROM python:3.11-slim

# Install system dependencies required for OCR and PDF processing
RUN apt-get update && apt-get install -y --no-install-recommends \
	gcc \
	libpoppler-cpp-dev \
	poppler-utils \
	tesseract-ocr \
	tesseract-ocr-eng \
	&& rm -rf /var/lib/apt/lists/*

# Note: the system packages above (poppler, tesseract) are only required when you need
# OCR or to rasterize PDFs (scanned statements). For local development where you only
# process digital text PDFs, you can run without Docker or omit these packages — the
# application will fall back to pure-text extraction when OCR/rendering is not available.

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
# Cloud Run sets the PORT environment variable, default to 8080 if not set
ENV PORT=8080
CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT
