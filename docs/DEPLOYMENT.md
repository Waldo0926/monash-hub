# Deployment

Production is served at `https://monashhub.secureview.tech` from a Linux host running nginx and Docker Compose. This document intentionally describes the Monash Hub deployment only; unrelated services and host-specific credentials are outside the repository.

## Security boundary

- Production secrets live in the host environment / `.env` and GitHub environment secrets, never in Git.
- PostgreSQL is not published to the internet.
- Application containers bind to loopback or an internal Docker network and nginx owns the public HTTP(S) ports.
- Deployment changes must not modify unrelated services on a shared host.
- Raw crawl output, database dumps and user data are not committed.

## Server layout

The current deployment script expects the checkout at:

```text
/opt/monash-hub/
├── repo/        # checkout of this repository
├── backups/     # database backups
└── data/        # host-persistent application data
```

The path is an operational convention, not a credential. Hostname, SSH user, port, private key and known-host material are supplied through GitHub environment secrets.

## First deploy

### 1. Create the application directories

```bash
mkdir -p /opt/monash-hub/{repo,backups,data}
```

Create a read-only deploy key for the repository and clone `main` into `/opt/monash-hub/repo`.

### 2. Create the environment file

```bash
cd /opt/monash-hub/repo
cp .env.example .env
sed -i "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(openssl rand -base64 24)|" .env
sed -i "s|^SECRET_KEY=.*|SECRET_KEY=$(openssl rand -hex 32)|" .env
chmod 600 .env
```

Review the remaining variables before starting production. Do not commit the resulting `.env`.

### 3. Start / update the stack

```bash
./deployment/deploy.sh
```

The deployment script backs up the database, pulls the reviewed `main` branch, rebuilds containers, applies migrations and idempotent seed data, restarts services, waits for the health endpoint, and then runs `deployment/smoke.sh` against the new containers: the API must report the commit that was just checked out, a unit and a search must answer, and the home page and a unit page must render in English and Chinese. A failed smoke check rolls back like a failed health check.

### 4. TLS and nginx

The repository contains nginx templates for the application. Obtain a certificate for the production hostname before enabling a server block that references it. The exact ACME/certbot procedure depends on the host's existing nginx setup.

After the certificate exists, install the Monash Hub nginx snippets from `deployment/nginx/`, run `nginx -t`, then reload nginx. `monash-hub-limits.conf` and `monash-hub-log.conf` go in `/etc/nginx/conf.d/` and have to be there before the site is enabled. A deploy does not touch nginx, so a change to these files has to be installed by hand.

The access log leaves out everything after `?` in the address and the referer, which is where search words are. Anything that reads the log still finds the fields of nginx's `combined` format in the same order.

#### Profile pictures

nginx reads `/avatars/` straight from `/opt/monash-hub/avatars/`. If `/opt/monash-hub` is closed to other users (mode 750), nginx cannot enter it and every picture is a 404, while the upload itself still succeeds. Let only the nginx user pass through, without opening the folder to everyone:

```sh
sudo setfacl -m u:www-data:x /opt/monash-hub
sudo -u www-data test -x /opt/monash-hub/avatars && echo ok
```

#### Android app files

The three `/app/` blocks in `monash-hub.conf` serve the 马莫百科 app's updates and APK from `/srv/mamo/app/`. The files come from the mamo-app repository. A deploy of this repository neither writes nor deletes them, so keep that folder and these blocks when the site file is replaced.

Do not copy host-wide nginx configuration, credentials, certificates or unrelated server blocks into the repository.

## Loading official-source data

Typical commands are:

```bash
./deployment/crawl.sh handbook --all
./deployment/crawl.sh official --all
./deployment/crawl.sh seed
```

The crawler is deliberately rate-limited and resumable. Run the official crawl before reseeding translations after extractor changes so source hashes describe the current extracted content.

Test fixtures in `backend/tests/fixtures/` are intentionally minimal synthetic documents. They are not production crawl output and are not a mirror of Monash pages.

## Scheduled refreshes

Two systemd timers keep the data current. Both run
`deployment/scheduled-refresh.sh`, which holds one lock so they never overlap,
and reindex Chinese search afterwards.

| Timer | When | What |
| --- | --- | --- |
| `monash-hub-refresh-official.timer` | Wednesday 12:20 (host local time) | official pages whose refresh tier is due |
| `monash-hub-refresh-handbook.timer` | Sunday overnight | every unit, then every degree and area of study |

