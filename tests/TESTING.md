# Testing — DataPilot AI

All commands run from the repo root (`ai-agent-portfolio/`). Smoke checks need
**no API key and no network** except the explicit install step. Python 3.11/3.12
only (upstream pins predate 3.14).

## 1. Headless smoke test (no key, no network)

```bash
cd ai-agent-portfolio
python3 tests/smoke_test.py \
  --app app.py \
  --requirements requirements.txt \
  --data samples/sample_data.csv
# RESULT: PASS (5 pass, 0 skip, 0 fail) once deps are installed
```

Checks: `app.py` exists, requirements parse, `py_compile` passes (compiled,
never executed), Streamlit importable, sample CSV sanity (30 rows,
`date,product,region,units,revenue`). Exit `1` on any FAIL; missing Streamlit
is a SKIP with the install command, not a crash.

## 2. Unit/AppTest suite

Upstream tests adapted for the new layout (`tests/conftest.py` puts the repo
root on `sys.path`; entrypoint renamed to `app.py`). `test_upload_chart.py`
exercises upload → preview → native chart switching with a dummy key string
and **no model call** (Streamlit `AppTest`).

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt pytest
.venv/bin/python -m pytest tests/test_code_blocks.py tests/test_upload_chart.py -q
```

(`pytest` is a test-only dependency — intentionally not in `requirements.txt`.)

## 3. Run the app locally (headless server check)

```bash
source .venv/bin/activate
streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false
curl -s http://localhost:8501/healthz        # expect: ok
curl -s http://localhost:8501/_stcore/health # newer Streamlit health route
```

Stop with `Ctrl+C`. Then open `http://localhost:8501` for manual checks.

## 4. Without a real API key — actual expected behaviour

Verified from the code (no mock/demo answer mode exists upstream — do not
expect one):

1. App loads; sidebar warns *"Please enter your OpenAI API key to proceed."*
2. Enter **any non-empty string** in the key field: upload/preview/native
   chart (`Plot the uploaded data`) work fully locally — this is the no-spend
   demo path. Ship `samples/sample_data.csv` so reviewers can do this.
3. Clicking **Submit Query** with a dummy/invalid key (or a model ID your
   account can't access) shows an on-screen error
   (*"Error generating response from the agent: …"*) — it must **not** crash
   the page or hang. Record that as PASS for the no-key path; a live answer
   requires a real key (§5).

## 5. With a real OpenAI key (BYOK)

Paste your key in the sidebar (never commit it; the app does not read keys
from `.env`). If the default model `gpt-6-luna` errors as unavailable, change
the sidebar **OpenAI model ID** field or relaunch with
`OPENAI_MODEL=<model-your-account-can-access>`.

Manual checks with `samples/sample_data.csv`:

- "What is total revenue by region?"
- "Which product had the highest revenue?"
- "Show the monthly revenue trend."
- "Summarize this dataset."

Spot-check ground truth (stdlib only, total revenue $94,281.12):

```bash
python3 - <<'EOF'
import csv, collections
rows = list(csv.DictReader(open("samples/sample_data.csv")))
by_region = collections.Counter(); by_product = collections.Counter()
for r in rows:
    by_region[r["region"]] += float(r["revenue"])
    by_product[r["product"]] += float(r["revenue"])
print("by region :", {k: round(v, 2) for k, v in by_region.items()})
print("by product:", {k: round(v, 2) for k, v in by_product.items()})
print("total     :", round(sum(by_region.values()), 2), "| rows:", len(rows))
EOF
```

Regenerate the sample data deterministically: `python3 samples/make_sample.py`

## 6. Troubleshooting

| Symptom | Fix |
|---|---|
| `[SKIP] streamlit available` | Install deps in a 3.11/3.12 venv: `uv pip install --python .venv/bin/python -r requirements.txt` |
| `[FAIL] app.py exists` | Run from repo root or pass `--app <path>` |
| Install fails on Python 3.14 | Expected — use `uv venv --python 3.12 .venv` |
| Query errors immediately | Dummy key, invalid key, or model ID unavailable: use a real key you own and set the sidebar model ID / `OPENAI_MODEL` to a model your account can access |
| `curl` health checks fail | Server not up yet/wrong port: check the terminal URL, adjust `--server.port` |
