#!/usr/bin/env bash
#
# Send the checked-out commit to the China mainland server and run deploy-cn.sh
# there. Run by .github/workflows/deploy-cn.yml.
#
#   CN_DEPLOY_HOST=... CN_DEPLOY_USER=... SSH_KEY_FILE=... deployment/push-cn.sh <sha>
#
# The link to Guangzhou can be slow: on 2027-01-02 one 14.5 MB archive took 16
# minutes, most of it files that had not changed. Files the server already has
# are now copied there from the running release, and an upload that stops is
# picked up where it stopped. The release itself is only touched once the whole
# new tree has arrived. A server without rsync gets the full archive as before.
set -euo pipefail

DEPLOY_SHA="${1:?usage: $0 <commit sha>}"
: "${CN_DEPLOY_HOST:?}" "${CN_DEPLOY_USER:?}" "${SSH_KEY_FILE:?}"
PORT="${CN_DEPLOY_PORT:-22}"
APP_DIR="${CN_APP_DIR:-/opt/monash-hub-cn}"
ATTEMPTS="${CN_UPLOAD_ATTEMPTS:-4}"
RETRY_SECONDS="${CN_UPLOAD_RETRY_SECONDS:-15}"
TARGET="$CN_DEPLOY_USER@$CN_DEPLOY_HOST"
# Relative to the deploy user's home. The name stays the same between commits
# so that a stopped upload can be resumed by the next run.
STAGE=".cache/monash-hub-cn-stage"

if [[ ! "$DEPLOY_SHA" =~ ^[0-9a-f]{40}$ ]]; then
  echo "error: not a full commit sha: '$DEPLOY_SHA'" >&2
  exit 1
fi
# Both end up in commands the server's shell reads.
if [[ ! "$APP_DIR" =~ ^/[A-Za-z0-9._/-]+$ || ! "$PORT" =~ ^[0-9]+$ ]]; then
  echo "error: CN_APP_DIR or CN_DEPLOY_PORT has characters that are not allowed" >&2
  exit 1
fi
head_sha="$(git rev-parse HEAD)"
if [[ "$head_sha" != "$DEPLOY_SHA" ]]; then
  echo "error: checked out $head_sha, asked to deploy $DEPLOY_SHA" >&2
  exit 1
fi

ssh_opts=(
  -i "$SSH_KEY_FILE"
  -o BatchMode=yes
  -o IdentitiesOnly=yes
  -o StrictHostKeyChecking=yes
  -o ConnectTimeout=20
  # A dead link ends the attempt instead of using up the job's time.
  -o ServerAliveInterval=15
  -o ServerAliveCountMax=4
)
remote() { ssh -p "$PORT" "${ssh_opts[@]}" "$TARGET" "$@"; }

retry() {
  local attempt
  for (( attempt = 1; attempt <= ATTEMPTS; attempt++ )); do
    if "$@"; then
      return 0
    fi
    echo "attempt $attempt of $ATTEMPTS failed: $1" >&2
    if (( attempt < ATTEMPTS )); then
      sleep "$RETRY_SECONDS"
    fi
  done
  return 1
}

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# git archive, not the checkout: only files in the commit are sent.
mkdir "$work/tree"
git archive --format=tar "$DEPLOY_SHA" | tar -x -C "$work/tree"

prepare() {
  remote "bash -s" -- "$APP_DIR" "$STAGE" <<'REMOTE'
set -euo pipefail
if [[ ! -d "$1" ]]; then
  echo "error: target directory $1 does not exist on CN host" >&2
  exit 1
fi
if [[ ! -f "$1/.env.cn" ]]; then
  echo "error: $1/.env.cn is missing" >&2
  exit 1
fi
mkdir -p "$HOME/$2"
if command -v rsync >/dev/null 2>&1; then echo rsync; else echo archive; fi
REMOTE
}

upload_changes() {
  # --checksum: git archive stamps every file with the commit time, so times
  # say nothing about what changed. --copy-dest takes an unchanged file from
  # the running release on the server.
  rsync -rlpz --checksum --delete --partial --timeout=60 --stats \
    --copy-dest="$APP_DIR" \
    -e "ssh -p $PORT ${ssh_opts[*]}" \
    "$work/tree/" "$TARGET:$STAGE/"
}

upload_archive() {
  scp -P "$PORT" "${ssh_opts[@]}" "$work/tree.tar.gz" "$TARGET:$STAGE.tar.gz"
}

retry prepare > "$work/method"
method="$(tail -1 "$work/method")"
echo "==> Uploading $DEPLOY_SHA ($method)"
case "$method" in
  rsync) retry upload_changes ;;
  archive)
    tar -cz -C "$work/tree" -f "$work/tree.tar.gz" .
    retry upload_archive
    ;;
  *) echo "error: unexpected answer from the CN host: $method" >&2; exit 1 ;;
esac

echo "==> Installing into $APP_DIR and running deploy-cn.sh"
# Not retried: a deploy that failed has already rolled back and needs a look.
remote "bash -s" -- "$APP_DIR" "$DEPLOY_SHA" "$STAGE" "$method" <<'REMOTE'
set -euo pipefail
app_dir="$1"
deploy_sha="$2"
stage="$HOME/$3"
method="$4"

if [[ "$method" == rsync ]]; then
  # By content here too: a changed file can keep its size and time.
  rsync -a --checksum --delete --exclude='.env.cn' --exclude='.git' "$stage/" "$app_dir/"
else
  rm -rf "$stage"
  mkdir -p "$stage"
  tar -xzf "$stage.tar.gz" -C "$stage"
  rm -f "$stage.tar.gz"
  find "$app_dir" -mindepth 1 -maxdepth 1 ! -name '.env.cn' ! -name '.git' -exec rm -rf {} +
  cp -a "$stage/." "$app_dir/"
fi
rm -rf "$stage"

chmod +x "$app_dir/deployment/deploy-cn.sh"
# stdin is this script; deploy-cn.sh must not read the rest of it.
PROJECT_DIR="$app_dir" "$app_dir/deployment/deploy-cn.sh" --at "$deploy_sha" </dev/null
REMOTE
