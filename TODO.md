# TODO / 待办总览

> GitHub Issues are the executable backlog (`priority:P0`–`P3`, `area:*`). This file is the prioritized overview and must link to Issues rather than becoming a drifting list. Tick an item only after its Issue is closed with verification evidence.
>
> GitHub Issues 是唯一可执行的待办清单；本文件仅作按优先级排列的总览，改动行为或关闭 Issue 时同步更新，避免文档漂移。

- Issues: https://github.com/Waldo0926/monash-hub/issues
- Stage-by-stage roadmap & MVP acceptance: [`docs/ROADMAP-STATUS.md`](docs/ROADMAP-STATUS.md)
- Shipped history & evidence: [`CHANGELOG.md`](CHANGELOG.md)

## Shipped baseline / 已交付基线

- [x] Stage 0 · Foundation: FastAPI + PostgreSQL + Nuxt 3 + Docker Compose + CI + automated deployment
- [x] Stage 1A/1B · Handbook Core & Official Knowledge Seed: 2026/2027 Handbook ingestion, curated official seeds with `read_order` priority, source provenance, and protected-glossary Chinese translations
- [x] Stage 2/2B · Unified Search, Zero-AI QA & Study Planning: degree pages, Handbook-checked course map, unit tree, WAM/GPA calculator, and `/units/compare`
- [x] Stage 3 · Community: posts, answers, tags, votes, bookmarks, moderation, email verification, and notifications
- [x] Operations & Mainland mirror: daily DB backup timer (`monash-hub-backup.timer`) + off-site pull script (`deployment/pull-backup.sh`), and mainland read-only deployment template ([`docs/CN-READONLY.md`](docs/CN-READONLY.md))

## P1 — Next up / 优先推进

Verify the withdrawal deadline sources in the [roadmap](docs/ROADMAP-STATUS.md) after the API deploy and mainland public-data sync. / 部署与国内公开数据同步后，按路线图复核退课截止日及其来源。

- [ ] Try the `extension/` on the real Allocate+, Moodle and WES, then list it in the Chrome store and fill in `frontend/data/schoolExtension.ts` / 用真实的 Allocate+、Moodle 和 WES 试一遍 `extension/`，再上架 Chrome 商店并填好 `frontend/data/schoolExtension.ts`
- [ ] Upgrade Pillow to 13.1.0 once it is on PyPI and drop `--ignore-vuln GHSA-rr9w-vmjp-9cg9` from `.github/workflows/ci.yml` / Pillow 13.1.0 发布后升级，并移除 CI 里对应的豁免
- [x] [#314](https://github.com/Waldo0926/monash-hub/issues/314) Spot-check full 2026 Handbook backfill across faculties and record evidence in [`docs/SOURCE-QUALITY-AUDIT.md`](docs/SOURCE-QUALITY-AUDIT.md) (30/30 sampled units across all 10 faculties matched live Handbook `__NEXT_DATA__` on 2026-12-13) / 跨学院抽检 2026 Handbook 全量回填质量并沉淀审计记录（2026-12-13 完成 10 个学院 30 门课抽检，全部一致）
- [ ] [#315](https://github.com/Waldo0926/monash-hub/issues/315) Track anonymised zero-result searches to guide the next curated official seed expansion (daily `zero:` aggregates, access logs without query strings, and `app.search.misses_report` CLI; close after deployment verification, first live miss review, and matching curated seeds) / 记录匿名无结果搜索词，用真实需求驱动官网 seed 扩充（已实现每日聚合计数、访问日志不含搜索词并提供 `misses_report` 脚本；待部署验证、查看首批线上高频词并添加对应官方 seed 后关闭）

## P2 — Hardening & quality / 质量加固

- [x] [#316](https://github.com/Waldo0926/monash-hub/issues/316) Complete post-deploy live acceptance for Handbook year comparison (`#262`, [`docs/HANDBOOK-COMPARISON.md`](docs/HANDBOOK-COMPARISON.md)) (verified live on 2026-12-13 at `9a61ae9`) / 完成 `/units/compare` 跨年对比上线后实机验收（2026-12-13 已在生产环境完成验收）
- [x] [#317](https://github.com/Waldo0926/monash-hub/issues/317) Benchmark and selectively backfill official-page Chinese translation quality via `crawler/translate/compare.py` (dual Markdown + JSON reports landed in PR #337; 12-paragraph read-only benchmark ran 2026-12-13 with `glm-4.5-flash` and `glm-4-flash`; production audit confirmed all 20 legacy Argos/`glm-4-flash` rows belong to `retired` pages and ran incremental `glm-4.5-flash` backfill + `reindex_zh --what guides` on 2026-12-13 leaving `0` stale active hashes and `2,932/2,932` active `status='ok'` pages on `glm-4.5-flash`) / 评估并择优回填高访问官网页面的中文译文质量（已于 2026-12-13 完成基准测试、确认 20 条旧引擎记录均属 `retired` 页面并执行 `glm-4.5-flash` 增量回填与 `reindex_zh --what guides`，全部 2932 个在役官网页面均已同步且无过期哈希）

## Explicitly not now / 明确暂不做

See [`docs/ROADMAP-STATUS.md`](docs/ROADMAP-STATUS.md) (Stages 5–8): advertising, native apps, credit matching, and letting a language model answer students directly without structured official sources.
