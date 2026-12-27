---
title: DataPilot AI
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: "1.41.1"
app_file: app.py
pinned: false
license: apache-2.0
---

# DataPilot AI — Chat with your data

> **Deploy note:** copy this file to the Space repo root as `README.md`
> (keep the frontmatter). Upload `app.py`, **`code_blocks.py`** (imported by
> `app.py`), and `requirements.txt` alongside it. Python 3.11/3.12.

Upload a CSV or Excel file and ask questions in plain English. An Agno agent
with DuckDB/Pandas tools generates SQL against your data and answers in
Markdown. Upload preview and native charts work locally; only *Submit Query*
calls OpenAI.

## API key — bring your own (BYOK)

There is **no key configured on this Space** and none is needed in secrets.
Paste your own OpenAI API key in the sidebar at runtime; it stays in your
session and is sent only to OpenAI when you submit a query. Never use a key
you don't own, and never enter a key on a machine you don't trust.

Optional Space variable: `OPENAI_MODEL` — default model ID if you want
something other than the app default (also editable in the sidebar).

## Run locally

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
source .venv/bin/activate
streamlit run app.py    # http://localhost:8501 — paste your key in the sidebar
```

## Notes

- Demo only: don't upload sensitive/confidential data.
- Free Spaces sleep when idle; first load after wake can take ~30–60s.
- Credit: based on `ai_data_analysis_agent` from Shubhamsaboo/awesome-llm-apps (Apache-2.0).
