"""Split the cleaned documents into chunks: small, complete pieces of text.

python make_chunks.py                    build data/chunks.jsonl
python make_chunks.py --sample 5         print 5 random chunks to read
python make_chunks.py --find "EEE F342"  print chunks whose heading contains this

Each document is cut where its own structure changes:
  Bulletin course descriptions  one chunk per course
  Bulletin semester tables      one chunk per page, so a table is never split
  FAQ tables                    one chunk per question
  everything else               one chunk per section, split again if too long
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path
from statistics import median

MAX_CHARS = 1500      # about 350 tokens; many embedding models read only 512
MIN_CHARS = 60        # shorter pieces are stray labels, not information
DATA = Path("data")
OUTPUT = DATA / "chunks.jsonl"

# These pages hold numbers or dates. facts.csv answers those questions exactly.
# The dates page prints each date above its event, so splitting it by heading
# would attach every date to the wrong event.
NUMBERS_ONLY = {"bitsat_cutoffs", "placement_stats_2024_25", "bitsat_important_dates",
                "nirf_2025_engineering"}

BULLETIN = {
    "source_id": "bulletin_2025_26", "campus": "all", "tier": "official",
    "applies_to": "2025-26",
    "source_url": "https://www.bits-pilani.ac.in/wp-content/uploads/uploadsnew/Academic-Bulletin-2025-26.pdf",
}
# PDF pages of the 2025-26 Bulletin, checked by hand. Left out: admissions (the
# 2026 brochure is newer), the Mumbai and Dubai campuses, postgraduate,
# off-campus and administration pages, and plain lists of course names.
GENERAL_PAGES = [                 # (campus, first page, last page)
    ("all", 14, 17), ("all", 22, 22), ("pilani", 23, 41), ("all", 42, 43),
    ("pilani", 44, 48), ("goa", 63, 78), ("hyderabad", 79, 102),
    ("all", 103, 106), ("all", 108, 143),
]
PROGRAMME_PAGES = [*range(209, 314), *range(337, 432)]
COURSE_PAGES = range(611, 752)

COURSE = re.compile(r"""
    ^\s*([A-Z]{2,5})              # department: EEE
    \s*([A-Z]\d{3}                # number: F342
        (?:[A-Z](?![a-z]))?)      # optional extra letter: the T in F421T
    (?![A-Z](?![a-z]))            # that letter must not be left over
    \s*(?=[A-Z]|e-)               # a title must follow, not ":" or "is"
    (.+)$                         # the title, with units at the end
