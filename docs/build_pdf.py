"""Build docs/RAG-From-Scratch-Explained.pdf.

Run from the repo root:  python docs/build_pdf.py
Needs: pip install reportlab
"""
import math
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

OUT = Path(__file__).parent / "RAG-From-Scratch-Explained.pdf"
CREATOR = "Master Mind Imran AI Shaper"
SPACE = "https://huggingface.co/spaces/EmranAIShaper/rag-from-scratch"
DATASET = "https://huggingface.co/datasets/EmranAIShaper/rag-from-scratch-docs"
REPO = "https://github.com/emran-Automation-Techlead/rag-from-scratch"

NAVY = colors.HexColor("#16213e"); BLUE = colors.HexColor("#0f3460"); GREEN = colors.HexColor("#1f9d55")
ORANGE = colors.HexColor("#d9822b"); PURPLE = colors.HexColor("#6b46c1"); RED = colors.HexColor("#c0392b")
GREY = colors.HexColor("#5a6473"); LIGHT = colors.HexColor("#eef2f7"); TEAL = colors.HexColor("#138496")

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontSize=10, leading=14.5, spaceAfter=6)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=17, textColor=NAVY, spaceBefore=6, spaceAfter=8)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, textColor=BLUE, spaceBefore=10, spaceAfter=4)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=3)
cell = ParagraphStyle("cell", parent=body, fontSize=8.8, leading=11.5, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)
note = ParagraphStyle("note", parent=body, backColor=colors.HexColor("#fff8e6"), borderPadding=6,
                      leftIndent=6, rightIndent=6, spaceBefore=6, spaceAfter=10)
caption = ParagraphStyle("caption", parent=body, fontSize=8.5, textColor=GREY, alignment=1, spaceBefore=2)
title = ParagraphStyle("title", parent=h1, fontSize=26, leading=31, spaceAfter=6)
subtitle = ParagraphStyle("subtitle", parent=body, fontSize=12.5, leading=17, textColor=GREY)
code = ParagraphStyle("code", parent=ss["Code"], fontSize=7.8, leading=10, backColor=colors.HexColor("#f6f8fa"),
                      borderPadding=5, leftIndent=4, rightIndent=4, spaceBefore=4, spaceAfter=8)


def P(t, s=body): return Paragraph(t, s)
def B(items): return [Paragraph(i, bullet, bulletText="•") for i in items]
def F(t): return "<font face='Courier'>" + t + "</font>"
def C(t): return Preformatted(t.strip("\n"), code)
def link(url, text=None): return f"<link href='{url}' color='#0f3460'><u>{text or url}</u></link>"


def table(rows, widths):
    data = [[Paragraph(str(c), cellb if r == 0 else cell) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c5cdd8")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
          ("BACKGROUND", (0, 0), (-1, 0), BLUE)]
    st += [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(2, len(rows), 2)]
    t.setStyle(TableStyle(st))
    return t


# ---------- drawing helpers ----------
def box(d, x, y, w, h, t, sub=None, fill=BLUE, size=8):
    d.add(Rect(x, y, w, h, fillColor=fill, strokeColor=fill, rx=4, ry=4))
    d.add(String(x + w / 2, y + h / 2 + (2 if sub else -3), t, fontName="Helvetica-Bold", fontSize=size,
                 fillColor=colors.white, textAnchor="middle"))
    if sub:
        d.add(String(x + w / 2, y + h / 2 - 8, sub, fontName="Helvetica", fontSize=6.5,
                     fillColor=colors.white, textAnchor="middle"))


def frame(d, x, y, w, h, t, col=GREY):
    d.add(Rect(x, y, w, h, fillColor=None, strokeColor=col, strokeDashArray=[3, 2], rx=5, ry=5))
    d.add(String(x + 6, y + h - 10, t, fontName="Helvetica-Bold", fontSize=7.5, fillColor=col))


def arrow(d, x1, y1, x2, y2, col=NAVY, dash=None):
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=1, strokeDashArray=dash))
    a = math.atan2(y2 - y1, x2 - x1)
    s = 4
    p1 = (x2 - s * math.cos(a) + s * .6 * math.sin(a), y2 - s * math.sin(a) - s * .6 * math.cos(a))
    p2 = (x2 - s * math.cos(a) - s * .6 * math.sin(a), y2 - s * math.sin(a) + s * .6 * math.cos(a))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=col, strokeColor=col))


