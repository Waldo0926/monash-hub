#!/usr/bin/env bash
#
# Copy the newest Monash Hub database backup off the VPS.
#
#   deployment/pull-backup.sh                 # into ~/Backups/monash-hub
#   SERVER=mcs21-vps DEST=/Volumes/x deployment/pull-backup.sh
#
# Run on a machine that is not the VPS (a Mac, a home server). The backups the
# VPS keeps are on the same disk as the database; this is the copy that is still
# there if the VPS is not, including when its rental ends.
set -euo pipefail

SERVER="${SERVER:-mcs21-vps}"
REMOTE_DIR="${REMOTE_DIR:-/opt/monash-hub/backups}"
DEST="${DEST:-$HOME/Backups/monash-hub}"
KEEP="${KEEP:-10}"

mkdir -p "$DEST"
latest="$(ssh -o BatchMode=yes "$SERVER" "ls -1t $REMOTE_DIR/monashhub-*.sql.gz | head -1")"
if [[ -z "$latest" ]]; then
  echo "no backup found in $SERVER:$REMOTE_DIR" >&2
  exit 1
fi
name="$(basename "$latest")"
if [[ -f "$DEST/$name" ]]; then
  echo "already have $name"
else
  scp -q -o BatchMode=yes "$SERVER:$latest" "$DEST/$name.partial"
  gzip -t "$DEST/$name.partial"
  mv "$DEST/$name.partial" "$DEST/$name"
  echo "copied $name to $DEST"
fi
# Keep the newest KEEP copies here.
ls -1t "$DEST"/monashhub-*.sql.gz | tail -n +"$((KEEP + 1))" | while read -r file; do rm -f "$file"; done
