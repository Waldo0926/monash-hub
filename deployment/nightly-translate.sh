#!/usr/bin/env bash
#
# The night's translation on our own GPU, run by monash-hub-translate.timer.
#
# Sends what changed since last night, then replaces what another engine wrote,
# most read pages first. It stops at TRANSLATE_NIGHT_ENDS and goes on the next
# night. While the GPU renders something it waits (crawler/translate/pace.py).
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
STATE_DIR="${STATE_DIR:-/opt/monash-hub/state}"
COMPOSE=(docker compose -f docker-compose.yml -f deployment/translate-resources.yml -p monash-hub)
mkdir -p "$STATE_DIR"
cd "$PROJECT_DIR"

setting() { sed -n "s/^$1=//p" .env 2>/dev/null | tail -1 | tr -d '[:space:]'; }

if [[ "$(setting TRANSLATE_AT_NIGHT)" != 1 ]]; then
  echo "TRANSLATE_AT_NIGHT is not 1; nothing to do"
  exit 0
fi

ends="$(setting TRANSLATE_NIGHT_ENDS)"
end="$(date -d "${ends:-07:00}" +%s)"
now="$(date +%s)"
if (( end <= now )); then
  end="$(date -d "tomorrow ${ends:-07:00}" +%s)"
fi
workers="$(setting TRANSLATE_WORKERS)"
locales="$(setting TRANSLATE_LOCALES)"

exec 8>"$STATE_DIR/translate.lock"
if ! flock -n 8; then
  echo "a translation pass is already running"
  exit 0
fi

failed=0
no_model=0
for locale in ${locales:-zh}; do
  for target in official faq curriculum units; do
    left=$(( (end - $(date +%s)) / 60 ))
    (( left >= 2 )) || break 2
    status=0
    "${COMPOSE[@]}" run --rm crawler python -m crawler.translate.run \
      --locale "$locale" --targets "$target" --fields all --upgrade \
      --workers "${workers:-2}" --max-minutes "$left" || status=$?
    case "$status" in
      0) ;;
      3) no_model=1; break 2 ;;
      *) echo "translation pass failed: $locale $target"; failed=1 ;;
    esac
  done
done
"${COMPOSE[@]}" run --rm crawler python -m app.search.reindex_zh || failed=1

# One night without the GPU is a long render. Three is a machine that is off.
count_file="$STATE_DIR/nights-without-model"
if (( no_model )); then
  nights=$(( $(cat "$count_file" 2>/dev/null || echo 0) + 1 ))
  echo "$nights" >"$count_file"
  if (( nights == 3 )); then
    docker compose -p monash-hub exec -T api python -m app.core.notify \
      "Monash Hub: no translation for three nights" \
      "The local model was not available. Check the GPU machine and its tunnel." || true
  fi
else
  rm -f "$count_file"
fi
exit "$failed"
