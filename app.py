"""Gradio front end for the from-scratch RAG pipeline (Hugging Face Space)."""
import os
from pathlib import Path

import gradio as gr

import rag

try:
    from dotenv import load_dotenv
    load_dotenv()  # local runs: read OPENAI_API_KEY from .env; on HF it comes from Space secrets
except ImportError:
    pass

# The knowledge base lives in a Hugging Face Dataset repo, so documents can be
# updated without redeploying the app. Override with the DOCS_DATASET variable.
DOCS_DATASET = os.getenv("DOCS_DATASET", "EmranAIShaper/rag-from-scratch-docs")
LOCAL_DIR = Path(__file__).parent / "sample_docs"  # fallback for offline local development


def load_knowledge_base() -> list[tuple[str, str]]:
    try:
        from huggingface_hub import snapshot_download
        folder = snapshot_download(repo_id=DOCS_DATASET, repo_type="dataset",
                                   allow_patterns=["*.txt", "*.md", "*.pdf"],
                                   ignore_patterns=["README.md"])
        docs = rag.load_documents(folder)
        print(f"Loaded {len(docs)} documents from dataset {DOCS_DATASET}")
        return docs
    except Exception as exc:
        if LOCAL_DIR.is_dir():
            print(f"Dataset {DOCS_DATASET} unavailable ({exc}); using {LOCAL_DIR}")
            return rag.load_documents(LOCAL_DIR)
        raise


SAMPLE_DOCS = load_knowledge_base()
SAMPLE_STORE = rag.build_index(SAMPLE_DOCS)


def describe(docs) -> str:
    return "**Indexed:** " + ", ".join(f"`{name}`" for name, _ in docs)


def index_uploads(files, include_samples):
    """Build a per-session index from uploaded files (plus the samples, if ticked)."""
    docs = list(SAMPLE_DOCS) if include_samples else []
    try:
        docs += rag.load_files([f if isinstance(f, str) else f.name for f in files or []])
    except Exception as exc:
        raise gr.Error(f"Could not read a file: {exc}")
    if not docs:
        raise gr.Error("No readable .txt, .md or .pdf files, and samples are excluded.")
    return rag.build_index(docs), describe(docs), []


def reset_to_samples():
    return SAMPLE_STORE, describe(SAMPLE_DOCS), [], None


def respond(question, history, store, k):
    question = (question or "").strip()
    if not question:
        return "", history, gr.update()
    # Retrieve with the previous user turn too, so a follow-up ("but they said 10 days")
    # still finds the chunks about the topic being discussed.
    previous = [m for m in history if m.get("role") == "user"]
    search_text = question
    if previous:
        search_text = rag.format_history(previous[-1:], turns=1).removeprefix("User: ") + " " + question
    hits = store.search(search_text, k=int(k))
    prompt = rag.build_prompt(question, hits, history)
    try:
        answer = rag.generate(prompt)
    except Exception as exc:
        cause = exc.__cause__ or exc.__context__  # e.g. the httpx error behind "Connection error."
        detail = f" ({type(cause).__name__}: {cause})" if cause else ""
        print(f"LLM call failed: {exc!r}{detail}")
        answer = f"LLM call failed: {exc}{detail}"
    if answer is None:
        answer = "_No `OPENAI_API_KEY` set, so here is the prompt the LLM would receive:_\n\n```\n" + prompt + "\n```"
    sources = "\n".join(f"| {s:.3f} | `{src}` | {chunk[:120]}... |" for s, chunk, src in hits)
    retrieved = ("| Score | Source | Chunk |\n|---|---|---|\n" + sources) if hits else "_No chunk passed the minimum score._"
    history = history + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]
    return "", history, retrieved


with gr.Blocks(title="RAG from scratch") as demo:
    gr.Markdown(
        "# RAG from scratch\n"
        f"*Created by **{rag.CREATOR}***\n\n"
        "Load → chunk → TF-IDF embed → cosine retrieval → grounded prompt → LLM. "
        "No frameworks. Ask about the sample IT and HR policies, or upload your own documents."
    )
    store = gr.State(SAMPLE_STORE)
    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(height=420, label="Chat")
            question = gr.Textbox(placeholder="e.g. How long is a password reset link valid?", label="Question")
            with gr.Row():
                ask_btn = gr.Button("Ask", variant="primary")
                clear_btn = gr.Button("Clear chat")
            gr.Examples(
                ["How long is a password reset link valid?",
                 "How many days of annual leave can I carry over?",
                 "What is the cafeteria menu today?"],
                inputs=question,
            )
        with gr.Column(scale=2):
            indexed = gr.Markdown(describe(SAMPLE_DOCS))
            files = gr.File(label="Upload .txt / .md / .pdf", file_count="multiple",
                            file_types=[".txt", ".md", ".pdf"])
            include_samples = gr.Checkbox(value=False, label="Keep sample documents too")
            with gr.Row():
                index_btn = gr.Button("Index uploads")
                reset_btn = gr.Button("Reset to samples")
            k = gr.Slider(1, 5, value=2, step=1, label="Chunks to retrieve (k)")
            retrieved = gr.Markdown("_Retrieved chunks will appear here._")

    ask_btn.click(respond, [question, chatbot, store, k], [question, chatbot, retrieved])
    question.submit(respond, [question, chatbot, store, k], [question, chatbot, retrieved])
    clear_btn.click(lambda: ([], "_Retrieved chunks will appear here._"), None, [chatbot, retrieved])
    index_btn.click(index_uploads, [files, include_samples], [store, indexed, chatbot])
    reset_btn.click(reset_to_samples, None, [store, indexed, chatbot, files])

if __name__ == "__main__":
    demo.launch()
