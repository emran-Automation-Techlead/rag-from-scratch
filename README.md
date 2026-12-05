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

📄 **Detailed write-up (PDF):** [docs/RAG-From-Scratch-Explained.pdf](docs/RAG-From-Scratch-Explained.pdf) covers the architecture, data flow, every stage with code, prompt design, worked examples with real scores, deployment, security and production upgrades.

## Tech stack

| Layer | Technology | Role |
|---|---|---|
| Language | Python 3.12 | Pipeline and app |
| Retrieval | Standard library only (`math`, `re`, `collections.Counter`) | Tokenising, TF-IDF, cosine similarity, in-memory vector store. No NumPy, no vector DB |
| LLM | OpenAI `gpt-4.1-mini` via the `openai` SDK | Writes the answer from retrieved context (temperature 0) |
| UI | Gradio 6.9 | Chat, retrieved-chunk table, file upload, k slider |
| Document parsing | `pypdf` | Text from uploaded PDFs |
| Knowledge base | Hugging Face Datasets + `huggingface_hub` | Documents downloaded at startup |
| Hosting | Hugging Face Spaces (CPU basic) | Runs the app |
| Secrets | HF Space secret, `python-dotenv` locally | `OPENAI_API_KEY` never in code |
| Docs | `reportlab` | Builds the PDF ([docs/build_pdf.py](docs/build_pdf.py)) |

## Architecture

```mermaid
flowchart LR
    U([User<br/>browser]) -- question --> APP
    APP -- answer + sources --> U
    subgraph SPACE[Hugging Face Space]
        APP[app.py<br/>Gradio UI] <--> RAG[rag.py<br/>pipeline]
        RAG --- IDX[(In-memory<br/>TF-IDF index)]
        SEC{{Space secret<br/>OPENAI_API_KEY}} -.-> RAG
    end
    DS[(HF Dataset<br/>rag-from-scratch-docs)] -- download at startup --> RAG
    RAG -- grounded prompt --> LLM[OpenAI API<br/>gpt-4.1-mini]
    LLM -- answer --> RAG
    GH[GitHub repo] -. code .-> SPACE
```

## Data flow

```mermaid
flowchart TD
    subgraph INDEX[A. Indexing - once at startup]
        L[0. Load<br/>.txt .md .pdf] --> C[1. Chunk<br/>40 words, 10 overlap]
        C --> F[2. Fit TF-IDF<br/>learn IDF]
        F --> E[2. Embed chunks<br/>unit vectors]
        E --> S[(4. Vector store<br/>chunk, vector, source)]
    end
    subgraph ANSWER[B. Answering - every message]
        Q[User message<br/>+ last 3 turns] --> QE[Embed query]
        QE --> CS[3. Cosine vs every chunk]
        S --> CS
        CS --> K{4. Any chunk<br/>score >= 0.05?}
        K -- yes, top-k --> P[5. Prompt<br/>rules + numbered context + history]
        K -- no --> AB[Abstain prompt]
        P --> G[6. gpt-4.1-mini, T=0]
        AB --> G
        G --> A([Answer with citations])
    end
```

## How the assistant decides what to say

```mermaid
flowchart LR
    M[Message] --> ID{About the<br/>assistant?}
    ID -- yes --> WHO["I am the RAG From Scratch assistant,<br/>created by Master Mind Imran AI Shaper"]
    ID -- no --> T{Topic in the<br/>documents?}
    T -- question --> ANS[Answer confidently<br/>+ cite sources]
    T -- claim --> COR[Confirm or correct it<br/>from the document]
    T -- no --> IDK["I don't know - the documents<br/>don't cover that."]
```

## How it works (stage by stage)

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
docs/                   Detailed PDF write-up and the script that builds it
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
