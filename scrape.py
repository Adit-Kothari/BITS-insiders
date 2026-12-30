"""Download the pages listed in sources.csv and turn them into clean text.

A source whose method is "manual" (such as a Google Drive file) is not
downloaded: save it in data/raw yourself, named after its id.

python scrape.py              download everything, then clean it
python scrape.py --clean-only redo the cleaning without downloading again
python scrape.py --discover   list other useful BITS links found on the pages

Output: data/raw/       the original files, never edited
        data/clean/     one readable .md file per source
        data/old/       earlier versions of pages that changed
        data/manifest.csv  what was fetched, when, and whether it changed
"""
import argparse
import csv
import hashlib
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import pymupdf
import requests
from bs4 import BeautifulSoup, Comment, NavigableString

from pdf_text import bold_lines, page_text

try:
    import truststore            # check certificates the way Windows does
    truststore.inject_into_ssl()
except ImportError:
    pass                         # fall back to the certificates bundled with requests

USER_AGENT = "BITSInsiderStudentProject/0.1"
DELAY_SECONDS = 3            # pause between requests, to be polite
THIN_PAGE_CHARS = 500        # below this, look at the page yourself

DATA = Path("data")
RAW, CLEAN, OLD = DATA / "raw", DATA / "clean", DATA / "old"
MANIFEST = DATA / "manifest.csv"
MANIFEST_FIELDS = ["id", "url", "campus", "category", "tier", "applies_to", "retrieved_on",
                   "characters", "content_hash", "result"]


# ---------- 1. Download ----------