def label(d, x, y, t, size=6.8, col=NAVY, bold=False, anchor="middle"):
    d.add(String(x, y, t, fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
                 fillColor=col, textAnchor=anchor))


def architecture_diagram():
    d = Drawing(490, 250)
    frame(d, 120, 70, 250, 170, "Hugging Face Space (CPU basic)", BLUE)
    box(d, 10, 150, 90, 40, "User", "web browser", GREY)
    box(d, 140, 180, 210, 34, "app.py  -  Gradio UI", "chat, retrieved-chunk table, uploads, k", TEAL)
    box(d, 140, 115, 210, 40, "rag.py  -  pipeline", "load, chunk, TF-IDF, cosine, prompt, LLM call", BLUE)
    box(d, 140, 78, 100, 26, "In-memory index", None, PURPLE, 7.5)
    box(d, 250, 78, 100, 26, "Space secret", "OPENAI_API_KEY", RED, 7.5)
    box(d, 390, 150, 92, 40, "OpenAI API", "gpt-4.1-mini", GREEN)
    box(d, 135, 10, 140, 40, "HF Dataset", "rag-from-scratch-docs", ORANGE)
    box(d, 300, 10, 140, 40, "GitHub repo", "source code + docs", NAVY)
    arrow(d, 100, 176, 140, 194); label(d, 115, 195, "question")
    arrow(d, 140, 188, 100, 166, GREY); label(d, 121, 147, "answer", col=GREY)
    arrow(d, 245, 180, 245, 155); arrow(d, 260, 155, 260, 180, GREY)
    arrow(d, 350, 140, 390, 164); label(d, 380, 128, "prompt")
    arrow(d, 390, 176, 350, 150, GREEN); label(d, 380, 194, "answer", col=GREEN)
    arrow(d, 190, 50, 190, 78, ORANGE); label(d, 150, 60, "startup download", col=ORANGE, anchor="end")
    arrow(d, 190, 104, 190, 115, PURPLE)
    arrow(d, 300, 104, 300, 115, RED)
    arrow(d, 370, 50, 330, 78, NAVY, dash=[2, 2]); label(d, 395, 60, "code (manual upload)", col=NAVY)
    return d


def pipeline_diagram():
    d = Drawing(490, 230)
    frame(d, 0, 130, 490, 95, "A. Indexing  -  once, at startup", ORANGE)
    steps = [("0. Load", ".txt .md .pdf"), ("1. Chunk", "40 words, 10 overlap"), ("2. Fit TF-IDF", "learn IDF"),
             ("2. Embed", "unit vectors"), ("4. Store", "(chunk, vec, src)")]
    x = 12
    for i, (t, s) in enumerate(steps):
        box(d, x, 150, 84, 44, t, s, ORANGE if i == 0 else BLUE)
        if i < len(steps) - 1:
            arrow(d, x + 84, 172, x + 96, 172)
        x += 96
    frame(d, 0, 0, 490, 122, "B. Answering  -  every message", TEAL)
    q = [("Message", "+ last 3 turns", GREY), ("Embed query", "same TF-IDF", BLUE), ("3. Cosine", "score all chunks", BLUE),
         ("4. Top-k", "score >= 0.05", BLUE), ("5. Prompt", "rules + context", PURPLE)]
    x = 12
    for i, (t, s, c) in enumerate(q):
        box(d, x, 58, 84, 40, t, s, c)
        if i < len(q) - 1:
            arrow(d, x + 84, 78, x + 96, 78)
        x += 96
    box(d, 300, 8, 84, 36, "6. LLM", "gpt-4.1-mini, T=0", GREEN)
    box(d, 396, 8, 84, 36, "Answer", "with [1] citations", TEAL)
    arrow(d, 438, 58, 342, 44)
    arrow(d, 384, 26, 396, 26)
    arrow(d, 446, 150, 446, 98, PURPLE, dash=[2, 2]); label(d, 440, 138, "index", col=PURPLE, anchor="end")
    label(d, 150, 26, "No chunk >= 0.05  ->  abstain prompt (no guessing)", 7, RED, True)
    return d


