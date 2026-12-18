# ⚡ NOTICE2ACTION — AI-Powered College Notice Intelligence

Students miss deadlines because college notices are scattered across PDFs, scanned circulars, WhatsApp forwards and notice-board photos. **Notice2Action** turns any notice into a clear summary, a deadline and a to-do list, then helps you track them.

**Upload a notice → extract text → AI analysis → summary, category, deadline, eligibility, documents and action items → tasks saved → deadlines tracked.**

## Features

| | |
|---|---|
| **Dashboard** | KPIs (notices processed, upcoming deadlines, urgent notices, pending tasks), deadline radar, category chart, upcoming and recent lists |
| **AI Notice Analyzer** | Upload a PDF (text or scanned), PNG/JPG photo or TXT, or paste text. Extraction uses PyMuPDF, with a Qwen vision model for OCR. GPT-OSS 120B on Groq returns structured JSON |
| **Hallucination guard** | The JSON is validated against a fixed schema. **Every date is checked against the source text, and any date that isn't written in the notice is removed** (a warning is shown) |
| **AI Assistant** | Ask questions across all notices or one notice. Uses sentence chunking and TF-IDF retrieval (word and char n-grams). Answers are grounded and cite their sources, and the assistant says when the answer isn't in your notices |
| **Task Manager** | Tasks are created automatically from action items. Includes deadlines, priority, overdue/this-week grouping, completion tracking and custom tasks |
| **Demo Mode** | 12 realistic sample notices (placements, internships, scholarships, exams, fees, events, workshop, hostel), loaded on first launch and **clearly labelled "Demo data"** |
| **Persistence** | SQLite (`data/notice2action.db`) |

**Without an API key** the app still works. Demo data is browsable. Uploads are processed by a transparent **rule-based** extractor, labelled *Rule-based* and never presented as AI. The assistant shows the most relevant passages instead of a generated answer.

## Tech stack
Python · Streamlit · custom CSS · Groq (GPT-OSS 120B, Qwen 3.8 vision, auto-fallback between models) · PyMuPDF · scikit-learn · SQLite · Plotly · python-dotenv

## Run locally
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then paste your key from https://console.groq.com/keys
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Push this folder to a GitHub repository. `.env`, `secrets.toml` and the database are git-ignored.
2. Go to [share.streamlit.io](https://share.streamlit.io), click **Create app**, pick the repo and set main file `app.py`. Under *Advanced settings*, choose Python 3.12.
3. In *Advanced settings → Secrets*, paste:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
4. Click **Deploy**.

> Streamlit Cloud's disk is ephemeral. Uploaded notices persist while the app is running and reset when it restarts, at which point demo data is re-seeded.

## Tests
```bash
python tests/test_core.py      # extraction, validation, demo data, SQLite, retrieval
python tests/test_ai_mock.py   # live-AI code path with a mocked Groq response
python tests/test_app.py       # headless run of every page + upload/analyze/chat/task flows
```

## Project structure
```
app.py              # Streamlit UI: pages, navigation
n2a/ai.py           # Groq client, analysis prompt, JSON validation, date grounding, rule-based fallback, Q&A, vision OCR
n2a/extract.py      # PDF / image / text extraction
n2a/retrieval.py    # chunking + TF-IDF semantic search
n2a/db.py           # SQLite persistence
n2a/demo_data.py    # sample notices (fictional institute & companies)
n2a/ui.py           # design system (CSS + HTML components)
```
