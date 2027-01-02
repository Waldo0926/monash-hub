#!/usr/bin/env bash
#
# Read the due official pages on a machine Monash answers and store them on the
# server. For a home machine, with OFFICIAL_FETCH=harvest set on the server.
#
#   SERVER=my-vps deployment/harvest-relay.sh
#
# Run weekly by deployment/systemd/monash-hub-harvest.timer, settings in
# /etc/monash-hub-harvest.env (see the service file). For each host:
#
#   1. ask the server which pages are due (crawl.sh official-due)
#   2. read only those, with the same fetcher and robots rules as the server
#   3. copy the file over and store it (crawl.sh official-harvest)
#
# The server keeps the refresh tiers, so this asks Monash for what a crawl on
# the server would have asked for, not every page every day. A host whose read
# or store fails is retried the next week; the server mails once nothing has
# been stored for OFFICIAL_HARVEST_MAX_HOURS, by anyone or by this machine.
# A run that worked reports SOURCE to the server (harvest-sources.sh).
set -euo pipefail

SERVER="${SERVER:?SERVER must be the ssh host of the Monash Hub server}"
SERVER_REPO="${SERVER_REPO:-/opt/monash-hub/repo}"
SERVER_DIR="${SERVER_DIR:-/opt/monash-hub/harvest}"
WORK_DIR="${WORK_DIR:-/data/monash-hub-harvest}"
REPO_DIR="${REPO_DIR:-$WORK_DIR/repo}"
VENV="${VENV:-$WORK_DIR/venv}"
HOSTS="${HOSTS:-www.monash.edu www.monash.edu.my}"
KEEP_DAYS="${KEEP_DAYS:-7}"
# This machine in the server's OFFICIAL_HARVEST_SOURCES.
SOURCE="${SOURCE:-$(hostname -s)}"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-$WORK_DIR/ms-playwright}"

mkdir -p "$WORK_DIR/out"
exec 9>"$WORK_DIR/relay.lock"
if ! flock -n 9; then
  echo "a harvest is already running; skipping this one"
  exit 0
fi

# Before the cooldown starts, so that a repaired machine can run the same week.
# A virtual environment cannot be moved: its scripts keep the old path. One that
# was moved failed here every week from 2026-12-04 with only "cannot execute".
if ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
  echo "error: $VENV/bin/python does not run or has no pip. Create the virtual" \
    "environment again at this path, do not move or copy one here:" \
    "python3 -m venv --clear $VENV" >&2
  exit 1
fi

# Failed attempts cool down too. Reloading the timer or restarting this
# service must not cause a second batch of upstream requests the same week.
marker="$WORK_DIR/last-attempt"
if [[ -f "$marker" ]] && (( $(date +%s) - $(stat -c %Y "$marker") < 518400 )); then
  echo "weekly cooldown: no upstream requests"
  exit 0
fi
touch "$marker"

# The seed list has to be the server's, or slugs it asks for are unknown here.
git -C "$REPO_DIR" pull -q --ff-only
cd "$REPO_DIR"
# The bounded programme catalogue is imported from backend/app by seeds.py.
# Harvest has no database dependency, but still needs both package roots.
export PYTHONPATH="$REPO_DIR/backend:$REPO_DIR${PYTHONPATH:+:$PYTHONPATH}"

# Only what the harvest imports, at the versions the server pins. The
# translation model in crawler/requirements.txt is not needed to read pages.
"$VENV/bin/python" -m pip install -q \
  $(grep -E '^(beautifulsoup4|lxml|httpx)==' backend/requirements.txt) \
  $(grep -E '^playwright==' crawler/requirements.txt)
"$VENV/bin/python" -m playwright install chromium

stamp="$(date +%F)"
failed=0

relay() {
  local host="$1" slugs file
  slugs="$(ssh "$SERVER" "$SERVER_REPO/deployment/crawl.sh official-due $host" | tail -1)"
  if [[ -z "$slugs" ]]; then
    echo "$host: nothing is due"
    return 0
  fi
  echo "$host: $(tr ',' '\n' <<<"$slugs" | wc -l) pages due"
  file="$WORK_DIR/out/$host-$stamp.jsonl.gz"
  # Resumes the file if today's run was stopped part way.
  "$VENV/bin/python" -m crawler.official.harvest --host "$host" --out "$file" --slugs "$slugs" --min-interval 10
  ssh "$SERVER" "mkdir -p $SERVER_DIR"
  scp -q "$file" "$SERVER:$SERVER_DIR/"
  ssh "$SERVER" "$SERVER_REPO/deployment/crawl.sh official-harvest $SERVER_DIR/$(basename "$file")"
  echo "$host: stored"
}

# One host each: the throttle is per host, and the two sites do not share one.
pids=()
for host in $HOSTS; do
  relay "$host" > >(sed -u "s/^/[$host] /") 2>&1 &
  pids+=("$!")
done
for pid in "${pids[@]}"; do
  wait "$pid" || failed=1
done

find "$WORK_DIR/out" -name '*.jsonl.gz' -mtime +"$KEEP_DAYS" -delete
ssh "$SERVER" "find $SERVER_DIR -name '*.jsonl.gz' -mtime +$KEEP_DAYS -delete" || true
if (( ! failed )); then
  # The pages are stored either way. Without the report the server mails that
  # this machine is silent, which is the side to err on.
  ssh "$SERVER" "$SERVER_REPO/deployment/harvest-sources.sh seen $SOURCE" \
    || echo "could not report $SOURCE to the server" >&2
fi
exit "$failed"
