#!/usr/bin/env bash
#
# Deploy the China mainland read-only Monash Hub stack (Tencent Cloud Guangzhou).
#
#   /opt/monash-hub-cn/deployment/deploy-cn.sh                 # latest origin/main (git checkout)
#   /opt/monash-hub-cn/deployment/deploy-cn.sh --at <sha>      # already extracted commit (tarball deploy)
#
# Mirrors deployment/deploy.sh for docker-compose.cn.yml (project monash-hub-cn):
# builds api/web/migrate for a reviewed commit, tags previous images for rollback,
# applies Alembic migrations, restarts services, and verifies both API health
# (matching APP_COMMIT) and web rendering on loopback.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub-cn}"
ENV_FILE="${ENV_FILE:-.env.cn}"
COMPOSE=(docker compose -f docker-compose.cn.yml --env-file "$ENV_FILE" -p monash-hub-cn)

cd "$PROJECT_DIR"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "error: $PROJECT_DIR/$ENV_FILE is missing. Copy .env.cn.example and fill it in." >&2
  exit 1
fi

if [[ "${1:-}" != "--at" ]]; then
  sha_from_ssh="$(sed -nE 's/.*\b([0-9a-f]{40})\b.*/\1/p' <<<"${SSH_ORIGINAL_COMMAND:-}")"
  DEPLOY_SHA="${DEPLOY_SHA:-${1:-$sha_from_ssh}}"

  echo "==> Fetching origin"
  git fetch --prune origin
  if [[ -z "$DEPLOY_SHA" ]]; then
    DEPLOY_SHA="$(git rev-parse origin/main)"
  elif ! git merge-base --is-ancestor "$DEPLOY_SHA" origin/main; then
    echo "error: $DEPLOY_SHA is not on origin/main; only reviewed commits are deployed" >&2
    exit 1
  fi
  git checkout -q --detach "$DEPLOY_SHA"
  echo "    now at $(git rev-parse --short HEAD) - $(git log -1 --pretty=%s)"
  exec "$PROJECT_DIR/deployment/deploy-cn.sh" --at "$DEPLOY_SHA"
fi
DEPLOY_SHA="$2"

echo "==> Keeping running CN images as fallback"
for service in api web migrate; do
  if docker image inspect "monash-hub-cn-$service:latest" >/dev/null 2>&1; then
    docker tag "monash-hub-cn-$service:latest" "monash-hub-cn-$service:previous"
  fi
done

rollback() {
  echo "==> Rolling back CN containers to previous images" >&2
  local restored=0
  for service in api web; do
    if docker image inspect "monash-hub-cn-$service:previous" >/dev/null 2>&1; then
      docker tag "monash-hub-cn-$service:previous" "monash-hub-cn-$service:latest"
      restored=1
    fi
  done
  if [[ $restored -eq 1 ]]; then
    "${COMPOSE[@]}" up -d --no-build api web
    echo "    previous CN images restored" >&2
  else
    echo "    no previous CN images available" >&2
  fi
}

echo "==> Building CN images"
export APP_COMMIT="$DEPLOY_SHA"
"${COMPOSE[@]}" --profile tools build

echo "==> Running migrations on CN database"
"${COMPOSE[@]}" run --rm migrate

echo "==> Starting CN services"
"${COMPOSE[@]}" up -d

api_port="$(sed -n 's/^CN_API_PORT=//p' "$ENV_FILE" | tail -1)"
api_port="${api_port:-18100}"
web_port="$(sed -n 's/^CN_WEB_PORT=//p' "$ENV_FILE" | tail -1)"
web_port="${web_port:-18101}"

echo "==> Waiting for CN API health on 127.0.0.1:${api_port}"
for attempt in $(seq 1 30); do
  if curl -fsS "http://127.0.0.1:${api_port}/api/health" >/dev/null 2>&1; then
    break
  fi
  if [[ $attempt -eq 30 ]]; then
    echo "error: CN API did not become healthy" >&2
    "${COMPOSE[@]}" logs --tail 50 api >&2
    rollback
    exit 1
  fi
  sleep 2
done

echo "==> Verifying CN API commit and web response"
health_json="$(curl -fsS "http://127.0.0.1:${api_port}/api/health")"
if ! grep -q "$DEPLOY_SHA" <<<"$health_json"; then
  echo "error: CN API health commit mismatch: $health_json" >&2
  rollback
  exit 1
fi
if ! curl -fsS "http://127.0.0.1:${api_port}/api/v1/public/mamo" >/dev/null 2>&1; then
  echo "error: CN public mamo endpoint check failed" >&2
  rollback
  exit 1
fi

echo "==> Waiting for CN web on 127.0.0.1:${web_port}"
for attempt in $(seq 1 15); do
  if curl -fsS "http://127.0.0.1:${web_port}/" >/dev/null 2>&1; then
    break
  fi
  if [[ $attempt -eq 15 ]]; then
    echo "error: CN web homepage check failed on 127.0.0.1:${web_port}" >&2
    "${COMPOSE[@]}" logs --tail 50 web >&2
    rollback
    exit 1
  fi
  sleep 2
done

echo "==> Done: CN read-only stack is live at ${DEPLOY_SHA:0:7}"
echo "$health_json"