def decision_diagram():
    d = Drawing(490, 175)
    box(d, 5, 115, 95, 40, "User message", None, GREY)
    box(d, 130, 115, 110, 40, "About the assistant?", "who are you / who made you", PURPLE)
    box(d, 270, 140, 210, 30, "\"I am the RAG From Scratch assistant", "created by " + CREATOR + "\"", PURPLE)
    box(d, 130, 55, 110, 40, "Topic in the documents?", "retrieved context", BLUE)
    box(d, 270, 90, 100, 36, "Question", "answer + cite [n]", GREEN)
    box(d, 380, 90, 100, 36, "Claim", "confirm or correct", GREEN)
    box(d, 270, 10, 210, 36, "\"I don't know - the documents", "don't cover that.\"  (no citations)", RED)
    arrow(d, 100, 135, 130, 135)
    arrow(d, 240, 145, 270, 152, PURPLE); label(d, 252, 156, "yes", col=PURPLE)
    arrow(d, 185, 115, 185, 95); label(d, 192, 103, "no", anchor="start")
    arrow(d, 240, 85, 300, 90, GREEN); label(d, 255, 60, "yes", col=GREEN)
    arrow(d, 240, 70, 410, 90, GREEN)
    arrow(d, 185, 55, 270, 28, RED); label(d, 215, 32, "no", col=RED)
    return d


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, 10 * mm, f"RAG From Scratch  -  created by {CREATOR}")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


W = A4[0] - 36 * mm
story = []

# ---------- cover ----------
story += [Spacer(1, 40 * mm), P("RAG From Scratch", title),
          P("A framework-free retrieval-augmented generation pipeline, from notebook to a live Hugging Face Space",
            subtitle), Spacer(1, 6 * mm), P(f"Created by <b>{CREATOR}</b>", subtitle), Spacer(1, 14 * mm),
          table([["Resource", "Link"],
                 ["Live demo (HF Space)", link(SPACE)],
                 ["Knowledge base (HF Dataset)", link(DATASET)],
                 ["Source code (GitHub)", link(REPO)]], [55 * mm, W - 55 * mm]),
          Spacer(1, 12 * mm),
          P("<b>Contents</b>"),
          *B(["1. What it is and why", "2. Tech stack", "3. Architecture", "4. Data flow",
              "5. The pipeline, stage by stage", "6. Prompt design and answer behaviour", "7. Worked example with real numbers",
              "8. Deployment and configuration", "9. Security", "10. Limits and production upgrades",
              "11. Interview talking points"]),
          PageBreak()]

# ---------- 1 ----------
story += [P("1. What it is and why", h1),
          P("Large language models answer fluently but do not know your private documents, and they will invent "
            "an answer rather than admit they don't know. <b>Retrieval-augmented generation (RAG)</b> fixes this: "
            "find the passages that are relevant to the question, put them in the prompt, and tell the model to "
            "answer only from them, with citations."),
          P("This project builds the whole pipeline <b>without LangChain, LlamaIndex or a vector database</b>. "
            "Every stage is a few lines of plain Python, so you can see and explain exactly what each part does. "
            "It ships as a Gradio chat app on Hugging Face Spaces that answers questions about two sample policy "
            "documents (IT service and HR leave), and you can upload your own files."),
          P("<b>What it does well</b>"),
          *B(["<b>Grounded answers</b> with numbered citations like [1], tied to the source file.",
              "<b>Claim correction</b>: \"they told me 10 days\" gets \"The HR Leave Policy says five days, not ten\".",
              "<b>Follow-up questions</b> work, because recent chat history is used for retrieval and in the prompt.",
              "<b>Abstention</b>: questions the documents don't cover get \"I don't know\" instead of a guess.",
              "<b>Transparency</b>: the UI shows the retrieved chunks and their similarity scores."])]

