#!/usr/bin/env bash
#
# The scheduled refreshes, run by the systemd timers in deployment/systemd/.
#
#   deployment/scheduled-refresh.sh official   # seed pages that are due, then reindex
#   deployment/scheduled-refresh.sh handbook   # every unit and degree, weekly
#
# Nothing refreshed on its own before this: crawl.sh said the first crawls were
# meant to be watched, and by late September every official page had last been
# checked on 30 August - census and fee dates included - while the site told
# readers when each was "last checked". The refresh tiers in
# crawler/sync/refresh.py (7 days for dates and admin pages, 14 days) only mean
# something if something asks what is due.
#
# One lock for both crawls: they share the crawler container's CPU budget and
# the same upstream, and neither is urgent enough to run beside the other.
#
# Translation runs after the crawl lock is released, under a lock of its own
# (shared with translate.sh). A first fill takes hours,
# and while it held the crawl lock the 02:26 Handbook refresh saw it and
# skipped itself, leaving the week's crawl undone.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
STATE_DIR="${STATE_DIR:-/opt/monash-hub/state}"
COMPOSE=(docker compose -p monash-hub)
mkdir -p "$STATE_DIR"
cd "$PROJECT_DIR"

# The engine is whatever .env says (TRANSLATE_ENGINE, default the offline
# model). It matters: a page that changes is translated again here, and the
# offline model would put back what the chat model had just replaced.
engine="$(sed -n 's/^TRANSLATE_ENGINE=//p' .env 2>/dev/null | tail -1)"
# Every language the site offers (Chinese; English is the source). Each pass only sends what changed since the
# last one (it skips any target whose English hash it has already translated),
# so after the first fill this is minutes, not hours.
locales="$(sed -n 's/^TRANSLATE_LOCALES=//p' .env 2>/dev/null | tail -1)"
locales="${locales:-zh}"

# Two strings at a time. Zhipu's free tier answers glm-4.5-flash two at a
# time: measured from the VPS, 40 requests two in flight all came back, and
# with three or four in flight 17 to 19 of them were refused with 429.
workers="$(sed -n 's/^TRANSLATE_WORKERS=//p' .env 2>/dev/null | tail -1)"

# OFFICIAL_FETCH=harvest: official pages are read on another machine and stored
# with crawl.sh official-harvest, so this server does not ask for them. From
# 2026-10-25 Monash refused the VPS address, by 2026-10-27 on both sites, and
# every run here failed each due page and mailed about it. Everything after
# the fetch still runs; the alert instead says when the newest harvest is too
# old to trust.
official_fetch="$(sed -n 's/^OFFICIAL_FETCH=//p' .env 2>/dev/null | tail -1 | tr -d '[:space:]')"
harvest_max_hours="$(sed -n 's/^OFFICIAL_HARVEST_MAX_HOURS=//p' .env 2>/dev/null \
  | tail -1 | tr -d '[:space:]')"
# The machines that should each deliver, separated by commas. Empty: only the
# newest harvest is checked, whoever stored it.
harvest_sources="$(sed -n 's/^OFFICIAL_HARVEST_SOURCES=//p' .env 2>/dev/null \
  | tail -1 | tr -d "\"'\r" | tr ',' ' ')"

# One failed pass (a provider that stops answering, one language the engine
# cannot do) is logged and the next one still runs, as does the reindex.
translate() {
  docker compose -f docker-compose.yml -f deployment/translate-resources.yml -p monash-hub \
    run --rm crawler python -m crawler.translate.run --fields all \
    --engine "${engine:-argos}" --workers "${workers:-2}" "$@" \
    || echo "translation pass failed: $*"
}

# A step that fails is remembered, not fatal: a unit crawl that could not read
# the Handbook index used to end the script there, so degrees, the search
# reindex and the week's translation were all skipped with it. The exit
# status still says something failed, so systemd shows the run as failed.
failed=0

exec 9>"$STATE_DIR/scheduled-refresh.lock"
if ! flock -n 9; then
  echo "another scheduled refresh is running; skipping this one"
  exit 0
fi

case "${1:-}" in
  official)
    if [[ "$official_fetch" == harvest ]]; then
      echo "OFFICIAL_FETCH=harvest: official pages come from crawl.sh official-harvest;" \
        "not fetching them here"
    else
      # Only pages whose tier says they are due, so running this often costs
      # a handful of requests, not the whole seed list.
      "${COMPOSE[@]}" run --rm crawler python -m crawler.official.run || failed=1
    fi
    ;;

  handbook)
    # Units crawled in the last six days are skipped, so a run interrupted by
    # a deploy or a reboot resumes rather than starting over next week.
    "${COMPOSE[@]}" run --rm crawler \
      python -m crawler.handbook.run --all --skip-fresh 144 --min-interval 2 || failed=1
    "${COMPOSE[@]}" run --rm crawler \
      python -m crawler.handbook.run_courses --all --skip-fresh 144 --min-interval 2 || failed=1
    ;;
  *)
    echo "usage: $0 {official|handbook}" >&2
    exit 2
    ;;
esac

