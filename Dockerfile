# Generic Streamlit AI agent app — Dockerfile
# Assumptions: entrypoint is `app.py` at repo root, deps in `requirements.txt`.
# Build:  docker build -t streamlit-agent .
# Run:    docker run --rm -p 8501:8501 --env-file .env streamlit-agent
#         then open http://localhost:8501

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app

# System deps kept minimal; extend here only if requirements need them
# (e.g. build-essential, libpq-dev). slim is enough for most LLM SDKs.
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1

CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true", \
     "--browser.gatherUsageStats=false"]
