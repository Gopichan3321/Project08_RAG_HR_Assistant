"""
ingest.py - load documents (.md / .pdf / .docx / .txt) and split them into chunks.

Every format is first normalised to Markdown-style headings ("# Title", "## Section"),
then split by section, then into overlapping word windows. Each chunk carries a
"contextual header" (document title > section) so a chunk like "12 days per year"
still says *what* it is about.
"""
import re
from pathlib import Path
from dataclasses import dataclass


@dataclass
class Chunk:
    id: str
    doc: str
    title: str
    section: str
    text: str          # chunk body
    def full(self):    # what gets indexed and sent to the LLM
        return f"{self.title} > {self.section}\n{self.text}"


def _pdf_to_md(path):
    from pypdf import PdfReader
    lines = [l.strip() for p in PdfReader(str(path)).pages for l in (p.extract_text() or "").splitlines()]
    out, first = [], True
    for l in lines:
        if not l:
            continue
        if first:
            out.append("# " + l); first = False
        elif re.match(r"^\d+\.\s+[A-Z]", l) and len(l) < 70:
            out.append("## " + l)
        else:
            out.append(l)
    return "\n".join(out)


def _docx_to_md(path):
    import docx
    out = []
    for p in docx.Document(str(path)).paragraphs:
        st = p.style.name.lower()
        if st.startswith("heading 1") or st == "title":
            out.append("# " + p.text)
        elif st.startswith("heading"):
            out.append("## " + p.text)
        elif p.text.strip():
            out.append(p.text)
    return "\n".join(out)


def load_document(path) -> str:
    path = Path(path)
    ext = path.suffix.lower()
    if ext in (".md", ".txt"):
        return path.read_text(encoding="utf-8", errors="ignore")
    if ext == ".pdf":
        return _pdf_to_md(path)
    if ext == ".docx":
        return _docx_to_md(path)
    raise ValueError(f"unsupported file: {path.name}")


def chunk_document(doc_name, md, chunk_words=120, overlap=30):
    title = next((l[2:].strip() for l in md.splitlines() if l.startswith("# ")), doc_name)
    sections = re.split(r"\n(?=## )", md)
    chunks = []
    for sec in sections:
        lines = sec.strip().splitlines()
        if not lines:
            continue
        if lines[0].startswith("# "):           # title block (title + metadata line)
            head, body = "Overview", " ".join(l for l in lines[1:] if not l.startswith("#"))
        else:
            head, body = lines[0].lstrip("# ").strip(), " ".join(lines[1:])
        words = body.split()
        if not words:
            continue
        step = max(1, chunk_words - overlap)
        for k, start in enumerate(range(0, max(len(words) - overlap, 1), step)):
            piece = " ".join(words[start:start + chunk_words])
            chunks.append(Chunk(id=f"{doc_name}#{len(chunks) + 1}", doc=doc_name, title=title, section=head, text=piece))
    return chunks


def build_chunks(docs_dir, chunk_words=120, overlap=30):
    chunks = []
    for p in sorted(Path(docs_dir).iterdir()):
        if p.suffix.lower() in (".md", ".pdf", ".docx", ".txt"):
            chunks += chunk_document(p.stem, load_document(p), chunk_words, overlap)
    return chunks
