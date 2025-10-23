"""Rasterize PDFs to image-based PDFs to simulate scanned statements."""
import argparse
from pathlib import Path
from pdf2image import convert_from_path
from PIL import Image
from PyPDF2 import PdfWriter, PdfReader
from io import BytesIO


def rasterize(input_pdf: Path, out_pdf: Path):
    images = convert_from_path(str(input_pdf), dpi=150)
    writer = PdfWriter()
    for img in images:
        buf = BytesIO()
        img.save(buf, format='PDF')
        buf.seek(0)
        r = PdfReader(buf)
        for p in r.pages:
            writer.add_page(p)
    with open(out_pdf, 'wb') as fh:
        writer.write(fh)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    inp = Path(args.input)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in inp.glob('*.pdf'):
        try:
            rasterize(p, out_dir / p.name)
        except Exception as e:
            print('Failed', p, e)


if __name__ == '__main__':
    main()