When Monash refuses the server's address, set `OFFICIAL_FETCH=harvest` in
`.env`. The official refresh then stops fetching pages itself, and they are
read on a machine Monash answers (`python -m crawler.official.harvest`) and
stored with `deployment/crawl.sh official-harvest FILE`. Translation, the
search reindex and the next-Handbook check still run weekly, and the
alert mails once the last stored harvest is older than
`OFFICIAL_HARVEST_MAX_HOURS` (240 by default). Remove the line to fetch on the
server again.

### The harvest machine

Any Linux machine Monash answers, with ssh access to the server.
`deployment/harvest-relay.sh` asks the server which pages are due
(`crawl.sh official-due HOST`), reads only those, copies the file over and
stores it. Once:

```bash
mkdir -p /data/monash-hub-harvest && cd /data/monash-hub-harvest
git clone https://github.com/Waldo0926/monash-hub.git repo
python3 -m venv venv
PLAYWRIGHT_BROWSERS_PATH=$PWD/ms-playwright venv/bin/pip install playwright
PLAYWRIGHT_BROWSERS_PATH=$PWD/ms-playwright venv/bin/python -m playwright install --with-deps chromium
echo 'SERVER=my-vps' > /etc/monash-hub-harvest.env      # an ssh host that logs in as the server's root
echo 'SOURCE=home-server' >> /etc/monash-hub-harvest.env # this machine's name, the host name by default
sudo install -m 644 repo/deployment/systemd/monash-hub-harvest.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monash-hub-harvest.timer
sudo systemctl start monash-hub-harvest.service        # the first run, now
journalctl -u monash-hub-harvest -f
```

It runs weekly on Wednesday at about 03:00 (host local time). The script pulls the repository and installs
the pinned packages itself, so the seed list stays the server's.

Create the virtual environment at the path it will stay at. It cannot be moved or
copied: its scripts keep the old path. To change the path, make a new one there.
The script checks this first and stops with the command to run.

Add the same name to `OFFICIAL_HARVEST_SOURCES` in the server's `.env`. Each listed
machine has to finish a run within `OFFICIAL_HARVEST_MAX_HOURS`, or the server
mails its name, again every seven days. A machine that does not use
`harvest-relay.sh` reports for itself after storing its pages:

```bash
ssh my-vps /opt/monash-hub/repo/deployment/harvest-sources.sh seen laptop
```

Install or update them:

```bash
sudo install -m 644 deployment/systemd/monash-hub-refresh@.service \
  deployment/systemd/monash-hub-refresh-*.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monash-hub-refresh-official.timer monash-hub-refresh-handbook.timer
systemctl list-timers 'monash-hub-*'
journalctl -u 'monash-hub-refresh@*' -n 50
```

### Translating at night on our own GPU

Optional. The model is an Ollama server that only listens on this host's
loopback, for example port 11435 of an SSH tunnel to a workstation. In `.env`:

```bash
TRANSLATE_ENGINE=llm
TRANSLATE_LLM_KEY=ollama
TRANSLATE_LLM_URL=http://host.docker.internal:11439/v1
TRANSLATE_LLM_MODEL=gemma4:26b
TRANSLATE_LOCAL_GPU=1
TRANSLATE_AT_NIGHT=1
```

```bash
docker compose -p monash-hub --profile local-gpu up -d llm-gateway
sudo install -m 644 deployment/systemd/monash-hub-translate.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monash-hub-translate.timer
```

The two refreshes then only fetch. `deployment/nightly-translate.sh` starts at
00:30 host time, sends what changed, replaces what another engine wrote, and
stops at `TRANSLATE_NIGHT_ENDS` (07:00). The next night goes on from there.

A sentence whose translation fails a check stays in English and is tried again
on the next two nights. To see which check it was and what the model wrote:

```bash
docker compose -p monash-hub run --rm crawler python -m crawler.translate.rejected
# --check refusal, --target NUR2226
```

After changing a check so that it lets more through, raise `CHECKS_VERSION` in
`crawler/translate/run.py`. That gives the sentences already given up on three
new tries.

To give the GPU to a render, stop the model server on the workstation and start
it again afterwards. The run waits in between and loses nothing. It does not
notice a render that starts while the server is still up. After three nights
without the model `ALERT_EMAIL` gets one mail. To go back to the hosted model,
remove the last five lines, put its key back and disable the timer.

The offline model never replaces a chat model's translation unless the command
says `--allow-downgrade`. To take translations back from an older backup, load
it into a scratch database and export the machine rows:

```bash
psql "$SCRATCH" -Atc "select json_build_object('locale', locale, 'target_type', target_type,
  'target_key', target_key, 'translator', translator, 'strings', data->'strings')
  from content_translations where provenance = 'machine' and field = 'content'" > rows.jsonl
docker compose -p monash-hub run --rm -v "$PWD/rows.jsonl:/rows.jsonl:ro" crawler \
  python -m crawler.translate.restore /rows.jsonl            # add --apply to write
```

Sentences the backup does not have are translated in the next night.

## Moving to next year's Handbook

Monash publishes the next Handbook around October. Faculties post the next
year's course maps earlier, but a course map only gives the order to take
units in - prerequisites, offerings and assessment exist only in the Handbook,
so next year's data is not loaded from course maps.

The six-hourly official refresh checks whether the next Handbook is out
(`python -m crawler.handbook.next_year`, one request) and, the first time it
is, emails `ALERT_EMAIL` once. Then:

```bash
./deployment/crawl.sh handbook --all --year 2027 --min-interval 2
docker compose -p monash-hub run --rm crawler \
  python -m crawler.handbook.run_courses --all --year 2027 --min-interval 2
./deployment/translate.sh zh short --targets units
```

and only when all three are complete, set `CURRENT_ACADEMIC_YEAR=2027` in
`.env` and redeploy. The previous year stays in the database: a degree's
requirements follow the year the student commenced.

## Chinese search

After a crawl or translation update, refresh the Chinese search materialisation:

```bash
./deployment/crawl.sh reindex-zh --stats
./deployment/crawl.sh reindex-zh
```

English search continues to use its normal PostgreSQL text-search path. Chinese support combines glossary expansion with substring/trigram matching over reviewed or generated translated text.

## Email delivery

Development may use `EMAIL_PROVIDER=console`. Production should configure a real provider using environment variables such as:

```text
EMAIL_PROVIDER=resend
EMAIL_FROM_ADDRESS=<verified sender>
RESEND_API_KEY=<secret supplied outside Git>
```

SMTP can be configured instead through the corresponding `SMTP_*` variables in `.env.example`.

## Initial moderator account

The seeder can create the first moderator only when credentials are explicitly supplied at runtime:

```bash
docker compose -p monash-hub run --rm \
  -e ADMIN_EMAIL='you@example.com' \
  -e ADMIN_NICKNAME='moderator' \
  -e ADMIN_PASSWORD='<a password from your password manager>' \
  crawler python -m app.knowledge.seed
```

Do not add a real moderator password or email to repository configuration.

## Automated deployments

`.github/workflows/deploy.yml` runs only after a successful CI run on `main` (or a manual dispatch) and reads SSH connection values from GitHub environment secrets:

- `DEPLOY_HOST`
- `DEPLOY_USER`
- `DEPLOY_PORT`
- `DEPLOY_SSH_KEY`
- `DEPLOY_KNOWN_HOSTS`

The workflow contains secret *names*, not secret values.

## Routine deploy

```bash
cd /opt/monash-hub/repo
./deployment/deploy.sh
```

Do not edit application files directly on the production host. A deployment should always be reproducible from the reviewed repository plus environment-specific secrets/data.

## Rollback

`deploy.sh` puts the previous `api` and `web` images back on its own when the new API never reports healthy or fails the smoke check. For anything it did not catch, deploy a previously reviewed commit by its SHA:

```bash
cd /opt/monash-hub/repo
./deployment/deploy.sh <sha-on-main>
```

and restore the matching database backup from `/opt/monash-hub/backups` if a migration requires it. Keep backups outside Git and protect them as production data.

## Backups

`deployment/backup.sh` dumps the whole database to `/opt/monash-hub/backups`.
`deploy.sh` runs it before every deploy, and a daily timer runs it too, so
accounts, posts and ratings written between deploys are covered. Backups older
than 14 days are removed, but the newest 7 are always kept.

```bash
sudo install -m 644 deployment/systemd/monash-hub-backup.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monash-hub-backup.timer
```

Those files sit on the same disk as the database. From another machine, copy
the newest one off the server (it keeps the last 10 in `~/Backups/monash-hub`):

```bash
SERVER=mcs21-vps deployment/pull-backup.sh
```

The dump has the schema and the data, so restore it into an empty database
(on a new server, or after dropping and recreating `monashhub`), then run
`deploy.sh` so migrations and the containers match the code:

```bash
gunzip -c monashhub-<stamp>.sql.gz | docker compose -p monash-hub exec -T postgres \
  psql -U monashhub -d monashhub
```