class Fetcher:
    """Downloads files while respecting robots.txt and pausing between requests."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.robots = {}
        self.blocked_hosts = set()

    def _get(self, url):
        time.sleep(DELAY_SECONDS)
        return self.session.get(url, timeout=60)

    def allowed(self, url):
        parts = urlparse(url)
        host = f"{parts.scheme}://{parts.netloc}"
        if host not in self.robots:
            rules = RobotFileParser()
            response = self._get(host + "/robots.txt")
            if response.status_code == 200:
                rules.parse(response.text.splitlines())
            elif response.status_code in (404, 410):
                rules.parse([])                      # no robots.txt: no rules
            else:
                rules.disallow_all = True            # unclear: stay away
            self.robots[host] = rules
        return self.robots[host].can_fetch(USER_AGENT, url)

    def download(self, url):
        """Return (content, extension) or raise RuntimeError with the reason."""
        host = urlparse(url).netloc
        if host in self.blocked_hosts:
            raise RuntimeError("skipped: this site refused an earlier request")
        try:
            if not self.allowed(url):
                raise RuntimeError("not allowed by robots.txt")
            response = self._get(url)
            if response.status_code >= 500:          # server trouble: one retry
                time.sleep(10)
                response = self._get(url)
        except requests.RequestException as error:
            detail = re.search(r"[A-Z]+(?:_[A-Z]+)+", str(error))    # e.g. CERTIFICATE_VERIFY_FAILED
            reason = f" ({detail.group()})" if detail else ""
            raise RuntimeError(f"network error: {type(error).__name__}{reason}") from error
        if response.status_code in (401, 403, 429):  # a refusal: do not push
            self.blocked_hosts.add(host)
        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code}")
        is_pdf = response.content[:1024].lstrip().startswith(b"%PDF")
        return response.content, "pdf" if is_pdf else "html"


# ---------- 2. Turn HTML and PDF into text ----------

# "form" is not dropped: ASP.NET sites wrap the whole page in one form.
DROP_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "select",
             "textarea", "svg", "iframe", "template"]
# Where the real content usually sits. The first one with enough text is used.
MAIN_AREAS = ["#Content", "main", "[role=main]"]
DROP_NAMES = re.compile(r"(^|[-_])(menu|navbar|nav|footer|cookie|breadcrumbs?|offcanvas)([-_]|$)"
                        r"|^(sidebar|feedback)\d*$", re.I)
BLOCKS = {"p", "div", "section", "article", "main", "ul", "ol", "li", "table", "dl",
          "dt", "dd", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "td",
          "th", "tbody", "thead", "center", "figure", "fieldset"}


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def label_tabs(soup):
    """Turn each tab's clickable label into a heading above that tab's content."""
    for pane in soup.select(".tab-pane[id]"):
        target = "#" + pane["id"]
        for label in soup.find_all(["a", "button"]):
            if target in (label.get("href"), label.get("data-target"), label.get("data-bs-target")):
                heading = soup.new_tag("h2")
                heading.string = tidy(label.get_text(" "))
                pane.insert(0, heading)
                break


def is_mostly_links(tag):
    text = len(tidy(tag.get_text(" "))) or 1
    links = sum(len(tidy(link.get_text(" "))) for link in tag.find_all("a"))
    return links / text >= 0.5


def remove_page_furniture(area):
    """Delete menus and footers. A menu-like name alone is not enough: the
    element must also be short or made mostly of links."""
    for tag in area(DROP_TAGS):
        tag.decompose()
    for tag in area.find_all(True):
        if tag.decomposed or tag.name in ("html", "body", "main", "article"):
            continue
        names = list(tag.get("class") or []) + [tag.get("id") or ""]
        if "tab-pane" in names or not any(DROP_NAMES.search(name) for name in names):
            continue
        if len(tidy(tag.get_text(" "))) < 300 or is_mostly_links(tag):
            tag.decompose()


def table_lines(table):
    lines = []
    for row in table.find_all("tr"):
        cells = [tidy(cell.get_text(" ")) for cell in row.find_all(["td", "th"])]
        if any(cells):
            lines.append("| " + " | ".join(cells) + " |")
    return lines


def html_lines(node):
    """Walk the page top to bottom, keeping headings, lists and tables."""
    lines, inline = [], []

    def flush(prefix=""):
        text = tidy("".join(inline))
        inline.clear()
        if text:
            lines.append(prefix + text)

    def walk(parent, prefix=""):
        for child in parent.children:
            if isinstance(child, Comment):
                continue
            if isinstance(child, NavigableString):
                inline.append(str(child))
            elif re.fullmatch(r"h[1-6]", child.name):
                flush(prefix)
                heading = tidy(child.get_text(" "))
                if heading:
                    lines.append("#" * int(child.name[1]) + " " + heading)
            elif child.name == "table" and not child.find("table"):
                flush(prefix)
                lines.extend(table_lines(child))
            elif child.name == "br":
                flush(prefix)
            elif child.name in BLOCKS or child.find(list(BLOCKS)):
                flush(prefix)
                inner = "- " if child.name == "li" else prefix
                walk(child, inner)
                flush(inner)
            else:
                inline.append(child.get_text())

    walk(node)
    flush()
    return lines


def read_html(path):
    soup = BeautifulSoup(path.read_bytes(), "lxml")
    title = tidy(soup.title.get_text()) if soup.title else ""
    label_tabs(soup)
    area = soup.body or soup
    for selector in MAIN_AREAS:
        match = soup.select_one(selector)
        if match and len(tidy(match.get_text(" "))) >= 200:
            area = match
            break
    remove_page_furniture(area)
    return title, html_lines(area)


def read_pdf(path):
    lines = []
    with pymupdf.open(path) as doc:
        title = tidy(doc.metadata.get("title") or "")
        for number, page in enumerate(doc, start=1):
            lines.append(f"[page {number}]")
            headings = set(bold_lines(page)[1])
            for line in page_text(page).splitlines():
                if line.strip():
                    is_heading = " ".join(line.split()) in headings
                    lines.append("### " + tidy(line) if is_heading else line.rstrip())
    return title, lines


def drop_repeated_lines(pages):
    """Remove lines found on at least half of a website's pages (leftover menus)."""
    by_host = {}
    for page in pages:
        if page["kind"] == "html":
            by_host.setdefault(urlparse(page["url"]).netloc, []).append(page)
    for group in by_host.values():
        if len(group) < 4:
            continue
        counts = Counter(line for page in group for line in set(page["lines"]))
        for page in group:
            page["lines"] = [line for line in page["lines"] if counts[line] < len(group) / 2]


# ---------- 3. Files ----------

