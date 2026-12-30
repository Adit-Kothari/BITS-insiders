"""Print every place a piece of text appears in the extracted pages.

Usage: python show.py 4.19
       python show.py "Power Electronics" data/bulletin_pages.json
"""
import json
import sys

CONTEXT = 6  # lines to print after each hit

if len(sys.argv) not in (2, 3):
    sys.exit('Usage: python show.py "<text to find>" [pages file]')

target = sys.argv[1]
pages_file = sys.argv[2] if len(sys.argv) == 3 else "data/ar_pages.json"

with open(pages_file, encoding="utf-8") as f:
    pages = json.load(f)

hits = 0
for page in pages:
    lines = page["text"].splitlines()
    for n, line in enumerate(lines):
        if target in line:
            hits += 1
            print(f"\n--- PDF page {page['pdf_page']}, line {n + 1} ---")
            print("\n".join(lines[n:n + 1 + CONTEXT]))

print(f"\n{hits} lines contain {target!r}")