""", re.VERBOSE)
UNITS = re.compile(r"\s+(\d+\*?(?:\s+\d+\*?){0,2})\s*$")      # 3 1 4
MAIN_SECTION = re.compile(r"Minor in |[A-F]\. BITS ")            # main, though not in capitals
PAGE_LABEL = re.compile(r"^\s*(?:[IVX]+-\d+|\d+)\s*$")          # IV-73


def squash(text):
    return re.sub(r"\s+", " ", text.replace("\uf0b7", "-")).strip()


def join_lines(lines, vocabulary=frozenset()):
    """Join wrapped lines and repair words split by a hyphen at the line end."""
    text = ""
    for line in map(squash, lines):
        broken = re.search(r"([A-Za-z]+)-$", text)
        start = re.match(r"[a-z]+", line)
        if broken and start:
            whole = broken.group(1) + start.group()
            text = (text[:-1] if whole.lower() in vocabulary else text) + line
        else:
            text += ("\n" if text else "") + line
    return text


# ---------- Bulletin: one chunk per course ----------

def title_continues(course, line):
    """Does this bold line finish the course title, or start something new?"""
    unfinished = r"(-|,|&|\b(and|of|to|in|for|the|with|on))$"
    return (not course["units"] or line[0].islower()
            or bool(re.search(unfinished, course["title"][-1])))


def course_chunks(pages, vocabulary):
    courses, current = [], None
    for page in pages:
        bold = set(page["bold"])
        for line in page["text"].splitlines():
            clean = squash(line)
            if not clean or PAGE_LABEL.match(line):
                continue
            match = COURSE.match(line)
            if match:
                units = UNITS.search(match.group(3))
                title = UNITS.sub("", match.group(3))
                current = {"code": f"{match.group(1)} {match.group(2)}", "title": [title],
                           "units": squash(units.group(1)) if units else "", "body": [],
                           "page": page["pdf_page"]}
                courses.append(current)
            elif current is None:
                continue
            elif clean in bold and not current["body"] and title_continues(current, clean):
                units = UNITS.search(clean)
                if units and not current["units"]:
                    current["units"] = squash(units.group(1))
                current["title"].append(UNITS.sub("", clean))
            elif clean in bold and re.fullmatch(r"[A-Z][A-Za-z&,() -]+", clean):
                current = None                           # a department name
            else:
                current["body"].append(line)

    # The same course is often listed under two departments: keep one copy.
    merged, title_only = {}, {}
    for course in courses:
        title = squash(join_lines(course["title"], vocabulary))
        body = join_lines(course["body"], vocabulary)
        if len(body) < MIN_CHARS:
            title_only.setdefault(course["code"].split()[0], []).append((course, title))
            continue
        key = (title.lower(), re.sub(r"\W+", "", body.lower()))
        entry = merged.setdefault(key, {"codes": [], "title": title, "body": body, **{
            k: course[k] for k in ("units", "page")}})
        if course["code"] not in entry["codes"]:
            entry["codes"].append(course["code"])

    for entry in merged.values():
        heading = f"{' / '.join(entry['codes'])} {entry['title']}"
        units = f"Units (lecture, practical, total): {entry['units']}\n" if entry["units"] else ""
        yield {"kind": "course", "category": "courses", "heading": heading,
               "text": units + entry["body"], "page": entry["page"]}
    for department, group in title_only.items():
        names = "\n".join(f"{course['code']} {title}" for course, title in group)
        yield {"kind": "course_list", "category": "courses", "page": group[0][0]["page"],
               "heading": f"{department} courses listed without a description", "text": names}


# ---------- Bulletin: one chunk per semester table ----------

def is_semester_table(page):
    codes = re.findall(r"\b[A-Z]{2,5}\s+[A-Z]?\d{3,4}\b", page["text"])
    return len(codes) >= 10 and re.search(r"(?i)\bfirst\s+semester\b", page["text"])


def table_cells(line):
    line = re.sub(r"\b([A-Z]{2,5})\s+([A-Z]\d{3})", r"\1 \2", line.strip())
    return re.sub(r"\s{3,}", " | ", line)


def programme_chunks(pages, vocabulary):
    title, plain = "", []
    for page in pages:
        if not is_semester_table(page):
            plain.append(page)
            continue
        lines = [l for l in page["text"].splitlines() if l.strip() and not PAGE_LABEL.match(l)]
        first_table_line = next((i for i, l in enumerate(lines)
                                 if re.search(r"(?i)first\s+semester", l) and i > 0), 0)
        top = re.sub(r"\s+Yea?r?$", "", squash(" ".join(lines[:first_table_line])))
        if re.search(r"(?i)pattern", top) and len(top) < 300:
            title, heading = top, top
        else:
            heading = f"{title} (continued)"
        yield {"kind": "programme", "category": "programmes", "heading": heading,
               "text": "\n".join(map(table_cells, lines)), "page": page["pdf_page"]}
    yield from section_chunks(bulletin_blocks(plain), "programmes", vocabulary)


# ---------- Everything else: one chunk per section ----------

def bulletin_blocks(pages):
    """Blocks are (type, text, page), where type is heading, row or text."""
    for page in pages:
        headings = set(page["headings"])
        for line in page["text"].splitlines():
            if line.strip() and not PAGE_LABEL.match(line):
                kind = "heading" if squash(line) in headings else "text"
                yield kind, line.strip(), page["pdf_page"]


def markdown_blocks(lines):
    page, lines = None, [line for line in lines if line.strip()]
    for line, following in zip(lines, lines[1:] + [""]):
        marker = re.fullmatch(r"\[page (\d+)\]", line)
        if marker:
            page = int(marker.group(1))
        elif PAGE_LABEL.match(line):
            continue
        elif line.startswith("#"):
            rank = lambda text: len(text) - len(text.lstrip("#"))
            empty = page is None and 0 < rank(following) <= rank(line)
            if not empty:                                # skip headings with nothing under them
                yield "heading", line.lstrip("# "), page
        elif line.startswith("| "):
            yield "row", line, page
        elif (page is None and len(line) <= 60 and line[0].isupper()
              and line[-1] not in ".,;" and len(following) > 100 and following[0] not in "|#"):
            yield "heading", line.rstrip(": "), page     # an unmarked label above a paragraph
        else:
            yield "text", line, page


def split_long(text):
    """Cut one very long line into pieces at sentence ends."""
    pieces = [""]
    for sentence in re.split(r"(?<=[.?!;])\s+", text):
        if pieces[-1] and len(pieces[-1]) + len(sentence) > MAX_CHARS:
            pieces.append("")
        pieces[-1] = (pieces[-1] + " " + sentence).strip()
    return pieces


def pack(lines, repeat=""):
    """Fill chunks up to MAX_CHARS, ending on a full sentence where possible.
    `repeat` (a table's header row) is copied to the top of every chunk."""
    lines = [piece for line in lines for piece in (split_long(line) if len(line) > MAX_CHARS else [line])]
    groups, group = [], []
    for line in lines:
        if group and len(repeat) + sum(map(len, group)) + len(line) > MAX_CHARS:
            cut = next((i for i in range(len(group), len(group) // 2, -1)
                        if group[i - 1].rstrip().endswith((".", "?", "|"))), len(group))
            groups.append(group[:cut])
            group = group[cut:]
        group.append(line)
    if group:
        groups.append(group)
    return [[repeat, *g] if repeat else g for g in groups]


def question_rows(rows):
    """FAQ tables have a question in the first column of most rows."""
    cells = [[c.strip() for c in row.strip("| ").split(" | ", 1)] for row in rows]
    pairs = [c for c in cells if len(c) == 2]
    asked = sum("?" in question for question, _ in pairs)
    return pairs[1:] if len(pairs) > 3 and asked > len(pairs) * 0.4 else None


def section_chunks(blocks, category, vocabulary, title=""):
    heading, lines, rows, page = title, [], [], None
    previous, parent = None, ""

    def chunk(text_lines):
        text = join_lines(text_lines, vocabulary)
        if len(text) >= MIN_CHARS:
            yield {"kind": "section", "category": category, "heading": heading,
                   "text": text, "page": page}

    def finish():
        nonlocal lines, rows
        for group in pack(lines):
            yield from chunk(group)
        questions = question_rows(rows)
        if questions:
            for question, answer in questions:
                yield {"kind": "faq", "category": category, "heading": question,
                       "text": answer, "page": page}
        elif rows:
            for group in pack(rows[1:], repeat=rows[0]) if len(rows) > 1 else pack(rows):
                yield from chunk(group)
        lines, rows = [], []

    for kind, text, number in blocks:
        if kind == "heading":
            yield from finish()
            text = squash(text)
            capitals = text.isupper() and len(text) > 6 and not text.endswith("*")
            is_main = capitals or bool(MAIN_SECTION.match(text))
            if is_main:
                wrapped = capitals and previous == "heading" and parent and heading.endswith(parent)
                parent = f"{parent} {text}" if wrapped else text
                parts = [title, parent]
            elif previous == "heading":                  # two headings in a row
                parts = [heading, text] if text.lower() not in heading.lower() else [heading]
            else:
                parts = [title, parent, text]
            heading = " > ".join(dict.fromkeys(part for part in parts if part))
            page = number
        else:
            if rows and kind == "text":
                yield from finish()
            if not lines and not rows:
                page = number
            (rows if kind == "row" else lines).append(text)
        previous = kind
    yield from finish()


# ---------- Put it together ----------

def read_markdown(path):
    _, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in header.splitlines() if ": " in line)
    return fields, body.splitlines()


def words_in(text):
    return set(re.findall(r"[a-z]{4,}", text.lower()))


def build():
    bulletin_file = DATA / "bulletin_pages.json"
    if not bulletin_file.exists():
        sys.exit("data/bulletin_pages.json is missing. Run extract.py on the Bulletin first.")
    pages = {p["pdf_page"]: p for p in json.loads(bulletin_file.read_text(encoding="utf-8"))}
    if "headings" not in pages[1]:
        sys.exit("bulletin_pages.json is from an older extract.py. Run extract.py on the Bulletin again.")
    vocabulary = words_in(" ".join(p["text"] for p in pages.values()))
    chunks = []

    def add(source, new_chunks):
        for number, chunk in enumerate(new_chunks, start=1 + sum(
                c["source_id"] == source["source_id"] for c in chunks)):
            chunks.append({"id": f"{source['source_id']}-{number:04d}", **source, **chunk})

    pick = lambda numbers: [pages[n] for n in numbers]
    add(BULLETIN, course_chunks(pick(COURSE_PAGES), vocabulary))
    add(BULLETIN, programme_chunks(pick(PROGRAMME_PAGES), vocabulary))
    for campus, first, last in GENERAL_PAGES:
        title = "" if campus == "all" else f"{campus.capitalize()} campus"
        blocks = bulletin_blocks(pick(range(first, last + 1)))
        add({**BULLETIN, "campus": campus}, section_chunks(blocks, "general", vocabulary, title))

    for path in sorted((DATA / "clean").glob("*.md")) + sorted((DATA / "text").glob("*.md")):
        fields, lines = read_markdown(path)
        source_id = fields.get("id", path.stem)
        if source_id in NUMBERS_ONLY:
            continue
        source = {"source_id": source_id, "campus": fields.get("campus", "all"),
                  "tier": fields.get("tier", "official"),
                  "applies_to": fields.get("applies_to", "not stated"), "source_url": fields.get("source_url", ""),
                  "retrieved_on": fields.get("retrieved_on", fields.get("retrieved", ""))}
        title = source_id.replace("_", " ").capitalize()
        category = fields.get("category", "practice_school")
        add(source, section_chunks(markdown_blocks(lines), category, vocabulary, title))

    # Drop exact repeats, such as the same fee note printed twice.
    seen, unique = set(), []
    for chunk in chunks:
        key = (chunk["source_id"], chunk["heading"], chunk["text"])
        if key not in seen:
            seen.add(key)
            unique.append(chunk)
    return unique


def show(chunk):
    print(f"\n=== {chunk['id']} | {chunk['kind']} | campus {chunk['campus']} | page {chunk['page']} | {len(chunk['text'])} characters")
    print(f"HEADING: {chunk['heading']}\n{chunk['text']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", type=int)
    parser.add_argument("--find")
    options = parser.parse_args()
    if options.sample or options.find:
        if not OUTPUT.exists():
            sys.exit("Run python make_chunks.py first.")
        chunks = [json.loads(line) for line in OUTPUT.read_text(encoding="utf-8").splitlines()]
        if options.find:
            chunks = [c for c in chunks if options.find.lower() in c["heading"].lower()]
            print(f"{len(chunks)} chunks found")
        for chunk in random.sample(chunks, min(options.sample or 5, len(chunks))):
            show(chunk)
        return

    chunks = build()
    OUTPUT.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in chunks), encoding="utf-8")
    groups = {}
    for chunk in chunks:
        groups.setdefault((chunk["source_id"], chunk["kind"]), []).append(len(chunk["text"]))
    print(f"{'source':<24}{'kind':<13}{'chunks':>7}{'median':>8}{'longest':>9}")
    for (source_id, kind), sizes in groups.items():
        print(f"{source_id:<24}{kind:<13}{len(sizes):>7}{int(median(sizes)):>8}{max(sizes):>9}")
    print(f"\n{len(chunks)} chunks saved to {OUTPUT}")


if __name__ == "__main__":
    main()
