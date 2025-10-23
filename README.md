# Credit Card Statement Parser

Professional sample project scaffold for parsing credit card statements (text + scanned PDFs) and exposing a web UI and CLI.

Contents:
- `app/` - FastAPI app and static frontend
- `parser/` - PDF extraction and issuer parsers
- `scripts/` - helpers to generate synthetic sample PDFs and rasterize (scanned) versions
- `data/samples/` - place real or synthetic statement PDFs here
- `outputs/` - parsed JSON outputs

See `requirements.txt` for dependencies and the `Dockerfile` for containerization.

## Deployment Options

### 🚀 Recommended: Google Cloud Run (Production)
- Full OCR support (Tesseract included in Docker)
- No file size limits
- Persistent storage via GCS
- **📖 Complete beginner-friendly guide: `deploy/cloud-run-guide.md`**
- Quick reference: `deploy/cloud-run.md`

### ⚡ Alternative: Vercel (Demo/Testing Only)
- Quick serverless deployment
- **Limited**: No OCR, 4.5MB file limit, ephemeral storage
- Only works with text-based PDFs
- **See `deploy/vercel-deploy.md` for instructions**

**For production use with scanned PDFs, use Cloud Run.**

---

## Usage (Development)

1. Create a virtual environment and install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Generate synthetic samples (optional)

```powershell
python scripts/generate_sample_statements.py --out data/samples/sample
python scripts/rasterize_samples.py data/samples/sample --out data/samples/sample_scanned
```

3. Run the FastAPI app

```powershell
uvicorn app.main:app --reload --port 8000
```

4. CLI parse folder

```powershell
python -m parser.cli parse --input data/samples --output outputs
```

License: MIT
