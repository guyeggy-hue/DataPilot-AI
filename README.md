# DataPilot AI

**Chat with your data — AI analyst for CSV/Excel files**

[![License](https://img.shields.io/badge/License-Apache--2.0-green)](LICENSE)

> 🔗 **Live demo:** [TODO — add deployed URL after deploying (see `DEPLOY.md`), e.g. Hugging Face Spaces or Streamlit Cloud]

<!-- TODO(owner): add a real screenshot or short demo GIF here, e.g. docs/demo.gif —
     upload samples/sample_data.csv, show the native chart, then one Submit Query answer. -->

Upload a CSV or Excel file and ask questions about it in plain English — no SQL
or pandas knowledge required. Behind the scenes an Agno agent with DuckDB and
Pandas tools generates SQL against your data and answers in Markdown.

- 📁 Upload `.csv` or `.xlsx` — preview the table and columns instantly
- 📈 Plot the data natively (line/bar) — **works locally, no API spend**
- 💬 Ask questions like *"total revenue by region?"* — the agent writes and runs DuckDB SQL
- ⬇️ Download the Python snippet behind an answer for review (generated code is **never executed** by the app)

## How it works

```text
Browser ──▶ Streamlit UI (app.py)
              │  upload CSV/XLSX
              ▼
        pandas: clean dates/numerics ──▶ temp CSV ──▶ DuckDB table `uploaded_data`
              │                                              │
              ├─ preview + native charts (local, no LLM)     │
              │                                              ▼
              └─ your question ──▶ OpenAI Responses API (Agno agent + DuckDB/Pandas tools)
                                          │
                                          ▼
                             Markdown answer (+ optional Python download)
```

1. **Upload** — the file is read with pandas; date/numeric columns are coerced.
2. **Preview & plot** — table, column list, and native Streamlit charts. This path makes **no LLM call**.
3. **Ask** — on *Submit Query*, the Agno agent (OpenAI Responses model + DuckDB/Pandas tools) answers from the `uploaded_data` table.
4. **Review** — any Python code block in the answer can be downloaded as `analysis.py` for inspection; the app itself never runs it.

## Tech stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io) 1.41.1 (pinned upstream) |
| Data | [pandas](https://pandas.pydata.org), [DuckDB](https://duckdb.org) (via Agno tools), openpyxl for Excel |
| Agent | [Agno](https://www.agno.com) `Agent` + `OpenAIResponses` model |
| LLM | OpenAI Responses API — **bring your own key (BYOK)**, entered in the sidebar at runtime |
| Language | Python 3.11–3.12 (upstream pins predate Python 3.14) |

## Run it locally

### 1. Clone and create the environment

```bash
git clone [TODO: your repo URL]
cd ai-agent-portfolio        # this repo's folder name

# Option A: uv (recommended)
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt

# Option B: venv + pip
python3.12 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Launch

```bash
# if you used uv, activate the venv first:
source .venv/bin/activate
streamlit run app.py         # http://localhost:8501
```

### 3. Use it (no `.env` key needed)

1. In the **sidebar**, paste *your own* OpenAI API key (password field). It is
   kept only in your session and sent only to OpenAI when you submit a query —
   it is never written to disk by this app. **Never commit a key.**
2. Optionally change the **OpenAI model ID** in the sidebar if the default
   (`gpt-6-luna`) isn't available on your account, or set it before launch
   with `OPENAI_MODEL=<model-id>` (see `.env.example`).
3. Upload `samples/sample_data.csv` (30 rows: `date, product, region, units, revenue`)
   or your own CSV/XLSX, try **Plot the uploaded data**, then ask a question and
   click **Submit Query** (this is the only step that calls OpenAI and costs credits).

> No key handy? Preview and native charts still work after entering any
> non-empty text in the key field — no LLM call is made until *Submit Query*.

## Example questions

- "What is total revenue by region?"
- "Which product had the highest revenue?"
- "Show the monthly revenue trend."
- "Summarize this dataset: row count, columns, and any missing values."

Try uploading `samples/sample_data.csv` and compare answers with the totals in
`tests/TESTING.md`.

## Project structure

```text
.
├── app.py                  # Streamlit entrypoint (renamed from upstream ai_data_analyst.py)
├── code_blocks.py          # extracts Python snippets from model Markdown (download-only)
├── requirements.txt
├── samples/
│   ├── sample_data.csv     # 30-row demo dataset (date, product, region, units, revenue)
│   └── make_sample.py      # regenerates sample_data.csv deterministically
├── tests/
│   ├── test_code_blocks.py
│   ├── test_upload_chart.py
│   ├── smoke_test.py       # headless checks, no key/network
│   └── TESTING.md
├── Dockerfile / docker-compose.yml / hf-space-README.md / DEPLOY.md
├── ATTRIBUTION.md          # upstream credit + license notice — keep this file
└── LICENSE                 # Apache-2.0 (upstream license, retained verbatim)
```

## Changes from upstream

Core agent logic (preprocessing, DuckDB loading, Agno agent setup,
`code_blocks.py`) is unchanged from upstream except where noted. My changes:

- Renamed entrypoint `ai_data_analyst.py` → `app.py` (standard Streamlit/deploy naming) and added `st.set_page_config`, DataPilot AI branding, a privacy notice, and footer attribution
- Added a configurable **OpenAI model-ID field** in the sidebar (env `OPENAI_MODEL` still sets the default), so the app works when the upstream default model isn't on your account
- Added the sample dataset + generator, adapted upstream tests for the new layout, and a headless smoke test
- Added deployment configs (Docker, Hugging Face Spaces, Streamlit Cloud notes in `DEPLOY.md`)

## Known limitations

- **Demo only — no auth.** Don't upload sensitive/confidential data; submitted
  queries and results go to OpenAI.
- Upstream writes the preprocessed upload to a temp CSV in the system temp
  directory and does not clean it up; treat the host as disposable.
- OpenAI has no guaranteed free tier: *Submit Query* spends your key's credits.
  Preview/charts are local and free.
- CSV/XLSX only. Unusual column names/types may produce poor answers — test
  with `samples/sample_data.csv` first.

## Credits / Attribution

Built by **Tejash Kumar**, based on `ai_data_analysis_agent`
(`starter_ai_agents/ai_data_analysis_agent/`) from
[Shubhamsaboo/awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps)
(Apache-2.0). This is a rebranded portfolio adaptation — the upstream authors
retain copyright in their contributions and this project is not presented as
entirely original work. See [`ATTRIBUTION.md`](ATTRIBUTION.md).

## License

Apache License 2.0 — see [`LICENSE`](LICENSE) for the full upstream text.

---

<!-- TODO(owner) before publishing:
     1. Add the live demo URL (badge + line at top) after deploying per DEPLOY.md.
     2. Add docs/demo.gif or a screenshot.
     3. Fill the clone URL above with your published repo URL. -->
<!-- Owner name in this README/app footer: Tejash Kumar -->