# ---------- 2 ----------
story += [P("2. Tech stack", h1),
          table([["Layer", "Technology", "Role in this project"],
                 ["Language", "Python 3.12", "Whole pipeline and app"],
                 ["Retrieval", "Standard library: " + F("math") + ", " + F("re") + ", " + F("collections.Counter"),
                  "Tokenising, TF-IDF, cosine similarity, in-memory vector store. No NumPy, no vector DB."],
                 ["LLM", "OpenAI " + F("gpt-4.1-mini") + " via " + F("openai") + " SDK (>= 1.40)",
                  "Writes the final answer from the retrieved context. Temperature 0."],
                 ["UI", F("gradio") + " 6.9.0", "Chat, retrieved-chunk table, file upload, k slider"],
                 ["Document parsing", F("pypdf") + " (>= 4.0)", "Text extraction from uploaded PDFs"],
                 ["Knowledge base", "Hugging Face Datasets repo + " + F("huggingface_hub"),
                  F("snapshot_download") + " pulls the documents at startup"],
                 ["Hosting", "Hugging Face Spaces, CPU basic (free)", "Runs the Gradio app"],
                 ["Secrets", "HF Space secret; " + F("python-dotenv") + " for local runs",
                  F("OPENAI_API_KEY") + " never stored in code"],
                 ["Notebook", "Jupyter", "Step-by-step teaching version of the pipeline"],
                 ["Source control", "Git + GitHub", "Public repository"],
                 ["Docs", F("reportlab"), "Generates this PDF"]],
                [26 * mm, 58 * mm, W - 84 * mm]),
          P("<b>Why no framework?</b> A framework hides the five decisions that matter in RAG: how you split, how you "
            "embed, how you score, how many chunks you keep, and what you tell the model. Writing them by hand makes "
            "each one visible and swappable.", note),
          PageBreak()]

# ---------- 3 ----------
story += [P("3. Architecture", h1),
          P("The app runs entirely inside one Hugging Face Space. Documents live in a separate Hugging Face Dataset, "
            "so the knowledge base can change without touching the code. The only external call at question time is "
            "to the OpenAI API."),
          architecture_diagram(), P("Figure 1. Deployment architecture", caption),
          table([["Component", "Responsibility"],
                 ["User (browser)", "Asks questions, uploads documents, reads answers and retrieved chunks"],
                 [F("app.py"), "Gradio layout and event handlers; keeps a per-session index for uploads; "
                               "passes chat history; shows errors and the retrieved-chunk table"],
                 [F("rag.py"), "Stages 0-6 of the pipeline; the system prompt and the creator identity"],
                 ["In-memory index", "List of (chunk text, TF-IDF vector, source file). Rebuilt at startup or upload"],
                 ["HF Dataset", "Holds " + F("it_policy.txt") + " and " + F("hr_leave_policy.md") +
                  ". Downloaded once at startup; falls back to " + F("sample_docs/") + " locally"],
                 ["Space secret", F("OPENAI_API_KEY") + ", injected as an environment variable at runtime"],
                 ["OpenAI API", "Generates the answer from the grounded prompt"],
                 ["GitHub repo", "Source of truth for code, notebook and this document"]],
                [32 * mm, W - 32 * mm]),
          PageBreak()]

# ---------- 4 ----------
story += [P("4. Data flow", h1),
          P("There are two flows. <b>Indexing</b> runs once when the Space starts (or when you upload files). "
            "<b>Answering</b> runs for every chat message and reuses the index."),
          pipeline_diagram(), P("Figure 2. Indexing and answering flows", caption),
          P("<b>Indexing:</b> download documents, split each into overlapping word windows, learn IDF weights from all "
            "chunks, turn every chunk into a unit-length TF-IDF vector, and store it with its text and source file."),
          P("<b>Answering:</b> combine the new message with the previous user turn (so short follow-ups still find the "
            "right topic), embed it with the same TF-IDF model, score every chunk with cosine similarity, keep the top "
            "k above 0.05, build the grounded prompt with recent history, and call the LLM. If no chunk passes the "
            "threshold, the prompt tells the model to abstain instead of guessing."),
          PageBreak()]

