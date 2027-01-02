# China mainland read-only site (mumguide.cn)

The same code as monashhub.secureview.tech, run on the Tencent Cloud server in
Guangzhou with `CN_READONLY_MODE=true`. It is also the API the 马莫百科 WeChat
mini program reads (Waldo0926/monashhub-mini).

## What is turned off and what stays on

Sign-in, Google sign-in, the community, unit ratings, the Ask panel, profile
pictures, notifications and the "search found nothing" report remain disabled:
the API answers those paths with 403 (`backend/app/main.py`) and the web app
answers their pages with 404 (`frontend/middleware/cn-readonly.global.ts`).
Units, degrees, guides, key dates, fees, the planner check and the WAM/GPA
reference stay.

The consulting showcase (`/exchange`), mainland operating-entity portal
(`/about`, `星创途（厦门）教育咨询有限公司`) and `/api/v1/public/consulting` are
controlled independently from `CN_READONLY_MODE` via
`NUXT_PUBLIC_SHOW_CONSULTING_SERVICES` (default `true`) and
`NUXT_PUBLIC_SITE_OPERATOR`, so business scope, packages, pricing and process
are displayed without relaxing any read-only isolation safeguards. Paid
consulting enquiries, agreements and payments happen strictly through external
channels; no online ordering, payment, contract signing or client application
tracking is hosted on `mumguide.cn`.

## Files

| File | What |
| --- | --- |
| `docker-compose.cn.yml` | the stack, project `monash-hub-cn`, ports on 127.0.0.1 only |
| `.env.cn.example` | copy to `.env.cn` on the server and fill in the secrets |
| `deployment/nginx/monashhub-local-cn.conf` | 127.0.0.1:18080, for previews over an ssh tunnel while ICP is pending |
| `deployment/nginx/mumguide.cn.https.conf.template` | the public site, after ICP approval |
| `deployment/nginx/mumguide-limits.conf` | its rate limit zone, goes in `/etc/nginx/conf.d/` |
| `deployment/nginx/monash-hub-log.conf` | the access log format both sites use, goes in `/etc/nginx/conf.d/` |
| `deployment/sync-cn-public-data.sh` | copies the public tables from the main server |
| `deployment/push-cn.sh` | sends a commit to the server and runs `deploy-cn.sh` there, used by `deploy-cn.yml` |
| `deployment/deploy-cn.sh` | rebuilds, migrates and verifies `monash-hub-cn` with automatic rollback |

## Automated sync with main site

After GitHub secrets are configured in the `production-cn` environment (`CN_DEPLOY_HOST`, `CN_DEPLOY_USER`, `CN_DEPLOY_PORT`, `CN_DEPLOY_SSH_KEY`, `CN_DEPLOY_KNOWN_HOSTS`), set the repository variable `CN_AUTO_DEPLOY=true` (optional: `CN_APP_DIR`, default `/opt/monash-hub-cn`; `CN_SITE_URL=https://mumguide.cn` after ICP approval). Every merge to `main` deploys the overseas VPS and then starts `.github/workflows/deploy-cn.yml` for the same commit. That workflow runs `deployment/push-cn.sh`, which sends the files that changed over SSH to `/opt/monash-hub-cn` (preserving `.env.cn`, with no outbound GitHub access needed from Guangzhou) and runs `deployment/deploy-cn.sh --at <sha>`.

It has its own `cn-deploy` concurrency group, so a slow upload does not hold up the next production deploy. A stopped upload is tried four times and continues where it stopped; the running release is not touched until everything has arrived. When a run fails, an issue titled "China mainland deploy is failing" is opened and assigned to the owner, and the next successful run closes it. To deploy by hand, run the workflow from the Actions tab, with a commit on `main` or nothing for the latest.

Read-only public content endpoints `/api/v1/public/mamo`, `/api/v1/public/parents`, `/api/v1/public/tools` and `/api/v1/public/consulting` are enabled in `CN_READONLY_MODE=true` so the WeChat Mini Program and mainland site share consistent articles, rankings, entry scores, living costs, operator info and consulting packages.

## Keeping it current

Nothing is crawled on this server. Its data is whatever was last copied from
the main database, so it only changes when the sync runs:

```bash
deployment/sync-cn-public-data.sh      # from a machine with ssh to both servers
DST_PROXY_JUMP=<jump-host> deployment/sync-cn-public-data.sh  # when reaching CN via jump host
```

The sync copies a whitelist of public tables (units, degrees, official pages,
FAQ, translations, crawl runs) and never accounts, posts, ratings or search
terms. Run it after each weekly Handbook and official refresh, and after a
deploy that changes FAQ answers or translations: those live in the database,
so new code alone does not change them here.

Both servers have to be on the same migration. The script now checks
`alembic_version` on both sides first and stops if they differ, so deploy the
same commit to both before syncing.

`CURRENT_ACADEMIC_YEAR` must match the main site (2027 as of December 2026),
otherwise the mini program shows a different Handbook year from the website.

---

# 国内只读站（mumguide.cn）

和 monashhub.secureview.tech 是同一套代码，跑在腾讯云广州的服务器上，打开了
`CN_READONLY_MODE=true`。马莫百科小程序（Waldo0926/monashhub-mini）读的也是这个站的接口

## 关掉了什么与开放什么

登录、Google 登录、社区、课程评价、提问面板、头像、通知和“搜不到”反馈继续保持关闭。接口对这些路径返回 403，网页返回 404。课程、学位、官方指南、重要日期、学费、排课检查和 WAM/GPA 计算继续保留。

企业门户信息页（`/about`，运营主体为星创途（厦门）教育咨询有限公司）与留学咨询业务展示（`/exchange`）通过独立开关 `NUXT_PUBLIC_SHOW_CONSULTING_SERVICES`（默认 `true`）及 `NUXT_PUBLIC_SITE_OPERATOR` 控制，无需关闭 `CN_READONLY_MODE`。收费咨询仅作内容展示，不开放站内下单、支付、签约或个人进度追踪，实际沟通与签约通过独立业务渠道办理。

## 怎么保持数据最新

国内服务器不抓取任何页面，数据都是从海外数据库同步过来的，只有跑同步脚本时才会更新。每周 Handbook 和官网刷新之后跑一次；改了 FAQ 或翻译的部署之后也要跑，因为这些内容存在数据库里，只更新代码不会生效。若需经跳板机连国内目标主机，可设置 `DST_PROXY_JUMP=<jump-host>`

两边必须在同一个数据库迁移版本。脚本现在会先比对两边的 `alembic_version`，不一致就停下，所以先把同一个提交部署到两台服务器，再同步

`CURRENT_ACADEMIC_YEAR` 要和主站一致（2026年12月时是2027），不然小程序显示的 Handbook 年份会和网站不一样

## 与海外主站自动同步部署

在GitHub仓库的`production-cn`环境配置`CN_DEPLOY_HOST`、`CN_DEPLOY_USER`、`CN_DEPLOY_PORT`、`CN_DEPLOY_SSH_KEY`、`CN_DEPLOY_KNOWN_HOSTS`，并将仓库变量`CN_AUTO_DEPLOY`设为`true`（可选配`CN_APP_DIR`，默认`/opt/monash-hub-cn`；备案通过后再配`CN_SITE_URL=https://mumguide.cn`）。此后每次合入`main`，海外站部署通过后，会为同一个提交启动`.github/workflows/deploy-cn.yml`，由`deployment/push-cn.sh`经SSH把有变化的文件推送到`/opt/monash-hub-cn`（完整保留`.env.cn`，国内服务器无需直连GitHub），再执行`deployment/deploy-cn.sh`重建并验活。

它有自己的并发组`cn-deploy`，上传再慢也不会挡住主站的下一次部署。上传中断会重试，最多四次，从断开的地方接着传；全部传完之前不会动正在运行的版本。失败时会自动开一个标题为「China mainland deploy is failing」的Issue并指派给仓库所有者，下次成功后自动关闭。需要手动部署时，在Actions页面运行这个工作流，填`main`上的提交，留空就是最新的。

后端同时在只读模式下开放`/api/v1/public/mamo`、`/api/v1/public/parents`、`/api/v1/public/tools`与`/api/v1/public/consulting`，供微信小程序与国内站同步攻略目录、家长参考、开源工具及运营主体/咨询展示文案，更新文案无需重新提审小程序。
