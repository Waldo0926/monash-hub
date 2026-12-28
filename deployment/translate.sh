#!/usr/bin/env bash
#
# Machine-translate the stored content.
#
#   deployment/translate.sh zh short     # titles and the enumerable values
#   deployment/translate.sh zh all       # adds overviews, outcomes, workload
#   deployment/translate.sh ja short
#   deployment/translate.sh zh all --targets units --units FIT1008 FIT1055
#                                         # only these units, e.g. after a
#                                         # mid-year Handbook republish
#   deployment/translate.sh zh all --targets official --pages malaysia-academic-entry --refresh
#                                         # redo one official page
#
# Everything it writes is marked as machine-written. A hand-written translation
# for the same target always wins on read, so this can be re-run safely and
# translating a page properly later simply takes over.
#
# Measured on the eight-core VPS: `short` is about ten minutes, `all` about an
# hour and a half. Both are resumable - a unit whose English has not changed
# since it was last translated at the same `--fields` is skipped - so an
# interrupted pass is restarted by running the same command again.
#
# The pass gets more cores than a crawl does; see translate-resources.yml for
# what it is set to and why. TRANSLATE_CPUS overrides it.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
STATE_DIR="${STATE_DIR:-/opt/monash-hub/state}"
cd "$PROJECT_DIR"

# One pass at a time, the scheduled ones included (see scheduled-refresh.sh).
# Two passes over the same targets send the same sentences twice. This waits
# rather than failing, so a by-hand run started during a refresh still runs.
mkdir -p "$STATE_DIR"
exec 8>"$STATE_DIR/translate.lock"
if ! flock -n 8; then
  echo "waiting for the translation pass that is already running"
  flock 8
fi
COMPOSE=(docker compose -f docker-compose.yml -f deployment/translate-resources.yml -p monash-hub)

locale="${1:-zh}"
fields="${2:-short}"
shift 2 2>/dev/null || true

"${COMPOSE[@]}" run --rm crawler \
  python -m crawler.translate.run --locale "$locale" --fields "$fields" "$@"

if [[ "$locale" == "zh" ]]; then
  # A translation is visible immediately on its page, but search reads the
  # indexed copy on units and guides. Refresh it here so a successful Chinese
  # translation pass can never leave search one version behind.
  "${COMPOSE[@]}" run --rm crawler python -m app.search.reindex_zh
fi
