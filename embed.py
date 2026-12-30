"""Search the chunks by meaning instead of by shared words.

python embed.py                              build data/embeddings.npz (run after make_chunks.py)
python embed.py "how long is the exam"       show the closest passages

An embedding model turns a text into 384 numbers. Texts with similar meaning get
similar numbers, so "how long is the exam" lands near "3-hour test" even though
they share no important word. The model runs on your own computer: no key, no cost.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MODEL = "BAAI/bge-small-en-v1.5"          # small, English, about 70 MB, downloaded once
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "       # advised by the model's authors
CHUNKS = Path("data/chunks.jsonl")
STORE = Path("data/embeddings.npz")


def passage(chunk):
    return f"{chunk['heading']}\n{chunk['text']}"


def fingerprint(text):
    return hashlib.sha256(f"{MODEL}\n{text}".encode("utf-8")).hexdigest()[:16]


class Embedder:
    def __init__(self):
        from fastembed import TextEmbedding                 # slow to import, so only when needed
        self.model = TextEmbedding(model_name=MODEL, cache_dir=str(Path.home() / ".cache" / "fastembed"))

    def embed(self, texts):
        vectors = np.array(list(self.model.embed(texts, batch_size=32)), dtype=np.float32)
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def build(embedder=None):
    texts = [passage(json.loads(line)) for line in CHUNKS.read_text(encoding="utf-8").splitlines()]
    wanted = [fingerprint(text) for text in texts]
    known = {}
    if STORE.exists():                                      # keep vectors of passages that did not change
        with np.load(STORE) as store:
            known = dict(zip(store["fingerprints"].tolist(), store["vectors"]))
    new = {f: text for f, text in zip(wanted, texts) if f not in known}
    print(f"{len(texts)} passages, {len(new)} new. " + ("This can take several minutes the first time." if len(new) > 500 else ""))
    if new:
        embedder, keys = embedder or Embedder(), list(new)
        for start in range(0, len(keys), 256):
            batch = keys[start:start + 256]
            known.update(zip(batch, embedder.embed([new[key] for key in batch])))
            print(f"  {min(start + 256, len(keys))} of {len(keys)}", flush=True)
    np.savez_compressed(STORE, fingerprints=np.array(wanted), vectors=np.array([known[f] for f in wanted], dtype=np.float32))
    print(f"Saved {STORE}")


class MeaningSearch:
    def __init__(self, chunks, embedder=None):
        if not STORE.exists():
            sys.exit("data/embeddings.npz is missing. Run python embed.py first.")
        with np.load(STORE) as store:
            known = dict(zip(store["fingerprints"].tolist(), store["vectors"]))
        try:
            self.vectors = np.array([known[fingerprint(passage(chunk))] for chunk in chunks])
        except KeyError:
            sys.exit("data/embeddings.npz is older than data/chunks.jsonl. Run python embed.py again.")
        self.embedder = embedder or Embedder()

    def scores(self, question):
        """One similarity per chunk. Vectors have length 1, so a dot product is the cosine similarity."""
        return self.vectors @ self.embedder.embed([QUERY_PREFIX + question])[0]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 1:
        return build()
    chunks = [json.loads(line) for line in CHUNKS.read_text(encoding="utf-8").splitlines()]
    scores = MeaningSearch(chunks).scores(" ".join(sys.argv[1:]))
    for i in np.argsort(-scores)[:5]:
        print(f"\n{scores[i]:.2f}  {chunks[i]['heading']}  [{chunks[i]['id']}]\n      " + " ".join(chunks[i]["text"].split())[:200])


if __name__ == "__main__":
    main()
