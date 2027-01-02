#!/usr/bin/env bash
#
# Which harvest machines still deliver. Runs on the server.
#
#   deployment/harvest-sources.sh seen j1900        # a machine finished a run
#   deployment/harvest-sources.sh check 240 j1900 mac
#                                 # one line per machine silent for over 240 hours
#
# Two machines read the official pages. The crawl alert only looks at the
# newest stored harvest, so from 2026-12-04 one of them failed every week and
# nobody heard, because the other one kept delivering.
#
# check prints a machine again only after seven days, so one that is switched
# off for a month is four mails, not one a day.
set -euo pipefail

STATE_DIR="${STATE_DIR:-/opt/monash-hub/state}"
DIR="$STATE_DIR/harvest-sources"
REPEAT_SECONDS=604800

usage() {
  echo "usage: $0 seen SOURCE | check MAX_HOURS SOURCE..." >&2
  exit 2
}

# The name becomes a file name here and arrives over ssh.
valid() { [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]]; }

mtime() { stat -c %Y "$1" 2>/dev/null || stat -f %m "$1"; }

command="${1:-}"
shift || usage
case "$command" in
  seen)
    if [[ $# -ne 1 ]] || ! valid "$1"; then usage; fi
    mkdir -p "$DIR"
    touch "$DIR/$1.seen"
    ;;
  check)
    [[ $# -ge 1 && "$1" =~ ^[0-9]+$ ]] || usage
    max_hours="$1"
    shift
    mkdir -p "$DIR"
    now="$(date +%s)"
    for source in "$@"; do
      if ! valid "$source"; then
        echo "harvest machine '$source': not a valid name in OFFICIAL_HARVEST_SOURCES"
        continue
      fi
      if [[ -f "$DIR/$source.seen" ]]; then
        since="$(mtime "$DIR/$source.seen")"
        what="last finished a run"
      else
        # Counted from the first check, or adding a name would mail at once.
        [[ -f "$DIR/$source.expected" ]] || touch "$DIR/$source.expected"
        since="$(mtime "$DIR/$source.expected")"
        what="has not finished a run since it was listed"
      fi
      age=$(( now - since ))
      (( age > max_hours * 3600 )) || continue
      # Only a mail about this silence counts, not one from before it reported.
      if [[ -f "$DIR/$source.alerted" ]]; then
        alerted="$(mtime "$DIR/$source.alerted")"
        if (( alerted > since && now - alerted < REPEAT_SECONDS )); then
          continue
        fi
      fi
      touch "$DIR/$source.alerted"
      echo "harvest machine $source $what $(( age / 86400 ))d $(( age % 86400 / 3600 ))h ago," \
        "past the $max_hours hours allowed. Check the harvest log on that machine."
    done
    ;;
  *) usage ;;
esac
