"""Read a PDF page in the order a person would.

Plain left-to-right reading mixes the two halves of a two-column page. This
detects such pages and reads the left column first, then the right one.
Single-column pages and tables keep their normal layout.
"""
import re
from statistics import median

ROW_TOLERANCE = 3     # words within 3 points vertically are on the same line
MIN_GUTTER = 8        # smallest gap, in points, that can separate two columns
CELL_GAP = 12         # a gap this wide inside a line looks like table cells


def group_rows(words):
    """Group words (x0, y0, x1, y1, text, ...) into lines, top to bottom."""
    rows = []
    for word in sorted(words, key=lambda w: (w[1] + w[3]) / 2):
        middle = (word[1] + word[3]) / 2
        if rows and middle - rows[-1]["y"] <= ROW_TOLERANCE:
            rows[-1]["words"].append(word)
        else:
            rows.append({"y": middle, "words": [word]})
    for row in rows:
        row["words"].sort(key=lambda w: w[0])
    return rows


def crosses(row, x):
    """True if this line runs across x, so it belongs to the full page width."""
    left = [w[2] for w in row["words"] if w[0] < x]
    right = [w[0] for w in row["words"] if w[0] >= x]
    if not left:
        return False
    if max(left) > x + 1:
        return True
    return bool(right) and min(right) - max(left) < MIN_GUTTER


def gap_share(lines):
    """Share of lines that contain a cell-sized gap between two words."""
    def has_gap(words):
        return any(b[0] - a[2] > CELL_GAP for a, b in zip(words, words[1:]))
    return sum(has_gap(line["words"]) for line in lines) / len(lines)


def find_gutter(page, words):
    """Return the x position between two columns of prose, or None."""
    width, rows = page.rect.width, group_rows(words)
    if len(rows) < 12:
        return None
    options = range(int(width * 0.42), int(width * 0.58), 2)
    x = min(options, key=lambda option: (sum(crosses(r, option) for r in rows),
                                         abs(option - width / 2)))
    inside = [w for r in rows if not crosses(r, x) for w in r["words"]]
    sides = [[w for w in inside if w[0] < x], [w for w in inside if w[0] >= x]]
    if sum(crosses(r, x) for r in rows) > len(rows) * 0.35:
        return None
    for side in sides:
        lines = group_rows(side)
        if len(lines) < 8:
            return None
        spans = [line["words"][-1][2] - line["words"][0][0] for line in lines]
        full = max(w[2] for w in side) - min(w[0] for w in side)
        if median(spans) < full * 0.65:      # short lines: a table, not prose
            return None
        if gap_share(lines) > 0.35:          # wide gaps inside lines: table cells
            return None
    return x


def row_text(row):
    parts, end = [], None
    for word in row["words"]:
        if end is not None:
            parts.append("   " if word[0] - end > CELL_GAP else " ")
        parts.append(word[4])
        end = word[2]
    return "".join(parts)


def reading_order(words, x):
    """Lines in reading order. x is the gutter, or None for a single column."""
    if x is None:
        return group_rows(words)
    ordered, left, right = [], [], []

    def finish_columns():
        for side in (left, right):
            ordered.extend(group_rows(side))
            side.clear()

    for row in group_rows(words):
        if crosses(row, x):
            finish_columns()
            ordered.append(row)
        else:
            for word in row["words"]:
                (left if word[0] < x else right).append(word)
    finish_columns()
    return ordered


def page_text(page):
    words = page.get_text("words")
    x = find_gutter(page, words)
    if x is None:
        text = page.get_text(sort=True)
        return re.sub(r"(?<=\S) {4,}", "   ", text)     # shrink wide padding
    return "\n".join(row_text(row) for row in reading_order(words, x)) + "\n"


def bold_lines(page):
    """Return (every line set entirely in bold, the ones that look like headings).

    Bold runs of 3+ lines are usually emphasis or table headers, not headings."""
    bold, sizes = [], []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                if span["text"].strip():
                    sizes.append(span["size"])
                    if span["flags"] & 16 or "Bold" in span["font"]:
                        bold.append((span["bbox"], span["size"]))
    if not bold:
        return [], []
    body_size = median(sizes)

    def is_bold(word):
        cx, cy = (word[0] + word[2]) / 2, (word[1] + word[3]) / 2
        return any(b[0] - 1 <= cx <= b[2] + 1 and b[1] <= cy <= b[3] and size >= body_size - 0.6
                   for b, size in bold)

    words = page.get_text("words")
    everything, headings, run = [], [], []
    for row in reading_order(words, find_gutter(page, words)) + [None]:
        if row and all(is_bold(word) for word in row["words"]):
            run.append(" ".join(row_text(row).split()))
            everything.append(run[-1])
            continue
        if len(run) <= 2:
            headings.extend(line for line in run if re.match(r"[A-Z(]", line)
                            and 4 <= len(line) <= 110 and line[-1] not in ".,;")
        run = []
    return everything, headings
