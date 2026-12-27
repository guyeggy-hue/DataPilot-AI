# Deploy — DataPilot AI

Single Streamlit app. Facts verified against `app.py` (not generic assumptions):

| Fact | Consequence |
|---|---|
| Entrypoint is `app.py` at repo root; imports `code_blocks.py` beside it | Ship **both** files everywhere; set main file `app.py` on Streamlit Cloud |
| Dependencies in `requirements.txt` at repo root (Streamlit pinned `1.41.1`) | Use Python **3.11/3.12** — the pins predate Python 3.14 |
| **BYOK:** visitor pastes their own OpenAI key in the sidebar at runtime | **No host secret/key is required.** Never embed your own key in a public demo |
| Only optional env var: `OPENAI_MODEL` (default model ID; also editable in sidebar) | Set it as a host *variable* only if you want a different default |
| Port 8501, headless | Matches `Dockerfile` / Compose |

## Option 1 — Local (fastest verification)

```bash
cd ai-agent-portfolio
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
source .venv/bin/activate
streamlit run app.py            # http://localhost:8501
# paste YOUR OpenAI key in the sidebar — no .env needed
```

## Option 2 — Docker (local demo)

Requires Docker Desktop/Engine with Compose v2 (not available on the build
machine used for this repo — configs are ready but were not image-tested there).

```bash
cd ai-agent-portfolio
docker compose up --build       # http://localhost:8501
docker compose down             # stop
```

No `.env` is required. Optionally `OPENAI_MODEL=<id> docker compose up --build`
to change the default model. Visitors still supply their own key in the UI.

## Option 3 — Hugging Face Spaces (free public demo)

1. Create a free account at <https://huggingface.co>.
2. **New Space** → SDK **Streamlit**, hardware **CPU Basic** (free is enough),
   license Apache-2.0.
3. Push/upload to the Space repo: `app.py`, **`code_blocks.py`** (required —
   `app.py` imports it), `requirements.txt`, and optionally `samples/`.
   Do **not** upload `.env` or any real key (none is needed).
4. Replace the Space `README.md` with `hf-space-README.md` from this repo
   (its frontmatter sets `sdk: streamlit`, `app_file: app.py`).
5. Optional: Settings → Variables and secrets → add `OPENAI_MODEL` only if you
   want a non-default model ID. **Do not add your personal OpenAI key as a
   Space secret for a public demo** — visitors use BYOK in the sidebar.
6. Wait for the build to go green and open the Space URL. Free Spaces sleep
   when idle (~30–60s wake).

## Option 4 — Streamlit Community Cloud (free)

1. Push this repo to a **public GitHub** repo (contains `app.py`,
   `code_blocks.py`, `requirements.txt`).
2. <https://streamlit.io/cloud> → **New app** → repo/branch, **Main file path:
   `app.py`**, Python 3.12 if offered.
3. Deploy. **No secrets are needed** (BYOK). Optionally add `OPENAI_MODEL` in
   App settings → Secrets only to change the default model ID.
4. Note the app URL and put it in `README.md` (replace the TODO demo line).

## Pre-publish checklist

- [ ] `grep -RInE "sk-[A-Za-z0-9]{10,}" --exclude-dir=.venv --exclude-dir=.git .` returns nothing
- [ ] `.env` is git-ignored and not committed (`git status` clean of secrets)
- [ ] Local run verified: upload `samples/sample_data.csv`, preview + chart render with no model spend; one *Submit Query* with a real key (if available) returns a sane answer
- [ ] `OPENAI_MODEL` sidebar/default tested against an account that can access the model (upstream default is `gpt-6-luna`)
- [ ] README demo URL + screenshot added; owner name (Tejash Kumar) shown in app footer/README
