# BINANCE AMT ORDERFLOW PRO (DEMO ONLY) - single container for hosting (e.g. Render).
# Build context: this folder.  docker build -t bamt .
# The dashboard (Next.js standalone) listens on $PORT; the FastAPI backend stays on 127.0.0.1:8000.

# ---------- dashboard build ----------
FROM node:22-slim AS web
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
ENV BAMT_STANDALONE=1 NEXT_TELEMETRY_DISABLED=1
RUN npm run build \
 && cp -r .next/static .next/standalone/.next/static \
 && rm -f .next/standalone/.env .next/standalone/.env.production

# ---------- runtime ----------
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NEXT_TELEMETRY_DISABLED=1 \
    DEMO_ONLY=true BAMT_REQUIRE_AUTH=true BAMT_DATA_DIR=/app/data
COPY --from=web /usr/local/bin/node /usr/local/bin/node
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/bamt backend/bamt
COPY run.py run.py
COPY --from=web /src/.next/standalone web
RUN useradd --create-home --uid 10001 bamt && mkdir -p /app/data && chown -R bamt /app/data
USER bamt
EXPOSE 10000
CMD ["python", "run.py", "--container"]
