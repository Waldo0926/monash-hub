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

- [ ] [#314](https://github.com/Waldo0926/monash-hub/issues/314) Spot-check full 2026 Handbook backfill across faculties and record evidence in [`docs/SOURCE-QUALITY-AUDIT.md`](docs/SOURCE-QUALITY-AUDIT.md) / 跨学院抽检 2026 Handbook 全量回填质量并沉淀审计记录
- [ ] [#315](https://github.com/Waldo0926/monash-hub/issues/315) Track anonymised zero-result searches to guide the next curated official seed expansion / 记录匿名无结果搜索词，用真实需求驱动官网 seed 扩充

## P2 — Hardening & quality / 质量加固

- [ ] [#316](https://github.com/Waldo0926/monash-hub/issues/316) Complete post-deploy live acceptance for Handbook year comparison (`#262`, [`docs/HANDBOOK-COMPARISON.md`](docs/HANDBOOK-COMPARISON.md)) / 完成 `/units/compare` 跨年对比上线后实机验收
- [ ] [#317](https://github.com/Waldo0926/monash-hub/issues/317) Benchmark and selectively backfill official-page Chinese translation quality via `crawler/translate/compare.py` (dual Markdown + JSON baseline-delta reports landed; live backfill still open) / 评估并择优回填高访问官网页面的中文译文质量（已补充双输出对比报告与基线对照，待线上抽检回填）

## Explicitly not now / 明确暂不做

See [`docs/ROADMAP-STATUS.md`](docs/ROADMAP-STATUS.md) (Stages 5–8): advertising, native apps, credit matching, and letting a language model answer students directly without structured official sources.
