# AgentPay Nexus API — container image for Choreo (and Docker Compose).
# Choreo requirements: numeric non-root USER between 10000 and 20000, and a read-only
# filesystem except /tmp (so the SQLite fallback lives in /tmp; use PostgreSQL in Choreo).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DATABASE_URL=sqlite:////tmp/agentpay.db

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY openapi.yaml ./openapi.yaml

USER 10014
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