# ---------- 5 ----------
story += [P("5. The pipeline, stage by stage", h1),
          P("Stage 0. Load", h2),
          P(F("load_documents(folder)") + " reads every " + F(".txt") + ", " + F(".md") + " and " + F(".pdf") +
            " file and returns " + F("(source, text)") + " pairs. Keeping the file name lets every answer say "
            "which document a fact came from."),
          P("Stage 1. Chunk", h2),
          P("Fixed windows of 40 words; each window starts 30 words after the previous one, so neighbours share "
            "10 words. The overlap stops a fact being cut in half at a boundary."),
          C('''
def chunk_text(text, chunk_size=40, overlap=10):
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")   # step would be <= 0
    words = text.split()
    step = chunk_size - overlap                                       # NOT chunk_size
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + chunk_size]))
        if start + chunk_size >= len(words):
            break                                                     # no tiny duplicate tail
    return chunks'''),
          P("Each sample document has 186 words, giving 6 chunks each and <b>12 chunks</b> in total."),
          P("Stage 2. Embed with TF-IDF", h2),
          P("Each chunk becomes a sparse vector " + F("{token: weight}") + ". Weight = term frequency x inverse "
            "document frequency, where IDF = log((1 + n) / (1 + df)) + 1 and n is the number of chunks. Rare words "
            "weigh more than common ones. The vector is divided by its length so it has length 1."),
          table([["Token", "IDF in this corpus", "Meaning"],
                 ["the", "1.080", "Appears in almost every chunk: carries little signal"],
                 ["leave", "1.773", "Common in the HR document only"],
                 ["fifteen", "2.179", "Appears in a few chunks"],
                 ["password / reset", "2.872", "Rare: a strong signal when it matches"]],
                [32 * mm, 36 * mm, W - 68 * mm]),
          P("The vocabulary has 188 distinct tokens. In production this class is replaced by a dense embedding model; "
            "nothing else in the pipeline needs to change."),
          P("Stage 3. Similarity", h2),
          P("Because every vector has length 1, the dot product <b>is</b> cosine similarity. The code loops over the "
            "smaller sparse vector, so scoring is cheap."),
          C('''
def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(t, 0.0) for t, v in a.items())'''),
          P("Stage 4. Retrieve", h2),
          P(F("VectorStore.search") + " embeds the query, scores all chunks, sorts by score and keeps the top k that "
            "score at least 0.05. This is a brute-force O(N x d) scan: fine for thousands of chunks; beyond that, use "
            "an approximate nearest-neighbour index."),
          P("Stage 5. Build the prompt", h2),
          P("The prompt numbers each chunk and tags it with its file, includes the last three chat exchanges, and "
            "gives the model four explicit rules (see section 6)."),
          C('''
Use ONLY the document context below. Rules:
1. Answer directly and confidently with the exact facts and numbers from the documents. Cite sources like [1].
2. If the user states a claim, check it against the documents: confirm it if it matches,
   or politely correct it with what the document actually says. Do not hedge.
3. Use the conversation so far to understand follow-up messages.
4. Only if the documents say nothing about the topic, reply
   "I don't know - the documents don't cover that." with no citations.

Conversation so far: ...
Context:
[1] (hr_leave_policy.md) # HR Leave Policy ## Annual Leave Full-time employees receive ...
[2] (hr_leave_policy.md) first quarter of the next year; any remaining days are forfeited ...

User: but while onboarding they said 10 unused days
Answer:'''),
          P("Stage 6. Generate", h2),
          P("The prompt is sent to " + F("gpt-4.1-mini") + " with temperature 0 (stable, factual answers), a 60-second "
            "timeout and two retries, together with a system message that sets the assistant's identity and "
            "repeats the grounding rules. Without an API key, the app shows the prompt instead of calling the model."),
          PageBreak()]

