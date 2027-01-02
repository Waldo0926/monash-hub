# Architecture

## The shape of it

```
                    Internet
                       │  HTTPS
              monashhub.secureview.tech
                       │
              nginx (already on the host)
                ├── /       → Nuxt SSR   (127.0.0.1:8101)
                └── /api/*  → FastAPI    (127.0.0.1:8100)
                                  │
                    ┌─────────────┴─────────────┐
                    │   monash-hub-internal     │   private Docker network
                    │                           │
                PostgreSQL 17            Crawler (on demand)
                 no published port        no published port
```

One FastAPI application, one PostgreSQL database, one Nuxt server. No message
broker, no Redis, no Elasticsearch, no model provider. Every one of those would
be a real cost and none of them buys anything the MVP needs: full-text search is
`tsvector`, fuzzy matching is `pg_trgm`, and the "AI" answers are templates over
parsed fields.

## Public and private

The rule the project runs on: **centralise what has to be shared, localise what
belongs to one person.**

| Data | Where | Why |
| --- | --- | --- |
| Handbook units | Central PostgreSQL | Crawl once, serve everyone |
| Official Monash pages | Central PostgreSQL | Same |
| Community posts and answers | Central PostgreSQL | Worthless unless shared and searchable |
| Personal Moodle session, grades, deadlines | Not stored. Client side, later | No public value, real risk, and no reason to hold it |
| Lecture slides, recordings, PDFs | Never | We index; we are not a file mirror |

## The sync pipeline

Both crawlers run the same shape:

```
discover → fetch → normalise → hash → compare → parse → validate → persist → index
```

Two properties matter more than throughput:

1. **Unchanged content costs nothing.** `content_hash` is computed over the
   normalised record, not the raw page, so Handbook build ids and nav churn do
   not register as changes. If the hash matches, nothing is parsed, written or
   reindexed.
2. **A failure never destroys good data.** A fetch error, a parse error, or a
   suspiciously short text extraction leaves the previous row intact, marks the
   page `status='error'` and writes a `crawl_history` row. Silent overwriting is
   the failure mode we most want to avoid.

Refresh intervals are tiered by how fast the page actually moves: `dynamic`
twice a day (dates, deadlines), `medium` every two days (how-tos), `stable`
fortnightly (policy). See `crawler/sync/refresh.py`.

## Search

Three indexes, all in PostgreSQL:

- Generated `tsvector` columns on `units`, `official_pages`, `faq_entries` and
  `community_posts`, with GIN indexes. Generated columns cannot drift out of
  sync with their row the way a trigger or an application-side update can.
- Trigram GIN indexes on unit and page titles, for typos.
- An exact unit-code shortcut ahead of both, because someone typing `FIT2102`
  wants that unit and nothing else.

Results are **grouped by source**, never merged into one ranked list. A merged
list is exactly how a student's opinion ends up looking like a Handbook fact.

## The zero-AI router

`POST /api/v1/ask` runs four deterministic stages:

1. Extract unit codes with a regex (`FIT2102`, `fit 2102`, `FIT-2102`).
2. Classify intent against a bilingual keyword dictionary. Longest match wins,
   with word boundaries for Latin keywords so `sc` does not fire inside
   `science`.
3. If there is a unit and a Handbook-backed intent, render the stored fields
   through a template.
4. Otherwise fall through: curated FAQ → official page search → community.

Subjective questions ("FIT2102 难不难") are detected and answered with the
published workload plus community threads. The system never produces a
difficulty score, because there is no honest way to compute one.

### The Ask button

Every page except `/search` has an Ask button in the corner
(`frontend/components/SiteAssistant.vue`). It opens a chat panel that sends
each question to the same `/v1/ask` endpoint, with the unit code when it is
asked on a unit page and the Handbook year when the page has `?year=`. This
API calls no model and needs no model key.

The panel adds two things the router does not know about, both plain word
matching in `frontend/utils/assistant.ts`: the site's own tools a question
names (WAM calculator, course map, unit tree and so on) and 马莫百科 posts that
share at least two pairs of Chinese characters with it.

At the same time the panel sends the question to `POST /v1/assistant/bot`,
which passes it on to the 马莫百科 WeChat bot (`backend/app/core/wxbot.py`).
The bot is a separate service. It answers from what its owner has taught it,
the 马莫百科 posts and sentences quoted from official pages, none of which this
API holds. Its reply shows under 来自马莫百科, and a reply that only repeats
Monash Hub is left out. The bot is optional: with `WXBOT_URL` or
`WXBOT_WEB_SECRET` unset, or the bot down or slow, the panel shows the
router's answer alone. Questions to the bot are limited to 60 an hour per
network.

When nothing matches anywhere, the panel shows the 马莫百科 QR code so the
reader can send the question to the account and get a reply later, with
links to the community and MoVA (Monash Connect Malaysia) under it.
The chat is kept in `sessionStorage`, so it survives a page change and is
gone with the tab.
Requests go through the same nginx limit as the rest of `/api/`.

## Trust boundaries in the UI

Three badges, three colours, three labels, and the label is always present, so
the distinction survives for colour-blind readers and in plain text:

| Badge | Means |
| --- | --- |
| Official Handbook | A parsed Handbook field, with the Handbook link |
| Official source | Text extracted from a monash.edu page, with the link and check date |
| Community | A student wrote this. It is experience, not a rule |

