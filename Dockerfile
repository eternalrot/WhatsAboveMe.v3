# Dockerfile
# Defines how to build the What's Above Me? container image

# ── Base image ────────────────────────────────────────────
# Use official Python 3.12 slim image
# "slim" = minimal size, no unnecessary packages
FROM python:3.12-slim

# ── Metadata ──────────────────────────────────────────────
LABEL maintainer="Pavlo Budko"
LABEL description="What's Above Me? — Satellite Tracker"
LABEL version="1.0"

# ── Environment variables ─────────────────────────────────
# Prevents Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# Prevents Python from buffering stdout/stderr
# Makes logs appear immediately in Docker logs
ENV PYTHONUNBUFFERED=1

# Flask settings
ENV FLASK_APP=app.py
ENV FLASK_ENV=production

# ── Working directory ─────────────────────────────────────
# All commands below run inside this folder
WORKDIR /app

# ── Install dependencies ──────────────────────────────────
# Copy requirements first — Docker caches this layer
# If requirements.txt hasn't changed, Docker skips pip install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application code ─────────────────────────────────
# Copy everything except files listed in .dockerignore
COPY . .

# ── Create necessary directories ──────────────────────────
RUN mkdir -p static templates

# ── Expose port ───────────────────────────────────────────
# Tell Docker this container listens on port 5000
EXPOSE 5000

# ── Health check ──────────────────────────────────────────
# Docker will check if the app is running every 30 seconds
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000')" \
    || exit 1

# ── Start command ─────────────────────────────────────────
# Use gunicorn for production (more reliable than Flask dev server)
# Workers=2: handle 2 requests simultaneously
CMD ["python", "app.py"]