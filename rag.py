"""Minimal RAG pipeline from scratch: load -> chunk -> embed -> index -> retrieve -> prompt -> generate.

Same code as RAG-from-scratch.ipynb, packaged as a module for the Gradio app.
"""
import math
import os
import re
from collections import Counter
from pathlib import Path

SUPPORTED = {".txt", ".md", ".pdf"}
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


# 0. LOADING
def load_document(path: Path) -> str:
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def load_files(paths) -> list[tuple[str, str]]:
    docs = []
    for path in map(Path, paths):
        if path.suffix.lower() in SUPPORTED:
            text = load_document(path).strip()
            if text:
                docs.append((path.name, text))
    return docs


def load_documents(folder) -> list[tuple[str, str]]:
    return load_files(sorted(Path(folder).iterdir()))


# 1. CHUNKING
def chunk_text(text: str, chunk_size: int = 40, overlap: int = 10) -> list[str]:
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")
    words = text.split()
    step = chunk_size - overlap
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + chunk_size]))
        if start + chunk_size >= len(words):
            break
    return chunks


# 2. EMBEDDING (TF-IDF)
def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class TfidfEmbedder:
    def fit(self, docs: list[str]) -> "TfidfEmbedder":
        n = len(docs)
        df = Counter(tok for d in docs for tok in set(tokenize(d)))
        self.idf = {tok: math.log((1 + n) / (1 + c)) + 1 for tok, c in df.items()}
        return self

    def embed(self, text: str) -> dict[str, float]:
        tf = Counter(tokenize(text))
        vec = {t: c * self.idf[t] for t, c in tf.items() if t in self.idf}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}


# 3. SIMILARITY
def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(t, 0.0) for t, v in a.items())


# 4. VECTOR STORE + RETRIEVAL
class VectorStore:
    def __init__(self, embedder: TfidfEmbedder):
        self.embedder = embedder
        self.items: list[tuple[str, dict[str, float], str]] = []

    def add(self, chunks: list[str], source: str = "") -> None:
        self.items.extend((c, self.embedder.embed(c), source) for c in chunks)

    def search(self, query: str, k: int = 2, min_score: float = 0.05):
        q = self.embedder.embed(query)
        scored = [(cosine(q, vec), chunk, src) for chunk, vec, src in self.items]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [hit for hit in scored[:k] if hit[0] >= min_score]


def build_index(documents: list[tuple[str, str]], chunk_size: int = 40, overlap: int = 10) -> VectorStore:
    chunked = [(name, chunk_text(text, chunk_size, overlap)) for name, text in documents]
    all_chunks = [c for _, chunks in chunked for c in chunks]
    store = VectorStore(TfidfEmbedder().fit(all_chunks))
    for name, chunks in chunked:
        store.add(chunks, source=name)
    return store


# 5. PROMPT ASSEMBLY
def format_history(history: list[dict] | None, turns: int = 3) -> str:
    """Last few chat turns as plain text, so follow-ups like "but they said 10 days" have context."""
    lines = []
    for msg in (history or [])[-2 * turns:]:
        content = msg.get("content", "")
        if isinstance(content, list):  # Gradio 6 stores content as [{"type": "text", "text": ...}]
            content = " ".join(part.get("text", "") for part in content if isinstance(part, dict))
        lines.append(f"{msg.get('role', 'user').capitalize()}: {content}")
    return "\n".join(lines)


def build_prompt(query: str, hits: list[tuple[float, str, str]], history: list[dict] | None = None) -> str:
    conversation = format_history(history)
    convo_block = f"Conversation so far:\n{conversation}\n\n" if conversation else ""
    if not hits:
        return (f"{convo_block}No document passage matched this message. If it is about who you are, answer that. "
                f"Otherwise say \"I don't know - the documents don't cover that.\"\n\nUser: {query}\nAnswer:")
    context = "\n".join(f"[{i + 1}] ({src}) {chunk}" for i, (_, chunk, src) in enumerate(hits))
    return (
        "Use ONLY the document context below. Rules:\n"
        "1. Answer directly and confidently with the exact facts and numbers from the documents. Cite sources like [1].\n"
        "2. If the user states a claim (for example something they were told), check it against the documents: "
        "confirm it if it matches, or politely correct it with what the document actually says, e.g. "
        "\"The HR Leave Policy says ..., not ...\". Do not hedge and do not say \"I don't know\" when the topic is covered.\n"
        "3. Use the conversation so far to understand follow-up messages.\n"
        "4. Only if the documents say nothing about the topic, reply \"I don't know - the documents don't cover that.\" "
        "with no citations.\n\n"
        f"{convo_block}Context:\n{context}\n\nUser: {query}\nAnswer:"
    )


# 6. GENERATION
_client = None


def get_client():
    global _client
    key = (os.getenv("OPENAI_API_KEY") or "").strip()  # pasted secrets often carry a trailing newline/space
    if _client is None and key:
        from openai import OpenAI
        _client = OpenAI(api_key=key, timeout=60, max_retries=2)
    return _client


CREATOR = "Master Mind Imran AI Shaper"
SYSTEM_PROMPT = (
    f"You are the RAG From Scratch assistant, created by {CREATOR}. "
    f"If the user asks who you are, who made you, or what you can do, say you are the RAG From Scratch "
    f"assistant created by {CREATOR}, and that you answer questions from the loaded documents with cited sources. "
    "For everything else, follow the rules in the user message exactly: answer only from the provided document "
    "context, confidently and with citations like [1]; when the user states something, confirm or correct it from "
    "the documents; say \"I don't know\" only when the documents don't cover the topic."
)


def generate(prompt: str) -> str | None:
    client = get_client()
    if client is None:
        return None
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content
