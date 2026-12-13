"""
retriever.py - hybrid search over chunks.

  * BM25 (keyword relevance, great for exact terms like "POSH", "MFA", "Rs 6,000")
  * TF-IDF with word 1-2 grams + character 3-5 grams (tolerates typos and word variants)
  * fused with Reciprocal Rank Fusion (RRF): score = sum(1 / (60 + rank))

A normalised BM25 score is also returned so the pipeline can refuse out-of-scope
questions *before* paying for an LLM call.

Upgrade path: replace or add a dense-embedding retriever (e.g. Voyage AI or
sentence-transformers) as a third ranked list in `search` and fuse it the same way.
"""
import re
import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import hstack

STOP = set("""a an the of to in for on and or is are am be can i my me we our you your do does did how what when where which who whom
why with at by from as it its this that these those there their them they if than then so per into about up get got have has
had will would should could may might must not no yes any all much many more most some such only own same just also out
over under again further once here other each few both nor too very s t don now
nimbus retail pvt ltd fictional""".split())  # company name is in every document: no information


def stem(w):
    """Tiny suffix stemmer (passwords -> password, travelling -> travel). Good enough for policy text."""
    if w.isdigit() or len(w) <= 4:
        return w
    for suf in ("ing", "ies", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            w = w[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    return w[:-1] if len(w) > 5 and w[-1] == w[-2] else w   # travell -> travel


def tokenize(text):
    return [stem(w) for w in re.findall(r"[a-z0-9]+(?:[.,][0-9]+)?", text.lower()) if w not in STOP]


class HybridRetriever:
    def __init__(self, chunks, rrf_k=60):
        self.chunks, self.rrf_k = chunks, rrf_k
        docs = [c.full() for c in chunks]
        self.bm25 = BM25Okapi([tokenize(d) for d in docs])
        self.word = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words=list(STOP))
        self.char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.M = hstack([self.word.fit_transform(docs), self.char.fit_transform(docs)]).tocsr()
        self.bm25_ceiling = None

    def _bm25(self, q):
        return self.bm25.get_scores(tokenize(q))

    def _tfidf(self, q):
        v = hstack([self.word.transform([q]), self.char.transform([q])]).tocsr()
        return cosine_similarity(v, self.M)[0]

    def search(self, query, k=4, method="hybrid"):
        b, t = self._bm25(query), self._tfidf(query)
        if method == "bm25":
            fused = b
        elif method == "tfidf":
            fused = t
        else:
            fused = np.zeros(len(self.chunks))
            for scores in (b, t):
                for rank, idx in enumerate(np.argsort(-scores)):
                    fused[idx] += 1 / (self.rrf_k + rank + 1)
        order = np.argsort(-fused)[:k]
        # relevance gate: best BM25 score relative to the score a query made of the chunk's own words would get
        qn = len(tokenize(query)) or 1
        rel = float(b.max() / (qn * 4.0)) if b.max() > 0 else 0.0
        return [(self.chunks[i], float(fused[i])) for i in order], min(rel, 1.0)