# Mail a person when the run failed or too many targets did - at most once a
# day for each kind, including manual invocations, since
# Cloudflare refusing the VPS tends to last. crawler.sync.alert prints nothing
# when the last runs look fine.
alert_args=()
case "$1" in
  official)
    job_types=(official)
    # The last official run is now the last harvest stored, and a harvest that
    # stopped coming would otherwise look like a clean run forever.
    if [[ "$official_fetch" == harvest ]]; then
      alert_args=(--max-age-hours "${harvest_max_hours:-240}")
    fi
    ;;
  handbook) job_types=(handbook handbook_course handbook_aos) ;;
esac
problems="$("${COMPOSE[@]}" run --rm crawler python -m crawler.sync.alert \
  "${alert_args[@]}" "${job_types[@]}" 2>/dev/null || echo "could not read crawl_jobs")"
if [[ -z "$problems" && "$failed" -ne 0 ]]; then
  problems="a crawl step exited with an error before it recorded a run"
fi
marker="$STATE_DIR/alerted-$1-$(date +%F)"
if [[ -n "$problems" && ! -f "$marker" ]]; then
  echo "$problems"
  touch "$marker"
  "${COMPOSE[@]}" exec -T api python -m app.core.notify \
    "Monash Hub: the $1 refresh needs a look" \
    "$problems

journalctl -u monash-hub-refresh@$1 has the full log; /api/health shows
the last run of each kind." || true
fi

# Each harvest machine on its own: one that stopped is hidden above for as long
# as another still delivers. Apart from the mail above, which is sent at most
# once a day and would otherwise swallow this one.
if [[ "$1" == official && "$official_fetch" == harvest && -n "$harvest_sources" ]]; then
  read -r -a sources <<<"$harvest_sources"
  silent="$(STATE_DIR="$STATE_DIR" deployment/harvest-sources.sh check \
    "${harvest_max_hours:-240}" "${sources[@]}" || echo "could not check the harvest machines")"
  if [[ -n "$silent" ]]; then
    echo "$silent"
    "${COMPOSE[@]}" exec -T api python -m app.core.notify \
      "Monash Hub: a harvest machine has stopped" \
      "$silent

See \"The harvest machine\" in docs/DEPLOYMENT.md." || true
  fi
fi

# Is next year's Handbook out? One request. When it first is, say so once -
# loading a new year and switching to it is a decision for a person, and the
# faculties' course maps for that year are already up months before.
if [[ "${1}" == official ]]; then
  answer="$("${COMPOSE[@]}" run --rm crawler python -m crawler.handbook.next_year 2>/dev/null | tail -1 || true)"
  if [[ "$answer" == published* ]]; then
    year="$(awk '{print $2}' <<<"$answer")"
    marker="$STATE_DIR/handbook-$year-published"
    if [[ ! -f "$marker" ]]; then
      touch "$marker"
      echo "the $year Handbook is now published: $answer"
      "${COMPOSE[@]}" exec -T api python -m app.core.notify \
        "Monash Hub: the $year Handbook is published" \
        "handbook.monash.edu now lists $year ($answer). Load it with
deployment/crawl.sh handbook --all --year $year (and run_courses), then switch
CURRENT_ACADEMIC_YEAR when it is complete. See docs/DEPLOYMENT.md." || true
    fi
  fi
fi

# A refreshed page keeps its translations, but search reads the flattened copy.
"${COMPOSE[@]}" run --rm crawler python -m app.search.reindex_zh

# The crawl is done; let the other refresh have the upstream.
flock -u 9
exec 9>&-

# TRANSLATE_AT_NIGHT=1: monash-hub-translate.timer does the translation, on a
# GPU that has other work by day. A changed sentence is in English until then.
at_night="$(sed -n 's/^TRANSLATE_AT_NIGHT=//p' .env 2>/dev/null | tail -1 | tr -d '[:space:]')"
if [[ "$at_night" == 1 ]]; then
  echo "TRANSLATE_AT_NIGHT=1: changed pages are translated tonight"
  "${COMPOSE[@]}" run --rm crawler python -m app.search.reindex_zh
  exit "$failed"
fi

exec 8>"$STATE_DIR/translate.lock"
if [[ "$1" == official ]]; then
  # Weekly: a refresh that finds a pass running leaves its pages
  # to the next one rather than queueing behind it.
  if ! flock -n 8; then
    echo "a translation pass is running; changed pages wait for the next refresh"
    exit "$failed"
  fi
  # A page that changed keeps its old translation, flagged stale, until it
  # is translated again. Only changed or new pages are sent, and a person's
  # translation still wins on read.
  for locale in $locales; do
    translate --locale "$locale" --targets official
  done
else
  # Weekly, so it waits its turn instead of skipping a week. Nothing
  # translated the new Handbook English before this, so a unit Monash
  # rewrote stayed in English until somebody ran translate.sh by hand.
  # Stored sentences are reused; only the ones that changed reach the engine.
  flock 8
  for locale in $locales; do
    translate --locale "$locale" --targets units
    translate --locale "$locale" --targets curriculum
  done
fi
"${COMPOSE[@]}" run --rm crawler python -m app.search.reindex_zh
exit "$failed"
