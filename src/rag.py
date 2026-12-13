"""
rag.py - the RAG pipeline: rewrite -> retrieve -> gate -> generate -> validate citations.

  from rag import RAGPipeline
  bot = RAGPipeline()
  bot.ask("How many sick leaves do I get?")
"""
import re, time
import config
from ingest import build_chunks
from retriever import HybridRetriever
from generator import get_generator

REFUSAL = "I couldn't find this in the company policies. Please contact HR at hr@nimbus-retail.example."


class RAGPipeline:
    def __init__(self, docs_dir=config.DOCS_DIR, chunk_words=config.CHUNK_WORDS, overlap=config.CHUNK_OVERLAP,
                 top_k=config.TOP_K, min_relevance=config.MIN_RELEVANCE, force_demo=False):
        self.chunks = build_chunks(docs_dir, chunk_words, overlap)
        self.retriever = HybridRetriever(self.chunks)
        self.gen = get_generator(force_demo)
        self.top_k, self.min_relevance = top_k, min_relevance
        self.by_id = {c.id: c for c in self.chunks}

    def ask(self, question, history=None):
        t = time.time()
        history = history or []
        standalone = self.gen.rewrite(question, history)
        hits, relevance = self.retriever.search(standalone, self.top_k)
        out = {"question": question, "standalone_question": standalone, "relevance": round(relevance, 3),
               "retrieved": [{"id": c.id, "doc": c.doc, "section": c.section, "score": round(s, 4)} for c, s in hits]}
        if relevance < self.min_relevance:                     # guardrail 1: off-topic -> no LLM call
            out.update(answerable=False, answer=REFUSAL, citations=[], confidence="low", gated=True)
        else:
            res = self.gen.answer(standalone, hits)
            valid = {c.id for c, _ in hits}
            cited = [c for c in res.get("citations", []) if c in valid]  # guardrail 2: drop invented citations
            cited += [c for c in re.findall(r"\[([^\]]+#\d+)\]", res["answer"]) if c in valid and c not in cited]
            if res["answerable"] and not cited:                # guardrail 3: an answer without a valid source is not trusted
                res = {"answerable": False, "answer": REFUSAL, "confidence": "low"}
            out.update(answerable=res["answerable"], answer=res["answer"], confidence=res["confidence"], gated=False,
                       citations=[{"id": c, "doc": self.by_id[c].doc, "section": self.by_id[c].section, "snippet": self.by_id[c].text[:220]} for c in cited])
        out["latency_s"] = round(time.time() - t, 3)
        out["mode"] = self.gen.name
        return out
