---
title: RAG From Scratch
emoji: 📚
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.9.0
python_version: "3.12"
app_file: app.py
pinned: false
short_description: Framework-free RAG with TF-IDF retrieval and cited answers
---

# RAG From Scratch

Created by **Master Mind Imran AI Shaper**.

A retrieval-augmented generation (RAG) pipeline built without LangChain, LlamaIndex or a vector database. Every stage is plain Python you can read in one sitting.

**Live demo:** [huggingface.co/spaces/EmranAIShaper/rag-from-scratch](https://huggingface.co/spaces/EmranAIShaper/rag-from-scratch)
**Knowledge base:** [huggingface.co/datasets/EmranAIShaper/rag-from-scratch-docs](https://huggingface.co/datasets/EmranAIShaper/rag-from-scratch-docs)

## How it works

| Stage | What happens | Code |
|---|---|---|
| 0. Load | Read `.txt`, `.md` and `.pdf` files | `rag.load_documents` |
| 1. Chunk | Split into 40-word windows with a 10-word overlap | `rag.chunk_text` |
| 2. Embed | TF-IDF sparse vectors, L2-normalised (standard library only) | `rag.TfidfEmbedder` |
| 3. Score | Cosine similarity (a dot product, since vectors are unit length) | `rag.cosine` |
| 4. Retrieve | Brute-force top-k over an in-memory store, with a minimum score | `rag.VectorStore` |
| 5. Prompt | Numbered, source-tagged context, recent chat history and grounding rules | `rag.build_prompt` |
| 6. Generate | OpenAI `gpt-4.1-mini` at temperature 0 | `rag.generate` |

## Answer behaviour

- **Grounded:** answers come only from the retrieved passages and cite them like `[1]`.
- **Corrects wrong claims:** "they told me 10 days" gets "The HR Leave Policy says five days, not ten".
- **Follow-ups work:** the last three exchanges are passed to the model and used for retrieval.
- **Abstains when the documents don't cover the topic:** "I don't know - the documents don't cover that."

## Example

| You ask | It answers |
|---|---|
| How long is a password reset link valid? | A password reset link is valid for fifteen minutes [1]. |
| but while onboarding they said 10 unused days *(follow-up about leave)* | The HR Leave Policy states you can carry over up to five unused days … not ten days [1][2]. |
| What is the cafeteria menu today? | I don't know - the documents don't cover that. |

## Project layout

```
app.py                  Gradio UI: chat, retrieved-chunk table, file upload, k slider
rag.py                  The pipeline (stages 0-6)
RAG-from-scratch.ipynb  Step-by-step notebook version with explanations
sample_docs/            Sample IT and HR policies (fictional), used for local runs
dataset/README.md       Dataset card for the Hugging Face dataset repo
requirements.txt
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
echo OPENAI_API_KEY=sk-... > .env
python app.py
```

At startup the app downloads documents from the Hugging Face dataset. If the dataset can't be reached, it reads `sample_docs/` instead. Without an `OPENAI_API_KEY`, the app shows the prompt it would send rather than an answer.

## Configuration

| Name | Required | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Yes, for answers | OpenAI key (a Space **secret** on Hugging Face) |
| `OPENAI_MODEL` | No | Defaults to `gpt-4.1-mini` |
| `DOCS_DATASET` | No | Dataset repo to load documents from. Defaults to `EmranAIShaper/rag-from-scratch-docs` |

## Known limits and production upgrades

| This project | Production replacement |
|---|---|
| Word-window chunks | Token-based, structure-aware splitting |
| TF-IDF vectors | Dense embedding model |
| Linear scan | Vector database with an ANN index (HNSW / IVF) |
| Fixed minimum score | Calibrated threshold or a reranker |
| No measurement | Golden question set and evaluation in CI |

The sample documents are fictional and for demonstration only.
