"""Search the chunks by keyword, ranked with BM25.

python search.py "hostel rooms for first year"
python search.py "hostel rooms for first year" --campus goa
python search.py "power electronics" --top 3

BM25 scores a chunk by the question's words it contains:
  a rare word (Pilani's "Oasis") counts more than a common one ("student"),
  repeating a word helps less and less, and long chunks get no unfair bonus.
"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

CHUNKS = Path("data/chunks.jsonl")
K1, B = 1.5, 0.75         # usual BM25 settings
HEADING_WEIGHT = 2        # a word in the heading counts this many times
STOP_WORDS = set("a an and are as at be by can do does for from get how i if in is it me my of "
                 "on or that the there they this to what when where which who will with you your".split())


def words(text):
    """Lower-case words, with a simple plural rule so hostels matches hostel."""
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w
            for w in found if w not in STOP_WORDS]


class Search:
    def __init__(self, chunks):
        self.chunks = chunks
        self.counts = [Counter(words(c["heading"]) * HEADING_WEIGHT + words(c["text"])) for c in chunks]
        self.lengths = [sum(count.values()) for count in self.counts]
        self.average = sum(self.lengths) / len(self.lengths)
        self.containing = Counter(word for count in self.counts for word in count)

    def rarity(self, word):
        n = self.containing[word]
        return math.log(1 + (len(self.chunks) - n + 0.5) / (n + 0.5))

    def score(self, i, query):
        total = 0
        for word in query:
            times = self.counts[i][word]
            if times:
                size = 1 - B + B * self.lengths[i] / self.average
                total += self.rarity(word) * times * (K1 + 1) / (times + K1 * size)
        return total

    def find(self, question, campus=None, top=5):
        query = set(words(question))
        allowed = {campus, "all", "not_stated"} if campus else None
        scored = [(self.score(i, query), i) for i, c in enumerate(self.chunks)
                  if allowed is None or c["campus"] in allowed]
        best = sorted((s for s in scored if s[0] > 0), key=lambda s: -s[0])[:top]
        return [(round(score, 1), self.chunks[i]) for score, i in best]


def load():
    if not CHUNKS.exists():
        sys.exit("data/chunks.jsonl is missing. Run python make_chunks.py first.")
    return Search([json.loads(line) for line in CHUNKS.read_text(encoding="utf-8").splitlines()])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--campus", choices=["pilani", "goa", "hyderabad"])
    parser.add_argument("--top", type=int, default=5)
    options = parser.parse_args()
    results = load().find(options.question, options.campus, options.top)
    if not results:
        print("Nothing found.")
    for rank, (score, chunk) in enumerate(results, start=1):
        page = f", page {chunk['page']}" if chunk["page"] else ""
        print(f"\n{rank}. {chunk['heading']}   (score {score})")
        print(f"   campus: {chunk['campus']} | source: {chunk['source_id']}{page} | "
              f"{chunk['tier']} | applies to: {chunk.get('applies_to', 'not stated')}")
        print("   " + " ".join(chunk["text"].split())[:400])


if __name__ == "__main__":
    main()