# ---------- 6 ----------
story += [P("6. Prompt design and answer behaviour", h1),
          P("Every message ends in one of four outcomes:"),
          decision_diagram(), P("Figure 3. How the assistant decides what to say", caption),
          table([["Control", "Where", "What it prevents"],
                 ["Answer only from context", "Prompt rule 1, system message", "Answers made up from the model's general knowledge"],
                 ["Numbered, source-tagged chunks", F("build_prompt"), "Unverifiable answers: every fact can be traced to a file"],
                 ["Confirm or correct claims", "Prompt rule 2", "Agreeing with wrong information the user brings in"],
                 ["Chat history (3 turns)", F("format_history") + ", retrieval query", "Follow-ups losing their topic"],
                 ["Explicit \"I don't know\"", "Prompt rule 4", "Guessing on topics outside the documents"],
                 ["Minimum score 0.05", F("VectorStore.search"), "Sending irrelevant context when nothing matches"],
                 ["Temperature 0", F("generate"), "Different answers to the same question"],
                 ["Identity", "System message", "\"I don't know\" when asked who the assistant is"]],
                [42 * mm, 42 * mm, W - 84 * mm]),
          P("<b>Why keep \"I don't know\"?</b> Removing it would make the assistant answer every question, including "
            "ones the documents can't support, so it would invent answers. Abstaining on uncovered topics is the "
            "point of RAG; being confident on covered topics is what rule 1 and rule 2 enforce.", note),
          PageBreak()]

# ---------- 7 ----------
story += [P("7. Worked example with real numbers", h1),
          P("Retrieval scores below come from the shipped sample documents (12 chunks, k = 3 shown). Answers are from "
            "the live Space."),
          table([["Question", "Top 3 scores (source)", "Answer"],
                 ["How long is a password reset link valid?",
                  "0.495 it_policy.txt<br/>0.076 hr_leave_policy.md<br/>0.071 it_policy.txt",
                  "A password reset link is valid for fifteen minutes [1]."],
                 ["How many days of annual leave can I carry over?",
                  "0.559 hr_leave_policy.md<br/>0.241 hr_leave_policy.md<br/>0.141 hr_leave_policy.md",
                  "You can carry over up to five unused days of annual leave into the first quarter of the next "
                  "year; any remaining days are forfeited [1][2]."],
                 ["(follow-up) but while onboarding they said 10 unused days", "Retrieved with the previous question",
                  "The HR Leave Policy states that you can carry over up to five unused days ... not ten days [1][2]."],
                 ["my manager told me reset links last one hour", "it_policy.txt",
                  "The IT Service Policy states that reset links expire after fifteen minutes, not one hour."],
                 ["What is the cafeteria menu today?",
                  "0.196 it_policy.txt<br/>0.192 hr_leave_policy.md<br/>0.188 it_policy.txt",
                  "I don't know - the documents don't cover that."],
                 ["who are you?", "(identity)",
                  "I am the RAG From Scratch assistant created by " + CREATOR + "."]],
                [45 * mm, 45 * mm, W - 90 * mm]),
          P("<b>Read the scores:</b> in-scope questions have a clear winner (about 0.5) far above the rest. The "
            "out-of-scope question scores about 0.19 on three unrelated chunks, matched only through common words like "
            "\"what\", \"is\" and \"the\". The retriever lets them through because the threshold is 0.05; the prompt "
            "rule is what makes the model abstain. A calibrated threshold, stopword removal or a reranker would stop "
            "it earlier.", note),
          PageBreak()]

