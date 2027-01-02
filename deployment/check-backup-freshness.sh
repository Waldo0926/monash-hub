#!/usr/bin/env bash
#
# Check that the newest Monash Hub database backup is valid and younger than
# MAX_AGE_HOURS (default: 36 hours). Sends one alert email via app.core.notify
# when stale, missing, or corrupt, throttled to at most once every 24 hours.
#
#   deployment/check-backup-freshness.sh
#   BACKUP_DIR=/tmp/test-backups MAX_AGE_HOURS=36 NO_NOTIFY=1 deployment/check-backup-freshness.sh
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
BACKUP_DIR="${BACKUP_DIR:-/opt/monash-hub/backups}"
STATE_DIR="${STATE_DIR:-/opt/monash-hub/state}"
MAX_AGE_HOURS="${MAX_AGE_HOURS:-36}"
REPEAT_SECONDS="${REPEAT_SECONDS:-86400}"
NO_NOTIFY="${NO_NOTIFY:-0}"
COMPOSE=(docker compose -p monash-hub)

mtime() { stat -c %Y "$1" 2>/dev/null || stat -f %m "$1"; }

send_alert() {
  local message="$1"
  echo "FAIL: $message" >&2
  if [[ "$NO_NOTIFY" == "1" ]]; then
    return 0
  fi
  mkdir -p "$STATE_DIR"
  local marker="$STATE_DIR/backup-stale.alerted"
  local now
  now="$(date +%s)"
  if [[ -f "$marker" ]]; then
    local last
    last="$(mtime "$marker")"
    if (( now - last < REPEAT_SECONDS )); then
      return 0
    fi
  fi
  touch "$marker"
  cd "$PROJECT_DIR"
  "${COMPOSE[@]}" exec -T api python -m app.core.notify \
    "Monash Hub backup freshness alert" "$message" || true
}

if [[ ! -d "$BACKUP_DIR" ]]; then
  send_alert "Backup directory does not exist: $BACKUP_DIR"
  exit 1
fi

latest=""
while IFS= read -r candidate; do
  latest="$candidate"
  break
done < <(ls -1t "$BACKUP_DIR"/monashhub-*.sql.gz 2>/dev/null || true)

if [[ -z "$latest" ]]; then
  send_alert "No monashhub-*.sql.gz backups found in $BACKUP_DIR"
  exit 1
fi

if [[ ! -s "$latest" ]]; then
  send_alert "Latest backup is empty: $(basename "$latest")"
  exit 1
fi

if ! gzip -t "$latest" 2>/dev/null; then
  send_alert "Latest backup failed gzip integrity check: $(basename "$latest")"
  exit 1
fi

now="$(date +%s)"
file_mtime="$(mtime "$latest")"
age_seconds=$(( now - file_mtime ))
if (( age_seconds < 0 )); then
  age_seconds=0
fi
max_seconds=$(( MAX_AGE_HOURS * 3600 ))
age_hours=$(( age_seconds / 3600 ))

if (( age_seconds > max_seconds )); then
  send_alert "Latest backup $(basename "$latest") is ${age_hours}h old (threshold: ${MAX_AGE_HOURS}h) in $BACKUP_DIR"
  exit 1
fi

rm -f "$STATE_DIR/backup-stale.alerted" 2>/dev/null || true
echo "OK: $(basename "$latest") (${age_hours}h old <= ${MAX_AGE_HOURS}h)"
