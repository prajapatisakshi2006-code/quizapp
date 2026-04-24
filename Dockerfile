# ─────────────────────────────────────────────────────
#  Stage 1 – Build dependencies
# ─────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends gcc libffi-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --upgrade pip \
    && pip install --prefix=/install --no-cache-dir -r requirements.txt


# ─────────────────────────────────────────────────────
#  Stage 2 – Runtime image
# ─────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

LABEL description="QuizFlow – Quiz web app with auto-scaling"

COPY --from=builder /install /usr/local

WORKDIR /app

RUN groupadd -r quizapp && useradd -r -g quizapp quizapp

# Copy application files
COPY app.py .
COPY index.html .
COPY login.html .
COPY requirements.txt .

RUN chown -R quizapp:quizapp /app



EXPOSE 5007

ENV FLASK_ENV=production \
    PORT=5007 \
    GUNICORN_WORKERS=4 \
    GUNICORN_THREADS=4

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5007/health')" || exit 1

CMD gunicorn --workers ${GUNICORN_WORKERS} \
             --threads ${GUNICORN_THREADS} \
             --bind 0.0.0.0:${PORT} \
             --access-logfile - \
             --error-logfile - \
             app:app