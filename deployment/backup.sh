#!/usr/bin/env bash
#
# Back up the Monash Hub database on the VPS.
#
#   /opt/monash-hub/repo/deployment/backup.sh
#
# Run by deploy.sh before every deploy and daily by
# deployment/systemd/monash-hub-backup.timer. Before the timer existed a backup
# was only taken when something was deployed, so a quiet fortnight meant the
# accounts, posts and ratings written in it were in no backup at all. Those are
# the part of the database a crawl cannot rebuild.
#
# Backups stay on the same disk as the database, which protects against a bad
# migration and nothing else. deployment/pull-backup.sh copies the newest one
# to another machine.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
BACKUP_DIR="${BACKUP_DIR:-/opt/monash-hub/backups}"
KEEP_DAYS="${KEEP_DAYS:-14}"
# Never prune below this many files, whatever their age: if the timer stops
# for a month, the last good backups must still be there.
KEEP_AT_LEAST="${KEEP_AT_LEAST:-7}"
COMPOSE=(docker compose -p monash-hub)

cd "$PROJECT_DIR"
mkdir -p "$BACKUP_DIR"

if ! "${COMPOSE[@]}" ps --status running --services 2>/dev/null | grep -qx postgres; then
  echo "    postgres is not running - nothing to back up"
  exit 0
fi

stamp="$(date -u +%Y%m%dT%H%M%SZ)"
target="$BACKUP_DIR/monashhub-$stamp.sql.gz"
# Read the two values needed rather than sourcing the file. .env is a Compose
# env file, not a shell script: Compose is happy with EMAIL_FROM_NAME=Monash
# Hub, and `.` is not.
db_user="$(sed -n 's/^POSTGRES_USER=//p' .env | tail -1)"
db_name="$(sed -n 's/^POSTGRES_DB=//p' .env | tail -1)"

# Written under a temporary name and renamed once complete, so a dump that
# dies halfway never looks like a backup.
"${COMPOSE[@]}" exec -T postgres \
  pg_dump -U "${db_user:-monashhub}" "${db_name:-monashhub}" \
  | gzip > "$target.partial"
gzip -t "$target.partial"
mv "$target.partial" "$target"
chmod 600 "$target"
echo "    saved $target ($(du -h "$target" | cut -f1))"

# Drop backups older than KEEP_DAYS, but keep the newest KEEP_AT_LEAST.
mapfile -t old < <(ls -1t "$BACKUP_DIR"/monashhub-*.sql.gz 2>/dev/null | tail -n +"$((KEEP_AT_LEAST + 1))")
for file in "${old[@]}"; do
  if [[ -n "$(find "$file" -mtime +"$KEEP_DAYS" 2>/dev/null)" ]]; then
    rm -f "$file"
  fi
done
rm -f "$BACKUP_DIR"/*.partial
