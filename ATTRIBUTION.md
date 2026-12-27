# Attribution

## Upstream project

This project — **DataPilot AI** — is built by **Tejash Kumar**, based on the
**AI Data Analysis Agent** (`starter_ai_agents/ai_data_analysis_agent/`) from
[Shubhamsaboo/awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps),
licensed under the **Apache License, Version 2.0**.

- Upstream repository: <https://github.com/Shubhamsaboo/awesome-llm-apps>
- Upstream agent: `starter_ai_agents/ai_data_analysis_agent/` (`ai_data_analyst.py`, `code_blocks.py`)
- License: Apache-2.0 — <https://www.apache.org/licenses/LICENSE-2.0>

## What this means

- The original code and any directly derived material remain copyrighted by their
  respective upstream authors. This rebrand does **not** claim authorship of the
  upstream work.
- Under Apache-2.0 this project may be used, modified, and redistributed, provided
  that:
  1. the `LICENSE` file (full Apache-2.0 text) is retained in this repository;
  2. this attribution/notice is retained;
  3. modified files carry a notice stating that they were changed (see the header
     comment in `app.py` and "Changes from upstream" in `README.md`);
  4. no upstream author, project, or trademark is used to imply endorsement of
     this project.
- The software is provided "AS IS", without warranty of any kind (see `LICENSE`).

## Portfolio rebrand notes

- App name / tagline ("DataPilot AI" / "Chat with your data — AI analyst for
  CSV/Excel files") and the "Tejash Kumar" owner line are presentation changes only.
- Changes from upstream (also listed in `README.md`):
  - Entrypoint renamed `ai_data_analyst.py` → `app.py`; added `st.set_page_config`,
    branding, privacy notice, and footer attribution in `app.py`
  - Configurable OpenAI model-ID sidebar field (default from `OPENAI_MODEL` env or `gpt-6-luna`)
  - Added `samples/` demo dataset, adapted tests under `tests/`, headless smoke test
  - Added deployment files (`Dockerfile`, `docker-compose.yml`, `hf-space-README.md`, `DEPLOY.md`)
  - Core logic (`preprocess_and_save`, DuckDB load, Agno agent, `code_blocks.py`) unchanged otherwise

## Keep this file

Do not delete this file when publishing the portfolio repo.