### Backup freshness alerts and restore drills

Two companion scripts verify that backups stay current and can actually be
restored without touching the live `monashhub` database:

- `deployment/check-backup-freshness.sh` verifies that the newest
  `monashhub-*.sql.gz` dump in `/opt/monash-hub/backups` passes `gzip -t` and is
  no older than `MAX_AGE_HOURS` (36 hours by default). When a backup is missing,
  corrupt, or stale, it sends an alert through `app.core.notify` (throttled to
  once every 24 hours).
- `deployment/backup-drill.sh` restores the newest dump (or a specified path)
  into a disposable temporary database named `monashhub_drill_<timestamp>_<pid>`,
  runs `python -m app.core.backup_check verify-db --database-name "$tmp_db"`
  (reusing the `api` container's own `DATABASE_URL` credentials so no database
  password appears in process arguments) to verify total table count and
  minimum row counts (`MIN_ROWS_USERS=1`, `MIN_ROWS_UNITS=100`,
  `MIN_ROWS_COURSES=1`, `MIN_ROWS_OFFICIAL_PAGES=100`,
  `MIN_ROWS_FAQ_ENTRIES=1`, `MIN_ROWS_CONTENT_TRANSLATIONS=1000`;
  `community_posts` may be 0), sends an alert via `app.core.notify` on gzip,
  restore, or verification failure, and always drops the temporary database on
  exit via a `trap`.

Install and enable both timers alongside the daily backup timer:

```bash
sudo install -m 644 \
  deployment/systemd/monash-hub-backup-check.* \
  deployment/systemd/monash-hub-backup-drill.* \
  /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monash-hub-backup-check.timer monash-hub-backup-drill.timer
```

Run a manual check or scratch restore drill at any time:

```bash
./deployment/check-backup-freshness.sh
./deployment/backup-drill.sh
```

## Auth table cleanup

`deployment/prune-auth.sh` runs `python -m app.core.prune_auth` inside the `api`
container to delete expired rows from `auth_throttle` (older than 2 days by
default) and `email_verification_codes` (older than 30 days by default). The
auth endpoints also run a probabilistic 1 in 200 cleanup, while the daily timer
ensures expired rows are removed even during quiet periods, shortly before the
04:40 database backup.

```bash
sudo install -m 644 deployment/systemd/monash-hub-prune-auth.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monash-hub-prune-auth.timer
./deployment/prune-auth.sh
```

## Verification

Useful checks include:

```bash
./deployment/smoke.sh --base https://monashhub.secureview.tech --commit "$(git rev-parse HEAD)"
curl -s https://monashhub.secureview.tech/api/health | python3 -m json.tool
docker compose -p monash-hub ps
docker compose -p monash-hub logs --tail 100 api
```

`/api/health` reports service/data freshness information and the commit the
API was built from (`commit`, baked in by `deploy.sh` through the `APP_COMMIT`
build argument), without exposing credentials. `smoke.sh` reads only, so it is
safe to run against production at any time; without `--commit` it skips the
commit comparison.

## Isolation checklist

Before and after a production deploy:

- Compose project name is `monash-hub`.
- PostgreSQL has no public port.
- API/web containers are reachable only through the intended reverse-proxy path.
- Only Monash Hub containers, volumes and nginx configuration are modified.
- Secrets, dumps and raw production crawl output remain outside version control.

### Weekly official refresh and refusal handling

Official page tiers have a seven-day minimum (stable pages: fourteen days).
A final HTTP 403 or exhausted HTTP 429 closes that host for the remainder of
that run; robots failures already close the host without requesting its pages.
The last valid page and its original last-checked timestamp remain intact.
Weekly timers do not catch up immediately on reboot. Use only one harvest
relay, and disable older six-hour launchd/systemd schedules. On macOS use
StartCalendarInterval (Weekday 3, Hour 3, Minute 0), remove StartInterval, and
set RunAtLoad to false. Keep a persistent attempt marker so restarting the
relay cannot immediately retry a failed batch (six-day minimum cooldown).
Pass --min-interval 10 to the relay harvest command.

Set OFFICIAL_FETCH=harvest on the receiving server and
OFFICIAL_HARVEST_MAX_HOURS=240 to allow a weekly relay plus three days of
slack. This threshold concerns delivery age; a partial harvest still reports
failed pages. A refused request does not by itself prove an IP ban. Ask Monash
ITS to review the source IP, UTC timestamp, URL, User-Agent and any request ID;
do not rotate addresses to get around a refusal.