def read_csv(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def raw_file(source_id):
    for extension in ("html", "pdf"):
        path = RAW / f"{source_id}.{extension}"
        if path.exists():
            return path
    return None


def download_all(sources):
    fetcher, results = Fetcher(), {}
    for number, source in enumerate(sources, start=1):
        if source.get("method") == "manual":
            saved = raw_file(source["id"])
            results[source["id"]] = "saved by hand" if saved else (
                f"MANUAL: open the url in a browser and save it as data\\raw\\{source['id']}.pdf")
            print(f"[{number}/{len(sources)}] {source['id']}: {results[source['id']]}")
            continue
        try:
            content, extension = fetcher.download(source["url"])
        except RuntimeError as error:
            results[source["id"]] = f"FAILED: {error}"
        else:
            for old in ("html", "pdf"):
                if old != extension:
                    (RAW / f"{source['id']}.{old}").unlink(missing_ok=True)
            (RAW / f"{source['id']}.{extension}").write_bytes(content)
            results[source["id"]] = "ok"
        print(f"[{number}/{len(sources)}] {source['id']}: {results[source['id']]}")
    return results


def clean_all(sources, downloads):
    previous = {row["id"]: row for row in read_csv(MANIFEST)}
    today, pages, rows = date.today().isoformat(), [], []
    for source in sources:
        path = raw_file(source["id"])
        if path is None:
            continue
        kind = path.suffix[1:]
        title, lines = read_pdf(path) if kind == "pdf" else read_html(path)
        pages.append({**source, "kind": kind, "title": title, "lines": lines})
    drop_repeated_lines(pages)
    cleaned = {page["id"]: page for page in pages}

    for source in sources:
        before = previous.get(source["id"], {})
        download = downloads.get(source["id"], "not downloaded this time")
        page = cleaned.get(source["id"])
        if page is None:
            rows.append({**source, "characters": 0, "result": download})
            continue
        text = "\n".join(page["lines"])
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        if source.get("method") == "manual":
            retrieved = date.fromtimestamp(raw_file(source["id"]).stat().st_mtime).isoformat()
        else:
            retrieved = today if download == "ok" else before.get("retrieved_on", "unknown")
        output = CLEAN / f"{source['id']}.md"
        if not before.get("content_hash"):
            result = "new"
        elif before["content_hash"] == digest:
            result = "unchanged"
        else:
            result = "changed"
            if output.exists():
                output.replace(OLD / f"{source['id']}_{before['retrieved_on']}_{before['content_hash']}.md")
        if download.startswith("FAILED"):
            result = f"{download} (kept the earlier copy)"
        elif len(text) < THIN_PAGE_CHARS:
            result += ", THIN: check this page"
        header = [f"{key}: {value}" for key, value in [
            ("id", source["id"]), ("title", page["title"]), ("source_url", source["url"]),
            ("campus", source["campus"]), ("category", source["category"]),
            ("tier", source["tier"]), ("applies_to", source.get("applies_to", "not stated")),
            ("retrieved_on", retrieved)]]
        output.write_text("---\n" + "\n".join(header) + "\n---\n\n" + text + "\n", encoding="utf-8")
        rows.append({**source, "retrieved_on": retrieved, "characters": len(text),
                     "content_hash": digest, "result": result})
    write_csv(MANIFEST, MANIFEST_FIELDS, rows)
    return rows


# ---------- 4. Suggest more pages ----------

USEFUL = re.compile(r"hostel|mess|club|fest|sport|librar|medical|facilit|admission|scholarship|"
                    r"placement|programme|program|minor|dual|research|lab|centre|center|department|"
                    r"curriculum|syllabus|bulletin|handbook|fee|bitsat|practice", re.I)
UNWANTED = re.compile(r"dubai|wilp|login|gallery|news|event|tender|career|faculty|/tag/|/feed|"
                      r"\.(jpe?g|png|gif|zip|docx?|xlsx?)$", re.I)


def discover(sources):
    known = {source["url"].rstrip("/") for source in sources}
    found = {}
    for source in sources:
        path = raw_file(source["id"])
        if path is None or path.suffix != ".html":
            continue
        soup = BeautifulSoup(path.read_bytes(), "lxml")
        for link in soup.find_all("a", href=True):
            url = urldefrag(urljoin(source["url"], link["href"].strip()))[0]
            text, parts = tidy(link.get_text(" ")), urlparse(url)
            host = parts.hostname or ""
            if parts.scheme not in ("http", "https"):
                continue
            if host != "bits-pilani.ac.in" and not host.endswith(".bits-pilani.ac.in"):
                continue
            if url.rstrip("/") in known or UNWANTED.search(url) or not USEFUL.search(url + " " + text):
                continue
            found.setdefault(url.rstrip("/"), {"url": url, "link_text": text, "found_on": source["id"]})
    rows = sorted(found.values(), key=lambda row: row["url"])
    write_csv(DATA / "discovered.csv", ["url", "link_text", "found_on"], rows)
    print(f"{len(rows)} links saved to {DATA / 'discovered.csv'}")
    print("Copy the useful ones into sources.csv yourself. Nothing is downloaded automatically.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-only", action="store_true")
    parser.add_argument("--discover", action="store_true")
    options = parser.parse_args()

    sources = read_csv(Path("sources.csv"))
    if not sources:
        sys.exit("sources.csv is missing or empty. Run this from the project folder.")
    ids = [source["id"] for source in sources]
    if len(ids) != len(set(ids)):
        sys.exit("Two rows in sources.csv share the same id.")
    for folder in (RAW, CLEAN, OLD):
        folder.mkdir(parents=True, exist_ok=True)

    if options.discover:
        discover(sources)
        return
    downloads = {} if options.clean_only else download_all(sources)
    rows = clean_all(sources, downloads)
    print(f"\n{'source':<26}{'characters':>11}  result")
    for row in rows:
        print(f"{row['id']:<26}{row['characters']:>11}  {row['result']}")


if __name__ == "__main__":
    main()
