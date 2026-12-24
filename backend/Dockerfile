# API image. Also used by the crawler service, which runs the same code with a
# different command - see crawler/Dockerfile for the browser-enabled variant.
FROM python:3.15-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# glibc gives threads their own malloc arenas, up to 8 per core, and rarely
# hands the memory back. Requests run on a thread pool here, so the API kept
# growing until its container limit. Two arenas kept it flat in a load test.
ENV MALLOC_ARENA_MAX=2

WORKDIR /srv

ARG PIP_INDEX_URL=""
COPY backend/requirements.txt /srv/backend/requirements.txt
RUN pip install --no-cache-dir ${PIP_INDEX_URL:+-i "$PIP_INDEX_URL"} -r /srv/backend/requirements.txt

COPY backend /srv/backend
COPY crawler /srv/crawler
# 马莫百科 post list, shared with the website (app/knowledge/public_content.py).
COPY frontend/data/mamo-posts.json /srv/frontend/data/mamo-posts.json

# Both packages are importable: the crawler reads the parsers and models that
# live in the backend app.
ENV PYTHONPATH=/srv/backend:/srv

WORKDIR /srv/backend

# The commit being built, so /api/health can report it. Compose passes it from
# APP_COMMIT in the environment; deploy.sh sets that to the SHA it checked out.
ARG APP_COMMIT=""
ENV APP_COMMIT=$APP_COMMIT

# Runs unprivileged. Nothing here needs to write to the image.
RUN useradd --system --create-home --uid 10001 monashhub && chown -R monashhub /srv
USER monashhub

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4).status == 200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*", "--no-access-log"]
