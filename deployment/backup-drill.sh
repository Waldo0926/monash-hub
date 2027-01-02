#!/usr/bin/env bash
#
# Restore-drill the newest Monash Hub backup into a disposable temporary
# PostgreSQL database, verify table count and core row counts, then drop the
# temporary database. Never modifies the production database or existing dumps.
#
#   deployment/backup-drill.sh
#   deployment/backup-drill.sh /opt/monash-hub/backups/monashhub-20270102T044000Z.sql.gz
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
BACKUP_DIR="${BACKUP_DIR:-/opt/monash-hub/backups}"
MIN_TABLES="${MIN_TABLES:-10}"
MIN_ROWS_USERS="${MIN_ROWS_USERS:-1}"
MIN_ROWS_UNITS="${MIN_ROWS_UNITS:-100}"
MIN_ROWS_COURSES="${MIN_ROWS_COURSES:-1}"
MIN_ROWS_OFFICIAL_PAGES="${MIN_ROWS_OFFICIAL_PAGES:-100}"
MIN_ROWS_FAQ_ENTRIES="${MIN_ROWS_FAQ_ENTRIES:-1}"
MIN_ROWS_CONTENT_TRANSLATIONS="${MIN_ROWS_CONTENT_TRANSLATIONS:-1000}"
NO_NOTIFY="${NO_NOTIFY:-0}"
COMPOSE=(docker compose -p monash-hub)

cd "$PROJECT_DIR"

db_user=""
db_name=""
if [[ -f .env ]]; then
  db_user="$(sed -n 's/^POSTGRES_USER=//p' .env | tail -1)"
  db_name="$(sed -n 's/^POSTGRES_DB=//p' .env | tail -1)"
fi
db_user="${db_user:-monashhub}"
db_name="${db_name:-monashhub}"

tmp_db=""
cleanup() {
  if [[ -n "$tmp_db" ]]; then
    "${COMPOSE[@]}" exec -T postgres psql -v ON_ERROR_STOP=1 -U "$db_user" -d postgres \
      -c "DROP DATABASE IF EXISTS \"$tmp_db\" WITH (FORCE);" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

notify_failure() {
  local reason="$1"
  echo "FAIL: $reason" >&2
  if [[ "$NO_NOTIFY" != "1" ]]; then
    "${COMPOSE[@]}" exec -T api python -m app.core.notify \
      "Monash Hub backup restore drill failed" "$reason" || true
  fi
}

backup="${1:-}"
if [[ -z "$backup" ]]; then
  while IFS= read -r candidate; do
    backup="$candidate"
    break
  done < <(ls -1t "$BACKUP_DIR"/monashhub-*.sql.gz 2>/dev/null || true)
fi

if [[ -z "$backup" || ! -f "$backup" ]]; then
  notify_failure "no backup file found to restore-drill in $BACKUP_DIR"
  exit 1
fi

if ! gzip -t "$backup" 2>/dev/null; then
  notify_failure "backup file $(basename "$backup") failed gzip integrity check"
  exit 1
fi

stamp="$(date -u +%Y%m%d%H%M%S)"
tmp_db="monashhub_drill_${stamp}_$$"
if [[ "$tmp_db" == "$db_name" ]]; then
  notify_failure "temporary database name matches production database"
  exit 1
fi

echo "Restore drill: $(basename "$backup") -> temporary database $tmp_db"

if ! "${COMPOSE[@]}" exec -T postgres psql -v ON_ERROR_STOP=1 -U "$db_user" -d postgres \
  -c "CREATE DATABASE \"$tmp_db\";" >/dev/null; then
  notify_failure "Could not create temporary database $tmp_db for $(basename "$backup")"
  exit 1
fi

if ! gunzip -c "$backup" | "${COMPOSE[@]}" exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U "$db_user" -d "$tmp_db" >/dev/null; then
  notify_failure "psql restore failed for $(basename "$backup") into $tmp_db"
  exit 1
fi

if ! output="$("${COMPOSE[@]}" exec -T api python -m app.core.backup_check verify-db \
  --database-name "$tmp_db" \
  --min-tables "$MIN_TABLES" \
  --min-rows "users=$MIN_ROWS_USERS" \
  --min-rows "units=$MIN_ROWS_UNITS" \
  --min-rows "courses=$MIN_ROWS_COURSES" \
  --min-rows "official_pages=$MIN_ROWS_OFFICIAL_PAGES" \
  --min-rows "faq_entries=$MIN_ROWS_FAQ_ENTRIES" \
  --min-rows "content_translations=$MIN_ROWS_CONTENT_TRANSLATIONS" \
  --json 2>&1)"; then
  notify_failure "Verification failed for $(basename "$backup"): $output"
  exit 1
fi

echo "PASS: $(basename "$backup") verified on $tmp_db"
echo "$output"
