"""Step 2 exercise: write a regex that finds clause numbers.

1. Fill in PATTERN. Put the clause number inside ( ) so it can be captured.
2. Run: python try_regex.py
"""
import json
import re
import sys
from collections import Counter

PATTERN = r""  # <-- write your regex here

# (line of text, clause number you should capture, or None for no match)
CASES = [
    ("4.19 A student may be", "4.19"),
    ("   4.19      A student may be", "4.19"),
    ("10.02 The Institute shall", "10.02"),
    ("4.19", "4.19"),
    ("refer to clause 4.19 for details", None),
    ("4.5 for first degree students", None),
    ("4.195 is not a clause", None),
    ("27", None),
]

if not PATTERN:
    sys.exit("PATTERN is empty. Write your regex first.")

regex = re.compile(PATTERN)
if regex.groups < 1:
    sys.exit("Put the clause number inside ( ) so it can be captured.")

passed = 0
for text, expected in CASES:
    m = regex.search(text)
    got = m.group(1) if m else None
    ok = got == expected
    passed += ok
    print("PASS" if ok else "FAIL", repr(text), "expected", expected, "got", got)
print(f"\n{passed}/{len(CASES)} test cases passed")

if passed < len(CASES):
    sys.exit("Fix these before trying the real document.")

with open("data/ar_pages.json", encoding="utf-8") as f:
    pages = json.load(f)

found = Counter()
for page in pages:
    for line in page["text"].splitlines():
        m = regex.search(line)
        if m:
            found[m.group(1)] += 1

print(f"\nReal document: {len(found)} different clause numbers")
print("Found:", sorted(found, key=lambda c: tuple(map(int, c.split(".")))))
print("Found more than once:", {c: n for c, n in found.items() if n > 1})
