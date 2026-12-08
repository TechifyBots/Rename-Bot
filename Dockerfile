# syntax=docker/dockerfile:1
FROM python:3.14.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Asia/Kolkata

# ffmpeg: metadata rewrite + duration probes. tzdata: TZ env above.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        ffmpeg \
        tzdata \
    && rm -rf /var/lib/apt/lists/*

# Non-root user; /app stays writable (log file, downloads, session file).
RUN groupadd --system app \
    && useradd --system --gid app --no-log-init app \
    && mkdir -p /app \
    && chown app:app /app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app . .
RUN python -m compileall -q bot.py config.py helper plugins

USER app
CMD ["python", "bot.py"]
