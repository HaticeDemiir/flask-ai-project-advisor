FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 appuser

COPY app.py ai_handler.py ./
COPY templates/ ./templates/
COPY static/ ./static/
RUN mkdir -p static/pdfs && chown -R appuser:appuser /app
USER appuser

EXPOSE 5001
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s --retries=6 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5001/', timeout=2)" || exit 1

# Analysis makes nine sequential API requests (up to 45 seconds each).
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "1", "--threads", "4", "--timeout", "480", "--access-logfile", "-", "app:app"]
