"""Lightweight retrieval: sentence-aware chunking + TF-IDF (word + char n-grams) cosine similarity."""
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion

MIN_SCORE = 0.06


def chunk_text(text: str, size: int = 550, overlap: int = 1) -> list[str]:
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    chunks, cur = [], []
    for s in sents:
        if cur and sum(len(x) for x in cur) + len(s) > size:
            chunks.append(" ".join(cur))
            cur = cur[-overlap:] if overlap else []
        cur.append(s)
    if cur:
        chunks.append(" ".join(cur))
    return chunks


class Index:
    def __init__(self, notices: list[dict]):
        self.chunks = []
        for n in notices:
            header = f"{n['title']} ({n.get('category') or ''})"
            for c in chunk_text(n.get("raw_text") or ""):
                self.chunks.append({"notice_id": n["id"], "title": n["title"], "source": n["source"],
                                    "text": c, "search": header + ". " + c})
        self.vec = None
        if self.chunks:
            self.vec = FeatureUnion([
                ("w", TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)),
                ("c", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)),
            ])
            self.mat = self.vec.fit_transform([c["search"] for c in self.chunks])

    def search(self, query: str, k: int = 4, notice_id: int | None = None) -> list[dict]:
        if not self.chunks:
            return []
        q = self.vec.transform([query])
        scores = (self.mat @ q.T).toarray().ravel() / 2.0  # union of two L2-normalised blocks
        idx = np.argsort(-scores)
        out = []
        for i in idx:
            if notice_id is not None and self.chunks[i]["notice_id"] != notice_id:
                continue
            if scores[i] < MIN_SCORE or len(out) >= k:
                break
            out.append({**self.chunks[i], "score": float(scores[i])})
        return out
