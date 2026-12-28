"""Print every place a piece of text appears in the extracted pages.

Usage: python show.py 4.19
"""
import json
import sys

CONTEXT = 6  # lines to print after each hit

if len(sys.argv) != 2:
    sys.exit("Usage: python show.py <text to find>")

target = sys.argv[1]

with open("data/ar_pages.json", encoding="utf-8") as f:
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
