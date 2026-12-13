"""
config.py - the ONLY file you need to edit.

Paste your Anthropic API key below (console.anthropic.com):
  API_KEY = "sk-ant-..."
Leave it empty to run in DEMO MODE (extractive answers, no API calls, free).

⚠️  Delete your key before pushing to GitHub or sharing the zip.
"""
import os

API_KEY = ""          # <-- paste your key here

MODEL = "claude-sonnet-5-5"      # answers (see docs.claude.com for current model names)
FAST_MODEL = "claude-haiku-5-5"  # rewriting follow-up questions, LLM-as-judge evaluation
TEMPERATURE = 0.0
MAX_RETRIES = 4

# Retrieval
CHUNK_WORDS = 120        # words per chunk (see the chunk-size experiment in the notebook)
CHUNK_OVERLAP = 30       # words shared between neighbouring chunks
TOP_K = 4                # chunks sent to the LLM
MIN_RELEVANCE = 0.30     # below this (normalised BM25), refuse without calling the LLM (see threshold sweep in the notebook)

API_KEY = API_KEY or os.environ.get("ANTHROPIC_API_KEY", "")
DEMO_MODE = not API_KEY
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(ROOT, "data", "docs")
CACHE_DIR = os.path.join(ROOT, "outputs", "llm_cache")
