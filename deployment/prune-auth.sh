#!/usr/bin/env bash
#
# Prune expired rate-limit and email verification rows on the VPS.
#
#   /opt/monash-hub/repo/deployment/prune-auth.sh
#
# Run daily by deployment/systemd/monash-hub-prune-auth.timer. Auth endpoints
# also trigger probabilistic pruning on 1 in 200 requests, which is not enough
# to clear expired rows during quiet periods.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
COMPOSE=(docker compose -p monash-hub)

cd "$PROJECT_DIR"

if ! "${COMPOSE[@]}" ps --status running --services 2>/dev/null | grep -qx api; then
  echo "error: api service is not running; cannot prune auth tables" >&2
  exit 1
fi

"${COMPOSE[@]}" exec -T api python -m app.core.prune_auth "$@"
