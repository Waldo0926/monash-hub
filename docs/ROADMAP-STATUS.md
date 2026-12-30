# Roadmap status

Tracks this repository against the product roadmap. Update it when a stage
moves.

## Where we are

For calendar changes, compare the deployed API and mainland mirror with the campus Principal Dates, including 2027 S1, S2 and October intake. Check both the final Withdrawn date and the retained source link.

**Stage 0 complete. Stage 1A and 1B delivered at seed scale. Stages 2 and 3
have working first versions.**

| Stage | State | Notes |
| --- | --- | --- |
| 0 · Foundation | Done | Repo, Docker Compose, PostgreSQL, FastAPI, Nuxt shell, design tokens, CI, production deploy |
| 1A · Handbook Core | Done | Parser, discovery through the Handbook's own search endpoint, and all 5,228 published 2026 units |
| 1B · Official Knowledge Seed | Done at seed scale | 82 curated pages plus the student sites' long tail, clean text, hashes, Official Search |
| 2 · Unified Search + Zero-AI QA | First version | Grouped search, bilingual intent router, answer templates |
| 2B · Study planning | First version | Degree pages, course map checked against the Handbook, unit tree, WAM/GPA with in-browser OCR, Handbook year picker, own classes, assignments, marks and typed-in exams on `/school`, final exam target on `/marks` |
| 3 · Community | First version | Posts, answers, tags, votes, bookmarks, reports, moderation, verified accounts, password recovery, notifications |
| 4 · Public Beta | In progress | Deployed and public at monashhub.secureview.tech; no promotion yet |
| 5 · Knowledge Expansion | Not started | Driven by real search queries, not by crawling more |
| 6 · Monetise | Not started | Needs real traffic first |
| 7 · Intelligence | Not started | Deliberately last. See AGENTS.md |
| 8 · Mini Program | In progress | Active companion WeChat Mini Program (`Waldo0926/monashhub-mini`) reusing the mainland read-only API (`mumguide.cn` / `/api/v1/public/*`) |

## Definition of done: MVP acceptance

- [x] `https://monashhub.secureview.tech` loads over HTTPS
- [x] No horizontal overflow on phone or desktop
- [x] Home search reaches Unit / Official / Community results
- [x] Unit Detail shows the structured fields, source and last-checked date
- [x] SC / WAM / visa / exchange queries reach the right official page
- [x] Handbook, official and community are visually distinct
- [x] Loading, empty, error and stale states implemented
- [x] Anonymous reading; sign-in only for writing
- [x] PostgreSQL not exposed; API same-origin under `/api`; crawler has no port
- [x] Basic SEO: titles, meta, canonical, sitemap, robots
- [x] Registration and password recovery through an emailed code
- [x] An answer reaches the person who asked, on the home page and in the header
- [x] Selectable interface in English and 简体中文 (Japanese/Korean were retired from the language switcher in October 2026; translation tables remain temporarily for compatibility)

## Next, in order

1. **Spot-check the full crawl (#314, verified 2026-12-13).** Sampled 30 units
   across all 10 faculties (including 23 Malaysia-offered units) against live
   2026 Handbook pages; 30/30 matched with 0 parser regressions. See
   [source quality audit](SOURCE-QUALITY-AUDIT.md).
2. **Watch real queries (#315, implementation landed).** Anonymised short
   zero-result topic terms (`zero:` prefix, max 40 chars and 3 words, personal
   queries/sentences dropped), access logs without query strings, and
   `python -m app.search.misses_report` are ready to guide future curated
   official seeds once deployed. Review real recurring misses and add matching
   curated seeds before closing the issue.
3. **Seed the community.** An empty forum stays empty. A handful of genuinely
   useful threads is what makes the first visitors post.
4. **Complete change-tracking acceptance (#262 / #316, verified 2026-12-13).**
   Live acceptance on `/units/compare` (production commit `9a61ae9`) confirmed
   explicit year labels, Handbook links and check dates, commencement-degree
   context (`C2001` `2025` vs `2024` 404 non-substitution), fixed result labels
   during input edits, and zero horizontal overflow at `390x844`; see
   [comparison evidence](HANDBOOK-COMPARISON.md).

## Explicitly not now

Advertising, sponsorship, native mobile apps, credit matching, and a
language model inside the product. The only models in use are the translation
engines in `crawler/translate/` (Argos offline, or an LLM API for changed
pages), and neither ever answers a reader directly. Each of the rest has a stage; none of them is this one.