Sponsored content, when it eventually exists, gets a fourth badge and its own
region. It will never affect the ranking of an academic or policy answer.

## Accounts

Nickname, email, password. No real name, no student ID. The roadmap is explicit
that registration friction is what leaves a forum empty, and a student forum
does not need to know who anyone is.

Both registration and password reset are gated on a six-digit code sent to the
address. That is what makes an account recoverable at all: without a verified
address, a forgotten password is a lost account. Only an HMAC of the code is
stored, bound to the address, with a ten-minute expiry and five attempts.

Two things the endpoints deliberately do not reveal:

- **Whether an address has an account.** Requesting a code always returns the
  same body, and a registration code is simply not sent to an address that is
  already registered. "That email is taken" is reported only after a valid code
  proves the requester controls the address.
- **Which part of a sign-in was wrong.** Unknown email and wrong password return
  the same 401 with the same message.

Sessions are JWTs carrying the account's `token_version`. A password reset bumps
that column, which invalidates every token already issued, so sign-out-everywhere
without a session table to delete from.

## Notifications

One flat table. A notification copies the actor's nickname, the post title and a
short excerpt at the moment it is written, rather than joining at read time.
That costs a little duplication and buys two things: the list is a single
indexed read, and it still reads correctly after the post is edited or hidden.

They are written when someone answers your question, and when your answer is
marked helpful. Answering your own post notifies nobody.

The header badge polls `/notifications/unread-count` once a minute and pauses
while the tab is hidden. A WebSocket for a number that changes a few times a day
would mean a live connection per open tab for the whole session.

## Interface languages

English and 简体中文, switched from the header, remembered in a
cookie, resolved during SSR so the server and the browser render the same
markup.

There is no i18n library: `frontend/i18n/index.ts` is two plain objects and a
`translate()` that substitutes `{name}` placeholders, wired to `$t` by a plugin.
The app has no plural rules worth the dependency and formats its one date by
hand in UTC.

**Content is translated too, and says how.** Handbook fields and official page
text are translated into the reader's language; student posts never are, because
those are someone's own words.

The engine is Argos Translate (OPUS-MT through CTranslate2) running on the same
box: no key, no per-call cost, no rate limit, which is what makes five thousand
units possible at all. On its own it is wrong exactly where this product cannot
afford it. Measured on the real pages, it renders *census date* as 人口普查日期,
*unit* as 单位, *Exercise* as 锻炼 (physical exercise) and *Programming
paradigms* as 方案拟订模式. So every string goes through:

    agreed value?  ->  protect the terms  ->  translate  ->  put the terms back

`app/knowledge/glossary.py` holds 210 terms and 113 closed-list values (every
campus, teaching period, assessment type, level). A field value drawn from a
closed list never reaches the model at all. A term inside a sentence is swapped
for a letter placeholder (digits get rewritten by the model, letters survive)
and restored afterwards.

A few terms are also everyday words: "trade mark", "offering support",
"examination of the principles", "results of the experiment", "withdraw cash".
`SENSES` in the same file says which wording around the word makes it the
everyday one. There the term is not applied and the model translates the word
from its sentence. A stored translation that has the term's wording for an
everyday use is translated again, at most three times.

Human and machine rows sit side by side in `content_translations` with a
`provenance` column. The human one wins on read, so translating a page properly
later simply takes over from the machine without deleting anything, and the
notice on the page says which the reader is looking at.

## Does it hold up as it fills?

Measured on a generated forum of 2,000 accounts, 20,000 posts, 60,000 answers
and 40,000 notifications, considerably more than a first year is likely to
bring, on one PostgreSQL container:

| Query | p50 | p95 |
| --- | --- | --- |
| Community feed, recent | 0.22 ms | 0.69 ms |
| Community feed, by category | 0.26 ms | 0.30 ms |
| Unit thread feed | 0.23 ms | 0.29 ms |
| Community full-text search | 0.28 ms | 0.35 ms |
| Answers for one post | 0.20 ms | 0.24 ms |
| Unread notification count | 0.18 ms | 0.23 ms |
| Notification list | 0.15 ms | 0.23 ms |
| Sign-in lookup | 0.13 ms | 0.15 ms |

The whole database was 59 MB. Nothing here is close to needing a cache.

Three things make that true, and they are the ones to protect:

- **Composite indexes matching the orderings the feed actually offers**:
  `(is_hidden, is_pinned, updated_at)`, and the same with `category` and
  `unit_code` in front. Without them every community page load is a sequential
  scan plus a sort.
- **Counters updated atomically.** `answer_count`, `vote_count` and `view_count`
  are `UPDATE ... SET x = x + 1`, not read-modify-write. Two people opening a
  thread at the same moment would otherwise each read the same number and write
  it back, losing one.
- **No N+1 in the list endpoints.** Tags and authors are eager-loaded; a feed of
  twenty posts is a fixed handful of queries, not twenty-one.

## Why a monolith

Two people are building this. A modular monolith with clear package boundaries
(`handbook`, `knowledge`, `search`, `community`) can be split later if there is
ever a reason. Splitting first would buy deployment complexity and nothing else.

The reasons behind this and the other decisions that would be expensive to
reverse are written down in [docs/adr](adr/README.md).
