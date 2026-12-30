"""Step 1: extract text from a PDF, page by page, into a JSON file.

Usage: python extract.py data/ar.pdf data/ar_pages.json
"""
import json
import sys
from pathlib import Path

import pymupdf

from pdf_text import bold_lines, page_text

if len(sys.argv) != 3:
    sys.exit("Usage: python extract.py <input.pdf> <output.json>")

pdf_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])

if not pdf_path.exists():
    sys.exit(f"PDF not found: {pdf_path.resolve()}")

pages = []
with pymupdf.open(pdf_path) as doc:
    for i, page in enumerate(doc, start=1):
        # page_text reads two-column pages one column at a time
        bold, headings = bold_lines(page)
        pages.append({"pdf_page": i, "text": page_text(page), "bold": bold, "headings": headings})

with open(out_path, "w", encoding="utf-8") as f:
    json.dump(pages, f, ensure_ascii=False, indent=2)

empty = [p["pdf_page"] for p in pages if not p["text"].strip()]
print(f"{len(pages)} pages, {sum(len(p['text']) for p in pages)} characters")
print("Pages with no text:", empty)