# ---------- 8 ----------
story += [P("8. Deployment and configuration", h1),
          P("Repository layout", h2),
          C('''
app.py                   Gradio UI
rag.py                   Pipeline (stages 0-6), system prompt, CREATOR
RAG-from-scratch.ipynb   Notebook version with explanations
sample_docs/             Local copy of the documents (fallback)
dataset/README.md        Dataset card for the HF dataset
docs/                    This PDF and the script that builds it
requirements.txt         gradio, openai, pypdf, python-dotenv, huggingface_hub
README.md                Includes the HF Space configuration header'''),
          P("Deploying to Hugging Face", h2),
          *B(["Create a <b>Dataset</b> repo and upload the documents (.txt, .md, .pdf).",
              "Create a <b>Gradio Space</b> (CPU basic is enough) and upload " + F("app.py") + ", " + F("rag.py") +
              ", " + F("requirements.txt") + " and " + F("README.md") + ". The README header sets the SDK, "
              "version and entry file.",
              "In the Space settings, add " + F("OPENAI_API_KEY") + " as a <b>secret</b>.",
              "To change the knowledge base later, edit the dataset and restart the Space. No redeploy is needed."]),
          P("Configuration", h2),
          table([["Variable", "Type", "Default", "Purpose"],
                 [F("OPENAI_API_KEY"), "Secret", "none", "Required for answers; without it the app shows the prompt"],
                 [F("OPENAI_MODEL"), "Variable", F("gpt-4.1-mini"), "Model used for generation"],
                 [F("DOCS_DATASET"), "Variable", F("EmranAIShaper/rag-from-scratch-docs"), "Dataset to load documents from"]],
                [34 * mm, 18 * mm, 50 * mm, W - 102 * mm]),
          P("Run locally", h2),
          C('''
python -m venv .venv && .venv\\Scripts\\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
echo OPENAI_API_KEY=sk-... > .env                   # never commit this file
python app.py                                       # http://127.0.0.1:7860'''),
          P("9. Security", h1),
          *B(["The API key exists only as a Hugging Face Space secret (and in a local " + F(".env") +
              " that " + F(".gitignore") + " excludes). It is never in code, notebooks or this PDF.",
              "The key is stripped of whitespace before use. A pasted newline otherwise makes the HTTP header invalid, "
              "which the OpenAI SDK reports as a misleading \"Connection error\".",
              "Uploaded files are indexed in memory for the current session only and are not saved.",
              "Errors shown to the user include the exception type and message, never the key.",
              "The sample documents are fictional; there is no personal data in the dataset."]),
          PageBreak()]

# ---------- 10 ----------
story += [P("10. Limits and production upgrades", h1),
          table([["This project", "Production replacement", "Why"],
                 ["40-word windows", "Token-based, structure-aware splitting", "Respects sentences, headings and token limits"],
                 ["TF-IDF vectors", "Dense embedding model (e.g. text-embedding-3-small)", "Matches meaning, not only shared words"],
                 ["Linear scan of a Python list", "Vector database with an ANN index (HNSW / IVF)", "Sub-linear search, persistence, metadata filters"],
                 ["Top-k by cosine", "Hybrid search (BM25 + dense) and a reranker", "Better precision; handles exact terms like IDs"],
                 ["Fixed 0.05 threshold", "Calibrated threshold or reranker score", "Rejects out-of-scope questions in retrieval"],
                 ["Last 3 turns appended to the query", "LLM query rewriting", "Better standalone queries for follow-ups"],
                 ["Manual testing", "Golden question set, tracing, evaluation in CI", "Changes are judged by numbers"],
                 ["Index rebuilt on startup", "Incremental indexing pipeline", "Scales to large, changing corpora"]],
                [42 * mm, 58 * mm, W - 100 * mm]),
          P("11. Interview talking points", h1),
          *B(["\"TF-IDF here so it runs without an embedding API; in production, a dense embedding model.\"",
              F("step = chunk_size - overlap") + ", not " + F("chunk_size") + ": otherwise the overlap disappears.",
              F("set(tokenize(d))") + " when fitting: document frequency counts each document once.",
              F("or 1.0") + " after the norm prevents division by zero for queries with no known words.",
              "Unit vectors make the dot product equal to cosine similarity, the same trick vector databases use.",
              "Never send empty context: the no-hits branch tells the model to abstain.",
              "The weakness to raise yourself: the out-of-scope question still retrieves chunks at about 0.19 because "
              "of stopwords; the prompt is the last line of defence, and a reranker would fix it at retrieval.",
              "Grounding has two sides: abstain when the documents are silent, and be confident (and correct the user) "
              "when they are not."]),
          Spacer(1, 10 * mm),
          P(f"Created by <b>{CREATOR}</b>.  Live demo: {link(SPACE)}", caption)]

SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                  bottomMargin=18 * mm, title="RAG From Scratch - Explained", author=CREATOR).build(
    story, onFirstPage=footer, onLaterPages=footer)
print(f"wrote {OUT}")
