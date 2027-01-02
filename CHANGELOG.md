# Changelog

All notable changes to Monash Hub are documented here.

## Unreleased

- More everyday uses of mark, offering, examination and withdraw are told apart from the study term. "Dr. Mark Ng" read as 分数 Ng 博士, "mental status examination" as 精神状态考试, "withdraw consent" as 退选同意, and "a city offering a rich calendar" got 开课信息. A thesis is now examined (学位论文评审), not sat as an exam. Nineteen right sentences, such as "When do results come out?", are no longer sent to the model again. About 110 sentences are translated again. / mark、offering、examination、withdraw 的更多日常用法不再套用课程术语。之前 "Dr. Mark Ng" 译成「分数 Ng 博士」，"mental status examination" 译成「精神状态考试」，"withdraw consent" 译成「退选同意」，"a city offering a rich calendar" 里出现「开课信息」。学位论文的 examination 改译「评审」，不再译成考试。另有 19 句本来就译对的（如 "When do results come out?"）不再反复送去重译。约 110 句会重新翻译。
- The workflow that cleans tool signature lines from pull request descriptions runs again. It was triggered by `pull_request_target`, which GitHub blocks by default on public repositories, so every run stopped at startup. It now uses `pull_request` and only handles branches of this repository opened by its owner. / 清理 PR 描述里工具署名行的工作流恢复运行。原先用 `pull_request_target` 触发，公开仓库默认会拦截，每次都在启动时失败。现在改用 `pull_request`，只处理本仓库分支上由仓库所有者打开的 PR。
- Added a daily cleanup command (`python -m app.core.prune_auth`), wrapper script (`deployment/prune-auth.sh`), and systemd service and timer (`monash-hub-prune-auth.service`, `monash-hub-prune-auth.timer`) to prune expired `auth_throttle` rows (older than 2 days) and `email_verification_codes` rows (older than 30 days), while keeping the existing 1 in 200 probabilistic cleanup on auth endpoints. / 新增每日清理命令（`python -m app.core.prune_auth`）、执行脚本（`deployment/prune-auth.sh`）及systemd服务与定时器（`monash-hub-prune-auth.service`、`monash-hub-prune-auth.timer`），定期清理过期的限流记录（默认超过2天）与邮件验证码记录（默认超过30天），并保留认证接口原有的1/200概率清理。
- Removed the accidentally committed 10.6 MB `ruff` wheel from the repository root and added `*.whl` to `.gitignore`. / 删除仓库根目录误提交的10.6MB`ruff`安装包，并在`.gitignore`中加入`*.whl`。
- "Exclusion" is translated as being expelled only where the sentence is about that. "Racisms and exclusion" in ATS2716, the inclusion-exclusion principle in MTH4153 and a visa's three-year exclusion period all read as 退学处理; the next nightly run translates them again. / 「exclusion」只在真正指退学的句子里译成「退学处理」。此前 ATS2716 的「种族主义和排斥」、MTH4153 的「容斥原理」和签证的三年入境限制都被写成了退学处理，下一次夜间翻译会重翻。
- Notes in a unit's reading list are translated even when a book is listed in the same entry, such as "This can be purchased as an eText" under the ACF5956 textbook, or "A faculty-approved calculator". The choice is now made line by line: about 230 more lines read in Chinese, and titles and citations stay as published. One link in the travel guide is in Chinese too. / 学习资源里的说明和书目写在同一条时，说明也会翻译，例如 ACF5956 教材下面的「This can be purchased as an eText」，以及「A faculty-approved calculator」。现在按行判断，约 230 行说明会改为中文，书名和参考文献保留原文。出行指南里有一个链接也改为中文。
- Popular search counting now skips deployment smoke probes (`User-Agent: monash-hub-smoke`), merges spaced unit and degree codes such as `Etw 2001` into `ETW2001`, and excludes 2 to 4 letter code prefixes such as `Etw` and `Mg` on both write and read. / 热门搜索统计现在会跳过部署自检请求（`User-Agent: monash-hub-smoke`），将`Etw 2001`这类带空格的课号合并为`ETW2001`，并在写入和读取阶段一并排除`Etw`、`Mg`等2至4个字母的残缺课号前缀。
- The China mainland site is deployed by its own workflow, `deploy-cn.yml`, so a slow upload to Guangzhou no longer keeps the next production deploy waiting. Only changed files are sent: an update that took a 14.5 MB upload now sends about 0.5 MB. A stopped upload continues where it stopped, and a failed deploy opens an issue. / 国内站改由单独的工作流 `deploy-cn.yml` 部署，上传到广州再慢，也不会让主站的下一次部署排队。现在只传有变化的文件，原来要传 14.5 MB 的更新只需约 0.5 MB。上传中断后会接着传，部署失败会自动开 Issue。
- Japanese and Korean are removed. They left the language switcher in October 2026, and their interface text, glossary, translation prompts, search words and stored translations are now gone too. The site is in English and Chinese. An old `?locale=ja` link shows the English. / 删除日文和韩文。2026 年 10 月语言切换里已经撤下，这次把剩下的界面文字、术语、翻译提示词、搜索词和已存译文一并删掉。网站只有英文和中文，旧的 `?locale=ja` 链接显示英文。
- Each machine that reads the official pages is watched on its own. One of the two failed every week from 2026-12-04 without a mail, because the other still delivered. A machine listed in `OFFICIAL_HARVEST_SOURCES` that has not finished a run for ten days is now named in a mail, and a broken virtual environment is reported with the command that repairs it. / 每台读取官方页面的机器现在分开检查。两台里有一台从 2026-12-04 起每周都失败，但另一台一直正常，所以没有发过提醒。现在 `OFFICIAL_HARVEST_SOURCES` 里的机器超过十天没跑成功，就会发邮件写明是哪一台；虚拟环境损坏时也会给出修复命令。
- More of the unit page reads in Chinese: the offerings under each class activity, the title of the faculty page linked from a teach-out notice, and the names of units inside nested prerequisites and prohibitions, which were never sent for translation. "Applies to all offerings" is hidden again, as intended. The faculty's own teach-out wording stays as published. / 课程页又有几处改为中文：每项授课活动下的开课信息、停开通知里学院页面的链接标题，以及嵌套的先修和禁修条件里的课程名（以前从没送去翻译）。「Applies to all offerings」恢复为不显示。学院停开通知的原文保持不变。
- Unit pages no longer leave three things in English for Chinese readers: reading list notes such as "See Moodle for details about required resources." (on more than 900 units), the offerings beside each contact, and the assessment names on unit cards. Book titles and citations stay as published. / 中文课程页有三处不再显示英文：学习资源里的说明（如「See Moodle for details about required resources.」，涉及 900 多门课）、联系人旁边的开课信息，以及课程卡片上的考核名称。书名和参考文献保留原文。
- Added `Disallow` rules for `/tree?`, `/units/compare?`, and `/community?` in `robots.txt` while keeping the base pages indexable in the sitemap, and added a canonical link to `/tree`. / 在`robots.txt`中禁止抓取带参数的`/tree?`、`/units/compare?`与`/community?`，保留不带参数的页面在站点地图中继续收录，并为`/tree`补上canonical链接。
- English sentences left inside a translated passage are found and translated. About 30 units, FIT1008 and FIT1047 among them, and some course and official pages counted as done, so those lines were never tried again. They now get three tries like any other missed sentence, and the Chinese around them stays in the meantime. Six lines the model could not do, or got wrong, have wording written by hand. / 找出并翻译夹在中文段落里的英文句子。约 30 门课（包括 FIT1008 和 FIT1047），以及一些学位课程和官网页面，原来整段算「已翻译」，里面的英文句子从来不会再试。现在和其他漏翻的句子一样有三次机会，重试期间周围的中文照常显示。模型翻不出或翻错的六行改用人工译文。
- Fewer right translations are thrown away. The attendance rules of 14 units stayed English because 可能无法提供补课机会 (make-up classes may not be available) was taken for the model refusing to translate. Footnotes on official pages were dropped over their "1" or "*", and 124 rightly named double degrees were sent to the model again every night. Page summaries that end in a space were never sent and now are. The sentences that were still English get three new tries, and entries that are only codes no longer use any. For each sentence left in English the check that turned it down is stored with the model's answer; `python -m crawler.translate.rejected` lists them. / 少丢掉一些其实译对的句子。14 门课的出勤要求一直是英文，因为「可能无法提供补课机会」被当成模型拒绝翻译。官网页面的脚注因为开头的「1」或「*」整条被丢，124 处译对的双学位名称每晚都重翻一次。结尾带空格的页面摘要以前从没送去翻译，现在会送。还是英文的句子重新有三次机会，只有编号的条目不再占用重试。每个留在英文的句子都会记下是哪项检查拦的和模型的原译文，用 `python -m crawler.translate.rejected` 查看。
- Five more words are translated by what they mean in the sentence: mark, offering, examination, results and withdraw. "Trade marks" read as 贸易分数, "interpret the results of data analysis" as 数据分析的成绩, "cash withdrawals" as 现金退选. The agreed wording (分数, 开课信息, 考试, 成绩, 退选) now applies only where the word is about a unit, a grade or enrolment. About 1,290 stored sentences are translated again on the next nightly run. A sentence the model keeps getting wrong is tried three times, not every night. / 又有五个词按句子里的意思翻译：mark、offering、examination、results、withdraw。之前 "trade marks" 译成「贸易分数」，"interpret the results of data analysis" 译成「数据分析的成绩」，"cash withdrawals" 译成「现金退选」。现在只有说的是课程、成绩或选课时才用固定译法（分数、开课信息、考试、成绩、退选）。约 1,290 句已存译文会在下一次夜间任务里重译；模型一直译错的句子最多试三次，不再每晚重试。
- `node-forge`, used only by the development server, goes to 1.5.0 for its newly published certificate advisories. / 只在开发服务器里用到的 `node-forge` 升到 1.5.0，修复新公布的证书漏洞。
- Refreshed the README screenshots (`home`, `unit`, `plan`, `marks`) from the redesigned live site, replaced the outdated Ed Web screenshots on `/tools`, and synced the Study Kit `/tools` page with the My study panel, Allocate+ and WES support, and the WeChat bot `转人工` note. / 刷新了 README 中的改版后线上截图（首页、课程、选课规划、WAM/GPA），替换了 `/tools` 中旧版 Ed Web 截图，并同步补上了 Study Kit 的「我的 Monash」面板、Allocate+/WES 说明和公众号机器人「转人工」说明。
- The Ask endpoint (`/api/v1/ask`) now answers calendar questions (semester start, holidays, final exam period, census date, and scoped queries such as `27S1 开学时间`) directly from indexed key dates, defaulting to Malaysia with official sources and a link to `/dates`, while keeping unit-code questions on Handbook answers and falling back unchanged when no date rows match. / 提问接口（`/api/v1/ask`）现在会直接用已收录的重要日期回答开学、放假、期末考试周、census date以及带学期的问法（如`27S1 开学时间`），默认马来西亚校区并附官方来源与`/dates`完整日历链接；带课号的问题仍走课程回答，无匹配日期时保持原有回退。
- Expanded `/api/v1/ask` calendar-question phrasings to recognise polite lead-ins (`想知道什么时候开学`, `我想问什么时候放假`), named-holiday duration asks (`开斋节放几天假`), and end-of-exam phrasing (`when is the last day of exams`) while keeping all existing non-calendar negative tests and FAQ routing intact. / 为`/api/v1/ask`的日期识别补齐常见问法（`想知道什么时候开学`、`我想问什么时候放假`、`开斋节放几天假`、`when is the last day of exams`），同时保持所有非校历反例测试与既有FAQ路由不变。
- Fixes from the first night on `gemma4:26b`. A unit, course or official page whose English had not changed was skipped whole, so the 10 sentences the model missed would have stayed English. They are now tried again on the next runs, up to three times each, and a sentence that keeps failing stops costing a model call. The Handbook's "Exercise/s" and "test/s" lose the `/s` before translating, so ATS3147 shows 练习 instead of 练习/s. On the entry requirements page, the heading that lists the PhD, the MPhil and other research degrees is no longer read as one doctorate, and "Coursework Courses" is 授课型学位课程 like the site's reviewed pages. Rows already stored with these mistakes are translated again on the next night. `crawler.translate.run` takes `--pages SLUG` to redo chosen official pages. / 修好第一晚用 `gemma4:26b` 翻译留下的问题。英文没变的课程、学位和官网页面原来整页跳过，模型漏掉的 10 句会一直是英文，现在之后几晚会再试，每句最多三次，一直失败的就不再占模型时间。Handbook 里的「Exercise/s」「test/s」翻译前先去掉 `/s`，ATS3147 显示「练习」而不是「练习/s」。入学要求页列出 PhD、MPhil 和其他研究型学位的标题不再被当成一个博士学位来翻，「Coursework Courses」统一成网站人工校对过的「授课型学位课程」。已经存下的这几种错译，下一晚会重新翻。`crawler.translate.run` 加了 `--pages SLUG`，可以只重翻指定的官网页面。
- Translation can run at night on our own GPU (`gemma4:26b`). A new timer sends what changed and replaces what another engine wrote, waits while the GPU renders video, and stops in the morning. The offline model can no longer write over a chat model's rows by accident. On 2026-12-17 that put its name on every unit, although most sentences were still the chat model's. And `crawler.translate.restore` puts translations back from an older backup. / 翻译可以在夜里用自己的显卡跑（`gemma4:26b`）。新的定时任务会翻译有变动的内容，并替换其他模型的旧译文，显卡在做视频时会等待，早上自动停。离线小模型不会再误写大模型的译文（12 月 17 日全部课程页被标成离线模型，内容大多还是原来的），`crawler.translate.restore` 可以从旧备份找回译文。
- The Ask panel has the sky and island of the app's home page, by day and by night. Answers are no longer inside boxes: the main point is a headline, exam weights are drawn as one bar, a unit's prerequisites as large codes, and sources as cards with the date they were last checked. A question passed to the author shows what happens next, and the author's reply has its own card. Everything the panel could do before is still there. The search page looks the same as before. / 提问面板换成和 App 首页一样的天空和小岛，白天和晚上各一张。答案不再装进白框：重点写成大标题，考核占比画成一条，先修课代码写大，出处是带核对日期的卡片。转给作者的问题会写明接下来怎样，作者的回复有自己的卡片。原来的功能都在，搜索页的样子不变。
- `/school` can show attendance and OnTrack. Attendance has the school's own rate per semester and unit, and the classes that still need a code with the time left. OnTrack tasks join the assignments, and one that is also on Moodle is listed once. Both are optional, sit under their own heading and never count as missing. They need version 1.3.0 of the extension, which asks for each of the two sites only when the student wants it. Older versions keep working and do not show them. / `/school` 可以显示考勤和 OnTrack。考勤有学校算好的每学期和每门课的出勤率，还有哪些课没填签到码、还剩多久。OnTrack 的任务和作业排在一起，Moodle 上也有的只列一次。两个都是用得到才登录，不会算进「还差几个」。需要扩展 1.3.0，学生点了登录，浏览器才会问能不能读那个网站。旧版扩展照常能用，只是看不到这两块。
- Added a read-only official-page backlog report (`python -m crawler.official.backlog`, also wired as `deployment/crawl.sh official-backlog`, with `--json`) that reuses `crawler.sync.refresh.is_due` and `crawler.official.due.HOST_LIMITS` to show per-host total pages, due pages, due `stable` pages, never-checked pages, oldest unchecked days, per-run cap, and estimated runs to clear. / 新增只读官方页面积压统计命令（`python -m crawler.official.backlog`，也可通过`deployment/crawl.sh official-backlog`调用，支持`--json`），复用`crawler.sync.refresh.is_due`与`crawler.official.due.HOST_LIMITS`，按站点输出总页数、到期页数、长期类（`stable`）到期页数、从未检查页数、最久未检查天数、每次上限及预计清完次数。
- Grouped multi-year `Course` and `AreaOfStudy` rows by code and stamped each shared translation row with `years_marker` in `crawler.translate.run.translate_curriculum`, stopping unchanged multi-year courses from overwriting each other's `source_hash` and re-processing every night. / 在 `crawler.translate.run.translate_curriculum` 中按代码合并多年份的 `Course` 与 `AreaOfStudy` 记录并用 `years_marker` 统一打标，解决跨年课程每晚互相覆盖 `source_hash` 导致重复处理的问题。
- The Ask panel introduces itself as the assistant of the 马莫百科 official account. / 提问面板的自我介绍改成「马莫百科」微信公众号的问答助手。
- The Ask panel has a button for asking the author, and each answer offers the same when it did not help. The question is written out first and goes straight to the author. / 提问面板加了「转人工」按钮，每条回答下面也能转给作者，先写清楚问题再发。
- A question that nothing in the Ask panel can answer now goes to the author. The reply shows up in the panel the next time it is opened, and the Ask button carries a red dot until then. No sign in or contact details needed. / 提问面板答不上来的问题会转给作者。作者回复后，下次打开面板就能看到，看之前「提问」按钮上有红点。不用登录，也不用留联系方式。
- The site shows one contact address, wensx0926@gmail.com, in the footer and on the about, privacy, parents and exchange pages. / 网站上对外的联系邮箱统一为 wensx0926@gmail.com，页脚、关于、隐私政策、家长和交换页面都改了。
- The WAM / GPA page works out what the final exam has to bring. Four units to start with, more or fewer if needed. A unit code brings the level, the credit points and the assessment weights from the Handbook, and picking only a level works too. After the marks so far are typed in, each card shows the score needed for a pass, credit, distinction and high distinction, warns about a minimum mark on the exam, and the last card shows what WAM, GPA and CGPA would become. Where the Handbook does not name a minimum mark the page says so. Marks stay in the browser. / WAM / GPA 页面可以算期末要考多少分。默认四门课，可以加减。输入课程代码会从 Handbook 带出级别、学分和考核占比，只选级别也能算。填上已经出的分，每张卡片写明过线、C、D、HD 各要考多少，期末有最低分的会提醒，最后一张显示考完以后 WAM、GPA 和 CGPA 变成多少。Handbook 没写最低分的会直接说明。分数只留在浏览器里。
- `/school` has a place for exam dates, rooms and seat numbers typed in by hand, for finals and mid-semester tests. The next one shows on the exam card, and each can go into a calendar with a reminder one day and one hour before. If Moodle lists the same test, it appears once. They are kept in this browser only and do not move to another device. / `/school` 可以自己填考试时间、考场和座位号，期末期中都行。最近的一场显示在考试卡片上，也能加到日历，前一天和前一小时提醒。Moodle 里已经有的同一场考试只显示一次。只存在这个浏览器里，换设备不会带过去。
- Layout fixes after going through every page at phone, 915px and desktop width. On phones the Ask button is now a round button in one row with the tab bar, and below 1360px it is smaller, so it covers fewer buttons and form fields. The grade table on `/marks` no longer has overlapping headings, the living costs on `/parents` fit a phone without sliding sideways, and the cards at the end of that page take the full width. Dates, unit codes, campus labels and footer links stay whole when a line wraps, and paragraphs no longer end in a single word. A planned unit that no campus offers says so instead of showing a dash. / 按手机、915 宽和电脑三种宽度把每一页看了一遍，修了排版。手机上的「提问」改成圆形按钮，和底部菜单排成一行，窗口窄于 1360 时也变小，少挡按钮和输入框。`/marks` 的等级表表头不再重叠，`/parents` 的生活费在手机上不用左右滑，页面最后的几张卡片改成占满一行。日期、课程代码、校区标签和页脚链接换行时不会被拆开，段落最后一行不会只剩一个词。规划里的课如果没有校区开，会直接写出来，不再显示一个横杠。
- Replaced discontinued 2027 example unit codes (`FIT2004` and `FIT1008`) in user-facing placeholders and Ask starter questions across English and Chinese UI with `FIT2102`, and hid the "no matching results" notice on `/search` when a discontinued unit's teach-out notice is already shown. / 将中英文界面里已从2027年起停开的示例课号（`FIT2004`、`FIT1008`，包括首页搜索框、提问推荐问题、快捷搜索、成绩计算器与考试表单）替换为2027年马来西亚校区正常开课的`FIT2102`；搜索停开课程且已显示停开与替代提示时，不再在下方重复显示「没有匹配的结果」。
- The unit list picks a faculty and a school or department from two dropdowns. Since the redesign all 105 schools and departments stood above the results as buttons. Picking a faculty shortens the second list to its own departments. In the side panel the headings of these two filters were swapped, and are now the right way round. / 课程搜索用两个下拉框选学院和院系。改版后 105 个院系全部变成按钮堆在结果上面。选了学院以后，第二个下拉框只列这个学院的系。左侧筛选里这两组的标题原来写反了，也改了过来。
- Monash systems on the home page and in the footer now include the public class timetables for Malaysia and Australia, where anyone can look up a unit's class times and rooms without signing in. The links open the current week, or the current month on a phone. / 首页和页脚的常用系统加上马莫课室课表和澳莫课室课表，不用登录就能按课程查上课时间和课室。电脑上打开当前这一周，手机上打开当前这个月。
- The floating Ask button is back in the bottom right corner of every page and stays there while the page scrolls. Since the redesign Ask was only in the header, where few readers noticed it. The header button stays. The mainland site has neither, because it cannot answer questions. / 右下角的悬浮「提问」按钮回来了，每一页都有，页面滚动时一直在。改版后提问只放在顶部，很多同学没注意到。顶部的按钮保留。国内站不能提问，所以两个都不显示。
- `/school` has a new layout. The next class, the next deadline, exams and WAM, GPA, CGPA come first. Results use the full width, grouped by year, with whole unit names. What was read shrinks to one line. / `/school` 重新排版：下一节课、最近的作业、考试和 WAM、GPA、CGPA 放在最上面。成绩占整行，按年份分组，课名显示全。读取状态缩成一行。
- Added backup freshness checks (`deployment/check-backup-freshness.sh`, alerting when the newest dump is missing, corrupt, or older than 36 hours) and scratch-database restore drills (`deployment/backup-drill.sh` + `backend/app/core/backup_check.py`), along with systemd timers and tests that never touch the production database. / 新增数据库备份过期检查（`deployment/check-backup-freshness.sh`，超过36小时未更新、缺失或损坏时通过邮件告警）与临时库恢复演练脚本（`deployment/backup-drill.sh`、`backend/app/core/backup_check.py`）及对应systemd定时器与测试，演练仅在临时库执行且结束后自动清理，不触碰线上数据库。
- The browser extension is ready for the Chrome Web Store: it says what it will read and asks before the first read, has Chinese and English texts, and a name that is clearly not the university's. The privacy page has its own section on it. / 浏览器扩展准备好上架 Chrome 商店：第一次读取前先说明会读什么，学生同意了才读；有中英文界面，名字也不会让人以为是学校出品。隐私政策里加了单独的一段。
- Classes held in 2026 show up on `/school` again. Allocate+ is one site per year, and only the one for 2027 was read, so students of the October and November intakes saw no classes. From October to March the extension now reads both years in one go. A year that cannot be read keeps its last copy and is named next to the time. / `/school` 能看到 2026 年的课了。Allocate+ 每年一个网站，原来只读 2027 年的，十月和十一月入学的同学看不到课。扩展 1.2.0 在十月到三月会一次读两年，有一年没读到时保留上次的，并写明是哪一年。
- Moodle units that hide their marks no longer count as unread, a page that fails is tried twice more, and `/school` says which unit is missing assignments or marks. The extension is 1.2.1. / Moodle 上没开放成绩的课不再算没读到，打不开的页面会再试两次，`/school` 写明哪门课少了作业还是分数。扩展版本 1.2.1。
- `/school` keeps asking until Allocate+, Moodle and WES are all signed in: it says how many are left and which one is next, and keeps a card with a button for each. Cards without data say "Shows after you sign in" instead of "None for now". Classes and assignments older than 7 days, and results older than 30, ask for a new sign-in. / `/school` 会一直提示到三个系统都登录完：写明还差几个、接着登录哪个，没登录的留着大卡片和按钮。没有数据的卡片写「登录后显示」，不再写「暂时没有」。课表和作业超过 7 天、成绩超过 30 天会提醒重新登录。
- Added a full-server migration runbook to `docs/DEPLOYMENT.md` covering shared-host service inventory and measured memory footprint, migration order, estimated downtime, database dump and restore, `.env`, nginx, TLS certificates, systemd timers, GitHub Actions deploy secrets, DNS cutover, and rollback steps without exposing private hostnames, IPs, or keys. / 在 `docs/DEPLOYMENT.md` 补充整机迁移方案，覆盖同机服务清单与实测内存、迁移顺序、预计停机时间、数据库导出恢复、`.env`、nginx、证书、systemd 定时任务、GitHub Actions 部署密钥、DNS 切换与回滚步骤，不包含真实 IP、密钥或内部主机名。
- The home page and 我的 Monash show GPA and CGPA side by side. WES only gives the GPA on the Australian scale, so the CGPA is worked out in the browser from the unit results with the calculator's own table. The page used to be called 我的学校 (My school). The English name is not My Monash, because my.monash is the university's own portal. / 首页和「我的 Monash」同时显示 GPA 和 CGPA。WES 只给澳洲算法的 GPA，CGPA 用每门课的成绩在浏览器里算，公式和计算器一样。这一页原来叫「我的学校」。
- The Android app has one fixed download address, `/app/download/MonashGuide.apk`, and nginx no longer lets browsers reuse an older copy without asking. / 安卓 App 的下载网址固定为 `/app/download/MonashGuide.apk`，nginx 不再让浏览器直接用旧的缓存。
- 我的 Monash (My study) at `/school` shows a student's own classes from Allocate+, assignments from Moodle and results from WES. A browser extension in `extension/` reads them after the student signs in on the school's own page, and a calendar file or pasted results work without it. The page is in the top navigation, and the home page shows the next class, the next deadline and the WAM once something was read. Data stays in the browser and nothing goes to our server. The mainland site does not have this page. The header now uses two rows up to 1400px, because eight links, the bell and the account no longer fit on one. / 新增「我的 Monash」页面 `/school`，显示学生自己的 Allocate+ 课表、Moodle 作业和 WES 成绩。`extension/` 里的浏览器扩展在学生登录学校自己的页面后读取，不装扩展也能选日历文件或粘贴成绩。页面放进了顶部导航，读到资料后首页会显示下一节课、最近要交的作业和 WAM。资料只留在浏览器里，不会发到我们的服务器。国内站没有这个页面。顶部栏在 1400px 以内改成两行，因为八个入口加上通知和头像一行放不下。
- `deployment/nginx/monash-hub.conf` now holds the `/app/` blocks that already run on the server for the 马莫百科 Android app, so replacing the site file no longer removes the app's download and updates. `docs/DEPLOYMENT.md` explains the folder permission profile pictures need. / `deployment/nginx/monash-hub.conf` 补上服务器上已经在用的马莫百科安卓 App 的 `/app/` 设置，以后换这个文件不会把 App 的下载和更新弄没。`docs/DEPLOYMENT.md` 写明了头像需要的目录权限。
- New look, part 1 of 4: colours, header, phone tab bar, footer and home page. The header shows seven tools on every page from 701px up, with the rest under 全部工具 (All tools), and the phone tab bar opens the same list. The home page starts with search, the next campus date and the reader's own plan and WAM, followed by eight tools, more tools, the parents entry, the latest 马莫百科 posts, guides for this part of the semester, Monash systems and faculty units. Community moves from the header to 全部工具 because few people use it. The floating Ask button is now in the header. Chinese text breaks only between words (`plugins/zh-wrap.client.ts`). Saved plans and marks are read as before. / 网站改版第 1 部分（共 4 部分）：配色、顶部导航、手机底部导航、页脚和首页。701px 以上每页顶部都直接显示 7 个工具，其余在「全部工具」里，手机底部的「工具」打开同一份列表。首页先是搜索、校区最近的日期、自己的排课和 WAM，再往下是 8 个常用工具、更多工具、家长入口、马莫百科最近的文章、当季指南、常用系统和各学院的课程。社区用的人少，从顶部移到「全部工具」。悬浮的提问按钮移到顶部。中文只在词和词之间换行（`plugins/zh-wrap.client.ts`）。已保存的规划和成绩照常读取。
- New look, part 2 of 4: unit list, unit page, year comparison, degrees, search and electives. Unit cards are coloured by year level and show teaching periods as dots, with the exam status in words. The unit page draws the assessment weights as bars, names the heaviest item, and folds the longer sections; a link to a folded section opens it. Degree types show in full with "show more" instead of scrolling inside a box, and a degree page shows how its credit points split. The hydration warnings on `/electives` and degree pages with an elective browser are fixed, and the faculty, campus and period filters now ask the API for labels in the page language. / 网站改版第 2 部分（共 4 部分）：课程列表、课程详情、年份比较、学位、搜索和选修。课程卡片按年级分颜色，用圆点标开课学期，有没有考试直接写字。课程详情用柱子画考核比例，标题写出最重的一项，长内容可以折叠，点目录会自动展开。学位分类直接列出，多的点「再显示」，不用在小框里滚动，学位详情画出学分怎么分。修好了 `/electives` 和带选修浏览的学位页的 hydration 提示，学院、校区和学期筛选会按页面语言向接口要名称。
- New look, part 3 of 4: course map, plan list, WAM/GPA, unit tree, key dates, tuition fees, cost estimate and graduation checklist. Cards on the course map are coloured by year level, with a letter for the part of the degree. WAM and CGPA come first on the marks page, with a bar per unit that lights up with its row. The unit tree is drawn from top to bottom when that shows it larger, so a phone can read it. Key dates open with the next date and give each category its colour. Yearly fees have a bar for comparing them, and the estimate shows what 6% SST would add for international students, outside the total. Saved plans and marks load as before. / 网站改版第 3 部分（共 4 部分）：选课规划、全部规划、WAM/GPA、先修图、重要日期、学费、总花费估算和毕业清单。规划里的课程卡片按年级分颜色，用字母标出算在学位哪一部分。成绩页先看 WAM 和 CGPA，每门课一根柱子，和下面那一行一起亮。先修图会选能放得更大的方向画，手机上也看得清。重要日期先放最近的一个，每个分类一种颜色。每年学费加了对比条，估算页单独写出国际生 6% SST 大约多少，不算进总额。已保存的规划和成绩照常读取。
- A unit assessed differently per semester or campus now shows one set at a time, starting with the reader's campus. FIT1008 in 2026 used to list its S1 and S2 items together, with weights adding up to 200% and "Learning Portfolio, 100%" named as the heaviest for everyone. `GET /api/v1/units/{code}` returns `offering_scope_raw`, the scope in the Handbook's own words, next to the translated one. / 同一门课各学期或校区考核不同时，课程页一次只显示一套，默认先看自己校区的。2026 年的 FIT1008 原来把 S1 和 S2 混在一起，占比加起来是 200%，还对所有人写「学习档案占 100%」。`GET /api/v1/units/{code}` 多返回一个 `offering_scope_raw`，是没翻译的适用范围。
- New look, part 4 of 4: parents, official guides, 马莫百科, exchange service, about, community, sign-in, profile, notifications, moderation, privacy and the 404 page. The parents page opens with the yearly fee, the QS rank and the 高考 score, has a slider that lists the degrees a 高考 score can reach, and folds its longer sections. Guide topics show as cards, the exchange page shows its packages before the details, and the 404 page has a search box. The password field uses the words Show and Hide. The cost estimate says again that a listed fee does not mean the degree is taking applications. / 网站改版第 4 部分（共 4 部分）：家长页、官方指南、马莫百科、交换服务、关于、社区、登录注册、个人资料、通知、审核、隐私政策和 404 页面。家长页先写一年学费、QS 排名和高考成绩，新增一个按高考分数看能申请哪些专业的滑块，长的内容可以折叠。指南主题做成卡片，交换页先写套餐价格再写细节，404 页面有搜索框。密码框的眼睛图标改成文字「显示」和「隐藏」。总花费估算重新写明有学费不代表这个学位正在招生。
- The free study tools have their own pages. `/tools` lists Study Kit, Attendance Helper, Ed Web and the WeChat Q&A bot, and each one has a page with its features, sample questions, screenshots, setup steps and limits. All four are in the 全部工具 (All tools) menu, quick search and the sitemap, on both sites. On the home page they moved up from near the bottom to right under the eight main tools as coloured cards, and the six entries under 更多工具 (More tools) are cards with an icon and a short description instead of grey buttons. / 免费学习工具有了自己的页面。`/tools`列出Study Kit、签到助手、Ed Web和公众号问答，每个工具一页，写明功能、可以怎么问、截图、安装步骤和限制。四个工具都加进了「全部工具」菜单、快捷搜索和网站地图，国内外两个站都有。首页上它们从靠近底部的位置移到八个主要工具下面，做成彩色卡片。「更多工具」的六个入口从灰色按钮改成带图标和说明的卡片。
- New logo, a folded M on lime. It is drawn from one file, `frontend/assets/logo.svg`; `node scripts/make-icons.mjs` redraws the favicon, home screen icons and share image from it. / 换新 logo：青柠底的折页 M。图形只在 `frontend/assets/logo.svg` 一个文件里，换图后运行 `node scripts/make-icons.mjs` 重画网页图标、主屏幕图标和分享图。
- Renamed `weekOf` in `frontend/utils/keyDates.ts` to `keyDateWeekOf` so it no longer collides with `weekOf` in `frontend/utils/mySchool.ts` during Nuxt auto-import and typecheck. / 将 `frontend/utils/keyDates.ts` 中导出的 `weekOf` 改名为 `keyDateWeekOf`，消除与 `frontend/utils/mySchool.ts` 同名导出导致的 Nuxt 类型检查重复导入警告。
- A new unit's page lists the closing units it replaces, from the two IT faculty lists: FIT2115 names FIT1008 and FIT2085, FIT3234 names FIT2004. Before, only the old unit's page said so. Unit codes in a faculty notice are links. `GET /api/v1/units/{code}` returns this as `replaces`. / 新课的页面会写明它替代哪些旧课，内容取自两个校区 IT 学院的名单：FIT2115 替代 FIT1008 和 FIT2085，FIT3234 替代 FIT2004。原来只有旧课的页面写了。学院通知里的课程代码可以点。`GET /api/v1/units/{code}` 用 `replaces` 返回这些内容。
- Access logs no longer contain search words. The new `monashhub_no_query` format drops everything after `?` from the address and the referer, and keeps the fields the daily visitor counts need. Uvicorn's own access log is off. The privacy page says what the log keeps, for how long and what it is used for. nginx has to be updated by hand, see `docs/DEPLOYMENT.md`. / 访问日志不再含搜索词。新的 `monashhub_no_query` 格式去掉请求地址和来源地址里 `?` 之后的内容，每日访问统计需要的字段都保留。Uvicorn 自己的访问日志关闭。隐私页写明了日志记录什么、保留多久、用来做什么。nginx 配置需要手动更新，见 `docs/DEPLOYMENT.md`。
- Search recognises campus names and words such as EMGS and OSHC when Chinese is typed right next to them ("clayton怎么租房"). / 搜索词里的校区名和 EMGS、OSHC 等词前后紧跟中文时也能认出校区，例如「clayton怎么租房」。
- The API container may use 2 GB instead of 1 GB, and its image sets `MALLOC_ARENA_MAX=2`. The API was OOM-killed seven times between 12 November and 23 December 2026. In a load test with about 330 requests its memory went from 230 MB to 289 MB before and stayed at about 217 MB after, with similar response times. / API 容器内存上限从 1 GB 调到 2 GB，镜像里加了 `MALLOC_ARENA_MAX=2`。11 月 12 日到 12 月 23 日 API 因内存超限被杀了 7 次。压测约 330 个请求，原来内存从 230 MB 涨到 289 MB，现在保持在 217 MB 左右，响应时间差不多
- A post its author deleted, or a moderator hid, no longer stays in the "answered" list on other people's profiles. Its title was still shown there and the link led to a 404. / 作者删掉或被管理员隐藏的帖子，不再出现在别人个人资料的「回答过」列表里。原来标题还看得到，点进去是 404。
- Interpret the census table header and prefer explicit Malaysia withdrawal deadlines. Official change reports include dated milestones from the campus calendar. / 按表头解析退课日期，优先采用马来西亚校区明确发布的截止日。官网变更报告附校历里的具体日期。
- Read Malaysia orientation weeks from the campus calendar only. The shared summary page gave 18 to 26 February 2027, and the campus calendar says 22 to 26 February. / 马来西亚迎新周只读校区校历。原先取自澳洲汇总页的 2027 年 2 月 18 日至 26 日有误，校区校历为 2 月 22 日至 26 日。
- CI accepts one Pillow advisory (GHSA-rr9w-vmjp-9cg9) until 13.1.0 is out, and fails if the affected ImageMath module is ever used. / CI 暂时接受一条 Pillow 公告，等 13.1.0 发布后移除。代码一旦用到受影响的 ImageMath，CI 会失败。
- Search takes about half the database time, with the same results in the same order. Matching rows used to be found twice, once for the page and once for the count, the Chinese title was looked up again each time it was used, and every match was compared with its whole Chinese text even when that could not change the page. / 搜索在数据库里花的时间大约少一半，结果和顺序不变。原来同一批结果要找两遍，一遍取内容，一遍数总数，中文标题每用一次就重新查一次，每个结果还要和整篇中文比一遍，哪怕不影响这一页。
- Fixed the phone header for signed-in readers: with the bell and the account button it was about 20px wider than a 390px screen, so the page moved sideways. A 360px phone had the same problem before signing in. The logo stays and the name next to it is hidden there. / 修复手机上登录后的顶部栏：多了通知和头像两个按钮后，比 390px 的屏幕宽约 20px，页面会左右晃。360px 的手机没登录时也会。现在放不下时只留 logo，不显示旁边的名字。

## 2026-12-20: parents living-cost table, mobile parents entry and MDAC post

- Fixed the `/parents` living-cost layout by replacing the crushed multi-column `.living` flex grid with a semantic two-column `.living-table` (matching the note below it), wrapped all `.table` blocks in horizontal scroll containers, scoped `thead th` header styling, widened cell spacing, let `.compare` row labels wrap below `640px`, hid `.fee-table .wide-only` below `680px`, and stacked `.wechat` below `480px`.
- Made `家长入口` directly visible on mobile and tablet: promoted it to slot 4 of `MobileNav.vue` (and top of the `更多` sheet without lighting up `更多`), and added a compact `Parents` / `家长入口` pill in `AppHeader.vue` for `561px` to `1180px`.
- Added the 2026-12-20 马莫百科 post on Malaysia's MDAC Health Declaration update (from 1 January 2027 via MyNIISe 2.0 / NIISe Portal) to `frontend/data/mamo-posts.json` with its resized cover image at `frontend/public/img/mamo/mdac-health-declaration.jpg`.
- 修复 `/parents` 生活费排版错乱问题：将原先在长文案下挤压成竖排单字的多列 `.living` 网格改为语义化两列表格 `.living-table`（与下方“上表”说明一致），为页面全部 `.table` 外包横向滚动容器 `.table-wrap`，将表头小号灰色样式限定到 `thead th`，增加单元格间距，在 `640px` 以下允许 `.compare` 行标题换行，在 `680px` 以下隐藏 `.fee-table .wide-only` 次要列，并在 `480px` 以下将 `.wechat` 联系方式改为单列避免邮箱溢出
- 提升移动端和平板端 `家长入口` 可见度：将 `家长入口` 放到 `MobileNav.vue` 底部导航栏第4格及“更多”面板首位（且进入 `/parents` 时不再高亮“更多”），并在 `AppHeader.vue` 中为 `561px` 至 `1180px` 平板宽度增加顶部 `家长入口` 按钮
- 收录 2026-12-20 马莫百科推文（2027年1月1日起入境马来西亚 MDAC 新增健康声明，MyNIISe 2.0 与 NIISe Portal 填写指引）及封面图 `frontend/public/img/mamo/mdac-health-declaration.jpg` 到 `frontend/data/mamo-posts.json`

## 2026-12-17: one 马莫百科 post list, filled in by the wechat-bot

- The posts move out of `frontend/data/mamo.ts` into `frontend/data/mamo-posts.json`. The website imports it, `/api/v1/public/mamo` (mainland site and mini program) reads the same file, so the three no longer need editing separately. The backend image copies the file to `/srv/frontend/data/`. Posts may carry a `mainland` title and summary; without one the mainland title drops the English university name.
- The wechat-bot adds a post itself: when the author sends it an article link, it opens a pull request that adds the entry and the cover and merges it once CI passes (wechat-bot `wxbot/hubpost.py`). A test checks the file on every pull request: unique links, newest first, known topics, covers that exist.
- 马莫百科推文列表从 `frontend/data/mamo.ts` 移到 `frontend/data/mamo-posts.json`。网站直接引用，`/api/v1/public/mamo`（国内站和小程序）读同一个文件，三处不用再分别改。后端镜像会把这个文件复制到 `/srv/frontend/data/`。推文可以带 `mainland` 标题和摘要，没有的话国内用的标题会去掉学校英文名
- wechat-bot 会自己加推文：作者把文章链接发给它，它开 PR 加上这条和封面，CI 通过后自动合并（wechat-bot 的 `wxbot/hubpost.py`）。每个 PR 都有测试检查这个文件：链接不重复、最新的在前、分类有效、封面文件存在

## 2026-12-17: 马莫百科 post on when the degree arrives

- The 17 December 2026 post (the graduation steps, when the testamur arrives after conferral, the 2027 rounds and the ceremonies at all three campuses) is added to `/mamo` with its cover, and to the `/api/v1/public/mamo` snapshot that the mainland site and the mini program read.
- 马莫百科 12 月 17 日的推文（毕业几步、授予后多久拿到学位证、2027 各轮时间、三个校区的典礼）加到 `/mamo`，带封面，同时加进国内站和小程序读的 `/api/v1/public/mamo`

## 2026-12-17: official page change feed, cited pages read every day

- New `GET /api/v1/official-changes?since=…` (`app/knowledge/changes.py`): official pages whose text changed after a time, each with up to 8 sentences added and 8 removed and the FAQ entries that cite it. The wechat-bot reads it every 6 hours and tells the owner when a page an answer is built on changed. Official text only; pages first read inside the window are left out.
- Pages a FAQ answer cites, the fee and key date pages (`FIRST_SLUGS`) and the graduations pages are read every day (`crawler/sync/refresh.py`, `DAILY_PAGES`, 20 hours) instead of every 7 or 14 days. That is about 40 pages, a dozen on www.monash.edu.my. On 2026-12-17 Monash announced free ceremonies on the graduations page, and the answers built on it would have waited up to a week.
- 新增 `GET /api/v1/official-changes?since=…`（`app/knowledge/changes.py`）：列出某个时间之后内容变了的官网页面，每页最多 8 句新增、8 句删除，以及引用它的 FAQ。wechat-bot 每 6 小时读一次，回答依据的页面变了就提醒作者。只有官网内容，时间段内第一次读到的页面不算改动
- FAQ 引用的页面、学费和重要日期页（`FIRST_SLUGS`）以及毕业页改成每天读一次（`crawler/sync/refresh.py` 的 `DAILY_PAGES`，间隔 20 小时），原来是 7 天或 14 天。大约 40 页，其中十来页在 www.monash.edu.my。12 月 17 日 Monash 在毕业页公布典礼免费，靠这页写的回答原本最多要等一周才会读到

## 2026-12-17: graduation answers for the new process and free ceremonies from 2027

- "Do I still need to apply to graduate?" is rewritten from the live monash.edu pages. Monash Malaysia's graduations page now links to the University's conferral, documents and ceremony pages, so the answer no longer splits by campus: no application anywhere, the four steps (course completion, the Conferral Confirmation form, monthly conferral, My eQuals and the posted testamur), the 2027 deadlines, what a missed form deadline does, and the 3 and 12 month delay rules, which the conferral page now states. It links the conferral schedule.
- New FAQ "How do I attend a graduation ceremony, and does it cost anything?". Monash announced on 17 December 2026 that ceremonies have no attendance fee from 2027; academic dress and optional services still cost money. The answer covers the invitation and GFP Portal RSVP after conferral, deferring once, tickets, the 2027 Malaysia rounds (Sunway Resort Hotel, April and November, with the conferral month and RSVP deadline for each), gown hire and fees, dress code, and the Australian rounds.
- New official pages: eligibility, course completion and confirming conferral details under `graduations/prepare`, the conferral schedule, graduation documents, ceremony invitations, international ceremonies, ceremony dates, academic dress, the Malaysia ceremony guide and the announcement. `graduation-eligibility` and `course-completion` keep their slugs at the new addresses.
- 27 pages under `graduations/apply`, `after`, `before` and `guides` leave the coverage list, and `coverage.LEAVE_OUT` keeps the link walk from adding them back. They redirect or still show the old "apply to graduate" steps and the attendance fee. The next full registration retires them.
- The graduation checklist's last item asks you to confirm your conferral details by the deadline instead of checking a graduation application.
- 根据 monash.edu 实时页面重写“毕业还需要自己申请吗”。马莫的毕业页现在直接链接到大学的授予、毕业文件和典礼页面，所以回答不再分校区：两边都不用申请，写清四步（课程完成、Conferral Confirmation 表格、每月授予、My eQuals 和邮寄证书）、2027 年截止日期、错过表格截止会怎样，以及推迟 3 个月和 12 个月的规则（授予页面现在写了）。来源链接改为授予时间表
- 新增 FAQ“怎么参加毕业典礼，要交钱吗？”。Monash 2026 年 12 月 17 日公布 2027 年起参加典礼不用交费，学位服和自选服务照常收费。回答写了授予后收到邀请、在 GFP Portal 报名、只能改期一次、门票、马莫 2027 年两轮典礼（Sunway Resort Hotel，4 月和 11 月，各自对应的授予月份和报名截止）、学位服租借和罚款、着装要求，以及澳大利亚的几轮典礼
- 新增官方页面：`graduations/prepare` 下的资格、课程完成和确认授予信息，授予时间表，毕业文件，典礼邀请，海外校区典礼，典礼日期，学位服，马来西亚典礼指南和这次的公告。`graduation-eligibility` 和 `course-completion` 保留原来的 slug，换成新地址
- `graduations/apply`、`after`、`before`、`guides` 下的 27 个页面移出官网页面列表，`coverage.LEAVE_OUT` 防止链接遍历再加回来。它们要么跳转，要么还显示旧的“申请毕业”步骤和典礼费用，下次完整注册时会下线
- 毕业准备清单最后一项改成按时确认学位授予信息，不再是查毕业申请

## 2026-12-16: drop a script widget's loading text from official pages

- `JUNK_TEXT` in `backend/app/knowledge/cleaner.py` now drops the loading and error states of a script widget on monash.edu.my event pages ("Loading...", "Something went wrong, please try and reload the page.", "Too slow? ...", "Reload page", "Continue to wait..."). They were in 64 stored pages, including the Coffee and Chat series, where they were indexed and translated as content. Which states came through differed from one crawl to the next, so these pages kept showing up as changed when nothing on them had. Only a paragraph made up of nothing but this text is dropped. `EXTRACTOR_VERSION` is now 9, with a test in `backend/tests/test_cleaner.py`.
- 官方页面清洗（`backend/app/knowledge/cleaner.py` 的 `JUNK_TEXT`）现在会去掉 monash.edu.my 活动页面上脚本组件的加载和出错提示（Loading...、Something went wrong, please try and reload the page.、Too slow? ...、Reload page、Continue to wait...）。库里有 64 个页面带着这些文字，包括 Coffee and Chat 系列，它们被当成正文建了索引、做了翻译。每次抓取出现的提示都不一样，所以这些页面明明没改也一直显示有更新。只有整段都是这类提示的段落才会被去掉。`EXTRACTOR_VERSION` 改为 9，测试在 `backend/tests/test_cleaner.py`。

## 2026-12-16: property-based testing, Python-TypeScript parity, fault injection, and AST mutation checks

- Added `hypothesis==6.131.9` to `backend/requirements-dev.txt` and added property-based test suites covering WAM/GPA algebraic invariants (`backend/tests/test_marks_properties.py`), recursive Handbook requisite trees and strict partial-order `Slot` scheduling (`backend/tests/test_plan_properties.py`), and bilingual search normalization plus protected-glossary invariants (`backend/tests/test_search_and_glossary_properties.py`).
- Added a 104-vector Python and TypeScript differential parity suite (`backend/tests/fixtures/marks_parity_vectors.json` verified by both `backend/tests/test_marks_properties.py` and `frontend/tests/marks-properties.test.ts` with zero new npm dependencies).
- Added crawler, pure parser, and LLM translation fault-injection tests (`backend/tests/test_fault_injection.py`) plus zero-dependency AST mutation checking on `marks.py` and `plan.py` (`backend/scripts/mutation_check.py`).
- 新增基于 Hypothesis 的性质测试、Python 与 TypeScript 104 组边界向量差分一致性校验、爬虫/解析/翻译故障注入测试以及零依赖 AST 变异测试（覆盖 WAM/GPA 计算、嵌套选课先修树、双语检索归一化与术语保护）。

## 2026-12-16: mypy type checking in CI

- CI now runs mypy 2.4.1 (`backend/mypy.ini`) through `backend/mypy_ratchet.py`. `backend/app` is clean; the crawler's 51 existing errors are counted per file and error code in `backend/mypy-baseline.json`, and any new one fails the build. Run `python mypy_ratchet.py --update` after fixing some to lower the baseline.
- Fixed the 77 errors mypy found in `backend/app` without changing behaviour: narrowed `None` before use (key dates, admissions evidence, degree names, glossary values, translated reading-list lines), typed `Session.execute` DML results as `CursorResult` for `rowcount`, read bs4 attributes through one `_attr()` helper, typed the community and review `author` relationships as `User`, used `Image.Resampling.LANCZOS`, and split `db.get` on post/answer/review so each call has a concrete model.
- CI 加入 mypy 2.4.1 类型检查（配置 `backend/mypy.ini`，由 `backend/mypy_ratchet.py` 执行）。`backend/app` 已经没有类型错误；爬虫现有的 51 个错误按文件和错误类型记在 `backend/mypy-baseline.json`，新增任何一个都会让 CI 失败，修掉一些后运行 `python mypy_ratchet.py --update` 降低基线。
- 修复 `backend/app` 里 mypy 报出的 77 个错误，行为不变：使用前先排除 `None`（关键日期、招生证据、学位名称、术语表、阅读清单翻译）、把 DML 的执行结果标成 `CursorResult` 以读取 `rowcount`、bs4 属性统一经 `_attr()` 读取、社区和评价的 `author` 关系标成 `User`、改用 `Image.Resampling.LANCZOS`，以及帖子、回答、评价分开调用 `db.get`。

## 2026-12-14: sync /parents living-cost reference note and Student Pass URL

- Updated `LIVING.note` and `LIVING.checked` in `frontend/data/parents.ts` to match Monash Malaysia's current Money Matters estimates (RM800 to RM1,500 monthly rent, RM1,500 to RM2,500 deposit, RM7 to RM30 per meal, RM100 to RM500 groceries), and updated `VISA.url` and `VISA.checked` to the current `student-pass2/new-international-students` page.
- 更新`frontend/data/parents.ts`中`/parents`页面生活费说明与学生签证官网链接：同步官网Money Matters最新估算范围（房租每月RM800至RM1,500、押金RM1,500至RM2,500、餐饮每餐约RM7至RM30、超市采购RM100至RM500）及`student-pass2/new-international-students`链接，核对日期更新为`2026-12-14`。

## 2026-12-14: mainland enterprise portal, consulting showcase sync, and CN readonly isolation guards

- Added `/about` (`frontend/pages/about.vue`, `frontend/data/company.ts`) and footer/homepage operator disclosures for `星创途（厦门）教育咨询有限公司`, clearly presenting business scope, non-official platform notices, and mainland read-only isolation controls.
- Decoupled consulting showcase visibility from `CN_READONLY_MODE` via `NUXT_PUBLIC_SHOW_CONSULTING_SERVICES` and `NUXT_PUBLIC_SITE_OPERATOR` (`frontend/utils/siteModePolicy.ts`, `frontend/composables/useSiteMode.ts`, `frontend/middleware/cn-readonly.global.ts`, `frontend/composables/useSectionNavigation.ts`, `frontend/components/CommandPalette.vue`, `frontend/pages/mamo.vue`, `frontend/server/routes/sitemap.xml.ts`, `frontend/server/routes/robots.txt.ts`, `docker-compose.cn.yml`, `.env.cn.example`).
- Updated `/exchange` (`frontend/data/exchangeService.ts`, `frontend/pages/exchange.vue`), `/parents` (`frontend/pages/parents.vue`), and `/privacy` (`frontend/pages/privacy.vue`) to include the 5-step consulting process, external-only signing/payment/tracking boundary, destination-specific visa compliance verification notice, and restored the original overseas `/parents` contact copy alongside operator links.
- Upgraded `/exchange`, `/about`, `/mamo`, `/parents`, `/dates`, `/fees`, `/fees/planner`, `/units/compare`, `/graduation-checklist`, `/courses/[code]`, `/courses/aos/[code]`, `/privacy`, and the homepage enterprise portal section to the full `var(--container)` (`1220px`) multi-column responsive grid system with split hero bands, card grids, and balanced asymmetric row spans.
- Refactored `backend/app/main.py` into `create_app()`, added `GET /api/v1/public/consulting` (`backend/app/knowledge/public_content.py`, `backend/app/api/v1/public_content.py`), added optional `DST_PROXY_JUMP` support to `deployment/sync-cn-public-data.sh`, updated `docs/CN-READONLY.md`, and added regression/isolation tests in `backend/tests/test_cn_readonly.py` and `frontend/tests/cn-readonly.test.ts`.
- 新增国内站企业门户页 `/about` 与页脚/首页运营主体展示（星创途（厦门）教育咨询有限公司），通过独立开关 `NUXT_PUBLIC_SHOW_CONSULTING_SERVICES` 同步开放 `/exchange` 付费咨询服务、套餐价格与办理流程展示，同时严格保持 `CN_READONLY_MODE=true` 下的账号、社区、AI问答、上传、在线下单支付与个人进度追踪禁用隔离；在 `/parents` 页恢复海外主站原有咨询表述，并将 `/exchange`、`/about`、`/mamo`、`/dates`、`/fees`、`/fees/planner`、`/units/compare`、`/graduation-checklist`、`/courses` 与 `/privacy` 等页面全面升级为 `1220px` 全宽多栏响应式布局，新增后端 `/api/v1/public/consulting` 接口、`sync-cn-public-data.sh` 跳板机参数与前后端只读隔离回归测试。

## 2026-12-14: fix unit/guide card width alignment, sticky sidebars, and guides/courses UI bugs

- Fixed unit detail layout in `frontend/pages/units/[code].vue` and `frontend/components/YearPicker.vue`: removed narrow `65ch` caps inside cards so text sections align flush with tables and grids, turned `.tiles` into an `auto-fit` grid, widened `.fits` grid tracks, added `scroll-margin-top` on section anchors, added a compact `inline` mode for `YearPicker`, and constrained sticky `.side` height with independent scroll so it clears the floating Ask button.
- Removed the same narrow `65ch` prose cap inside `frontend/components/PageBlocks.vue` and `frontend/components/UnitReviews.vue`, and added sticky `.side` height/scroll bounds across `frontend/pages/guides/[slug].vue`, `frontend/pages/plan.vue`, and `frontend/pages/marks.vue`.
- Fixed three frontend bugs found during the site-wide audit: `frontend/pages/guides/index.vue` rendering `<EmptyState>` below valid results whenever all results fit on one page; `frontend/pages/courses/[code].vue` and `frontend/pages/courses/aos/[code].vue` passing invalid `:at`/`:url` props to `<LastChecked>`; and `frontend/pages/courses/index.vue` passing `:body` instead of `:hint` to `<EmptyState>`.
- 修复课程详情页、指南详情页及全站多处排版与交互缺陷：移除卡片正文区的窄行宽限制使文字与表格/网格对齐、将工作量与专业方向卡片改为自适应网格、增加目录锚点顶部留白、为年份选择器新增横向紧凑模式，并为课程/指南/规划/均分页面的右侧粘性边栏补充高度上限与独立滚动以避让右下角提问按钮；同时修复`/guides`在结果未分页时误显示空状态、`/courses/[code]`与`/courses/aos/[code]`的`<LastChecked>`传参错误导致核对日期与官方链接丢失、以及`/courses`空状态提示传参错误三个页面Bug。

## 2026-12-14: parse and display Chief Examiner, Unit Coordinator, and full Handbook unit fields

- Extended `backend/app/handbook/parser.py`, `backend/app/models/handbook.py`, `backend/app/handbook/repository.py`, `backend/app/api/serializers.py`, and Alembic migration `f4c2a8b1d903` to ingest and expose previously uncaptured Handbook `subject` fields: `academic_contact_roles` (Chief Examiner / Unit Coordinator), `contact_information`, `enrolment_rules_group` / `enrolment_rules`, `special_note_to_students`, `handbook_statement`, `attendance_requirements`, `fieldwork`, `other_unit_costs`, `undergrad_postgrad_both`, `eftsl`, `quota_rationale` / `quota_enrolment_requirements`, and assessment `hurdle_supplementary_assessment` / `offering_scope`.
- Added `"contacts"` ask-router intent and `_contacts_answer()` (`backend/app/search/keywords.py`, `backend/app/search/router.py`), expanded translation string extraction (`crawler/translate/run.py`) and glossary terms (`backend/app/knowledge/glossary.py`, `frontend/i18n/handbook-terms.ts`), and updated `frontend/pages/units/[code].vue` to display CE/UC contacts (with campus highlighting), enrolment rules prose, notes, handbook statements, assessment details, activity scopes, attendance/fieldwork, other unit costs, study level, EFTSL, quota info, and `areas_of_study` fallback.
- 新增并展示Monash Handbook课程详情页此前缺失的字段：扩展解析器、数据库模型、迁移脚本与接口序列化，收录并显示主考官（CE）与课程协调人（UC）联系信息、其他联系说明、文字选课规则（`enrolment_rules`）、特别提示（`special_notes`）、补充考核政策声明（`handbook_statement`）、考核详情与门槛补充说明、教学活动适用范围、出勤与实地考察要求、其他课程费用、授课层次、EFTSL、名额限制说明与所属方向文本兜底，并在零AI问答路由中新增CE/UC查询支持。

## 2026-12-14: allow singular Chinese acronyms for plural English abbreviations

- Updated `acceptable_reply()` in `crawler/translate/llm.py` (`_SOURCE_ABBREVIATION`) so English plural acronyms (`APIs`, `MCQs`, `EMQs`) match singular Chinese acronyms (`API`, `MCQ`, `EMQ`) without false rejections, while still blocking altered abbreviations (`LKM` -> `LLM`), with regression tests in `backend/tests/test_translate_engines.py`.
- 修复`crawler/translate/llm.py`中`acceptable_reply()`的缩写校验规则（`_SOURCE_ABBREVIATION`），允许英文复数缩写（如`APIs`、`MCQs`、`EMQs`）在中文译文中对应为单数缩写（`API`、`MCQ`、`EMQ`）而不再误拦截，同时仍拦住被模型擅改的缩写（如`LKM`误改为`LLM`），并在`backend/tests/test_translate_engines.py`补充回归单测。

## 2026-12-14: README structure parity and scaling note link

- Moved `### 对照 Handbook 年份` in `README.zh-CN.md` under `## 你可以做什么？` (after `### 算 WAM / GPA`) to match `README.md`, and linked the 100x scaling design note in both `README.md` and `README.zh-CN.md`.
- 将 `README.zh-CN.md` 中的 `### 对照 Handbook 年份` 移回 `## 你可以做什么？` 下对应位置与英文版对齐，并在双语README开发者链接中补充百倍规模容量设计笔记入口。

## 2026-12-14: README test and official-page counts sync

- Synced the `By the numbers` summary tables in `README.md` and `README.zh-CN.md` to current repository counts (`1,008` backend test functions, `121` Vitest tests, `51` Playwright tests, and `2,932` active official-guide pages).
- 同步`README.md`与`README.zh-CN.md`中的数量概览表至当前仓库真实统计（`1,008`个后端测试函数、`121`条Vitest前端测试、`51`条Playwright浏览器测试与`2,932`个在役官网指南页面）。

## 2026-12-13: refresh frontend Nuxt toolchain lockfile for moderate audit advisories

- Refreshed `frontend/package-lock.json` via `npm audit fix` (updating `nuxt` and its `@nuxt/nitro-server`, `@nuxt/schema`, `@nuxt/vite-builder`, and `@nuxt/vite-server` toolchain to `4.7.1`), eliminating all Nuxt/Nitro/Vite/node-forge/terser advisories while keeping `npm run audit`, `npm run typecheck`, `vitest run` (121/121), `nuxt build`, and `check:design` passing.
- 通过`npm audit fix`刷新`frontend/package-lock.json`（将`nuxt`及`@nuxt/nitro-server`、`@nuxt/schema`、`@nuxt/vite-builder`、`@nuxt/vite-server`升级至`4.7.1`），消除全部Nuxt/Nitro/Vite/node-forge/terser工具链安全告警，并保持`audit`、`typecheck`、121项Vitest、`nuxt build`与`check:design`全部通过。

## 2026-12-13: official-page Chinese translation backfill and search index refresh (#317)

- Audited `official_pages` on production before backfilling (after backup `monashhub-20261213T134800Z.sql.gz`): confirmed all 20 remaining non-`glm-4.5-flash` rows (`2` `machine:argos+glossary` and `18` `machine:llm:glm-4-flash+glossary`) are `status='retired'` pages, while all `2,932` active `status='ok'` pages already used `machine:llm:glm-4.5-flash+glossary`.
- Ran incremental `crawler.translate.run --locale zh --targets official --engine llm --workers 4` with `glm-4.5-flash` (updated the 1 stale active page `malaysia-apply-to-graduate`, 2 strings) and refreshed Chinese search text via `python -m app.search.reindex_zh --what guides` (`1 of 3367 rewritten`, `3061/3367` total indexed including `2932/2932` active pages; `ok_pages_stale_hash = 0`), closing `#317`.
- 回填前审计生产库（已备 `monashhub-20261213T134800Z.sql.gz`）确认库内 20 条旧引擎官网记录（2 条 Argos、18 条 `glm-4-flash`）均属 `retired` 页面，全部 2932 个在役页面已使用 `glm-4.5-flash`；随后执行增量 `glm-4.5-flash` 回填（同步唯一过期页面 `malaysia-apply-to-graduate`，2 条字符串）及 `reindex_zh --what guides` 刷新索引（更新 1 条，在役页面 `2932/2932` 覆盖且过期哈希为 0），已关闭 `#317`。

## 2026-12-13: anonymised zero-result search tracking, 2026 Handbook spot-check, and live comparison acceptance (#314, #315, #316, #317)

- Added privacy-safe anonymised zero-result search aggregation (`normalise_zero()`, `record_zero_result()`, `zero_results()`, `missing_feedback()` in `backend/app/search/popular.py`, wired in `backend/app/api/v1/search.py` and excluded from `/api/v1/search/popular` and `CN_READONLY_MODE`), plus read-only `python -m app.search.misses_report` CLI, updated tests in `backend/tests/test_popular_searches.py`, and search-statistics disclosure in `frontend/pages/privacy.vue` (`#315`).
- Recorded the 30-unit cross-faculty 2026 Handbook backfill spot-check across all 10 faculties (30/30 matching live `__NEXT_DATA__` and production API `9a61ae9`, 0 parser regressions) in `docs/SOURCE-QUALITY-AUDIT.md` (`#314`).
- Recorded live production acceptance evidence for `/units/compare` (`FIT2102` 2026 vs 2027, `C2001` 2025 vs 2024 404 non-substitution, pending-input preservation, and `390x844` mobile overflow check) in `docs/HANDBOOK-COMPARISON.md` (`#316`).
- Completed a read-only 12-paragraph Chinese translation benchmark on production official pages via `crawler/translate/compare.py` (`glm-4.5-flash` vs `glm-4-flash`, both 12/12 translated with protected glossary intact; 20 older rows remain on Argos/`glm-4-flash`) and synced `TODO.md` and `docs/ROADMAP-STATUS.md` (`#317`).
- 新增匿名零结果搜索词聚合统计（`backend/app/search/popular.py`、`backend/app/api/v1/search.py`）与只读分析脚本`backend/app/search/misses_report.py`，严格过滤长问句与个人信息并排除出首页热门搜索与国内只读模式，同时更新`backend/tests/test_popular_searches.py`与`frontend/pages/privacy.vue`隐私说明（`#315`）。
- 完成2026 Handbook跨10个学院共30门课程的线上与官网实时对照抽检（30/30全部一致，零解析回归），并将记录写入`docs/SOURCE-QUALITY-AUDIT.md`（`#314`）。
- 完成`/units/compare`线上实机验收并将结果记录至`docs/HANDBOOK-COMPARISON.md`（`#316`）。
- 在生产库只读前提下运行`crawler/translate/compare.py`完成12段`glm-4.5-flash`与`glm-4-flash`译文对比测试（两模型均12/12成功且保留术语表），同步更新`TODO.md`与`docs/ROADMAP-STATUS.md`（`#317`）。

## 2026-12-13: dual JSON + Markdown translation model comparison report (#317)

- Added `--json-out` and `--baseline` support plus pure `summarize_model()`, `build_report()`, and `render_markdown()` helpers to `crawler/translate/compare.py`, reporting P50/P95 latency percentiles, failure/English-fallback counts, and optional baseline deltas alongside the human-review Markdown table.
- Added synthetic unit tests in `backend/tests/test_translate_compare.py` without network or database dependencies.
- 为`crawler/translate/compare.py`新增机器可读`--json-out`、基线对照`--baseline`以及`summarize_model()`、`build_report()`与`render_markdown()`，在保留双栏人工对比Markdown表的基础上补充P50/P95延迟分位数、失败/未译统计与基线变化量（服务#317），并新增脱敏纯单元测试`backend/tests/test_translate_compare.py`。

## 2026-12-09: resilient official host pause and dead seed cleanup

- Avoided pausing an entire official host on a single HTTP 403: `OfficialFetcher` now distinguishes per-page SSO/sign-in 403 responses from WAF blocks and pauses a host only after three consecutive host-level 403 refusals (`HOST_PAUSE_AFTER = 3`).
- Accepted legitimate redesigned short hub pages in `_short_on_monash()` (at least 100 characters and 4 extracted blocks when replacing a page under 400 characters) while still rejecting truncated long articles.
- Dropped three broken or SSO-gated seeds (`malaysia-graduations-graduations-faq`, `malaysia-department-of-psychology-general-studies`, `winter-closed-to-applications`) and updated `malaysia-apply-to-graduate` and `automatic-conferral` references to point at `malaysia-graduations`.
- 修复单页403导致整站暂停的问题：`OfficialFetcher`现在会区分单页SSO登录拦截的403与WAF整站拒绝，连续3次主机级403才会暂停该域名本轮抓取，避免单个失效或需登录页面拖垮后续数百个正常页面
- 调整`_short_on_monash()`对改版精简导航页的判定：当旧页面不足400字符且新提取内容达到100字符与4个结构块时允许更新，同时继续拦截长文章被截断的情况
- 移除3个已失效或需SSO登录的种子页面（`malaysia-graduations-graduations-faq`、`malaysia-department-of-psychology-general-studies`、`winter-closed-to-applications`），并将相关毕业引导引用更新至`malaysia-graduations`

## 2026-12-07: optional Cloudflare Web Analytics beacon

- Added optional cookie-free Cloudflare Web Analytics support via `NUXT_PUBLIC_CF_ANALYTICS_TOKEN` (`frontend/utils/analytics.ts`, `frontend/app.vue`, `docker-compose.yml`). When unset or in China read-only mode, no analytics script is rendered.
- 新增可选的无Cookie Cloudflare Web Analytics接入（环境变量`NUXT_PUBLIC_CF_ANALYTICS_TOKEN`），未配置或国内只读模式下自动跳过，不加载外部脚本。

## 2026-12-06: frontend design overhaul, dark mode, Cmd+K search and mobile fixes

- Typography and tokens: trimmed Google Fonts from five families to two (`Source Serif 4` and `IBM Plex Sans`), using local system CJK fonts and `tabular-nums` instead of a third monospace webfont. Consolidated body sizes onto a four-step token scale (`--text-heading`, `--text-body`, `--text-sm`, `--text-xs`, with a `13px` floor above the fold), removed non-input `ALL CAPS` micro-labels, centralized remaining hardcoded CSS hex colours into `assets/css/tokens.css`, and added global `prefers-reduced-motion` support.
- Dark mode: added automatic and manual light/dark switching (`useTheme`, persisted via `mh_theme` cookie with SSR `data-theme` support and a header toggle).
- Bug fixes: moved the site assistant trigger into the header so it no longer overlaps footer links, `/marks` cards or mobile content; suppressed duplicate native `<select>` carets and fixed language-selector hydration sync; filtered long raw questions and typo fragments out of the home trending terms (`utils/popularTerms.ts`); prevented orphan `↗` wrapping on footer external links; shortened `/marks` projection labels so the three-column row stays aligned; replaced Unicode glyphs in `MobileNav` and section drawers with crisp `PlanIcon` SVGs.
- Layout and UX improvements: hid the header search trigger while at the top of the home page to avoid dual search bars, compacted the home 3x3 entry tiles so all nine tools fit cleanly above the fold on desktop, removed the decorative eyebrow and nested card border in `MamoIntro`, deduplicated repetitive source pills on pure-official `/units` and `/guides` lists, placed the unit `<h1>` header above teach-out notices on `/units/[code]` so mobile opens on the unit title, aligned Malaysia-first ordering across `/guides` and the footer, upgraded `/parents` to a sticky horizontal scroll-spy TOC, and added a two-column guidance layout for sparse `/community` states.
- New capabilities: added global `Cmd/Ctrl + K` command search (`CommandPalette.vue`), shared campus preference (`useCampusPreference.ts`) wired into `/units` and `/guides`, one-click "Add to plan" (`quickAdd` in `usePlan.ts`) on unit cards and unit detail pages, and a CI design regression check (`frontend/scripts/check-design.mjs`).
- 前端字体与设计Token收口：将Google Fonts从5套精简为2套（`Source Serif 4`与`IBM Plex Sans`），中文回退系统字体并用`tabular-nums`替代第3套等宽字体；全站收敛为4档字号Token（首屏不低于`13px`），清理非输入框全大写标签与散落硬编码色值，并加入全局`prefers-reduced-motion`兜底
- 新增暗色模式：支持跟随系统与顶栏一键切换浅色/深色主题（`mh_theme` Cookie持久化，SSR直出无闪烁）
- 修复多项界面Bug：将`提问`入口整合进顶栏解决右下角浮球遮挡页脚、`/marks`和移动端正文的问题；修复下拉框双箭头和语言选择器状态同步；过滤首页热搜里的长问句和错拼词；修复页脚外链箭头孤立换行与`/marks`目标分数标签折行；移动端底部导航与抽屉全部替换为`PlanIcon`矢量图标
- 首页与核心页面改版：首页顶部隐藏顶栏搜索避免双搜索框，压实首页9宫格工具入口让首屏完整露面；去除`MamoIntro`标题前eyebrow与卡片套娃；纯官方目录页去重卡片重复来源胶囊；课程详情页将课程标题置顶到变动通知之前，改善手机首屏阅读；主站`/guides`和页脚统一马来西亚优先；`/parents`目录升级为吸顶横向滚动条并带章节高亮；`/community`帖子较少时启用双栏引导布局
- 新增实用功能与CI防回归：新增全站`Cmd/Ctrl+K`快捷搜索面板、跨页面校区偏好联动（`useCampusPreference`）、课程卡片与详情页一键加入选课规划（`quickAdd`），并在CI接入`scripts/check-design.mjs`设计规范回归检测

## 2026-12-05 — dead official pages dropped, a Maybank answer

- 34 pages are taken off the official page list. They now answer 404 or send you to another page: the old study abroad tour pages (Fiji, Japan, Porto, Singapore and Melbourne, Slovenia, Victoria and Tasmania, previous tours), the Cambodia eligibility page, the Caulfield program cost, double degree enrolment and posthumous awards. Four graduation pages (`graduations-apply`, `graduations-after`, `before-glossary`, `after-alumni`) now redirect to the new graduations page but were still served with their old "apply to graduate" text. The next full registration run retires them.
- New Malaysia FAQ on opening a Maybank account at the campus lounge, from the campus Maybank page and the orientation page. Search had "maybank开户流程" 20 times and "去maybank办银行卡需要带什么材料？" 8 times, and the second one used to open the special consideration documents answer. The answer says plainly that the Maybank page does not list what international students should bring.
- 官网页面列表删掉 34 个已经 404 或跳转到别的页面的页面：以前的海外游学团页面（斐济、日本、波尔图、新加坡和墨尔本、斯洛文尼亚、维州和塔州、往期游学团）、柬埔寨申请资格、Caulfield 项目费用、双学位注册和追授学位。另外四个毕业页面（`graduations-apply`、`graduations-after`、`before-glossary`、`after-alumni`）现在会跳到新的毕业页，但网站上还在显示旧的“申请毕业”内容。下次完整注册时会把它们下线
- 新增马来西亚校区的 FAQ：在校内 Maybank 营业点开户，内容来自校区 Maybank 页面和迎新页面。搜索记录里 “maybank开户流程” 有 20 次，“去maybank办银行卡需要带什么材料？” 有 8 次，后者以前会打开特殊考虑所需材料的回答。回答里写明 Maybank 页面没有列出国际生要带的材料

## 2026-12-05 — Monash Malaysia pages are read in turns

- A harvest asks www.monash.edu.my for at most 300 pages a run. The fee and key date pages and the dynamic and medium tiers (about 220 pages) are asked for every run; the stable pages, policy text re-read every 14 days when nothing stops it, take turns, oldest first. On 2026-12-02 the host refused the run after 85 of 1,466 due pages. `www.monash.edu` has read its full list without trouble and is not capped. `deployment/crawl.sh official-due HOST --limit N` overrides the cap, and `--limit 0` removes it.
- 马来西亚校区官网每次最多读 300 个页面。学费、重要日期页和 dynamic、medium 两档（约 220 页）每次都读，stable 档的政策说明页轮流读，最久没读的先读。12月2日那次读到 1466 页里的第 85 页就被拒绝了。`www.monash.edu` 一直能读完，不设上限。`deployment/crawl.sh official-due HOST --limit N` 可以改上限，`--limit 0` 不设上限

## 2026-12-05 — fees verified again, fee pages read first, an exchange service page

- Every Malaysia fee showed as unverified. The 2026-12-02 harvest was turned away by www.monash.edu.my after 85 of 1,466 pages, and the pages it never asked for were stored as failed (before #307 changed that), the two fee pages among them. On the server those 1,380 rows were set back to their last good read and their history to `deferred`, the same rule #307 applies to new runs.
- A harvest and an official run now read the fee pages and the key date pages first, then the dynamic tier, then the rest (`read_order` in `crawler/official/seeds.py`). A test checks the list against what the fee table and key dates actually read.
- `/exchange` was a placeholder that said integration was planned. It is now the paid exchange application and course planning service run by 马莫百科 with 星创途教育, labelled as paid and as not Monash's, after links to the official exchange guides. It is on the main site only: the mainland mirror answers it with 404 and leaves it out of the sitemap. The unused `/api/v1/exchange` placeholder is removed.
- The exchange page lists the CNY 500 consultation as well, says what it does not include, and mentions the tracking site full-service students can check.
- 交换服务页加上了 ¥500 的交换项目咨询，写明它不包含哪些内容，也写了全流程服务的同学可以在追踪网站上查申请进度
- 马来西亚校区的学费全部显示“未核实”。12月2日那次读取，www.monash.edu.my 在 1466 个页面读到第 85 个时拒绝了请求，后面没读的页面在 #307 之前都被记成失败，两个学费页也在里面。服务器上这 1380 条已经恢复到上次成功读取的状态，历史记录改为 `deferred`，和 #307 对新读取的处理一样
- 读取官网时先读学费页和重要日期页，再读 dynamic 档，最后读其他页面（`crawler/official/seeds.py` 里的 `read_order`），有测试核对这份列表和学费表、重要日期实际读的页面一致
- `/exchange` 原来只是一个写着“计划中”的占位页，现在改成马莫百科和星创途教育的交换申请与课程规划付费服务介绍，标明是付费服务、和 Monash 无关，前面先放官方交换指南的链接。只在主站显示，国内只读站返回 404，也不进 sitemap。没人用的 `/api/v1/exchange` 占位接口删掉了

## 2026-12-05 — graduation answer after the December change, safer ops

- The "Do I still need to apply to graduate?" answer is rewritten for the new monash.edu graduations page, which now describes course completion, monthly conferral rounds and documents with no application step. Monash Malaysia's graduation FAQ still says you must apply through the Graduation portal, so the answer gives Malaysia first and cites both campuses' pages. The delay rule confirmed by email in October stays marked as not on the website.
- Hand-checked Chinese for the new graduations page. The machine had turned "Graduating from Monash connects you" into a sentence about Monash Connect: the glossary built a plural "Monash Connects" and matched the verb. Names that start with Monash no longer get a plural form, only the possessive.
- FIT3143 "Parallel computing" is 并行计算, not 平行计算.
- `deployment/backup.sh` takes the database backup that `deploy.sh` used to take inline, and a daily timer (`monash-hub-backup.timer`) runs it, so accounts, posts and ratings written between deploys are in a backup. The newest 7 are never pruned. `deployment/pull-backup.sh` copies the newest one to another machine.
- China mainland read-only site: `CURRENT_ACADEMIC_YEAR` defaults to 2027 like the main site, the mumguide.cn nginx template rate limits the API (`mumguide-limits.conf`), and the data sync stops when the two databases are on different migrations. `docs/CN-READONLY.md` describes the setup.
- Google sign-in refuses a return path starting with `/\`, as the sign-in page already did.
- 根据 monash.edu 新的毕业页面重写了“毕业还要不要申请”的回答。新页面写的是课程完成、每月一轮的学位授予和毕业文件，没有申请这一步。马莫的毕业 FAQ 还写着要通过 Graduation portal 申请，所以回答先写马来西亚校区，再写澳大利亚，两边的官方页面都列出。10 月邮件确认的延后授予规则仍然标明官网没写
- 新毕业页面的中文改成人工核对的版本。机器把 “Graduating from Monash connects you” 翻成了 Monash Connect 学生服务中心，原因是术语表给 Monash Connect 生成了复数 “Monash Connects”，正好撞上动词。以 Monash 开头的名称现在只保留所有格，不再生成复数
- FIT3143 Parallel computing 改为“并行计算”
- 新增 `deployment/backup.sh`，部署前的备份改由它来做，另外加了每日定时器 `monash-hub-backup.timer`，两次部署之间新增的账号、帖子和评价也有备份。最新的 7 份永远不会被清理。`deployment/pull-backup.sh` 可以把最新一份拷到别的机器
- 国内只读站：`CURRENT_ACADEMIC_YEAR` 默认改成和主站一样的 2027，mumguide.cn 的 nginx 模板给接口加了限流（`mumguide-limits.conf`），两边数据库迁移版本不一致时同步脚本会停下。说明写在 `docs/CN-READONLY.md`
- Google 登录的返回路径不再接受以 `/\` 开头的地址，和登录页的规则一致

## 2026-11-19 — two dead official pages leave the seed list

- The official refresh alert of 2026-11-18 listed pages Monash answers with 403 or has moved. Read on a home machine, two of them are gone: `jcsmhs/study-with-us/current-students` now redirects to `jcsmhs/study-with-us` (already a seed), and the engineering `graduate-research/coursework-units` page returns 404. Both rows are removed from `seeds_coverage.py`, as a coverage build would do. The last good copy of each stays on the site until the next full registration.
- The Malaysia psychology General Studies page still answers 403 in a browser, so it stays: a 403 says nothing about whether the page exists.
- 2026年11月18日的官网刷新告警里，有些页面被Monash返回403或已经搬走。在家用电脑上读取后确认有两个已经不在了：`jcsmhs/study-with-us/current-students` 现在跳转到 `jcsmhs/study-with-us`（这个地址已经是seed），工程学院的 `graduate-research/coursework-units` 返回404。两行已从 `seeds_coverage.py` 删除，和重新生成覆盖列表的结果一致，网站上的旧内容保留到下次完整登记
- 马来西亚心理学系的 General Studies 页面在浏览器里仍然是403，所以保留，403不能说明页面是否还在

## 2026-11-17 — postgraduate units on the electives page

- The electives page has an undergraduate / postgraduate switch. Undergraduate is Handbook levels 1 to 4 (4 is honours and the fourth year of engineering), postgraduate is levels 5 and 6. "First year only" shows for undergraduate. The choice is in the address (`?stage=pg`).
- 找选修课页面加了本科和研究生的切换。本科是Handbook的Level 1到4（Level 4是荣誉学士和工程本科第四年），研究生是Level 5和6。“只看一年级”只在本科下显示。选择会写进网址（`?stage=pg`）

## 2026-11-17 — four exam colours, and the assessment on every unit card

- Every unit now has an exam status worked out from the Handbook's assessment items: **no exam listed** (no exam, quiz or test), **quiz or test** (no exam, but a quiz or test), **exam listed**, and **to check** (the Handbook lists no assessment). The API returns it as `exam_status` and filters and counts on it (`exam_status=none|quiz|exam|unknown`). A card says **final exam** only when the item's own name says final: most exam items are just called "Examination".
- Unit cards show the status in its colour (green, amber, red, grey) and a line with each assessment item and its weight, such as "Written 20% · Presentation 40%".
- The electives page is built around the four colours, with counts, plus "no prerequisite listed" and "first year only" switches. The sample and its counts are undergraduate units at the chosen campus. Its intro is one short line now.
- The unit list's exam filter offers the same four. Old `has_exam` links still work.
- Chinese: "没列出先修课" is now "无需先修课", and the exam filter no longer says "有期末考试" for any exam listed.
- 每门课都有了按Handbook考核项目算出的考试状态：**没列考试**（没有考试、quiz或test）、**有小测**（没列考试，但有quiz或test）、**有考试**、**待核实**（Handbook没列考核）。考核名称写明final的，卡片上标“期末考”。接口返回 `exam_status`，也能按它筛选和计数
- 课程卡片用颜色显示考试状态（绿、黄、红、灰），并列出每项考核和比例
- 找选修课页面改成四种颜色加数量，另有“无需先修课”“只看一年级”两个开关，只列所选校区的本科课。页面开头改成一句短话
- 课程列表的考试筛选也改成这四种，旧的 `has_exam` 链接照常能用
- 中文“没列出先修课”改成“无需先修课”。考试筛选里原来把“列出了考试”写成“有期末考试”，已改正

## 2026-11-17 — a cleaner electives page and footer

- The electives page is laid out again. The four conditions are one row of equal tiles with their counts, and the chosen one shows a dozen undergraduate units that fit, taking turns between faculties, with a button to the full list. The list by faculty is gone: the Handbook's "faculty" mixes faculties with departments, so it read as a jumble. The chosen condition is kept in the address (`?show=noPrereq`).
- `GET /api/v1/units` takes `sort=mixed`: the lowest-level unit of each faculty first, then the next of each, so a short sample is not all one subject.
- The footer uses the page's width, so its left edge lines up with the content above. The logo sits on one line with the name, the column headings use the body font, the features are one column, and the WeChat line and credits each have their own row.
- 找选修课页面重新排版：四个条件排成一行等宽的卡片并显示数量，选中的条件下面先列 12 门符合的本科课（轮流取各学院的课），再给一个查看全部的按钮。去掉了按学院分组：Handbook 里的“学院”混着学院和系，看起来很乱。选中的条件会写进网址（`?show=noPrereq`）
- `GET /api/v1/units` 新增 `sort=mixed`：先取每个学院等级最低的一门，再取每个学院的下一门，短列表不会全是同一个科目
- 页脚改用和页面相同的宽度，左边和上面的内容对齐。logo 和名字放在一行，栏目标题改用正文字体，功能导航改成一列，公众号和署名各占一行

## 2026-11-17 — the electives page says "exam", as the filter does

- The electives page called its first card "No final exam listed". The filter behind it is the unit list's "No exam listed": no assessment item in the Handbook is called an exam or examination, which covers final and mid-semester exams alike and does not cover quizzes or tests. The page now uses the same word and says what counts.
- 找选修课页面的第一个入口原来写“没列出期末考试”，而它背后的筛选就是课程列表的“未列出考试”：Handbook的考核项目里没有叫exam或examination的，期末考和期中考都算，quiz和test不算。页面现在用同一个说法，并写明算哪些。

## 2026-11-17 — electives page and a "no prerequisite listed" filter

- New `/electives` page: shortcuts into the unit list for the three things people ask about an elective (no final exam listed, no prerequisite listed, taught at my campus), with the number of units behind each link and the same list by faculty. It follows the campus chosen on the home page. Everything on it is a Handbook filter and the page says so: "not listed" is what the Handbook says, and whether a unit counts as a free elective is the course's own rule.
- The unit list has a new filter, `no_prereq=true`: units the Handbook lists no prerequisite for. A prerequisite kept only as text still counts as one; a prohibition or corequisite does not. `/units` and `/units/facets` both accept it, and it shows as a chip like the other filters.
- The home page links to the page beside "All units", and the sitemap lists it.
- The exchange answer (`exchange-eligibility`) now labels its Malaysia sentence "Malaysia:" like the other two-campus answers, so it is shown first as well. Same content in both languages.
- 新增 `/electives` 页面：选选修课最常问的三件事（没列出期末考试、没列出先修课、自己校区开不开）各有一个直接进课程列表的入口，旁边是符合条件的课程数量，下面按学院再列一遍。校区跟首页选的一致。页面上都是按Handbook做的筛选，并且写明：“没列出”只是Handbook没有写，一门课算不算自由选修要看自己学位的要求。
- 课程列表新增筛选 `no_prereq=true`：Handbook没有列出先修课的课。只保留成文字的先修要求也算先修课，prohibition和corequisite不算。`/units` 和 `/units/facets` 都支持，选中后和其他筛选一样显示成标签。
- 首页“全部课程”旁边加了入口，站点地图也收录了这个页面。
- 交换那条回答（`exchange-eligibility`）里马来西亚的一句改成和其他回答一样以“马来西亚：”开头，这样也会排到前面，中英文内容不变。

## 2026-11-16 — Malaysia first in two-campus answers, units by name in Ask

- A curated answer written for both campuses ("Australia: ... Malaysia: ...") now shows the Malaysia paragraph first, each campus in its own paragraph. On a phone the Malaysia half used to sit below a paragraph about CoE and student visas that does not apply at Monash Malaysia. The stored text and its translations are unchanged; only the order shown changes.
- `/ask` no longer answers "nothing answers this" when the question is the name of a subject (数据结构, "machine learning"). When no official page is about the question, it lists up to three degrees and five units whose title or overview matches, each linking to its Handbook page (`answer_type: name_matches`). Questions nothing matches still get the community fallback.
- The parents page names the university as 莫纳什大学 and mentions 蒙纳士大学, the name most families in China search for.
- Five Chinese unit titles corrected (word order in 公共关系导论 and Java 编程基础, a missing 导论, and the A/B suffix of the two TESOL practice units).
- 2026-11-17: the parents page now shows the English requirement, where it only said "see the English original". An "英语要求" part under entry requirements gives the IELTS (Academic) overall and per-skill minimums for most undergraduate degrees, for Human Nutrition and for Medicine, the three-year validity, the Malaysian Government's own two-year rule, and which other tests are and are not accepted. Typed in from Monash Malaysia's English Proficiency Tests page, with the link and the date under it.
- 同时适用两个校区的回答（“澳大利亚：……马来西亚：……”）现在先显示马来西亚，两个校区各占一段。以前在手机上，马来西亚那半段排在一段只跟澳洲有关的CoE和学生签证说明下面。存储的原文和译文不变，只改显示顺序。
- 问题本身是一个学科名字时（数据结构、machine learning），`/ask` 不再回答“没有收录”，而是在没有官方页面对得上时列出最多三个学位和五门课，各自链接到Handbook页面（`answer_type: name_matches`）。完全对不上的问题仍然转到社区。
- 家长页在“莫纳什大学”后面补上国内更常用的译名“蒙纳士大学”。
- 修正五门课的中文标题（公共关系导论、Java 编程基础的词序，一处漏掉的“导论”，两门TESOL实践课的A/B位置）。
- 2026-11-17：家长页的英语要求以前只写“见英文原文”，现在在录取要求下面加了“英语要求”一段：大部分本科专业、人类营养学和医学各自的雅思（学术类）总分和单项最低分，成绩3年有效，马来西亚政府另按2年计算的规定，以及学校接受和不接受哪些其他考试。数字按Monash Malaysia的English Proficiency Tests页面录入，下面附原文链接和核对日期。

## 2026-11-03 — explicit admissions evidence and partial-year comparisons

- Separate current programme-page application notices from tuition rows and future intake dates. Curated Malaysia sources retain provenance and expire to unverified after 30 days or a fetch failure; unreviewed programmes stay unverified. Fee tables can filter notice status.
- Missing/null Handbook fields now remain unavailable instead of being described as unchanged or as a policy addition/removal. The comparison summary names insufficient fields separately.
- 当前课程申请通知与学费、未来批次日期分开；只使用已审核的课程来源，保留出处，过期或抓取失败时退回未核实，支持状态筛选。
- Handbook 缺失字段不再显示为相同或政策增删，单独列出无法核对的字段。

## 2026-11-03 — source-year and rule-comparison accuracy

- Fee tables with mixed or undated source years no longer inherit the first page's year. Each fee section retains its own year, and degree cards use only the matched fee source. No intake/application status is inferred from a published fee.
- Handbook comparisons treat reordered AND/OR alternatives as equivalent while preserving nested groups and connector changes.
- 收费来源年份不一致或缺失时，不再沿用第一份来源的年份；分组保留自身年份，学位卡只使用匹配的收费来源。学费不用于推断开放申请状态。
- Handbook 对照不再把 AND/OR 选项单纯换序误报为规则变化，仍保留嵌套和连接符差异。

## Unreleased

- The browser extension is ready for the Chrome Web Store: it says what it will read and asks before the first read, has Chinese and English texts, and a name that is clearly not the university's. The privacy page has its own section on it. / 浏览器扩展准备好上架 Chrome 商店：第一次读取前先说明会读什么，学生同意了才读；有中英文界面，名字也不会让人以为是学校出品。隐私政策里加了单独的一段。
### Added (selected-intake and fee-year evidence, #264)

- Fee rows distinguish current notices, exact programme/year/intake notices and
  fee publication for the selected year; absence and conflicting notices need
  explicit source proof. Stale, failed and mismatching sources remain unverified.
- Fees expose Malaysia campus, source year, basis, hash and check date. Year,
  intake and selected-intake status filters persist in shareable URLs.
- Reconciled 68 bounded official sources on 2026-11-08, retaining one qualification
  title mismatch for manual review and leaving unknown course codes unknown.
- 学费年份、当前通知和所选批次的申请状态分别核验；资料不足继续显示未核实。


### Fixed (transcript attempts and plan verification)

- Results imports retain every attempt at a unit, including retakes and rows
  matching an existing unit code. The import help explains that records append.
- A full-year unit no longer accepts a same-year semester as a completed prerequisite.
- Plan edits invalidate earlier checks immediately; late responses and errors cannot
  replace the current verdict or finish its loading state.
- Textual or unsupported requisite rules stay unverified, with a manual-review
  warning and official Handbook link. Nested AND/OR rules preserve uncertainty.
- 成绩导入保留重修记录；全年课程不再误用同年课程作为已完成先修。
  规划检查忽略过期响应，无法自动核实的规则显示人工核对提示和官方来源。

### Changed (course map: extra semesters and adding several units at once)

- Summer A, Summer B, winter, full year and the October intake are now added
  from a row of buttons under each year on the course map. They used to be
  behind a "Teaching periods" toggle in the toolbar that most students never
  found. At the Malaysia campus the October intake is listed first, and other
  campuses do not see it at all because it only runs in Malaysia.
- An extra semester has a small remove button on its label. If units are
  already planned in it, the page asks before taking them off the plan.
- The add-unit dialog lets you tick several units and add them in one go.
  Tapping a row ticks it and shows its details at the same time, and tapping
  it again unticks it. The footer says how many are ticked, warns about any
  that do not run in that semester, and warns when the semester would go past
  the usual four units. With nothing ticked the button still adds the unit on
  screen, so the old one-at-a-time way works as before.

### Added (sign in with Google)

- Signing in with Google. An account is matched by email address, so a Google
  sign-in with an address that already has a password account signs into that
  same account rather than making a second one. Only addresses Google reports as
  verified are accepted, because matching by email is what the flow rests on.
  The button appears only where the server has credentials configured, so a
  deployment without them looks like a deployment without the feature.
- A Google sign-in completes only in the browser that started it: the start
  sets a short-lived cookie whose value is also inside the signed state, so a
  callback link from somebody else's sign-in cannot sign a reader into the
  sender's account. Signing in with Google returns to the same page a password
  sign-in would.

### Changed (every degree in the parents entry table, no trailing 。)

- The entry table on `/parents` now lists every undergraduate degree at the
  Malaysia campus, grouped by school, with 高考 (and single-subject rules),
  MUFY, CIMP/OSSD, A-Level, ATAR, IB, SAT, ACT, AP, DSE, UNSW Foundation
  Studies and Monash College Diploma Part 2, plus the diploma route. It
  scrolls both ways with the degree name and header fixed. Fees are the 2027
  international rate read from the same table as `/fees`, and links under
  the table go to `/courses` and `/fees`.
- `/courses` shows the link to `/fees` as a card with a short description
  instead of a small text link.
- Chinese copy no longer ends with 。: 307 interface strings and the whole
  parents page. Long paragraphs on `/parents` are split into short ones and
  the notes under the entry and fee tables are short lists. A test fails if a
  Chinese message ends with 。 again.

### Changed (more official content on the parents page)

- New sections on `/parents`: 学校概况 (founded 1998, about 13,800
  students from 91 countries, 140 partner universities, the SETARA
  Competitive rating), 奖学金 (High Achiever Award, Female in Engineering,
  Pharmacy Excellence, and what keeps a scholarship), 校园与生活 (facilities,
  Sunway-managed housing, the health centre, counselling, insurance, the
  security hotline) and 家长须知 (under Malaysia's PDPA the university tells
  parents nothing without the student's written authorisation).
- Rankings updated to THE 2027 (61st) and ARWU 2026 (76th), with two more
  world top 30 subjects taught in Malaysia. The page says these rank the
  whole university.
- The degree section now follows the welcome page and the FAQ on
  top-university-in-malaysia: one testamur for every campus, reading
  "Monash University", quality assured by TEQSA and recognised by MQA. The
  line saying a degree can be certified by 留服 had no source on the cited
  page and now points to 中国留学服务中心 for its rules instead.
- Fixed: MUFY is taught by Sunway College (Kuala Lumpur and Johor Bahru) and
  partner centres including Chengdu, not on the Malaysia campus. The
  Diploma of Higher Education Studies is added as the second route for a
  short 高考 score.
- Tuition shows the 6% service tax charged to international students since
  1 July 2025, and the yuan figure includes it.
- Transfer to Australia: at least one year in Malaysia first, fees then paid
  in Australian dollars at the Australian rate, and a table comparing
  exchange with transfer.
- Two official seeds added: `monash-rankings` (the page the rankings come
  from) and `malaysia-diploma-higher-education-studies`.

### Added (the Ask panel asks the 马莫百科 bot too)

- The 提问 panel sends each question to the 马莫百科 WeChat bot as well as to
  `/v1/ask`, through `POST /v1/assistant/bot`. What the bot knows that this
  API does not (answers the owner taught it, 马莫百科 posts, sentences quoted
  from official pages) shows up under 来自马莫百科. A reply that only repeats
  Monash Hub is left out.
- When neither has an answer, the panel asks the reader to send the question
  to the 公众号, with its QR code, where the author can reply later.
- "你好" and "你是谁" get an introduction instead of a search, and "谢谢" a
  short reply.
- The 马莫百科 block on the home and parents pages has a line that opens the
  panel: 也可以点右下角「提问」，在网页上直接问.
- The bot is optional: with `WXBOT_URL` or `WXBOT_WEB_SECRET` unset, or the
  bot down, the panel works as before. Questions passed to the bot are
  limited to 60 an hour per network.

### Added (a page for parents)

- `/parents` is a Chinese page for parents looking at the Malaysia campus:
  world rankings, the degree certificate, a table of entry scores for
  business, digital media, computer science and engineering by 高考 (with the
  score out of 750 and the single-subject rules), A-Level, IB, AP, SAT, ACT,
  MUFY and CIMP, the MUFY foundation route, transferring to an Australian
  campus, the exchange and short programmes, tuition with a yuan estimate,
  the student visa fee, living costs, and how to get in touch through 马莫百科.
  Each official fact links to the English page it came from and says when it
  was checked.
- The end of the page links to degrees, fees, guides and 马莫百科, then shows
  the same 马莫百科 block as the home page, always in Chinese, with the
  latest posts and the account's QR code, followed by the author's WeChat.
- Tuition is read from the same table as `/fees`. Yuan figures use 1 MYR =
  1.65 CNY, set in `data/parents.ts`.
- The page has its own share title, description and 1200x630 image for
  WeChat. "For parents" is in the header and in the phone's More menu, which
  now also lists Malaysia fees, and `/parents` is in the sitemap.

### Changed (a shorter home page and header)

- The home page heading is now 查课程、查政策、排选课 / "Find units, check
  policies, plan your degree", with no eyebrow or lead under it. Eight entries
  sit under the search box: units, degrees, course map, unit tree, WAM/GPA,
  guides, community and Malaysia fees.
- The guide list under the hero follows the semester. It reads the key dates
  and shows exam pages near exams, enrolment pages while re-enrolment is open,
  census and timetable pages at the start of a semester, and the usual
  special consideration pages otherwise.
- Monash systems sit under the key dates. The 马莫百科 block follows the
  season guides, without its "not an official account" line. The
  sync-frequency grid and the community line are gone from the home page.
- Each faculty row links its faculty name to the filtered unit list and shows
  the teaching periods at the chosen campus. When a unit from that faculty is
  among the popular searches, the most searched one takes the example's place.
- The header has six entries; the course map, unit tree and WAM/GPA calculator
  are under one Planning menu. The language switcher offers English and
  简体中文 only, and the scheduled translation run defaults to Chinese.

### Fixed (links on "click here" survive translation)

- A translated paragraph lost any link sitting on "click here", "here" or
  "read more". Those words are never translated on their own, so there was
  nothing to look for in the Chinese sentence and the link was dropped. The
  printing services page lost all ten of its PDF guides this way and showed
  plain 点击此处 text. The usual wording in Chinese, Japanese and Korean is
  now looked for after the anchor's own translation and the English.
- Takes effect on the next request, no re-translation needed.

### Added (Monash Malaysia tuition fees, from the pages already indexed)

- `/fees` lists every row on Monash Malaysia's /ugfees and /pgfees, grouped
  by level and school, with a filter by course name. Each degree page viewed
  as Malaysia also gets a card with its own fee. The amounts come from the
  table blocks the official refresh already stores (`malaysia-ugfees`,
  `malaysia-pgfees`), so a price change on monash.edu.my shows up after the
  next harvest without anything being typed in.
- Per year or whole course is read for every row. The undergraduate page
  says per year in its column header; the postgraduate page writes it inside
  each fee cell, and most coursework master's fees are for the whole course
  while the Master of Pharmaceutical Science is per year.
- The first cell is read for every degree it names, so Engineering's single
  row covers all eight honours degrees, and a list of majors does not turn
  into degrees. Two prices in one cell (the DHES streams) keep their labels,
  and Monash English's untitled second row carries on from the first.
- An amount that does not read as a number is shown as Monash printed it,
  with a warning. In October 2026 the Bachelor of Pharmacy (Honours)
  international fee was printed as "74,40".
- A few facts the tables leave out sit next to the fee: Software Engineering
  takes no new students from S1 2028, Materials and Biomedical Engineering
  charge the Malaysia fee for the first two years only, and the Master of
  Professional Counselling has no 2027 fee.
- Links to the page from the degree list and the home page's "Also here"
  line. The header navigation is unchanged.
- Every fee shows how it moved since 2026 under the amount, for Malaysian
  and international students alike ("vs 2026: +RM 2,880 (+5.3%)"), with the
  2026 amount on hover. The index first read the fee pages after they had
  switched to 2027, so the 2026 amounts were typed into
  `backend/app/knowledge/tuition_2026.py` from Monash Malaysia's printed 2026
  University Profile and prospectuses, each row with its source. A change is
  only shown between rows with the same basis and the same streams, and a
  course with no printed 2026 fee (Computer Science in Artificial
  Intelligence) shows none.
- From 2028 the previous year comes from the stored versions of the same
  fee pages, so the printed table is only needed this once.
- /ugfees and /pgfees are re-read every two days instead of every fourteen.
  The "/fees" rule that puts fee pages on the medium tier did not match
  them, so when Monash printed the pharmacy fee as "74,40" and then fixed
  it, the site would have kept the wrong amount for up to two weeks.

### Added (official pages read elsewhere, without the server failing them)

- `OFFICIAL_FETCH=harvest` in `.env` stops the six-hourly official refresh
  from fetching pages on the server. Monash refuses the VPS address on both
  sites, so every run failed each due page and mailed about it; the pages are
  now read on a home machine and stored with `crawl.sh official-harvest`.
  Translation, the search reindex and the next-Handbook check run as before.
- In that mode the alert also mails when the newest stored harvest is older
  than `OFFICIAL_HARVEST_MAX_HOURS` (72 by default), since a harvest that
  stopped arriving would otherwise look like a clean run forever.
- `deployment/harvest-relay.sh` and `monash-hub-harvest.timer` do that read
  daily on a home machine. The server still decides what is due
  (`crawl.sh official-due HOST`), so Monash is asked for the pages a crawl on
  the server would have asked for, not all 1,450 on each site every day.

### Fixed (the crawl alert counted pages the run never asked for)

- The official refresh only reads the pages that are due, but the alert
  measured its failures against the whole seed list. On 2026-10-27 every page
  the run tried failed and the mail said 194 of 2917, and a run with fewer
  than 146 due pages could have failed all of them without a mail. The share
  is now taken over the targets the run tried, with the list size alongside.
- The mail lists the three most common kinds of failure under the line, so it
  no longer takes a SELECT on the server to see what went wrong. When most of
  an official run was refused (robots.txt unreadable or HTTP 403), it says the
  site is turning the server away and points at `crawler.official.harvest`.
  By 2026-10-27 www.monash.edu refused the server too, not only
  www.monash.edu.my.

### Added (Chinese for the sentences the machine could not translate)

- 234 sentences on 177 guides stayed in English after every translation pass:
  the free model's content filter refused a few (a sexual-health glossary), and
  for the rest its rendering failed the facts check - a dollar amount read as
  澳元, a date or number changed, "I can't…" taken for the model's apology.
  They now have Chinese in `backend/app/knowledge/official_zh_gaps.py`, drafted
  by AI and checked against the English only, stored as curated wording in a
  row of their own per guide. Amounts, dates, codes, addresses and names are
  copied as written.
- The apology check let an English "I can't" through only with a straight
  apostrophe. Monash writes it curly ("I can’t log in"), so 我无法登录 was
  thrown away as the model declining, and those questions stayed English. Both
  spellings count now, and so do "couldn’t", "can not" and "won’t be able".

### Added (pages the index was missing)

- `deployment/crawl.sh gaps` listed 865 addresses that indexed pages link to
  and no seed covers. Most were already here under another address, a landing
  page of links, or gone; 435 had never been read. Read on a machine Monash
  does not refuse, 46 of those turned out to be real pages the index did not
  hold.
- 24 of them are added: Monash Malaysia's Academic Integrity compulsory module,
  and on the Australian side how to read the Handbook (its help pages, the unit
  abbreviation key, course maps), the Arts, Engineering, Medicine and Science
  faculty pages on majors, minors and course planning, Student Academic
  Success and its consultations, the Safer Community Unit, Security, the sexual
  harm page, Business industry experience and placements, IT's industry-based
  learning, Prato, the study-abroad getting-started page, scholarships, and
  help with results.
- The rest are left out: 10 are the School of IT's course maps at a second
  address (their `/Course-Offered/` spelling), which the index already holds;
  the others are for applicants rather than students, or a tab of a page that
  is already in.

### Fixed (what a translation must keep)

- The same audit read every stored translation for more than money. It found
  a year changed (February 2021 intake as 2022年2月, July 2026 as 2027年7月),
  a phone number left out, a Zoom meeting ID replaced by the model's apology
  (很抱歉，我无法提供…), and links with the glossary inside the path, so they
  went nowhere.
- A translation now keeps every number of three digits or more (a year, a
  phone number, an ID, an amount) and every web and email address, and is not
  an apology. Grouping (45,000 and 45000), spacing inside a phone number, a
  magnitude in Chinese (2.5亿) and a decade (20 世纪 80 年代) are not changes.
  The check runs on every path: when a string is translated, when a stored one
  is reused (so the next pass translates it again), and when a machine string
  is read (it shows as the English until then). A person's wording is not
  second-guessed.
- "Malaysia" in a sentence is the country (马来西亚): "Bank Negara Malaysia"
  had become 马来西亚校区的…. "Malaysia campus", "Monash Malaysia" and the
  campus labels stay 马来西亚校区, and so does "Malaysia" in the Handbook.
- A page's translation says when it last changed (`translation.updated`), so
  the WeChat bot, which keeps its own copy of each page, reads it again after
  the Hub translates more of it. Before this the bot's copy of 896 pages was
  far behind.

### Fixed (money in translations)

- The Chinese Malaysia printing page said colour printing costs 每页/每面 1.10
  澳元. The English and the official page say RM1.10. The chat model changed
  the currency and kept the number, so the number check let it through.
- An amount with its currency (RM1.10, RM 45,000, A$50, $31, $13 billion) is
  now kept out of the model's hands like a date or a unit code, and put back
  exactly as Monash wrote it.
- A translation in another currency than its English (澳元 or 元 for RM, 美元
  for an Australian page's $, 澳元 on a Malaysia fee table) is not used, on any
  path through the translator. A stored machine string like that is read as
  the English until it is translated again, and the next pass translates it
  again. An audit of the live rows on 2026-10-26 found 97 Chinese strings
  (95 on guide pages, 2 in units), 13 Japanese and 28 Korean.

### Added (Let's Begin pages for new Monash Malaysia students)

- The 30 pages of Monash Malaysia's "Let's Begin" guide for new students are
  indexed: accepting the offer, the visa, arriving, enrolment step by step,
  orientation, weeks 1 to 3 and week 4. They are in no sitemap and were only
  linked from the index tiles. Five one-line pointer pages and a video page
  are left out.
- Each of those addresses serves the same tiles with its own article in a
  slide-in panel. The cleaner now reads the panel alone, under the page's own
  title, instead of the 34 tile titles followed by the article under
  "Monash University - Let's Begin".
- A table written entirely in `<thead>` (the Let's Begin important dates) keeps
  every row as data. Before, only the first row was kept as the header and the
  rest were left out of the search text. Second header rows now reach the
  search text too.

### Added (crawler tools)

- `deployment/crawl.sh gaps` lists official pages that stored pages link to
  but no seed covers, most linked first. It reads the database only.
- `crawler.official.harvest --slugs` reads only the named pages, so one page
  can be re-read on a member's computer without reading the whole site.

### Added (key dates: Malaysia WES re-enrolment)

- The Malaysia key dates list the WES re-enrolment window for next year and
  the late re-enrolment window after it, read from the table on the official
  Monash Malaysia re-enrolment page. Australia does not get them. That page is
  now refreshed with the other date pages.
- The date column on the home-page card is a little wider, so a range across
  two months ("11月28日–12月11日") stays on one line.

### Added (key dates: Allocate+ and WES)

- The home-page key dates card and /dates now list the Allocate+ dates
  (preference entry opens and closes, timetable adjustment opens and closes)
  for Semester 1, Semester 2 and, in Malaysia, the October intake, with the
  time the page prints. Malaysia and Australia come from their own tab of the
  official Allocate+ dates page, which differ (Malaysian preference entry
  closes at 10am, Australian at 5pm).
- The day WES opens for a first enrolment, from the official "Dates for WES
  access" page, is listed for Australia. That page has no Malaysia section, so
  it is not shown for Malaysia.
- Both are read from the pages on every refresh, like the census and exam
  dates, so a change on monash.edu reaches the card without a code change.
  The source links under the card name the pages the dates came from.

### Fixed (official pages: campus tabs on the newer tab layout)

- Pages using the newer tab layout (buttons with `role=tab`) lost their
  "Australia" and "Malaysia" labels: both labels came out as headings above
  the first panel, so the Malaysian dates read as Australian. Each panel now
  gets its own label as a tab heading, and a date card's title ("Semester one
  2027") is a heading rather than a line of the card above it.

### Fixed (course map: the settings row lines up)

- Campus, degree, start year and the verdict pill sit on one baseline. The
  pill used to hang below the inputs, and choosing a degree added a note under
  it that pushed the campus and year boxes down; the note now takes a row of
  its own under the degree only. The pill has a label, "Check", like the
  inputs beside it; on a phone it keeps a row of its own, without the label.

### Changed (home page: the searches shown are the ones people make)

- The row under the home search box shows the terms searched most in the last
  two weeks, labelled "Searched lately". Until three terms qualify it shows
  the same six examples as before, labelled as examples. A term is counted
  when a search for it found something, once per search, in a row that holds
  the term, the day and a count: no address, account or time. A day counts
  for at most 20 searches of a term and a term has to have been searched on
  two different days, so one person cannot put words on the home page.
  Anything that looks personal (an address, a long number, a sentence) is not
  counted. Rows older than 60 days are dropped. New table `search_terms`,
  `GET /v1/search/popular`.

### Added (course map: a plan code for moving a plan between devices)

- "Copy plan code" in the course map's More menu puts a link to this page on
  the clipboard with the plan written into it after the "#", which a browser
  never sends to the server. On the other device the link opens the plan as a
  new plan, or the link or the bare code goes into "Paste plan code" there. The
  code is one readable line (`MH1|name|start year|years|campus|degree|periods|
  units`), so a chat app passes it along as it is. The note under the plan
  names it next to Export.

### Fixed (phones: the add-unit dialog and the bar at the bottom)

- On a phone the add-unit dialog gave the list of units a third of the screen
  and the rest to an empty preview, so three units of a degree did not fit.
  Until a unit is picked the list has the screen and the preview is one line;
  the split comes back once there is a unit to show. The line no longer says
  "on the left", which is where the list is on a desktop only.
- A part's "find units" button, and anything else the page scrolls into view
  on a phone, stops above the bar at the bottom instead of landing behind it
  (seen on an iPhone SE).

### Added (course map: the degree's own list, find units for a part, chain focus on the graph)

- With a degree chosen, the add-unit dialog lists the units the degree names
  that are not on the map yet, before anything is typed: the ones that run in
  the opened semester first, each with the part it counts towards in that
  part's colour, the specialisation it comes through when it does, and a mark
  when the plan's campus does not teach it. Typing still searches everything.
  Parts that ask for one of several specialisations offer the units of the one
  the plan has started, or of all of them until then. A free elective part has
  no list to offer.
- In the progress panel, a part that is not full yet is a button: it opens the
  dialog on the first semester with room, showing only what that part still
  wants, with a link back to the whole degree.
- On the unit tree, selecting a unit now dims everything that is not on its
  chain: what it needs, all the way back, and what needs it. The side panel
  says how many units are on the chain and has a box to show the whole graph
  again. Keyboard selection (Enter on a node) works the same.
- The browser tests' seed gains a fourth unit (FIT2085, needs FIT1008) and one
  synthetic degree (C9001) so the course map has a structure to test against.

### Changed (course map: first steps, local-only note, More menu)

- An empty plan opens with three numbered steps: choose campus and degree,
  set the start year (and what that year decides), then add a unit. They go
  once the first unit is on the map.
- "Saved in this browser only" sits next to the plan name, so the plan is not
  taken for something saved to an account.
- CSV, export, import and print are in a "More" menu. Undo, teaching periods
  and clear stay on the bar, which now fits one row on a phone instead of
  scrolling sideways.
- The problem count is a button that scrolls to the first unit with a problem
  and focuses it.
- Under the degree box, the plan says which Handbook year the degree rules come
  from.
- The privacy note said the plan is "not uploaded", but checking it sends the
  unit codes, teaching periods and campus to `/v1/plan/check`. It now says
  that, and that the server does not keep them.
- In Chinese the first steps and the progress panel say 专业与学位, matching
  the rest of the site.

### Removed (a staff tool listed as a guide)

- "Welcome to the Connect Tutor" is Monash Connect's tool for officers to check
  an email reply before sending it. It was listed among the support guides;
  it is now left out of coverage and retired at the next full registration.
### Changed (home page: 马莫百科 block, three main tools, quieter community)

- 马莫百科 has its own block under the search: what the account covers, its
  three latest posts with links, the account's real QR code, a copy button for
  the name and a link to /mamo#follow for the group chat. On a touch screen the
  hint says to long-press the code inside WeChat or copy the name, since a
  phone cannot scan its own screen. Tapping the code opens it full size to zoom
  or save. No pop-up, nothing gates the rest of the site.
- Units, the course map and the official guides get a tile each. Degrees, the
  unit tree, the WAM/GPA calculator and the community are one line of links
  under them. The header keeps its shape.
- In Chinese, 学位 is now 专业与学位 in the header, footer, page title and
  assistant. Families in China say 专业 for what Monash calls a course, and
  专业方向 already means a major or specialisation on this site, so the plain
  专业 would have been ambiguous.
- The community section, which had one post, is a single line under the
  assessment guides.
- The header lists 马莫百科 before the community, which is now last. On phones
  the bottom bar's community slot goes to 马莫百科; the community stays in the
  More menu.
- The example searches under the search box were labelled "Often searched" and
  热门搜索, but they are a fixed list and the site does not log searches. They
  are now labelled Try / 试试搜 / 検索例 / 검색 예시.
- The key-dates card no longer lists its headline date twice. The big number
  is the next academic date (census, withdrawal, swot vac, exams, results)
  rather than a public holiday, a date already underway says so at the same
  size, and the list under it is four rows with a link to all dates.

### Added (all key dates)

- /dates lists every upcoming key date for the chosen campus by month, with
  public holidays on by default and a switch to hide them. It names the
  teaching periods it covers and links the official pages for the rest. The
  campus choice is shared with the home page.
- `/v1/key-dates` takes `limit` up to 60 (was 20) so the page gets the full
  list. The card and the page share their wording through
  `frontend/utils/keyDates.ts`.
- The site assistant offers /dates for questions about key dates, swot vac,
  exam weeks, results and public holidays.

### Changed (owner name)

- The footer, READMEs and COPYRIGHT.md name the owner as Waldo instead of a
  full name.

### Fixed (guide pages broken into short lines)

- Text, links and bold written side by side in a `<div>` became one block
  each, so the misconduct page's tiles read "impartial and fair to" / "all
  parties" and the IT re-enrolment page split "Check the handbook for units on
  offer" into three lines and lost the link. A run of inline content is now one
  paragraph.
- A `<br>` in the middle of a phrase ("fair to<br>all parties") is a space. One
  after a full stop or a colon, or before a capital, a number or a lettered
  item ("b) continuing ..."), still breaks the line.
- `<li>` written with no list around it becomes a list.
- `EXTRACTOR_VERSION` is 8, so each page is re-extracted the next time it is
  fetched.
### Fixed (searching a unit that has closed)

- Searching a unit code that an earlier Handbook has but this year's does not
  (FIT1008, gone from 2027) used to say only that the Handbook has no such
  unit. It now says which Handbook last had it, shows the faculty's teach-out
  notice word for word and links to the unit's last page. A code in no Handbook
  at all is still treated as a typo.
- A unit still running that its faculty is closing (FIT1043, final offering S1
  2027 at Monash Malaysia) shows the same notice above its search result.
- The notice shows Monash Malaysia and the Australian campuses side by side,
  the reader's campus first, each with a link to its faculty page. The two lists
  change units on different dates (FIT3161 is gone in Australia and runs to S2
  2027 in Malaysia), so neither is used to fill a gap in the other: a campus
  whose list leaves the unit out says so. The unit page uses the same notice.
### Fixed (WAM needed this semester)

- "What do I need this semester" on `/marks` took one level for every planned
  unit, so a semester mixing Level 1 units with Level 2 or 3 units gave the
  wrong mark: Level 1 counts half towards the WAM. It now asks how many planned
  units are at Level 1 and how many at Level 2 or above, and weights each.

### Fixed (pages about past years)

- 152 pages about a year that is over leave the guides: OSHC price lists
  and SSAF from 2016-2025, past re-enrolment, unit discontinuation and
  non-standard dates, timetables and results release dates, past intakes and
  principal dates, and past events and student representatives. Course maps
  stay for students who started in the last five years (2021 on, in 2026),
  since a student follows the map of the year they commenced; older ones go.
  Course codes such as C2001 and "students who commenced from 2014" are not
  read as years. The rule runs on every coverage build, so each January the
  previous year's pages drop out.

### Fixed (Malaysia pages checked by hand)

- Monash Malaysia's exam rules and its five eExam pages under
  examinations-results answer "Access Denied" even to a signed-in student, so
  they leave the guides instead of keeping their old text. eExam questions are
  answered from Monash Malaysia IT services' public Online assessment (eExams)
  pages.
- The fee calculator is listed as a link to the calculator app
  (fin-feescalc.monash.edu.my), which needs a Monash sign-in, under its own
  title. It used to be stored as "Student association".
- The Malaysia special consideration page is empty and the Malaysia menu now
  links to the University-wide page, so the home page's Malaysia list shows
  that page and the Malaysia copy is retired.
- The talent release form (a photo and video consent form) leaves the guides.

### Fixed (guides that are not guidance)

- 174 pages from the Monash Malaysia schools' sites leave the guides: their
  about sections (leadership, staff lists, departments, vision and mission,
  rankings), competitions and their galleries, the 2005-2017 study-trip
  posts, lab and research team pages, CMS listings and site maps, news posts
  and test copies. Accreditation pages and the study-trips overview stay.
  They are retired at the next scheduled refresh; nothing is fetched for it.
- A school's page is filed under enrolment only when its address is about
  courses (course, unit, enrol, timetable, current students...); the rest go
  under support. Every faculty page used to default to enrolment, which made
  选课与课程规划 hold 1,331 pages.

### Fixed (answers that hold for one country only)

- The curated answers on intermission, withdrawing from a unit, work hours,
  the CoE and census dates are written in an Australia part and a Malaysia
  part, each from that campus's official page, and cite both pages. The
  intermission answer used to tell every student on a student visa that
  intermission changes their CoE; a CoE is Australian, and in Malaysia the
  Student Pass rules apply (medical intermission can stay, any other cancels
  the pass, and coming back needs a new eVAL 4 to 2 months before the
  semester). Such an answer carries no single-campus label.
- New answer: do international students need health insurance (OSHC in
  Australia; the medical insurance Monash Malaysia buys with the Student Pass).
- New answers: underload on a student visa, and overload, each for both
  campuses. The Malaysia parts give the SORS forms, the Friday of Week 2
  deadline and the International Student Pass Office, from the notes on the
  forms.
- The GPA answer said N is worth 0. A fail is 0.3 on Monash's scale; the
  answer now gives the whole scale and Malaysia's CGPA values.
- The automatic conferral answer adds how to delay conferral (3 months in the
  system, up to 12 through Monash Connect), as the graduations office
  confirmed in October 2026; no page says it yet.
- A test fails when an answer names a rule of one country (CoE, OSHC,
  Student Pass, eVAL...) without naming the country, in English or Chinese.

### Changed (official pages)

- The guides cover both Monash sites from their sitemaps: about 3,100
  pages, up from 662 - Monash Malaysia's whole site and monash.edu's student
  pages, less research news and research sections, staff and alumni pages,
  testimonials, conference and campaign sites, event sign-ups, CMS drafts
  and the 2020-22 COVID-19 notices. A page already listed stays when it is in
  no sitemap but still has its text (the Malaysia eExam pages). A listed page
  Monash moved keeps its slug and translations at the address the sitemap
  gives now, unless that address is a school's copy of a central page.
- A page Monash writes as a paragraph inside a list ("April 2026 ceremony in
  Malaysia, you'll get:" before its items) keeps the paragraph.
- A list inside a list item stays under that item, indented, and the outer
  list goes on below it with its numbering. It came after the whole outer
  list, so Monash Malaysia's work rules showed the allowed places and banned
  jobs under the last rule. The page text numbers an ordered list 1, 2, 3
  instead of 1, 1, 1. Pages with such lists show as changed once.
- Among pages that match a question equally, the hand-picked ones come first.
  With the long tail listed, 全日制 found a science honours FAQ before the
  study load page.
- Monash Malaysia's site refuses the server's address since 2026-10-25. Its
  pages can be read on another computer (`crawler.official.harvest`) and
  stored by the server with its own code (`deployment/crawl.sh
  official-harvest FILE`).
- A harvest stopped mid-write no longer loses the pages after it. Each page
  is now its own gzip member, and a file torn by an earlier stop is read up
  to each tear and on from the next member; before, reading stopped at the
  first tear, so the server loaded none of 680 pages and a resumed run read
  them again. A torn member is never read on into the next one, which can
  come out as valid lines with the wrong fields. The server reads a harvest
  one page at a time and keeps each compressed until it is stored; 723
  pages held whole took more than the crawler's 2 GB.
- A page that is short on Monash's site too - a hub of links such as
  Malaysia's enrol and re-enrol page, or a short answer - is stored when
  there is no longer copy to keep. A long page that suddenly reads short
  still keeps its last good copy (Malaysia's special consideration page now
  holds only its title and a link to the central page).
- A page that a script sends on to another site while it loads is not
  stored: cms-academic/checkmk was stored as the Okta sign-in form. Link
  reports, a backup copy, a safety-video list and the open-day event pages
  are left out of coverage (3,102 rows).
- A full re-crawl (`--all`) no longer clears the date a page was last read
  before fetching it. On 2026-10-25 the 359 Malaysia pages it was refused on
  lost their "last checked" date; a page now keeps it until a read works.

- Tables keep their shape. A cell that spans rows or columns is drawn merged,
  as on monash.edu, instead of moving every cell below it one column left; a
  second header row ("Malaysian / International" under "Tuition fees") and a
  table's footer row are kept; a cell with its own line breaks keeps them.
- Collapsed content is read in full. The question of each accordion item was
  the text of its toggle button and was dropped with the other page controls,
  so the student pass page had 75 answers and no questions. An accordion is
  now read as sections, so an answer keeps its paragraphs, lists and tables.
- On a phone, a table wider than the screen shows a shadow at the edge it
  continues past and a line saying to swipe it sideways.
- A page whose article is only a title no longer shows the cookie banner as
  its text, and "Content cannot be accessed", a sign-in widget's placeholder
  at the top of students/admin, /dates and /timetables, is left out.
- Every official page is re-extracted on its next fetch (extractor version 7).

### Changed (Chinese translation)

- A stored translation that lost a web or email address, or carried the
  prompt with it, is not reused: a `--refresh` pass on 2026-10-25 put 179
  of them back, such as forms.Monash.edu/选课注册-amendment for
  forms.monash.edu/enrolment-amendment. They are translated again, and the
  official pass picks them out of pages that are otherwise up to date.
- The chat-model translator defaults to Zhipu's free `glm-4.5-flash`. Read
  against the English over 70 paragraphs of the guides, `glm-4-flash` turned
  conditions around ("provided you have one semester left") and
  `glm-4.7-flash` was refused with 429 37 times in 30 paragraphs on the free
  tier; `glm-4.5-flash` was the fastest and the most accurate.
  `TRANSLATE_LLM_MODEL` still overrides it. The scheduled passes send two
  strings at a time instead of four, since the free tier refused 17 of 40
  requests with three in flight and none with two; `TRANSLATE_WORKERS` in
  `.env` changes it.
- Web addresses are kept as written. The glossary keeps "Monash" in English
  and matched it inside addresses too, so 1,174 stored translations read
  `www.Monash.edu`, and a path such as `mon2750-monash-innovation-guarantee`
  is case-sensitive. Stored strings are repaired when a pass reuses them.
- A paragraph that opens with a bold label ("**How to apply** Visit: …") is
  translated as the label and the sentence, joined with a colon. Whole, it
  came back as 如何申请访问 (how to apply to visit), or without the label.
- A reply that repeats the prompt's GLOSSARY or TEXT lines is rejected. The
  check was skipped whenever the prompt carried a glossary, and one stored
  string had another string's prompt appended to it.
- "course of action" is 行动方案, not 学位课程的行动; "semester break" and
  "mid-semester break" keep the break (学期假期, 学期中假期).
- On-campus and Off-campus are pinned only on Handbook pages, where they are
  attendance modes. On a guide "off-campus accommodation" came back as
  校外授课住宿.
- The prompt no longer says an award is always a degree, so a scholarship
  award is a scholarship.
- A reply carrying an abbreviation the English did not have is rejected:
  LKM, the Malaysian qualifications agency's form, came back once as LLM.
- `python -m crawler.translate.compare` puts several models side by side on
  stored paragraphs, without writing anything, for the next time.

### Fixed (a crawl that goes wrong costs less)

- One failed fetch of an official page no longer takes it off the site. It
  used to be marked as an error, which hid it from the guides, search, key
  dates and the assistant until a later fetch worked, so a single timeout or
  bot challenge hid text that was still right. The last good copy now stays
  up with the date it was last read, and only a 404 or 410 takes a page down.
  Pages already hidden this way come back on their next attempt.
- An official page that now redirects to the section above it, or to the
  home page, is not stored. That is what a removed page usually does, and the
  landing page reads fine, so it would replace the seed's text without anyone
  noticing. It is recorded as failed with the new address.
- A `robots.txt` that the WAF refuses over `httpx` is read again with the
  browser in `auto` mode. Since unreadable robots files close the host, a
  monash.edu.my that refuses `httpx` everything would otherwise never be
  crawled again.
- A Handbook index page that fails is retried like a unit page. One timeout
  in the roughly 180 index requests of a weekly refresh used to end the run,
  and the degree crawl, search reindex and translation after it.
- One run marks at most 25 units, degrees or areas of study inactive (or 2%
  of its targets if that is more). A Handbook answering 404 for everything
  would otherwise have taken every unit off the site for a week.
  `--max-withdrawals` raises the cap after a person has checked.
- `scheduled-refresh.sh` runs every step even when one fails, and still exits
  non-zero so systemd shows the run as failed.

### Added (a crawl that goes wrong is reported)

- A Handbook run stops after 30 units, degrees or areas of study fail in a
  row and records why. A Handbook that was down used to cost three attempts
  for each of 5,000 units, far past the 10 hours systemd allows. The official
  run has no such stop, since one site refusing says nothing about the next.
- A run stopped by systemd is recorded as failed, and a job left "running"
  by an older run is closed when the next one of its kind starts.
- `scheduled-refresh.sh` mails `ALERT_EMAIL` when the last run of that kind
  failed, is still marked running, or more than 5% of its targets (and at
  least five) failed. At most one email a day for each kind.
- `/api/health` shows the last run of each kind under `crawls` and says
  whether the weekly Handbook refresh is more than eight days old
  (`handbook_overdue`). `last_crawl` is still there.
- The browser transport opens a new page when Chromium's page crashes, up
  to twice a run. It used to keep the dead page, so every page after it
  failed.

### Fixed (course transfer for Malaysia students)

- 转专业 from a Monash Malaysia student was answered with the Australian
  admissions page. `POST /v1/ask` now takes an optional `campus`
  (`malaysia` or `australia`); that campus's own official pages come before
  the ones listed for every campus, and a campus named in the question still
  wins. The Malaysia group chat bot can pass `campus: "malaysia"`.
- Malaysia's Internal Course Transfer page and the university's Course or
  campus transfer page have reviewed Chinese titles with 转专业 in them; the
  machine title 转学位课程 never matched what students type.
- A long Chinese question ranks the page whose Chinese title names its topic
  first, so 转专业是符合要求就可以还是择优录取 behaves like 转专业.
- ICP, what Malaysia students call an internal course transfer, finds those
  pages. Monash's own pages do not use the abbreviation.

### Changed (AskMira is gone)

- Monash Malaysia replaced AskMira with MoVA, the Monash Connect virtual
  assistant, and the Student Hub counter with Monash Connect. The footer's
  Malaysia links and the assistant's "ask Monash" link now go to
  monash.edu.my/student-services/connect with the chat open, and the link
  text says you can also visit Monash Connect on campus.

### Added (add to home screen)

- The site can be added to a phone's home screen and opens full screen like an
  app, with its own icon. The manifest's description and shortcuts (units,
  degrees, guides, course map) follow the interface language.
- Unit, degree and guide pages, the home page and the course map, tree and
  marks pages open with no network once they have been read. Pages and the API
  still come from the network first; a saved copy is used only when there is
  no connection, and the page then says it may be out of date. Only successful
  answers are saved, and ratings, community, accounts, notifications, search
  and the assistant are never saved.
- A page that was never saved shows an offline page in the reader's language,
  listing the pages that are.
- An app left open picks up a new deploy: it checks when it comes back to the
  front and reloads on the next link.
- On phones, after a few pages, a one-line hint explains how to add the site
  for iPhone Safari, Android browsers (including Huawei, Xiaomi, OPPO and vivo)
  and WeChat. "Don't show again" hides it for good; the same steps are in the
  footer.
- The unit, degree and guide lists answer 503 when the API is down, like the
  detail pages, so an error is never saved over a good copy.

### Fixed (special consideration answers)

- The special consideration answer gave a deadline of two university working
  days after the assessment and said short extensions go through the teaching
  team. Monash's page says to apply by 11.55pm on the day the assessment is due
  or scheduled, that one form covers a short extension and an extension through
  special consideration, and that you can't ask your chief examiner for one.
- The supporting documents answer named a Monash Health Professional Report,
  which the official page no longer mentions, and said screenshots are not
  accepted (they are, with timestamps, for technical problems). It now says
  what the page says: a medical certificate for a medical condition, what is
  not accepted, the NAATI translation rule, the impact statement and the rule
  for campuses outside Australia.
- The deferred final assessment answer said there is no separate form. Deferral
  has its own form (deferred and rescheduled assessments), due by 11.55pm on
  the day the assessment is set.
- The supplementary assessment answer said special arrangements can move it.
  It cannot be rescheduled; special arrangements only cover a time-zone clash.

### Added (browser tests)

- Playwright tests for the unit page, the course map and unit ratings, run in
  CI against PostgreSQL, the API and the production build of the web app, at a
  desktop and a phone size. See `e2e/README.md`.

### Fixed (course map)

- A unit placed in a semester or campus it is not taught in named the other
  semesters and campuses in English ("Second semester", "Clayton") inside an
  otherwise Chinese, Japanese or Korean sentence. They now follow the
  interface language.

### Added (Monash Malaysia General Studies and transport)

- Monash Malaysia's General Studies page (the MPU units a Malaysia campus
  student must pass to graduate) and its maps and transport page are indexed.
- Search and the assistant understand 通识课, 通识, MPU and General Study, and
  交通, 校车, 公交, 轻轨, 停车场 and 校园地图.
- Three assistant answers: which MPU units to take, how to get to the campus
  and around Sunway, and where a classroom is (the Monash Study app).
- The hurdle answer follows the Assessment Regime Procedure for teaching periods
  from 27 July 2026 (additional assessment capped at 50% on a weighted hurdle,
  N below 45), and a new answer says what changed: threshold hurdles are gone
  from every unit by 31 December 2026. The hurdles page has a Chinese title.
- The assistant ignores greetings and words like 您好, 孩子, 家长 and 啥, so a
  parent's question finds the same answer as a student's.
- 怎么去机场 and other airport questions get the Malaysia transport answer
  (KL Sentral, then the express train to KLIA).
- The hurdles page headings have a checked Chinese translation. The first one
  had been machine translated into a sentence about course codes.

### Security

- Pillow 13.0.0, which fixes 24 advisories against 12.3.0 that pip-audit
  started reporting on 2026-10-22.

### Added (Malaysia teach-out notices)

- Monash Malaysia's School of IT list of closing and renamed units is indexed
  next to the Faculty of IT list on monash.edu. The two differ: FIT1043 is gone
  in Australia but runs once more in Malaysia, and FIT1055 is only on the
  Malaysian list.
- A unit page shows the notice for the reader's campus (Malaysia unless their
  plan says otherwise), with the campus next to the title and a button to see
  the other campus's list. A degree page tags units from the list for the campus
  it is showing.

### Changed (crawler image)

- The crawler image is built from `python:3.14-slim`, the same Python as the
  API image, and installs its own Chromium with `playwright install`. The
  playwright pin no longer waits for a matching prebuilt image, so it is on
  1.64. A new workflow builds the image and launches the browser whenever the
  crawler or its requirements change.

### Changed (frontend dependencies)

- `vue-router` 5.4 and `@types/node` 26, the versions Nuxt 4.6 already ships
  with, so the tree has one copy of each.
- TypeScript 6.0, the last release of the JavaScript compiler. 7 is the Go
  compiler and has no programmatic API until 7.1, so `vue-tsc` cannot run on
  it yet; Dependabot skips 7 until it can.

### Added (issue templates, Dependabot and decision records)

- Three issue forms: a bug, wrong information on a page (which asks for the
  Monash page that has it right), and a feature request. Security problems
  are pointed at SECURITY.md instead of a public issue.
- Dependabot opens one grouped PR a month per ecosystem (backend and crawler
  pip, frontend npm, GitHub Actions, the three Dockerfiles). CI audits and
  tests each one like any other change.
- `docs/adr/` records five decisions and why: the monolith, search in
  PostgreSQL, answers without a language model, the glossary in front of
  machine translation, and accounts without real names.

### Added (a release workflow)

- Pushing a tag `v<version>` publishes a GitHub Release. The workflow checks
  that the tag matches `backend/app/version.py` and that the CHANGELOG has a
  `## <version>` section, runs CI on the tagged commit, and uses that
  section as the release notes. Steps are in `docs/RELEASING.md`. Nothing
  about deployment changes: `main` still deploys on merge.
- The API version now lives in one place, `backend/app/version.py`, and
  `/api` reports it. It is set to 1.0.0 to match the tag that already
  exists; the API used to call itself 0.1.0.

### Added (a deploy now proves the right commit is live)

- `/api/health` and `/api` report the git commit the API was built from.
  `deploy.sh` passes the SHA it checked out as the `APP_COMMIT` build
  argument.
- `deployment/smoke.sh` asks a running site what a visitor would: the home
  page in English and Chinese, a unit page, a unit search, a search for WAM,
  robots.txt and the sitemap, and 404s for a missing unit and a missing path.
  With `--commit` it also checks the commit the API reports.
- `deploy.sh` runs it against the new containers after the health check and
  rolls back on failure. The Deploy workflow runs it again through the public
  hostname, so "deployed" now means the public site answers from the commit
  CI tested, not just that something answered `/api/health`.

### Security (dependency upgrades, and an audit on every build)

- The API moves to Pillow 12.3.0, python-multipart 0.0.31 and PyJWT 2.15.0.
  Each of the old versions had published advisories (Pillow three,
  python-multipart six, PyJWT fourteen); pip-audit now reports none.
- The web app moves to Nuxt 4.6.2, Vue 3.5.44 and Vitest 5. The old lockfile
  carried 26 advisories, among them an XSS in Vue's server renderer, which
  is what renders every page here, and others in devalue, undici, svgo and
  the dev tooling. Two remain, braces and node-forge, which have no fixed
  release yet; neither is in the server bundle that runs in production, and
  `frontend/scripts/audit.mjs` lists both with the reason.
- CI runs pip-audit over the API pins and npm audit over the web lockfile on
  every push and pull request, so a new advisory fails the build instead of
  waiting to be noticed.

### Changed (scroll hint on degree panels)

- A degree panel whose list is taller than its box now shows a small bar at
  the bottom, "还有 N 个，下滑查看" (in all four languages). The count drops
  as you scroll, the bar goes away at the end of the list, and clicking it
  scrolls the list down. The bottom fade stays.

### Removed (dead Monash Malaysia career pages)

- 19 Monash Malaysia Career Services pages are gone from the seed list.
  Monash took them down (17 return 404) or moved them behind staff sign-in
  (2 now redirect to Okta), so every refresh logged them as failures. The
  next official refresh retires them; the Career Services overview and the
  jobs board stay.

### Fixed (Korean particles and a few mistranslated terms)

- Korean particles now match the glossary term in front of them (과목을,
  not 과목를). The model chose the particle for its own word, and the term
  put back afterwards often ends differently.
- *testamur*, *Department of Home Affairs* and *full-time load* have agreed
  wording. Korean had transliterated testamur, and both languages read the
  department as an academic one.
- The prompts say an award is a degree, not a prize.

### Fixed (Japanese and Korean translation quality)

- Korean kept none of its spaces. A rule that joins Chinese and Japanese
  words after a glossary term was also running over Korean.
- Japanese no longer doubles words around a glossary term
  (マレーシアキャンパスキャンパス, 履修取消するする). Verb terms such as
  *withdraw* and *enrol* are now nouns in Japanese and Korean, so the model
  adds the verb ending itself.
- Dates are written year first (2026年12月, not 12月2026年).
- A Japanese answer with Simplified Chinese characters in it is dropped and
  the English stays.
- "apply to graduate" has agreed wording, so Japanese no longer says
  graduate school. The prompts also tell the model not to leave clauses out.

### Fixed (machine translation into Japanese and Korean)

- The chat-model engine refused every language but Chinese, so the
  Japanese and Korean passes stopped as soon as they started. It now has a
  Japanese and a Korean prompt.
- Table cells with no words in them ("E116 - E140") are no longer sent to
  the model. It explained them instead of copying them, and enough of
  those in a row stopped the Chinese guide pass half way.
- Every string is sent marked as text to translate, so a FAQ question is
  translated rather than answered. A run of rejected replies now has to be
  three times longer before it stops a pass.
- In the scheduled refreshes, one failed translation pass no longer stops
  the passes after it or the search reindex.

### Fixed (a degree page nobody could link to)

- M6011 is published as "M6011 M6019". The pair was stored as the course
  code, so its page sat at /courses/M6011 M6019. The crawl now keeps the
  first code, and a migration renames the stored row (or drops it where
  the year already has M6011) along with its translations.

### Fixed (translation no longer blocks the weekly crawl)

- Scheduled translation now runs after the crawl lock is released, under
  its own lock that `translate.sh` shares. The first Japanese and Korean
  fill takes hours, and while it held the crawl lock the weekly Handbook
  refresh would have skipped itself. The weekly run waits for a running
  pass; the six-hourly official run leaves its pages for the next one.

### Fixed (Handbook names left in English)

- Every faculty, school and department the Handbook names (120 of them)
  now has a checked name in Chinese, Japanese and Korean. The faculty and
  school filters on the unit search page showed about 45 of them in
  English, such as School of Mathematics and Psychology.
- The filters now take their labels from the API, so Japanese and Korean
  get them too, and a name reads the same in the filter and on the unit
  page.
- Unit, degree and area of study pages use the glossary's wording for
  closed-list values (campus, teaching period, level, faculty, AQF level,
  type of area of study) even where an older machine translation said
  something else. In Japanese and Korean these values were all English.
- Added the campuses, teaching periods, assessment types and AQF levels
  that were missing, and the attendance modes, assessment types and
  activity types in Japanese and Korean.
- In Korean, Term 1 and Teaching period 1 no longer read the same as
  First semester (all three were 1학기).
- The marks calculator's level heading was still "Level 2" in Chinese,
  Japanese and Korean.
- The weekly Handbook refresh now translates the units and degrees it
  changed, and both scheduled refreshes cover Japanese and Korean as well
  as Chinese (`TRANSLATE_LOCALES` in `.env`).
- On a unit page, the part of each major that lists the unit ("Level 2 and
  3 elective units") now uses the major's own translation. It was English
  on about a third of Chinese unit pages.
- The faculty's advice in a unit's learning resources ("There are required
  texts for this unit...") is translated. Book citations stay English, and
  a line whose translation lost a link is shown in English.
- A guide names its publisher in the reader's language (Monash University
  Malaysia was English on 355 Chinese guides).
- The home page key dates card works in Japanese and Korean, and links its
  sources by their translated titles. The example faculties, search
  suggestions and dates on the home page are translated too.
- The exchange page text and the footer copyright line were English in
  every language. The teach-out tags on degree pages are now translated in
  Japanese and Korean as well as Chinese.

### Changed (footer points to 马莫百科)

- In the footer line about the 马莫百科 WeChat account, the account name
  now opens the 马莫百科 page, and a new blue "扫码关注、加好友" button opens it at
  the QR codes for following the account and adding the WeChat. All four
  languages.

### Changed (unit search filters fold away)

- The filters on the unit search page are now headings that open and
  close, with + and − on the right. Year and campus start open, the rest
  start closed unless a filter in them is set, so every heading fits on one
  screen. The panel scrolls on its own beside the results.
- Options are checkboxes with the number of units each one leaves, worked
  out with the other filters applied. Long lists show the six biggest
  values first and hide the rest behind "Show more". School and subject
  lists have a box to type into.
- New Faculty and School or department filters, from the Faculty and
  Organisational unit fields the Handbook already gives every unit.
- Several values can be ticked in one filter, such as Malaysia and
  Clayton, and mean any of them. Links with a single value still work.
- On a phone the filters open in a drawer from the side, with a button at
  the bottom to see the results.
- New `/api/v1/units/facets` endpoint for the counts. `/units/filters`
  now also lists faculties and schools, biggest first.

### Changed (degree type links in two rows)

- The type links above the degree panels are a grid of five equal columns.
  The first row holds the undergraduate types (specialist, comprehensive,
  double, Honours, diploma) and the second the vertical double degrees and
  postgraduate types, so ten types make two even rows. Each count sits in a
  pill on the right. Phones keep the single sideways-scrolling row.

### Changed (tools on the first screen of the home page)

- The eight tools (units, guides, unit tree, course map, degrees, WAM/GPA,
  community, 马莫百科) move from further down the page to under the search
  box, as two columns of tiles with an icon and one line each. A first
  visit sees what the site does without scrolling past the key dates.
- On a phone they are a four-across grid of icons under the search box.
- The old "Start here" section further down is removed, so they are not
  listed twice. The one-line descriptions now exist in all four languages.

### Added (Ask button on every page)

- An Ask button in the bottom right corner opens a chat panel. Questions
  go to the same zero-AI router as the search page, so answers still come
  from the Handbook, the FAQ, official pages and student posts, each with
  its source. No model and no API key.
- On a unit page the unit is filled in, so "有期末考试吗" is about that unit.
- Answers also point at the site's own tools when a question names one
  (WAM 怎么算 shows the calculator, "plan my units" shows the course map)
  and at matching 马莫百科 posts. When nothing matches, the panel says so
  and links to the community and AskMira.
- Full screen on phones, above the tab bar and the calculator's summary
  bar otherwise. Hidden on /search, which already does the same thing.
  All four languages.

### Changed (Honours degrees on the left)

- On the degree page the one-year Honours panel moves to the left column,
  under the undergraduate double degrees, with the vertical double degrees
  and diplomas after it. The right column was much longer than the left.

### Changed (search understands more of what students type)

- Traditional Chinese and full-width input are folded to Simplified and
  ASCII before anything else, so 簽證, 學費 and ＦＩＴ２００４ find what
  签证, 学费 and FIT2004 find. 12 of 180 test queries found nothing at all
  before; one does now (雅思, which no stored page mentions).
- English slang and abbreviations are searched in Monash's words as well:
  supp exam and resit reach Supplementary assessments, drop reaches
  withdraw, RPL reaches credit, comp sci and CS reach Computer Science,
  master of IT reaches Master of Information Technology, honors and MBA
  work. The query as typed is always searched too.
- Admin questions (学费, 毕业, how to enroll, census date) no longer list
  units and degrees. 毕业 listed 258 units and 83 Graduate Certificates.
- 毕业 means graduation, not "graduate": it leads with Graduations. The
  Chinese table has more campus words (毕业证, 在读证明, 续签, 缓考, 成绩复查,
  开学, 退费) and common unit topics (数据结构, 操作系统, 机器学习 and others).
- Degrees: a single bachelor comes before double degrees and graduate
  certificates unless a level is asked for. "computer science" listed two
  double degrees first. "double degree" and "honors" found nothing.
- Units: a title that says the query comes first, first year before
  honours and research units. "psychology" led with three PSY4xxx units.
  "accounting" no longer counts "IT account" as a match.
- Official pages: a page called what was asked comes first, then pages
  with the typed words as whole words. "supp exam" led with the eExam pages.
- 在读证明 no longer answers with the special consideration documents FAQ.
- Two-letter Chinese unit searches skip a trigram scan that never matched
  and took about a second.

### Changed (WAM/GPA calculator layout)

- The calculator now looks like the course map: units on the left, grouped
  by level with each level's weight and average, and a summary panel on the
  right with the WAM in a ring, the GPA or CGPA, a grade mix bar and the
  "what do I need" box. Each grade shows as a coloured tag, and clicking it
  sets a grade by hand (WN, SFR and so on).
- One add line at the bottom replaces the four empty rows. It looks the unit
  up in the Handbook first, so the row lands in the right level straight away.
- "Paste from WES" and "Read a screenshot" are under one Import button. The
  campus scale is a two-button switch. Removing a unit or clearing the list can
  be undone.
- On a phone each unit is a small card, and a bar above the tab bar shows the
  WAM, GPA and credit points while the summary is off screen.
- The calculation and the saved data are unchanged. Empty rows saved by the
  old page are dropped when it loads.
### Changed (degree list layout)

- The degree page groups degrees into panels by type, two columns on a wide
  screen: undergraduate types on the left, postgraduate and Honours on the
  right. Each panel shows six degrees and scrolls inside itself, so the whole
  list fits on about one screen instead of one long column.
- A row of type links with counts sits above the panels and jumps to a type,
  reopening the panel if it was folded. Panels fold from their header.
- On a phone the panels stack in one column, the type links scroll sideways,
  and each panel is shorter.
- The search box, campus and Handbook year controls are all 44px high. On a
  phone the campus and year selects split one row evenly.

### Changed (header controls)

- The search box in the header is one soft pill with the search button
  inside it, and the whole pill gets the focus ring.
- Language and account share one tray on the right. The language picker has
  a globe and a caret instead of a bordered box, sign in is a raised chip,
  and once signed in the tray holds the bell, your avatar and name, and an
  icon to sign out. Phones hide the sign out icon, which is also on the
  profile page.

### Changed (tab titles)

- Every browser tab reads "Page | Monash Hub", for example "选课规划 | Monash
  Hub", so a row of open tabs still shows which site each one is. The suffix
  comes from one title template in `app.vue`; pages set only their own name.
  The old " — Monash Hub" endings on some pages are gone, the unit tree page
  and the error page now have a title, and the home page reads
  "Monash Hub | Handbook, official guides and student community".

### Fixed (some part headings still had a full stop)

- Course translations the crawler stored before the change still read
  "B 部分。核心课程", so some degrees showed both separators. Stored strings
  that start with a part heading are now read with the colon.

### Fixed (course map Handbook year)

- The add-a-unit dialog on the course map searches the Handbook of the year
  the slot is in. It used to search the site's current Handbook, 2027 since
  October 2026, so a 2026 slot could not find FIT1058, which is taught in 2026
  but not listed in 2027. A year with no Handbook loaded uses the latest one
  before it, the same rule the plan check uses, and the hint names the year.
- The degree picker and the "against your degree" bars read the Handbook of
  the plan's start year, the course version the student enrolled in.

### Changed (plainer interface copy)

- Page intros, empty states, notices and error text in all four locales are
  shorter and plainer. Nothing uses a dash as punctuation any more, and the
  wording no longer leans on slogans. Meaning and behaviour are unchanged.
- Chinese degree part titles read "A 部分：基础课程" instead of
  "A 部分。基础课程", in `structure_zh.py` and in the composed labels. The
  seed on deploy writes the new wording.
- The course map status pill says "还没有课程" / "No units yet" without a full
  stop, and the notification panel no longer joins its two lines with a dash.

### Added (student ratings of units)

- Each unit page has a Student ratings section, labelled as community content:
  the average out of 5, how many students gave each score, and averages for
  teaching, content and assessment, plus difficulty and workload on their own
  scale. Below it are the reviews, sortable by newest, highest or lowest.
- Anyone can rate, signed in or not. One rating per account or per browser
  for each unit, and rating again edits it. A signed-out rating belongs to a
  random key the browser keeps, stored only as a keyed hash, and signed-out
  saves are limited per network address.
- Ratings can be reported and hidden like posts, and the moderation queue
  labels them. A hidden rating leaves the average but its author still sees it.
- The unit header shows the average next to the Handbook chips, unit cards in
  search show it too, and "Is it hard?" quotes the students' difficulty score.
- New table `unit_reviews` (migration `e7b3c5a19f42`). `GET /v1/units` results
  carry `rating`, and the sign-in page returns to the page in `?next=`.

### Changed (unit search)

- Results come in pages of 24 with numbered pages, and the page number is in
  the URL, so a filtered search can be shared and Back returns to the same
  page. A new search or filter starts again from page 1.
- Active filters show as chips above the results, each removable on its own.
- Campus, level and exam are one-tap pills instead of dropdowns, and there is
  a new subject filter (FIT, MAT and so on) from the existing `prefix` option.
- Sort sits next to the result count, and a list view shows one unit per row
  for scanning codes, with the student rating when a unit has one. The
  choice of view is remembered in the browser.

### Added (graduation)

- A curated answer to "Do I still need to apply to graduate?" in English and
  Chinese. It covers Monash's notice that from December 2026 awards are
  conferred automatically each month, testamurs follow shortly after and
  graduating in absentia ends, and points Malaysia campus students to their own
  pages, which still describe applying. Questions such as 还需要申请毕业吗,
  怎么申请毕业, 自动授予学位, "apply to graduate" and "testamur" now get it.
- A reviewed Chinese translation of the notice on the Graduations guide, which
  was shown in machine translation. The notice uses curly apostrophes, so the
  keys do too.

### Added (more than one course plan)

- A browser can keep up to 20 plans. `/plans` lists them as cards: the
  plan's name (editable in place), degree, credit points against the degree,
  problems, last updated, and a small grid of its semesters and unit codes.
  Each card can be opened on the map, duplicated, deleted (after a prompt) or
  exported to CSV.
- The course map shows the plan's name at the top, editable, with a link to
  all plans. Importing a JSON plan adds it as a new plan instead of replacing
  the one on screen.
- "Plan this degree" starts a new plan when the open one already has units
  for a different degree.
- Plans are stored under `mh_plans_v1`. A plan saved under the old
  `mh_plan_v1` key becomes the first plan; the old key is left in place.

### Fixed (the fee band said "Band SCA Band 2")

- The live Handbook labels the band "SCA Band 2", not "Band 2" as the fixture
  had it, so the parser kept the whole label and the unit page put its own
  "Band" in front. The parser now strips "SCA" as well, and migration
  `a3d7e2b95c41` cleans the rows the first crawl already wrote.

### Changed (马莫百科 page)

- Added the 2026-10-17 post on automatic monthly conferral, so all seven posts
  on the account are listed.
- The page opens with the account, its stats and a follow box with two QR
  codes: the 马莫百科 WeChat (MonashGuide) for the group chat, and the official
  account. Each has a copy button for readers already on their phone.
- The newest post is shown large with its cover, and the rest sit in a grid of
  cover cards that can be filtered by topic. Covers are the account's own,
  resized into `frontend/public/img/mamo/`.

### Changed (the course map is laid out like a map)

- Each year is a dark bar and each teaching period a row: the period's name,
  unit count and credit points on the left, the units across as cards. Empty
  slots up to a four-unit load are drawn so a row reads as a semester.
- A card shows the code, the Handbook title, credit points and which part of
  the degree it counts towards, as a coloured stripe and a letter that match
  the bars in the side panel. Problems are written inside the card.
- The side panel opens with a ring of credit points against the degree, with
  counts of units, problems and things worth a look.
- Campus, degree and start year sit at the top of the map with a pill that
  says whether the plan has problems. The toolbar is icons with labels.

### Added (moving units, undo, CSV, print)

- Drag a card to another teaching period, or use its move menu, a native
  select that works with a keyboard and on a phone.
- Undo and redo, from the toolbar or Ctrl/Cmd+Z and Shift+Ctrl/Cmd+Z, for the
  last 50 changes in this visit. Clear asks first.
- CSV export (year, period, code, title, credit points, part, issues) and a
  print layout that keeps each year on one page and drops the site chrome.
- "Saved on this device" under the map, and a "Plan this degree" button on
  degree pages that opens the map with that degree and campus picked.
- `POST /v1/plan/check` returns `unit_titles`, the Handbook title of every
  unit it found.

### Changed (the unit page reads faster)

- The header opens with four facts: credit points, when the unit is taught at
  the reader's campus, whether the Handbook lists an exam and how many items,
  and level.
- Every section has an icon, and the contents on the right follow the scroll.
- Assessment is a bar of how the marks are split, with each item, its type
  and any hurdle underneath, instead of a five-column table.
- Offerings are grouped by teaching period, with the reader's campus first and
  shaded. Workload shows the expected study time and each activity as tiles.

### Added (reading lists, where a unit fits, common questions)

- The parser keeps `learning_resources_grouped`, `highest_sca_band` and
  `study_abroad_unit`. A reading list keeps its links; a yes/no field the
  Handbook leaves out stays unknown. The new columns change every unit's
  content hash, so the next crawl rewrites each unit once.
- `GET /v1/units/{code}` returns `areas`: the majors, minors and
  specialisations whose curriculum lists the unit, and which part of it.
- New unit page sections: Learning resources, Where it fits (cards linking to
  each area of study), Common questions and More details (SCA band, study
  abroad, Handbook years). Common questions are written from the fields on the
  page, "is it hard" included: Monash Hub says it does not rate units and
  points to the workload and to Community. The same answers go out as
  FAQPage structured data.

### Changed (see a unit before adding it to the course map)

- "Add unit" on `/plan` opens a dialog instead of an inline list. Results are
  tagged S1, S2 and so on at the plan's campus, and picking one shows its
  overview, offerings by teaching period and requisites, with a line at the top
  saying whether it fits the semester you opened. That line comes from the
  same `/plan/check` the map runs, with the unit added, so the two always
  agree. Arrow keys move through the results, Enter adds, Esc closes, and the
  dialog stays open after adding so the next unit can be searched straight away.
- Unit search results carry each offering's untranslated campus and period and
  a short period label. "Semester 1" and "Semester 2" now shorten to S1 and S2
  the same way "First semester" and "Second semester" do.
### Added (what comes after a unit)

- `GET /v1/units/{code}/unlocks` lists the units that name a unit as a
  prerequisite or corequisite, each with the campus mark the tree uses, and
  how many units the whole downstream walk reaches. Withdrawn units and
  prohibitions are not counted.
- The requisites section on a unit page is split into Before and After. After
  shows the first eight units, the rest behind Show more, and links to the
  graph. The same list sits under the graph on `/tree`, whose zoom buttons now
  sit on the canvas instead of the section so the list does not move them.

### Fixed (asking about "this unit" on a unit page)

- The ask box on a unit page sent only the text, so "How good is this unit?"
  reached the router with no code and fell through to the official pages
  search. The page now sends its unit code and Handbook year; the router uses
  them only when the question names no unit, and a policy question asked on a
  unit page still gets the policy answer.

### Docs (crawling policy matches the fetcher)

- `docs/CRAWLING.md` now says who the crawler is (`MonashHubBot`), how
  `robots.txt` is read, and that a 429 waits for `Retry-After` on the same
  transport instead of switching to the browser. The four READMEs say the same
  in one line under the privacy boundary.

### Changed (what gets deployed is what CI tested)

- The deploy workflow passed nothing to the VPS, and the script reset the
  checkout to `origin/main`, so a push that landed between CI finishing and
  the SSH session opening went live untested. The workflow now passes the CI
  run's `head_sha`; `deploy.sh` checks that commit out (it also reads it from
  `SSH_ORIGINAL_COMMAND`, for the forced-command setup), refuses a commit
  that is not on `origin/main`, and re-executes the copy of itself that came
  with the commit rather than reading the rest of a file it just replaced.
- The images that were running are tagged `:previous` before the build, and
  if the new API never reports healthy they are put back before the script
  fails. The database keeps the release's migrations; the backup taken at the
  start is for the rest.
- The MTH2051 and FIT1055 refresh-and-assert steps, and the launch of the
  2026 requisite audit, are out of `deploy.sh` and `deploy.yml` and into
  `deployment/verify-handbook-parser.sh`. They were one-off repairs that made
  every deploy depend on the Handbook answering and on two units looking a
  particular way; the parser's unit tests cover both bugs.

### Changed (the crawler says who it is, and the unofficial engine is gone)

- The official-page fetcher sent a Chrome User-Agent and never read
  `robots.txt`. It now sends the same `MonashHubBot` name the Handbook fetcher
  always did, on the HTTP client and in the browser engine alike, reads each
  host's `robots.txt` once and does not fetch what it disallows (recorded in
  `crawl_history` as such). A 429 no longer flips the transport: it means
  slower, so the fetcher waits for `Retry-After` and tries the same way. An
  explicit `--transport httpx` is kept whatever the server says; only `auto`
  moves to the browser, and only on a 403.
- `--engine google`, the unofficial `translate_a/single` web endpoint with no
  key and no terms, is removed. `google-cloud` (keyed, billed) and `llm`
  remain. `Blocked` and the failure cap live in `crawler/translate/errors.py`
  rather than being imported from the Google module by the LLM one.
- A crawl whose failure was the database's own (a refused flush) could not
  mark its job failed: the handler committed without rolling back and raised
  `PendingRollbackError` over the real error. The job wrapper rolls back
  first, and the unit crawl skips a unit the schema refuses the way the
  course crawl already did, instead of ending the run.
- `.dockerignore` excludes `.env` files, so a local one cannot be copied into
  an image. A duplicate `_stored_strings` in the translation runner is gone.

### Changed (the frontend checks itself)

- `npm run typecheck` exists and runs in CI, with `vue-tsc`, `typescript` and
  `@types/node` as dev dependencies. It found fifteen errors: `error.generic`
  defined twice in every locale (the second definition won, so the error page
  and the action failures shared one sentence; the page's is `error.pageBroken`
  now), `avatar_url` missing from `SessionUser`, a return type in `apiFetch`,
  an index that could be undefined in the tree layout, and `process` without
  Node types. `npm test` runs Vitest over the pure utilities, starting with
  the password policy and the API error mapping.
- Three async handlers had `try/finally` and no `catch`, so a failed unit
  search, plan check or question left the reader with nothing and the console
  with an unhandled rejection. They say what went wrong now, as the profile
  page already did, and the notification panel does too.
- Storage is read through one `readToken()` that survives a browser with site
  data blocked, where every page that fetched used to throw. The token key is
  defined once.
- A unit, guide, degree, area of study or post the API does not have renders
  the same error card, but the response is now a 404 (and a 503 when the API
  is down) instead of a 200 with a canonical link, so search engines stop
  indexing pages for things that do not exist.
- An imported or stored plan is taken field by field: years are clamped to
  ten, periods must be a list of strings, entries must have a code, a year and
  a period. `years: 1e9` in a hand-edited export used to freeze the tab.
- The sitemap escapes what it puts in XML, and answers 503 rather than caching
  a half-walked list for an hour when the API fails part way.
- Smaller: unit codes typed on the marks page are URL-encoded; the plan and
  degrees page titles follow the language switch; the error page sits inside
  the layout; the home page's three fetches run together; ten translation
  keys nothing read are gone; a no-op `definePageMeta` is gone.

### Fixed (the forum's state machine at its edges, and what a guess costs)

- A hidden post's replies were still readable through the answers endpoint,
  which only checked the replies' own visibility. Accepting a nested reply
  marked the post solved without marking anything accepted, and is now
  refused; accepting a second answer clears the first wherever it sits. A
  reply its author deleted left the answer count once, and left it again when
  a moderator hid it. A moderator deleting someone else's post stamped it as
  author-deleted, so it could never be unhidden; a moderator's takedown is now
  a hide. Replies had no depth limit, and the thread loader and serialiser
  recurse, so a long enough chain was a thread nobody could open: past five
  levels a reply goes under the deepest ancestor with room. Marking an empty
  list of notifications read marked all of them.
- Password reset checks the code once before the nickname rule and once to
  spend it, and both counted as attempts, so the right code on the last
  allowed attempt passed the first check and was refused, uncaught, by the
  second. The attempt is now taken by one UPDATE that also enforces the cap,
  a check that only looks does not spend it, and the second call is caught.
  A verification email the provider failed to send no longer counts against
  the resend interval, so "try again shortly" is not answered with 429.
- Sign-in, code and report limits now take a transaction-level advisory lock
  on the key, so guesses arriving together queue instead of all passing the
  same count. `X-Real-IP` is believed only from `TRUSTED_PROXIES` when that
  is set.
- Avatars: a decompression bomb is refused as a bad image rather than a 503,
  the pixel cap is 16 million, phone photos follow their EXIF rotation, and
  transparency lands on white instead of black.
- Official-page links are resolved against the page they came from and kept
  only when they are web addresses, so a relative link no longer points at
  the Hub's own domain and `JavaScript:` in any spelling is dropped.

### Changed (docs say what the code does; reads are rate limited too)

- The README's privacy wording matched an earlier version of the code. A plan
  is still stored only in the browser, but each check sends it to the API to
  be compared with the Handbook; marks stay on the device, but the unit codes
  are looked up through the API. All four READMEs now say exactly that. The
  Chinese, Japanese and Korean READMEs carry the same badge strip as the
  English one, with a live CI badge, and the Japanese and Korean ones gained
  the technology stack, source boundary and licence sections the English one
  already had.
- `docs/ROADMAP-STATUS.md` said the course planner and anything involving a
  language model were explicitly not now, while both have shipped (the model
  only translates and never answers a reader). `docs/CRAWLING.md` still described the 20-unit,
  40-page seed. Both match the repository again.
- nginx: `/api/v1/community/posts`, `/api/v1/auth/` and the avatar upload are
  more specific than `/api/`, and the write zone does not count GET, so reads
  of those paths were not limited at all. They now carry the per-address API
  zone as well.

### Changed (light footer)

- The footer is a light grey surface with a rule above it instead of a deep
  navy block. It was the only dark surface on the site, and on a short page it
  was as tall as the content and outweighed it. Text, headings and links use
  the page's own ink and muted colours, links turn brand blue on hover, and the
  WeChat line keeps its accent bar in brand blue. The disclaimer is unchanged.
  The logo's `onDeep` tone, which only the dark footer used, is gone.

### Added (`/ask` names the guide page of an FAQ answer)

- An `official_faq` answer now carries `page_slug`, the official page the FAQ
  comes from. That page's guide (`/guides/{slug}`) shows the FAQ with the
  whole page, so a client outside the site, such as the WeChat bot, can send
  the reader there instead of only to the English original. `null` when the
  FAQ has no indexed page.

### Fixed (official-page search order: tags and past years)

- Among the pages a query is *about*, the order was decided by text rank, so a
  page that merely said the words in its summary could beat the page curated
  for them: 转专业 led with "Current Students - Pharmacy" instead of "Internal
  Course Transfer", 心理咨询 with one counsellor's profile instead of the
  counselling service. A page whose curated tag the query names now comes next
  after the title match. Pages whose title names a past year ("Principal dates
  (2022)") go after current ones, so 考试时间表 no longer opens on the 2022
  calendar. Checked read-only against the live index on 30 common queries:
  挂科, 抄袭, 学生准证, 医保, 退课 and 选课 also lead with the page for them now;
  none got worse.

### Added (faculty teach-out notices for closing units)

- The Faculty of IT's table of closing, renamed and changing units and the
  approved replacement for each (monash.edu/it ... /re-enrolment/undergraduate)
  is now an indexed official page, re-checked on the dynamic tier. A unit in it
  shows the faculty's notice at the top of its page, word for word with the
  page and when it was last checked, and a tag on its line in a degree ("Final
  offering S2 2027", "No longer offered", "Renamed"). Nothing is worked out by
  the site: no row, no notice, and the notice tells the reader to confirm with
  their faculty that it applies to their campus and intake year.
  `app/knowledge/teach_out.py` reads the tables from the stored page, so another
  faculty is one more page listed in `SOURCES` and in the seed list.

### Fixed (English left on degree pages; which Handbook to read)

- Degree and area-of-study pages listed double-degree parts ("Bachelor of
  Business"), majors, minors, specialisations and honours under the English the
  structure printed, although each has a page with a reviewed Chinese title
  (~245 distinct names in the live catalogue). A line now borrows the title of
  its own page; one whose page is not loaded stays in English rather than
  guessed. 13 area-of-study titles and 16 dropped units that no loaded year has
  (Artificial intelligence, Strategic marketing, Business environment, Arts study
  abroad and others) were added to the reviewed structure table.
- Degree pages, area-of-study pages and the unit tree carry a note: the {year}
  Handbook is for students starting in {year}; earlier intakes follow the
  Handbook of their own year (use the year picker). Where a unit is not listed it
  adds that replacements apply once a unit closes, that the faculty is expected to
  email which unit replaces which, and that faculty staff can be asked. The site
  names no replacement itself.

### Fixed (degree lines for units the year no longer lists keep their name)

- A degree that still names a unit the Handbook has dropped (or not yet added)
  showed that line in the English the degree page printed, e.g. ENG1005 and
  BEX3730 under a 2027 degree. The line stays tagged "not in this year", but its
  title now comes from the same code in the nearest other Handbook year (newer
  first on a tie), with that year's reviewed Chinese. Nothing else is borrowed:
  credit points, offerings and campus availability still say "not offered".
- "Not in this year" / 本年度未开设 named no year, and while 2026 is running a
  reader of the 2027 Handbook could take it to mean the unit is gone now. The tag
  on degree and area-of-study lines and the missing-unit wording in the unit tree
  now name the Handbook year ("Not in the 2027 Handbook" / 2027 Handbook 未列出),
  and say "not listed" rather than "not offered": the Handbook not listing a unit
  can also mean it was renumbered.
- A degree line for a unit the year does not list now offers the years that do:
  "Open in 2026 · 2025" beside it, each opening the unit in that Handbook. The
  line itself opens the latest year that has the unit (a year in the address is
  strict and would 404).

### Fixed (Chinese degree structure that was still English)

- Every degree and area of study in the 2026 and 2027 Handbooks was checked
  against the live Chinese pages. 174 rule paragraphs, notes and part titles
  (B2026 and its double degrees, Peninsula business degrees, accounting
  accreditation notes, computer science parts, nursing and health units,
  earth science options and the shared "Core units" / "Capstone units" style
  headings) had no wording and showed in English. They are now in the
  reviewed structure table.
- Guides: 56 sentences and 3 titles that were still English are translated
  (Malaysia re-enrolment, restricted transfer period, double degree pathway
  and others).
- A translation that is the model echoing its own prompt
  (`GLOSSARY: ... TEXT: Next`) is no longer shown: the translator rejects it,
  and the reader side ignores any already stored.
- Unit pages: activity durations read `24 小时` instead of `24 hours`; the
  assessment types Work integrated and Assignment have wording; assessment
  names and descriptions use the unit's translated strings where there are any.
- A unit listed in a degree or area of study whose item had no translation of
  its own now uses the translated title of the unit itself, so a new Handbook
  year no longer lists every unit in English beside a Chinese unit page.

### Changed (home page redesign: key dates, one voice, no template look)

- The home page leads with a **Key dates** card for the student's campus
  (Malaysia / Australia switch, remembered in a cookie): census and withdrawal
  deadlines, end of teaching, swot vac, exams, results and public holidays,
  soonest first, each with its source page and when it was last checked.
  `GET /v1/key-dates` reads the census, final-assessment and principal-dates
  tables already in the index; nothing new is crawled. A Sunday holiday and its
  Monday replacement are one item. Anything that does not parse is left out.
- "Units in the index" (which showed the first eight codes alphabetically, all
  ACB accounting) is now **Units across the faculties**: one example unit per
  faculty, a different list for Malaysia and Australia because Business is
  ACW/MKW at Malaysia and ACC/MKC at Clayton, each with every campus it runs
  at. `GET /v1/units?codes=` and `GET /v1/guides?slugs=` return hand-picked
  lists in the order given.
- The three entry cards and five tool tiles are one ruled **Start here**
  index of all eight tools, each with a line saying what it does. The footer
  (project, credits, disclaimer, official sources, Monash and Malaysia systems,
  WeChat note) is unchanged apart from colour.
- Palette: the Tailwind slate/blue defaults are gone. One blue (the Monash
  blue) for links and the mark, ink for primary buttons, greys leaning toward
  the brand. Header is white with a hairline instead of a solid blue bar.
- Type: Source Serif 4 / Noto Serif SC for page and section headings, IBM Plex
  Sans for text, IBM Plex Mono for unit codes and dates.

### Changed (Student Pass is 学生签证; pages keep the seed list's title)

- Monash Malaysia's Student Pass is now 学生签证（Student Pass） everywhere - the
  glossary, the hand-written guide and FAQ Chinese, the campus notice - and a
  polish rule rewrites 学生准证 in stored machine translations. That is what
  the students who hold one call it. 特别准证 (the Special Pass) is unchanged.
  学生签证 now also finds Malaysia's Student Pass pages; a campus in the
  question picks between the two countries' documents.
- A page is called what the seed list calls it, not what the fetched page
  calls itself: Monash Malaysia's student pass page titles itself "Before You
  Arrive", and "student pass" did not find it. The original title stays in the
  page's version history.
- A guide title's "(Monash Malaysia)" is put back as 「（马来西亚校区）」 after the
  rest is translated, never sent to the model: it returned 费用支付方式（Monash
  Malaysia（马来西亚校区）） and, once, 常见问题解答（新国际学生（Monash Malaysia
  （马来西亚校区））学生）. Stored titles translated that way are found and redone.
- A Chinese query ranks by the Chinese title: 学生签证 puts 学生签证（Student Pass）
  ahead of the PASS study-group page its English expansion also reaches.
- Among the pages a query is about, one whose title contains the whole query
  comes first: "student pass" now leads with Student Pass (Monash Malaysia), not
  "After Your Studies", which only mentions it.
- No two guides share a title any more. A heading that says nothing on its own
  ("Eligibility" x5, "WHAT YOU SHOULD KNOW" x4, "IMPORTANT", "FAQs") gets its
  section - "Eligibility - OS-HELP Loans", "What you should know - School of IT
  (International Exchange, undergraduate)" - and a title two pages share gets
  the same treatment (`coverage.disambiguate`). Research-supervisor profile
  pages and one-off career events are left out: people and dates, not guidance.
- The official translation pass translates only the strings a page has never
  had - a renamed title - when its English is otherwise unchanged, instead of
  skipping it or sending the whole page to the model again.
  中文：Student Pass 的中文统一为「学生签证」；页面标题以我们定的为准（马莫
  Student Pass 页不再叫 Before You Arrive），改名后只补译标题。

### Fixed (search: a campus in the question)

- Search now reads a campus in the question. 马莫, 大马, 马来西亚, 吉隆坡, Monash
  Malaysia (and 澳莫, 澳洲, Clayton, Melbourne) are taken out of the query and
  narrow it to that campus's pages and the all-campus ones, falling back to every
  page only when that finds nothing; both campuses named narrow nothing. Words
  only one campus has - 学生准证, Student Pass, EMGS, JomPAY / OSHC, HECS, CSP -
  point the search at it without being removed. Before: 马莫怎么交学费 listed
  Australian fee pages, 学生准证续签 led with the Australian visa page, and
  转校区 马来西亚 澳洲 found Malaysia's calendars. Synonyms for 转校区, 换校区,
  转校, 交费 and payment methods; 马莫 and 澳莫 alone search for the campus.
  中文：搜索能识别「马莫」「澳莫」等校区说法，优先显示对应校区和全校通用的页面。

### Fixed (translation: a content-filter refusal no longer stops the pass)

- Zhipu answers a sentence its content filter refuses with HTTP 400, code 1301.
  The LLM engine treated that like an outage - four retries, then a count
  toward "eight failures in a row, stop the run" - so a handful of sentences
  on one sexual-health page ended the official-pages pass twice and left the
  fifteen pages after it untranslated. A refusal now fails that sentence once
  (it stays in English) and the run goes on; other 400s are still retried.
  中文：智谱内容审核拒绝某句时，只让这一句保留英文，不再连带中止整轮翻译。

### Added (choose the Handbook year, like handbook.monash.edu)

- Students still studying commenced in 2025 or 2026, and a unit's rules,
  offerings and assessment are the ones of the year they took it. The unit
  and degree lists, unit, degree and area-of-study pages, and the prerequisite
  graph now have a year picker (2025, 2026 and 2027 once 2025 is loaded). The
  default stays the newest Handbook. A detail page only offers the years that
  list the code, so the picker never leads to "not found".
- The chosen year travels in `?year=` and every unit, degree and
  area-of-study link on the page keeps it, so following a 2025 unit's
  prerequisites stays in 2025. Changing campus no longer drops it.
- API: unit, degree, area-of-study and graph responses carry
  `available_years`; `/courses/filters` returns `years` and `academic_year`.
### Fixed (loading another Handbook year now gets its English translated)

- A unit's translation was stamped with its newest year's English only, so a
  unit already translated for 2026 and 2027 was skipped when the 2025 Handbook
  was loaded, and every sentence 2025 worded differently would have stayed
  English. A unit in several years is now stamped with a digest of all of
  them (`years_marker`), so adding a year makes it due once.
- Each pass first loads the translations already stored for a unit, degree or
  area of study into the translator (`Translator.prime`), so only sentences
  nobody has translated yet go to the model - re-visiting the 10,000 units
  already done costs no Zhipu calls. Reviewed labels in `structure_zh` still
  win over a stored machine string. This also ends the degrees' years taking
  turns at looking out of date and being re-sent every run.

### Fixed (the course planner checks each unit against the Handbook of the year it is placed in)

- The planner checked a whole plan against the current Handbook. Once the site
  moved to 2027, a plan with FIT1058 and FIT1043 in 2026 second semester -
  exactly what Monash taught in 2026 - reported FIT1058 as "not in this
  Handbook year" (it is gone from 2027) and FIT1043 as not taught that
  semester (2027 runs it in first semester only). Each unit is now read from
  the Handbook of its calendar year; a year with none loaded uses the latest
  one before it (2028 reads 2027) or the earliest loaded. The response lists
  which Handbook each year was checked against, and "not in the Handbook" now
  names the year.
- The prerequisite graph opens on FIT2086 (in both the 2026 and 2027
  Handbooks, taught at Malaysia, 10 units upstream and 57 downstream) instead
  of FIT2004, which the 2027 Handbook dropped. The unit-code examples in the
  placeholders and error messages follow.
### Fixed (deploys failed on a moved official page)

- Monash moved "Travel health, safety and security" from
  `study-abroad/overseas/...` to `study-abroad/outbound/...`, and the coverage
  rebuild (#127) kept its slug. Registering seeds matched pages by URL only, so
  it inserted a second row with the same slug and hit the unique constraint;
  every deploy since #128 stopped there, leaving production on an older build.
  A seed that matches no URL but an existing slug now moves that row to the new
  address (keeping its translations) and is fetched from there on the next
  refresh. Checked against production: it is the only seed whose address moved.

### Fixed (a unit dropped from next year's Handbook no longer reads "not found")

- With the site on the 2027 Handbook, every unit Monash renumbered or withdrew
  for 2027 - FIT2004 and FIT1008 among them, still in 2026 and still being
  taught - answered 404, and the prerequisite graph, which opens on FIT2004,
  showed "加载失败 / not found" by default. Without `?year=`, a unit, degree or
  area of study missing from the current Handbook is now read from the latest
  Handbook that lists it (`backend/app/handbook/years.py`), and the response
  carries `not_in_year`. The unit, degree, area-of-study and graph pages show
  a notice in all four languages naming both years, so nobody plans 2027
  around a 2026 page without knowing. An explicit `?year=` is still answered
  exactly, and a code in no Handbook is still a 404.

### Changed (official pages: campus from the page's own text; the tooling is in the repo)

- A monash.edu page is now labelled from what it says (`crawler/official/scope.py`):
  *All campuses* when it states it covers every campus, speaks to Malaysia
  alongside, or is a University-wide rule (assessment, academic integrity and
  misconduct, academic progress, complaints, the Handbook) with nothing
  Australian in it; *Australia* when it carries something only Australia has
  (HECS, CSP, OSHC, the subclass 500 visa, Home Affairs, Centrelink, TFN/USI) or
  sends Malaysia students elsewhere. Defaulting every monash.edu page to
  Australia told Malaysia students that rules binding them were not theirs.
  Graduation (one process for every campus - Malaysia students can also
  graduate at the Jakarta and Suzhou ceremonies) and results/WAM count as
  University-wide; New Colombo Plan pages are Australian whatever host country
  they list. Where the text misleads - Malaysia named only as a destination -
  `coverage.SCOPE_OVERRIDES` records the decision and why. Result: 391 Malaysia,
  52 all campuses, 258 Australia among the generated pages; in `seeds.py` the
  Engineering, Business and Arts course maps (they include Malaysia's) become
  all campuses, and Fees and Fee payment dates become Australia.
- The discovery walk and the filters that built `seeds_coverage.py` are now
  `crawler/official/discover.py` and `crawler/official/coverage.py` (rebuild:
  see the module docstrings), with tests. A rebuild keeps every registered
  page's slug. It adds Monash Malaysia's library, IT services and accommodation
  pages and the schools' remaining current-student pages, and leaves out
  staff-only pages and the Monash Online support page (it redirects to
  online.monash.edu, behind a Cloudflare bot challenge that refuses every fetch).
- Pages Monash keeps behind its Okta sign-in are now *listed, not copied*: a
  seed with `sign_in=` is never fetched; it is stored with its title, a
  description written here and its link, flagged `requires_sign_in`, and shown
  with a "sign-in required" notice instead of page text. The first two: the
  Faculty of Arts' course transfer page and Monash Malaysia's "Apply to
  graduate" (both looked blocked by the WAF; both redirect to Okta).
  中文：官方页面的校区改为按正文判定——写明适用所有校区、同时讲到马来西亚、或属于
  全校统一规章的标「全部校区」，含澳洲专属内容（HECS、OSHC、500 签证等）的才标
  「澳大利亚」；发现与筛选脚本正式入库；需要 Monash 登录的页面只列标题、简介和官方链接，
  标注「需登录」，不转载正文。

### Added (official pages: the whole student sites, Monash Malaysia first)

- 620 more official pages in `crawler/official/seeds_coverage.py`, found by
  walking www.monash.edu.my (student services, the schools' current-student
  pages, study abroad) and www.monash.edu (student admin, study success,
  support, study abroad, course and campus transfer) and kept where they carry
  real content. Left out: landing pages, duplicates, contact/login pages,
  application agents, and individual exchange programs and partner lists -
  those are monash-abroad-tracker's job; the Hub links to Monash's program
  search instead (Monash Global Campus programs in Prato are kept).
- Campus is tracked per page: monash.edu.my pages and monash.edu pages about
  Malaysia (its graduation ceremonies) are Malaysia; other monash.edu pages are
  Australia. The guides list gains a campus filter and "show more"; two new
  categories, Graduation and Student support & services.
- The official translation pass runs in seed order, so Monash Malaysia's pages
  are translated first.
  中文：新增 620 个官方页面（马莫优先：学生服务、各学院、毕业、缴费、学生准证、
  交换等；澳莫同步），按校区标注并可在官方指南页按校区筛选；交换只收政策与流程，
  不收各交换院校项目页。

### Added (official pages: hurdles, supplementary assessment, progress and appeals)

- 21 more official pages in the seed list, chosen for the rules that decide
  whether a student passes, progresses or graduates: hurdles (Monash's guidance
  on competency and threshold hurdles - threshold hurdles are removed from every
  unit by 31 December 2026, and a failed competency hurdle ends in NH 45),
  supplementary assessments, eExam rules and arrangements, results release and
  feedback, the assessment policy list, unsatisfactory-progress notices, APC
  hearings and decisions, exclusion appeals, academic misconduct (process,
  penalties, appeals), student complaints, the Handbook glossary, graduation
  eligibility and course completion. Three curated FAQ entries answer "what is a
  hurdle", "can I get a supplementary assessment" and "what does an
  unsatisfactory progress email mean", each tied to its page. The glossary pins
  threshold/competency hurdle, Hurdle Fail, additional assessment (额外考核, not
  补考), academic misconduct, APC, EAP and the Student Misconduct Panel.
  中文：新增 21 个官方页面（hurdle 及格门槛、补考、eExam 考试规则、成绩发布、学业
  进度预警与听证、退学申诉、学术不端、投诉、毕业资格等）和 3 条 FAQ，并在术语表里
  固定 hurdle 相关译法。

### Fixed (Chinese translations: the structure of a degree)

- The offline translator was rendering the words a degree page is built from
  differently in every sentence: *Breadth studies* as 面包研究 (bakery studies),
  *Robotics and mechatronics engineering* as 机器人和中程器工程 and, in other
  sentences of the same page, 中子医学, 中医药学 and 中杂技, *Curating* as 惩罚,
  a *stream* as 溪流 or 流, *Level 5 - Diploma*-style labels and "You will receive
  credit for ..." as a loan (贷款). `backend/app/knowledge/structure_zh.py` now
  holds one wording for each of the 2,600 distinct short labels and stock
  sentences that appear in the structure of a course or area of study (and in
  the Handbook's stock unit boilerplate); `structure.py` builds the next year's
  `Part X. <title>`, AQF level and `N words` labels from the same tables;
  `degrees.py` names 122 more disciplines fixed rather than left to the model
  (and separates *Pharmaceutical Science* 药物科学 from *Pharmacy* 药学,
  *Teaching* 教学 from *Education* 教育); the glossary pins mechatronics,
  curating, cervical/lumbar spine, microcredential and breadth study, and pins
  *stream* and *discipline* on the pages where they mean the academic sense.
  中文：修复学位结构页的中文翻译。此前离线翻译器对同一个词在每个句子里给出不同
  的错误答案，例如 Breadth studies 被译成“面包研究”，mechatronics 被译成“中程器、
  中子医学、中医药学、中杂技”，Curating 被译成“惩罚”，stream 被译成“溪流”。现在
  每个学位结构标签和 Handbook 通用句子都有固定译法。
- New provenance `curated`: wording that was written down and checked against the
  English but has not been read by anybody who reads Chinese. It beats the machine
  and is beaten by a human row, and a page that uses only it is still labelled
  machine translation - it is not called "checked".
  中文：新增 `curated` 来源等级：对照英文核对过、但未经中文母语者审阅的译文，优先于
  机器翻译、低于人工翻译，页面上仍标注为机器翻译，不会写成“已人工校对”。

### Added

- Added `--units CODE [CODE ...]` to `crawler.translate.run --targets units`, to
  re-translate specific units instead of a full-catalogue pass. This was
  missing when FIT1008 needed re-translating after Monash republished its
  Semester 2, 2026 description mid-cycle: the only way to pick it up was a
  full `--fields all --refresh` run, which takes 1.5-7 hours depending on the
  CPU cap and would have re-translated all ~5,200 units to fix one.
  中文：给 `crawler.translate.run --targets units` 增加了 `--units 课程代码...`
  参数，可以只针对指定课程重新翻译，不用跑全量。起因是 FIT1008 被 Monash 在
  学期中重新发布了 2026 年第二学期的课程简介，之前唯一的补救办法是跑一次全量
  的 `--fields all --refresh`，视 CPU 上限要花 1.5 到 7 小时，为了修一门课要
  把全部约5200门课重新翻译一遍。

### Fixed

- Fixed the question box missing a unit code written right up against
  Chinese text, e.g. `FIT2004有期末考试吗？` or `请问FIT2004…`. The unit-code
  pattern used `\b`, and Python's regex treats CJK characters as word
  characters, so there was no word boundary between `2004` and `有` and no code
  was found: `/api/v1/ask` fell back to an official-page search instead of the
  Handbook assessment answer it gives for `FIT2004 有期末考试吗？`. Both the
  search and the Handbook parser's unit-code patterns now use ASCII-only
  lookarounds, so `fit 2102`, `FIT-2102` and codes joined by `和` all work,
  and an 8-digit number still does not match.
  中文：修复了问答框识别不出紧贴中文的课程代码的问题，比如
  `FIT2004有期末考试吗？` 或 `请问FIT2004…`。课程代码的正则用的是 `\b`，
  而 Python 正则把中日韩文字也当作单词字符，所以 `2004` 和 `有` 之间没有
  单词边界，代码识别不到：`/api/v1/ask` 会退回到官方页面搜索，而不是像
  `FIT2004 有期末考试吗？` 那样给出 Handbook 考核信息。现在搜索和 Handbook
  解析器里的课程代码正则都改成只看 ASCII 字符的前后断言，`fit 2102`、
  `FIT-2102`、用 `和` 连起来的两个代码都能识别，8 位数字仍然不会被误认。
- Fixed a crash in `upsert_unit` when a unit's content reverts to a hash it
  had several versions ago - a Handbook edit undone, or a parser fix (like the
  FIT1055 one above) making today's output match an even older, correct
  crawl. It only compared the incoming hash against the unit's *current* one
  to decide whether anything changed, then unconditionally inserted a new
  `unit_versions` row - which collided with the unique `(unit_id,
  content_hash)` constraint whenever that exact hash had already been
  recorded further back in the unit's history, not just last time. Surfaced
  by the full-catalogue reparse this release's FIT1055 fix kicked off:
  `--fail-on-errors` meant one such unit (ADS1001) took the entire background
  pass down with it. The unit and its children still refresh normally; the
  redundant history row is now skipped instead of crashing.
  中文：修复了 `upsert_unit` 在课程内容"变回了历史上更早出现过的某个版本"时
  会崩溃的问题——比如 Monash 撤回了一次修改，或者是一次解析器修复（比如本次
  的 FIT1055 修复）让今天解析出的结果正好和更早、正确的某次抓取结果一致。
  原来的判断只拿新哈希和课程*当前*的哈希比较来决定"是否有变化"，然后无条件
  往 `unit_versions` 插一条新记录——只要这个哈希在这门课更早的历史里（不一
  定是上一次）出现过，就会撞上 `(unit_id, content_hash)` 的唯一约束而报错。
  这次 FIT1055 修复触发的全量重新解析就撞上了这个问题：`--fail-on-errors`
  下，ADS1001 这一门课踩中就把整个后台任务拖垮了。课程本身和它的子数据照常
  刷新，重复的历史记录现在会被跳过，而不是直接崩溃。
- Fixed the machine-translation coverage tracker (source hash + field scope,
  stored in each unit's `content_translations.note`) being silently wiped on
  every single deploy. The 2026-08-30 title-baseline import and
  `crawler.translate.run` share one machine row per unit - a unit gets exactly
  one machine translation, not one per producer - and the baseline seed step
  (which runs on every deploy, not just once) overwrote that row's `note` and
  `source_hash` with its own attribution regardless of whether a real
  `--fields all` translation already lived there. That told the coverage
  check every baseline-covered unit's translation had gone stale immediately
  after it was correctly done, which is why a routine `--fields all` run
  reported 0 units skipped instead of nearly all of them. Only a row the
  baseline itself creates now gets its attribution; a row `crawler.translate.run`
  already wrote keeps its coverage state and only gains the title string.
  中文：修复了每次部署都会悄悄清空翻译覆盖率追踪标记（源内容哈希+字段范围，
  存在每门课 `content_translations.note` 里）的问题。8月30日的课程名称基线
  导入和 `crawler.translate.run` 共用同一行机器翻译记录——一门课只有一条机器
  翻译，不是每个来源一条——而基线的种子步骤（每次部署都会跑，不是只跑一次）
  会无条件用自己的署名覆盖掉这一行的 `note` 和 `source_hash`，不管这一行是不
  是已经有一次真正的 `--fields all` 翻译。这会让覆盖率检查以为每门在基线里的
  课程翻译"刚做完就过期了"，也是为什么一次正常的 `--fields all` 运行会报告
  0 门课被跳过，而不是几乎全部跳过。现在只有基线自己新建的行才会打上它的署
  名；`crawler.translate.run` 已经写过的行会保留自己的覆盖率状态，只是新增
  这一个标题的翻译。
- Fixed a Handbook parser bug where units publishing their prerequisite and
  prohibition rules under `enrolment_rules` (rather than the structured
  `requisites` block) leaked CMS metadata into the rule text. FIT1055 was the
  reported case: its own unit code, plus raw `cl_id` identifiers and literal
  labels like `code` and `Enrolment Rule`, were being read as if they were
  part of the rule prose, which listed FIT1055 as prohibiting itself and
  broke study plans containing it. The parser now reads only the `description`
  field of each rule entry, and a defensive check strips any unit from its own
  requisite/prohibition groups regardless of source. This affects every unit
  whose rules are published in that shape, not just FIT1055.
  中文：修复先修图解析器的一个 bug——当课程的先修/互斥规则发布在
  `enrolment_rules` 字段（而非结构化的 `requisites` 字段）时，解析器会把
  CMS 元数据一并当作规则正文读入。以 FIT1055 为例：它自己的课程代码、原始
  `cl_id` 内部标识符，以及“code”“Enrolment Rule”这类字段标签，都被误当作
  规则文字的一部分，导致 FIT1055 被列为与自己互斥，选课规划里只要放入
  FIT1055 就会报错。现在解析器只读取每条规则的 `description` 字段，并新增
  一道防御性检查，无论数据来源如何都会把课程自身从其先修/互斥列表中剔除。
  这个问题影响所有采用该数据格式发布规则的课程，不只是 FIT1055。
- Gave the English header search field the space previously wasted by the
  oversized Search button, while preserving the full button label. Intermediate
  desktop widths now tighten their navigation spacing, and narrow tablets use
  the existing compact navigation instead of overflowing horizontally. Footer
  credits now distinguish the original concept by @Laceyxinx from the build
  and ongoing maintenance by @Waldo0926, with both GitHub profiles linked.
  中文：压缩英文页头“Search”按钮的多余留白，把空间还给搜索输入框；同时修复
  中等宽度桌面和平板的导航横向溢出。页脚新增清晰分行的署名，区分
  @Laceyxinx 提出的创意与 @Waldo0926 的搭建和持续维护，并链接双方 GitHub 主页。
- Moved Official Guides to the first navigation position beside the Monash Hub
  logo, ahead of Units, while retaining the clearer Chinese label `先修图` for
  the prerequisite and unlock graph. The footer now uses a deep brand navy
  instead of black, and its WeChat introduction spans the full row rather than
  wrapping into three lines inside the narrow first column.
  中文：将“官方指南”移到 Logo 旁并排在“课程”之前；关系图继续使用更准确的
  “先修图”。页脚由黑色改为品牌深蓝，微信公众号介绍改为横跨整行显示。
- Audited the rendered body structure of all 45 official guides and removed 98
  leaked interface controls across 10 affected pages. Nested-accordion buttons
  no longer append `View` / `Close` to real headings or appear as standalone
  paragraphs; hidden decision-tree actions such as `Go back`, placeholder text
  such as `No banners found`, and the duplicated topic selector on the course
  advice page are no longer presented as guide content. Existing reviewed
  Chinese heading translations are preserved under the cleaned English source
  keys, and the extractor version bump forces the next crawl to replace stored
  legacy blocks.
- Audited the Simplified-Chinese output of all 45 official guides, with
  page-specific human translations for policy labels, table cells and academic
  result terminology. This replaces misleading literal output such as `Yes` →
  `对`, `Pencil cases` → `笔会案件`, `First Class Honours` → `头等舱荣誉学位`,
  and weekday cells such as `Sat 01` → `卫星1号`; critical exam-rule sentences
  also retain their conditions and disciplinary consequences instead of being
  shortened into a different rule.
- Replaced the inconsistent unit-title output with a complete Simplified-Chinese
  baseline covering all 4,212 distinct titles in the 5,228-record 2026
  catalogue, so the Chinese interface no longer falls back to English names.
  The baseline remains explicitly machine-labelled and is overlaid by exact
  human-reviewed corrections, including `Accounting in business` → `商业会计`,
  `Assurance and audit services` → `鉴证与审计服务`, and high-risk curating,
  assurance, academic-literacy and communication terminology. Degree categories
  now use exact bilingual labels rather than renderings such as `大师研究型` and
  `PG主控制器`; changing the site language also reloads once so the selector
  and every navigation item cannot remain in different languages.
- Audited all 503 active degree records against their 2026 Handbook English
  titles and added 93 exact, human-reviewed Chinese title corrections, covering
  95 course codes. This fixes recurring errors such as *Business and Commerce*
  becoming 工商业, *Digital Media and Communication* becoming 数字媒体和通信,
  *Cardiovascular Perfusion* becoming 心血管输血, and *Aeromedical Retrieval*
  becoming 空中医疗检索, as well as broken partner names and Science Advanced
  subtitles. Curated seed rows now explicitly use human provenance, so they
  reliably override older machine translations and remain searchable.
- Chinese titles are searchable for units, degrees and official guides. The
  unified search did not include degrees at all, so a parent searching `理学学士`
  could not reach *Bachelor of Science*; translated unit and guide titles also
  depended on a separately refreshed index and exact title matches could sit
  below loosely related prose. Exact Chinese titles now rank first, the degree
  picker accepts Chinese too, and deploy/translation jobs refresh the longer
  Chinese content index automatically.
- Search direct answers now refresh when the language changes. The rest of the
  search page switched languages immediately, but a unit answer such as FIT2004
  kept its old translated title until the query itself changed.
- Unit titles whose subject is a list ("Introduction to the history and theory
  of art") are reordered too. Only a subtitle after a colon is left alone now;
  skipping every title with an "and" in it had left ten reading 导论对艺术的历史和理论.
- A double degree whose second subject contains "and" is split correctly.
  *Master of Global Business and Master of Regulation and Compliance* had been
  cut at every "and", so nothing paired up and the whole name went to the
  translator as one subject - producing 大师 in front of 硕士.

- Degree and unit names are now composed rather than translated whole. English
  names a qualification front-to-back and Chinese back-to-front, and a general
  translator handled the words without the order: *Bachelor of Science* had lost
  its subject entirely (学士), *Master of Teaching* read 师傅 (a craftsman),
  *Master of Accounting* 大师会计 (a guru), and *Doctor of Podiatric Medicine*
  had become a paediatrician. 452 of the 502 degrees are now built from an
  award, a subject and any qualifiers; the rest are left to the ordinary path.
  The same reordering fixes unit titles - 65 of 123 "Introduction to X" units
  read 导论到X, and one read 导论改为学术研究, "the introduction was changed to
  academic research".
- A search that matches units no longer opens with "No official answer indexed
  for this yet". Searching *2102* showed that notice above five Handbook
  results, because the answer router looks up FAQs and official pages and never
  sees what the result list found.
- A prerequisite made of nested groups is written out instead of coming up
  blank. FIT2004 needs one of FIT1008/FIT1054/FIT2085 *and* one of
  MAT1830/FIT1058; its outer group names no units of its own, so the planner had
  been showing "需要先修完 。" with nothing after it.
- The WAM/GPA calculator is usable on a phone. Its seven columns had been
  squeezed to about thirty pixels each, so the values could not be read; each
  row is now its own labelled block. The page also stopped scrolling sideways -
  a grid column had been sized to its widest child's minimum, pushing a 375px
  phone to 497px.

### Added

- Mobile navigation now includes a More menu with every destination from the
  desktop header, and the home page shows the same eight destinations directly
  in a responsive quick-access grid.

### Fixed

- Production deploys now apply the curated seed automatically, so
  human-reviewed unit titles such as `FIT2085` (工程师算法基础), `FIT1054`
  (算法基础（进阶）), and `ENG1014` (工程数值分析) cannot remain hidden behind
  older machine translations merely because a separate seed command was
  missed.
- A free elective part of a degree is now credited with the units no other part
  uses, instead of only the handful it happens to list. "Part E. Free elective
  studies" read 0/48 for a student whose plan held twelve units that counted
  towards it. 55 degrees have such a part.
- The plan checker reports what each unit is worth, not only the total, so units
  the degree does not name are no longer scored as zero credit points.
- The degree progress card no longer disappears when /plan is opened directly or
  reloaded. Which degree to load comes from the browser's own storage, so it is
  now fetched in the browser rather than on the server, which had no way to know
  it and was rendering the page against the API's index document.
- "major" and "minor" are translated as the academic senses in the prose
  describing how a degree is assembled, where that is what they always mean, and
  left to the translator elsewhere, where they are usually ordinary adjectives.
  "complete a major or minor from other courses" had been reading as an army
  rank and a child.
- "partner degree" no longer translates as a spouse.

### Documentation

- Added a direct production-site link to every language version of the README.
- Reworked the primary README as a Simplified Chinese, user-facing guide for students who need help finding and understanding Monash information.
- Added English, Japanese and Korean README versions, linked from every README.
- Clarified the separation between official Handbook data, official Monash sources and student community content.
- Documented community participation, including finding study partners, activity companions and students with shared interests, as a supporting feature.
- Moved developer-oriented references to the existing documentation set instead of placing local setup instructions in the user-facing README.

## Pull request history / PR 历史

This index records every pull request, including small fixes that do not need a
long release note. A closed PR that was not merged is labelled explicitly and
is not presented as shipped code.

这里记录每一个 PR，包括不需要单独撰写长篇发布说明的小修复。未合并就关闭的
PR 会明确标注，不会被误写成已经上线的功能。

### 2026-12-27

- [#393](https://github.com/Waldo0926/monash-hub/pull/393) feat: translate at night on our own GPU and keep better translations
- [#392](https://github.com/Waldo0926/monash-hub/pull/392) feat: Ask panel with the sky and island of the app's home page
- [#391](https://github.com/Waldo0926/monash-hub/pull/391) Ask the author from the Ask panel
- [#390](https://github.com/Waldo0926/monash-hub/pull/390) Pass unanswered Ask panel questions to the author
- [#389](https://github.com/Waldo0926/monash-hub/pull/389) fix: use one contact email on the site
- [#388](https://github.com/Waldo0926/monash-hub/pull/388) feat: optional attendance and OnTrack on /school, extension 1.3.0
- [#387](https://github.com/Waldo0926/monash-hub/pull/387) feat: final exam target on /marks, exams typed in by hand
- [#386](https://github.com/Waldo0926/monash-hub/pull/386) fix: line breaks, overlapping table headings and the Ask button on narrow screens
- [#384](https://github.com/Waldo0926/monash-hub/pull/384) fix: pick faculty and department from dropdowns on the unit list
- [#383](https://github.com/Waldo0926/monash-hub/pull/383) feat: link the public class timetables for Malaysia and Australia
- [#382](https://github.com/Waldo0926/monash-hub/pull/382) fix: read both Allocate+ years around New Year
- [#381](https://github.com/Waldo0926/monash-hub/pull/381) feat: bring back the floating Ask button on every page
- [#380](https://github.com/Waldo0926/monash-hub/pull/380) feat: 我的 Monash with a new layout, GPA and CGPA, extension ready for the store

### 2026-12-26

- [#379](https://github.com/Waldo0926/monash-hub/pull/379) feat: own classes, assignments and marks on /school
- [#378](https://github.com/Waldo0926/monash-hub/pull/378) perf: make search about twice as fast in the database
- [#377](https://github.com/Waldo0926/monash-hub/pull/377) chore: remove tool signature lines from PR descriptions
- [#376](https://github.com/Waldo0926/monash-hub/pull/376) chore: keep the app's nginx blocks in the repo and document the avatar permission
- [#375](https://github.com/Waldo0926/monash-hub/pull/375) fix: drop removed posts from the answered list on a profile
- [#374](https://github.com/Waldo0926/monash-hub/pull/374) fix: say which closing units a new unit replaces
- [#373](https://github.com/Waldo0926/monash-hub/pull/373) fix: show one set of assessments per semester or campus
- [#371](https://github.com/Waldo0926/monash-hub/pull/371) Add pages for the free study tools and move them up on the home page
- [#370](https://github.com/Waldo0926/monash-hub/pull/370) Redesign part 4: parents, guides, community and account pages
- [#369](https://github.com/Waldo0926/monash-hub/pull/369) Fix the phone header being too wide after sign-in
- [#368](https://github.com/Waldo0926/monash-hub/pull/368) Redesign part 3: course map, marks, unit tree, dates and fees
- [#367](https://github.com/Waldo0926/monash-hub/pull/367) Redesign part 2: units, degrees, search and electives
- [#366](https://github.com/Waldo0926/monash-hub/pull/366) Redesign part 1: navigation, footer, home page and logo

### 2026-12-24

- [#365](https://github.com/Waldo0926/monash-hub/pull/365) Recognise campus words typed right next to Chinese
- [#364](https://github.com/Waldo0926/monash-hub/pull/364) Raise the API memory limit to 2 GB and cap glibc arenas
- [#363](https://github.com/Waldo0926/monash-hub/pull/363) Correct withdrawal deadlines in the academic calendar
- [#361](https://github.com/Waldo0926/monash-hub/pull/361) Keep search words out of the access logs

### 2026-12-20

- [#362](https://github.com/Waldo0926/monash-hub/pull/362) Fix /parents tables, surface mobile parents entry, and add MDAC post
- [#360](https://github.com/Waldo0926/monash-hub/pull/360) Update public tools endpoint docstring to docs.sxwen.com
- [#359](https://github.com/Waldo0926/monash-hub/pull/359) Update tool docs links from docs.secureview.tech to docs.sxwen.com
- [#358](https://github.com/Waldo0926/monash-hub/pull/358) Update blog links from blog.secureview.tech to sxwen.com

### 2026-12-17

- [#357](https://github.com/Waldo0926/monash-hub/pull/357) Keep the 马莫百科 posts in one JSON file
- [#356](https://github.com/Waldo0926/monash-hub/pull/356) Add the 17 December 马莫百科 post
- [#355](https://github.com/Waldo0926/monash-hub/pull/355) Official page change feed, cited pages read every day
- [#354](https://github.com/Waldo0926/monash-hub/pull/354) Graduation answers for the new process and free ceremonies from 2027
- [#353](https://github.com/Waldo0926/monash-hub/pull/353) Drop a script widget's loading text from official pages

### 2026-12-16

- [#352](https://github.com/Waldo0926/monash-hub/pull/352) Add Hypothesis PBT, Python-TypeScript parity vectors, fault injection, and AST mutation checks
- [#351](https://github.com/Waldo0926/monash-hub/pull/351) Point the bs4 find() workaround at Launchpad bug 2161519
- [#350](https://github.com/Waldo0926/monash-hub/pull/350) ci: add mypy with a no-new-errors baseline, fix the 77 errors in backend/app

### 2026-12-14

- [#349](https://github.com/Waldo0926/monash-hub/pull/349) fix(parents): sync living cost note and student pass URL
- [#348](https://github.com/Waldo0926/monash-hub/pull/348) fix: restore overseas /parents copy and upgrade site-wide full-width UI layouts
- [#347](https://github.com/Waldo0926/monash-hub/pull/347) feat(cn): add mainland enterprise portal, consulting showcase sync, and readonly guards
- [#346](https://github.com/Waldo0926/monash-hub/pull/346) fix(frontend): align card widths, bound sticky sidebars, and fix guides/courses bugs
- [#345](https://github.com/Waldo0926/monash-hub/pull/345) feat(units): parse and display CE/UC contacts and remaining Handbook fields
- [#344](https://github.com/Waldo0926/monash-hub/pull/344) fix(translate): allow singular Chinese acronyms for plural English abbreviations
- [#343](https://github.com/Waldo0926/monash-hub/pull/343) docs: align README.zh-CN section order and link 100x scaling note
- [#342](https://github.com/Waldo0926/monash-hub/pull/342) docs: update README test counts and active official-page total

### 2026-12-13

- [#341](https://github.com/Waldo0926/monash-hub/pull/341) feat(translate): support gemma4 reasoning_effort=none and resumable --upgrade
- [#340](https://github.com/Waldo0926/monash-hub/pull/340) chore(frontend): refresh Nuxt toolchain lockfile for moderate audit advisories
- [#339](https://github.com/Waldo0926/monash-hub/pull/339) docs: record #317 official translation backfill and close checklist
- [#338](https://github.com/Waldo0926/monash-hub/pull/338) feat(search): track anonymised zero-result searches and record #314/#316/#317 verification
- [#337](https://github.com/Waldo0926/monash-hub/pull/337) feat(translate): add JSON metrics and baseline deltas to compare.py (#317)

### 2026-12-10

- [#335](https://github.com/Waldo0926/monash-hub/pull/335) fix(api): use 计算机 for DHES and smoother Australia transfer wording in public parents snapshot

### 2026-12-09

- [#336](https://github.com/Waldo0926/monash-hub/pull/336) fix(crawler): pause official host only after repeated non-SSO 403s and prune dead seeds

### 2026-12-07

- [#334](https://github.com/Waldo0926/monash-hub/pull/334) fix(api): tighten living-cost and scholarship pill formatting in public parents snapshot
- [#333](https://github.com/Waldo0926/monash-hub/pull/333) fix(parents): clarify intake availability and update 2026 Sunway living costs
- [#332](https://github.com/Waldo0926/monash-hub/pull/332) feat(parents): introduce Malaysia schools and majors before entry requirements
- [#331](https://github.com/Waldo0926/monash-hub/pull/331) fix(home): align hero 3x3 tool grid height with key dates card
- [#330](https://github.com/Waldo0926/monash-hub/pull/330) feat(web): support optional Cloudflare Web Analytics beacon
- [#329](https://github.com/Waldo0926/monash-hub/pull/329) feat: complete key dates (term start, orientation, mid-break, deferred exams, fees due, graduation, ME) and category/period filters

### 2026-12-06

- [#328](https://github.com/Waldo0926/monash-hub/pull/328) feat: upgrade /parents with PTE/TOEFL scores, budget overview, intake timeline and school filter
- [#327](https://github.com/Waldo0926/monash-hub/pull/327) feat: add /api/v1/public/tools API and Monash Open-Source Tools showcase
- [#326](https://github.com/Waldo0926/monash-hub/pull/326) fix(frontend): lay out home systems panel in full-width 4-column grid
- [#325](https://github.com/Waldo0926/monash-hub/pull/325) fix(cn): retry CN web homepage check while Nuxt boots
- [#324](https://github.com/Waldo0926/monash-hub/pull/324) fix(cn): sync /opt/monash-hub-cn via git archive over SSH
- [#323](https://github.com/Waldo0926/monash-hub/pull/323) feat(cn): add auto-deploy workflow and public content APIs for mini program
- [#322](https://github.com/Waldo0926/monash-hub/pull/322) docs: fix README home entry count from eight to nine
- [#321](https://github.com/Waldo0926/monash-hub/pull/321) feat(frontend): overhaul design tokens, dark mode, Cmd+K search and mobile UX
- [#320](https://github.com/Waldo0926/monash-hub/pull/320) fix(e2e): scope fees filter input locator in admissions spec
- [#319](https://github.com/Waldo0926/monash-hub/pull/319) feat(translate): support optional TRANSLATE_LLM_EXTRA for local Ollama models

### 2026-12-05

- [#318](https://github.com/Waldo0926/monash-hub/pull/318) chore(docs): add TODO overview and align project-status sync rules
- [#313](https://github.com/Waldo0926/monash-hub/pull/313) Drop 34 dead official pages, add a Maybank account FAQ
- [#312](https://github.com/Waldo0926/monash-hub/pull/312) Read Monash Malaysia pages in turns, at most 300 a run
- [#311](https://github.com/Waldo0926/monash-hub/pull/311) Exchange page: the 500 consultation and the tracking site
- [#310](https://github.com/Waldo0926/monash-hub/pull/310) Fee pages read first after the harvest pause; exchange service page
- [#309](https://github.com/Waldo0926/monash-hub/pull/309) Graduation answer after the December change, backups and CN mirror checks

### 2026-12-03

- [#308](https://github.com/Waldo0926/monash-hub/pull/308) chore(deps-dev): bump the npm group across 1 directory with 5 updates
- [#307](https://github.com/Waldo0926/monash-hub/pull/307) Distinguish deferred official crawl targets from fetch failures
- [#306](https://github.com/Waldo0926/monash-hub/pull/306) chore(deps): bump the python group in /backend with 10 updates
- [#304](https://github.com/Waldo0926/monash-hub/pull/304) chore(deps): bump playwright from 1.64.1 to 1.65.2 in /crawler in the python group

### 2026-11-26

- [#303](https://github.com/Waldo0926/monash-hub/pull/303) fix(ui): use balanced 3x3 home tool grid with electives tile and refine Mamo heading
- [#302](https://github.com/Waldo0926/monash-hub/pull/302) feat: add China mainland read-only mode and deployment stack
- [#301](https://github.com/Waldo0926/monash-hub/pull/301) ui: refine navigation, two-column footer, system entry cards and reading layout
- [#300](https://github.com/Waldo0926/monash-hub/pull/300) fix: tolerate malformed official curriculum reference URLs
- [#299](https://github.com/Waldo0926/monash-hub/pull/299) fix: restore official elective references and scoped unit browsing

### 2026-11-25

- [#298](https://github.com/Waldo0926/monash-hub/pull/298) fix: refresh official sources weekly and pause refused hosts

### 2026-11-19

- [#297](https://github.com/Waldo0926/monash-hub/pull/297) README: the electives page and exam colours on unit cards
- [#296](https://github.com/Waldo0926/monash-hub/pull/296) chore(crawler): drop two dead official seeds

### 2026-11-18

- [#295](https://github.com/Waldo0926/monash-hub/pull/295) Add postgraduate units to the electives page

### 2026-11-17

- [#294](https://github.com/Waldo0926/monash-hub/pull/294) Show exam status in four colours and each unit's assessment items
- [#292](https://github.com/Waldo0926/monash-hub/pull/292) Lay out the electives page and footer again
- [#291](https://github.com/Waldo0926/monash-hub/pull/291) fix: the electives page says exam, matching the filter behind it
- [#290](https://github.com/Waldo0926/monash-hub/pull/290) feat: IELTS requirements on the parents page
- [#289](https://github.com/Waldo0926/monash-hub/pull/289) feat: electives page and a no-prerequisite filter on the unit list
- [#288](https://github.com/Waldo0926/monash-hub/pull/288) fix: Malaysia first in two-campus answers, units by name in Ask, parents page naming
- [#286](https://github.com/Waldo0926/monash-hub/pull/286) fix: preserve exact commencement-year degree context (#262)
- [#285](https://github.com/Waldo0926/monash-hub/pull/285) feat: verify selected intake and fee-year applicability (#264)

### 2026-11-10

- [#287](https://github.com/Waldo0926/monash-hub/pull/287) fix: recover official harvest and retire obsolete crawl targets

### 2026-11-07

- [#284](https://github.com/Waldo0926/monash-hub/pull/284) fix: preserve transcript retakes and correct course-plan verification

### 2026-11-04

- [#283](https://github.com/Waldo0926/monash-hub/pull/283) fix: verify programme identity against fetched version titles
- [#282](https://github.com/Waldo0926/monash-hub/pull/282) fix: keep Handbook comparison identity and missing-source evidence accurate

### 2026-11-03

- [#281](https://github.com/Waldo0926/monash-hub/pull/281) feat: preserve Malaysia programme sources and expose admissions coverage
- [#280](https://github.com/Waldo0926/monash-hub/pull/280) feat: distinguish current admissions evidence and unknown Handbook fields
- [#279](https://github.com/Waldo0926/monash-hub/pull/279) fix: preserve fee source years and compare equivalent requisite rules

### 2026-11-02

- [#278](https://github.com/Waldo0926/monash-hub/pull/278) feat(plan): add extra semesters under each year, tick several units at once
- [#276](https://github.com/Waldo0926/monash-hub/pull/276) Bump the python group in /backend with 6 updates
- [#275](https://github.com/Waldo0926/monash-hub/pull/275) Bump the npm group in /frontend with 2 updates
- [#274](https://github.com/Waldo0926/monash-hub/pull/274) Bump playwright from 1.64.0 to 1.64.1 in /crawler in the python group
- [#272](https://github.com/Waldo0926/monash-hub/pull/272) Bump python from 3.14-slim to 3.15-slim in /backend

### 2026-11-01

- [#277](https://github.com/Waldo0926/monash-hub/pull/277) fix(plan): prohibitions run one way; 禁修课程 instead of 互斥课程
- [#271](https://github.com/Waldo0926/monash-hub/pull/271) fix: fee planner route, readable year comparison, Chinese dates and copy
- [#270](https://github.com/Waldo0926/monash-hub/pull/270) feat(handbook): prominent year comparison entry on unit search
- [#269](https://github.com/Waldo0926/monash-hub/pull/269) style(zh): concise UI messages and CI guard for mixed-script copy
- [#268](https://github.com/Waldo0926/monash-hub/pull/268) feat: privacy-first feedback, historic-content notices and 2027 intake evidence
- [#267](https://github.com/Waldo0926/monash-hub/pull/267) feat: cautious graduation-plan gap hints from commencement-year Handbook
- [#265](https://github.com/Waldo0926/monash-hub/pull/265) feat: Handbook year comparison, sourced calendar export and tuition scenarios
- [#261](https://github.com/Waldo0926/monash-hub/pull/261) docs: sync language support and improve Chinese UI copy

### 2026-10-31

- [#260](https://github.com/Waldo0926/monash-hub/pull/260) Add a privacy policy page
- [#259](https://github.com/Waldo0926/monash-hub/pull/259) fix(deps): bump node-forge to 1.4.2 so the npm audit step passes
- [#258](https://github.com/Waldo0926/monash-hub/pull/258) fix(parents): wider entry table with qualification jumps and clearer scroll cues
- [#257](https://github.com/Waldo0926/monash-hub/pull/257) feat(parents): every degree in the entry table, clearer fees link, no trailing 。

### 2026-10-30

- [#256](https://github.com/Waldo0926/monash-hub/pull/256) feat(parents): school intro, scholarships, campus life and parent notes

### 2026-10-29

- [#255](https://github.com/Waldo0926/monash-hub/pull/255) docs: refresh bilingual README and current architecture
- [#254](https://github.com/Waldo0926/monash-hub/pull/254) 提问面板接入马莫百科机器人
- [#253](https://github.com/Waldo0926/monash-hub/pull/253) 首页入口放大居中，说明分行
- [#252](https://github.com/Waldo0926/monash-hub/pull/252) 新增家长页 /parents
- [#251](https://github.com/Waldo0926/monash-hub/pull/251) 首页改版：8 个入口、当季指南、6 项导航

### 2026-10-28

- [#250](https://github.com/Waldo0926/monash-hub/pull/250) Show how each Malaysia fee moved since 2026
- [#249](https://github.com/Waldo0926/monash-hub/pull/249) Keep the link on "click here" in translated guides
- [#248](https://github.com/Waldo0926/monash-hub/pull/248) Show Monash Malaysia tuition fees from the indexed fee pages
- [#247](https://github.com/Waldo0926/monash-hub/pull/247) Let the server skip fetching official pages when they are read elsewhere
- [#246](https://github.com/Waldo0926/monash-hub/pull/246) Count the crawl alert against the pages the run tried

### 2026-10-27

- [#245](https://github.com/Waldo0926/monash-hub/pull/245) Translate the guide sentences the machine pass could not
- [#244](https://github.com/Waldo0926/monash-hub/pull/244) Index 24 pages the gap report found

### 2026-10-26

- [#243](https://github.com/Waldo0926/monash-hub/pull/243) Keep numbers, addresses and the country in translations
- [#242](https://github.com/Waldo0926/monash-hub/pull/242) Keep money in its own currency when translating
- [#241](https://github.com/Waldo0926/monash-hub/pull/241) Index the Let's Begin pages for new Malaysia students
- [#240](https://github.com/Waldo0926/monash-hub/pull/240) Add the Malaysia WES re-enrolment windows to the key dates
- [#239](https://github.com/Waldo0926/monash-hub/pull/239) Add Allocate+ and WES dates to the key dates
- [#238](https://github.com/Waldo0926/monash-hub/pull/238) Line up the course map's settings row
- [#237](https://github.com/Waldo0926/monash-hub/pull/237) Show the searches people make under the home search box
- [#236](https://github.com/Waldo0926/monash-hub/pull/236) README: unit page, course map and WAM screenshots, how to run it locally
- [#235](https://github.com/Waldo0926/monash-hub/pull/235) Move a plan between devices with a plan code
- [#234](https://github.com/Waldo0926/monash-hub/pull/234) Give the add-unit dialog's list the phone screen until a unit is picked
- [#233](https://github.com/Waldo0926/monash-hub/pull/233) README: uptime badge from the public status page
- [#232](https://github.com/Waldo0926/monash-hub/pull/232) Offer the degree's own units in the add-unit dialog, focus the tree on one unit's chain
- [#231](https://github.com/Waldo0926/monash-hub/pull/231) Help a new plan get started, keep rare tools in a More menu
- [#230](https://github.com/Waldo0926/monash-hub/pull/230) Leave out the Connect Tutor, a staff tool listed as a guide
- [#229](https://github.com/Waldo0926/monash-hub/pull/229) README: a screenshot, why the site exists, and numbers with a date
- [#228](https://github.com/Waldo0926/monash-hub/pull/228) Name the owner as Waldo in the footer and READMEs
- [#227](https://github.com/Waldo0926/monash-hub/pull/227) Give 马莫百科 its own home block, add a key dates page

### 2026-10-25

- [#226](https://github.com/Waldo0926/monash-hub/pull/226) Keep inline text in one paragraph and read loose list items as a list
- [#225](https://github.com/Waldo0926/monash-hub/pull/225) Show what replaces a closed or closing unit, for both campuses
- [#224](https://github.com/Waldo0926/monash-hub/pull/224) Split this semester's planned units into Level 1 and Level 2+
- [#223](https://github.com/Waldo0926/monash-hub/pull/223) Leave pages about past years out of the guides
- [#222](https://github.com/Waldo0926/monash-hub/pull/222) Drop the Malaysia exam pages closed to students and list the fee calculator as a link
- [#221](https://github.com/Waldo0926/monash-hub/pull/221) Leave school about pages, competitions and old posts out of the guides
- [#220](https://github.com/Waldo0926/monash-hub/pull/220) Keep a list inside a list item under that item
- [#219](https://github.com/Waldo0926/monash-hub/pull/219) Answer visa, insurance and study load questions for each campus
- [#218](https://github.com/Waldo0926/monash-hub/pull/218) Translate again a stored string that lost an address
- [#217](https://github.com/Waldo0926/monash-hub/pull/217) Store pages that are short on Monash's site too
- [#216](https://github.com/Waldo0926/monash-hub/pull/216) Read a harvest file past a torn gzip member, one page at a time
- [#215](https://github.com/Waldo0926/monash-hub/pull/215) Cover every student page on both Monash sites, read from their sitemaps
- [#214](https://github.com/Waldo0926/monash-hub/pull/214) Show official tables as they are and read collapsed content in full
- [#213](https://github.com/Waldo0926/monash-hub/pull/213) Translate with glm-4.5-flash and stop the glossary reaching into addresses
- [#212](https://github.com/Waldo0926/monash-hub/pull/212) Report crawls that go wrong and stop ones that cannot finish
- [#211](https://github.com/Waldo0926/monash-hub/pull/211) Keep official pages up when a crawl fails, and read robots.txt the way pages are read
- [#210](https://github.com/Waldo0926/monash-hub/pull/210) Improve official Monash coverage and prevent stale or mismatched crawl data
- [#209](https://github.com/Waldo0926/monash-hub/pull/209) Show Malaysia's course transfer page to Malaysia students

### 2026-10-24

- [#208](https://github.com/Waldo0926/monash-hub/pull/208) Replace AskMira with MoVA and Monash Connect for Malaysia
- [#207](https://github.com/Waldo0926/monash-hub/pull/207) Make the site installable and readable offline
- [#206](https://github.com/Waldo0926/monash-hub/pull/206) Match the special consideration, deferral and supplementary answers to Monash's pages
- [#205](https://github.com/Waldo0926/monash-hub/pull/205) Add Playwright browser tests for units, the course map and ratings
- [#204](https://github.com/Waldo0926/monash-hub/pull/204) Airport questions and the hurdles page headings
- [#203](https://github.com/Waldo0926/monash-hub/pull/203) Malaysia General Studies and transport pages, hurdle changes, parents' phrasing
- [#202](https://github.com/Waldo0926/monash-hub/pull/202) Pin the day in the key-dates endpoint tests
- [#201](https://github.com/Waldo0926/monash-hub/pull/201) Show Monash Malaysia's IT teach-out list to Malaysia readers

### 2026-10-19

- [#200](https://github.com/Waldo0926/monash-hub/pull/200) Move TypeScript to 6.0, the last JavaScript compiler release
- [#199](https://github.com/Waldo0926/monash-hub/pull/199) Build the crawler image on python:3.14-slim with its own Chromium
- [#197](https://github.com/Waldo0926/monash-hub/pull/197) Bump vue-router to 5.4 and node types to 26, keep TypeScript on 5.9
- [#196](https://github.com/Waldo0926/monash-hub/pull/196) Bump the python group across 1 directory with 11 updates
- [#194](https://github.com/Waldo0926/monash-hub/pull/194) Bump node from 22-slim to 26-slim in /frontend
- [#193](https://github.com/Waldo0926/monash-hub/pull/193) Bump playwright/python from v1.56.0-noble to v1.63.0-noble in /crawler
- [#192](https://github.com/Waldo0926/monash-hub/pull/192) Bump playwright from 1.56.0 to 1.64.0 in /crawler in the python group
- [#191](https://github.com/Waldo0926/monash-hub/pull/191) Bump the actions group with 3 updates
- [#190](https://github.com/Waldo0926/monash-hub/pull/190) Bump python from 3.12-slim to 3.14-slim in /backend
- [#189](https://github.com/Waldo0926/monash-hub/pull/189) Publish a GitHub Release from a version tag
- [#188](https://github.com/Waldo0926/monash-hub/pull/188) Prove the deployed commit is the one that is live
- [#187](https://github.com/Waldo0926/monash-hub/pull/187) Add issue forms, Dependabot and architecture decision records
- [#186](https://github.com/Waldo0926/monash-hub/pull/186) Upgrade dependencies with published advisories and audit them in CI

### 2026-10-18

- [#185](https://github.com/Waldo0926/monash-hub/pull/185) Show a scroll hint on degree panels
- [#184](https://github.com/Waldo0926/monash-hub/pull/184) Retire 19 dead Monash Malaysia career pages
- [#183](https://github.com/Waldo0926/monash-hub/pull/183) Fix Korean particles after glossary terms
- [#182](https://github.com/Waldo0926/monash-hub/pull/182) Fix Korean spacing and doubled Japanese glossary terms
- [#181](https://github.com/Waldo0926/monash-hub/pull/181) Let the chat-model engine translate Japanese and Korean
- [#180](https://github.com/Waldo0926/monash-hub/pull/180) File a course published under two codes by the first one

### 2026-10-17

- [#179](https://github.com/Waldo0926/monash-hub/pull/179) Translate outside the crawl lock so the weekly crawl never skips
- [#178](https://github.com/Waldo0926/monash-hub/pull/178) Translate every Handbook faculty and school name, in Japanese and Korean too
- [#177](https://github.com/Waldo0926/monash-hub/pull/177) Fold the unit search filters into groups and add faculty and school
- [#176](https://github.com/Waldo0926/monash-hub/pull/176) Link the footer WeChat line to the 马莫百科 page and its QR codes
- [#175](https://github.com/Waldo0926/monash-hub/pull/175) Lay out the degree type links as two rows of five
- [#174](https://github.com/Waldo0926/monash-hub/pull/174) Move the eight tools onto the first screen of the home page
- [#173](https://github.com/Waldo0926/monash-hub/pull/173) Add an Ask button that opens a chat panel on every page
- [#172](https://github.com/Waldo0926/monash-hub/pull/172) Move Honours degrees to the left column on the degree page
- [#171](https://github.com/Waldo0926/monash-hub/pull/171) Search: Traditional and full-width input, English slang, better ranking
- [#170](https://github.com/Waldo0926/monash-hub/pull/170) Redesign the WAM/GPA calculator layout
- [#169](https://github.com/Waldo0926/monash-hub/pull/169) Show degrees as scrollable panels grouped by type
- [#168](https://github.com/Waldo0926/monash-hub/pull/168) Redesign the header search, language and account controls
- [#167](https://github.com/Waldo0926/monash-hub/pull/167) Add a site name suffix to every tab title
- [#166](https://github.com/Waldo0926/monash-hub/pull/166) Search the course map by the Handbook of each slot's year
- [#165](https://github.com/Waldo0926/monash-hub/pull/165) Fix: read stored part headings with a colon
- [#164](https://github.com/Waldo0926/monash-hub/pull/164) Unit search: pages, filter chips, subject filter and a list view
- [#163](https://github.com/Waldo0926/monash-hub/pull/163) Add student star ratings to unit pages
- [#162](https://github.com/Waldo0926/monash-hub/pull/162) Rewrite interface copy in plainer wording
- [#161](https://github.com/Waldo0926/monash-hub/pull/161) Add a curated answer for automatic conferral from December 2026
- [#160](https://github.com/Waldo0926/monash-hub/pull/160) Refresh the 马莫百科 page and add the conferral post
- [#159](https://github.com/Waldo0926/monash-hub/pull/159) Keep several course plans and list them on /plans
- [#158](https://github.com/Waldo0926/monash-hub/pull/158) Redesign the course map: year bars, unit cards, progress ring
- [#157](https://github.com/Waldo0926/monash-hub/pull/157) Fix: store the SCA band as a bare number
- [#156](https://github.com/Waldo0926/monash-hub/pull/156) Feat/unit page refresh
- [#155](https://github.com/Waldo0926/monash-hub/pull/155) Feat: preview a unit and check that it fits before adding it to the plan
- [#154](https://github.com/Waldo0926/monash-hub/pull/154) Feat: show the units that come after a unit, on its page and under the tree
- [#153](https://github.com/Waldo0926/monash-hub/pull/153) Fix: questions asked on a unit page now know which unit they are about

### 2026-10-11

- [#152](https://github.com/Waldo0926/monash-hub/pull/152) Docs: crawling policy names MonashHubBot, robots.txt and the 429 wait

### 2026-10-10

- [#151](https://github.com/Waldo0926/monash-hub/pull/151) Deploy the commit CI tested and roll back when the API stays down
- [#150](https://github.com/Waldo0926/monash-hub/pull/150) Crawler: identify itself, read robots.txt, honour Retry-After; remove the unofficial Google engine
- [#149](https://github.com/Waldo0926/monash-hub/pull/149) Frontend: typecheck and unit tests in CI, caught failures, real 404s, plan import validation
- [#148](https://github.com/Waldo0926/monash-hub/pull/148) Community moderation edge cases, verification attempt accounting, atomic throttling

### 2026-10-09

- [#147](https://github.com/Waldo0926/monash-hub/pull/147) Docs match the code, badges on every README, rate limit reads of the guarded API paths

### 2026-10-05

- [#146](https://github.com/Waldo0926/monash-hub/pull/146) Light footer: match the rest of the site instead of a deep navy block

### 2026-10-04

- [#145](https://github.com/Waldo0926/monash-hub/pull/145) /ask: name the guide page of an FAQ answer
- [#144](https://github.com/Waldo0926/monash-hub/pull/144) Search: curated tags and current-year pages first among official pages
- [#143](https://github.com/Waldo0926/monash-hub/pull/143) Faculty teach-out notices for closing units
- [#142](https://github.com/Waldo0926/monash-hub/pull/142) Degree pages: no leftover English, and which Handbook year to read
- [#141](https://github.com/Waldo0926/monash-hub/pull/141) Degree lines for dropped units keep their name from another year
- [#140](https://github.com/Waldo0926/monash-hub/pull/140) Fix untranslated Chinese on degree, area of study, guide and unit pages
- [#139](https://github.com/Waldo0926/monash-hub/pull/139) Home page redesign: key dates, faculties, one visual voice

### 2026-10-02

- [#138](https://github.com/Waldo0926/monash-hub/pull/138) Titles: campus suffix kept out of the model; Chinese queries rank by Chinese title
- [#137](https://github.com/Waldo0926/monash-hub/pull/137) Search: a page titled with the whole query comes first
- [#136](https://github.com/Waldo0926/monash-hub/pull/136) Student Pass is 学生签证; guides keep the seed list's title; no shared titles
- [#135](https://github.com/Waldo0926/monash-hub/pull/135) Search: read a campus in the question (马莫 / 澳莫)
- [#134](https://github.com/Waldo0926/monash-hub/pull/134) LLM engine: a content-filter refusal fails one string, not the run
- [#133](https://github.com/Waldo0926/monash-hub/pull/133) Handbook year picker on unit, degree and graph pages
- [#132](https://github.com/Waldo0926/monash-hub/pull/132) Translate every Handbook year's English; only new sentences reach the model
- [#131](https://github.com/Waldo0926/monash-hub/pull/131) Fix deploy: let a registered page follow its seed to a new address
- [#130](https://github.com/Waldo0926/monash-hub/pull/130) Planner: check each unit against its own year's Handbook; graph opens on FIT2086
- [#129](https://github.com/Waldo0926/monash-hub/pull/129) Fall back to the last Handbook that lists a unit the current one dropped
- [#128](https://github.com/Waldo0926/monash-hub/pull/128) Coverage: leave out the Monash Online support page (Cloudflare challenge)
- [#127](https://github.com/Waldo0926/monash-hub/pull/127) Campus from page text; coverage tooling in the repo; sign-in pages listed, not copied
- [#126](https://github.com/Waldo0926/monash-hub/pull/126) Official pages: whole student sites (Monash Malaysia first), campus filter
- [#125](https://github.com/Waldo0926/monash-hub/pull/125) Fix main: 被劝退 routes to the unsatisfactory-progress page
- [#124](https://github.com/Waldo0926/monash-hub/pull/124) Official pages: hurdles, supplementary assessment, progress, appeals, graduation
- [#123](https://github.com/Waldo0926/monash-hub/pull/123) Scheduled refresh: translate changed official pages with the configured engine
- [#122](https://github.com/Waldo0926/monash-hub/pull/122) Polish: discipline as a field or a way of working is not 纪律
- [#121](https://github.com/Waldo0926/monash-hub/pull/121) Fix the strings that failed in the unit pass

### 2026-10-01

- [#120](https://github.com/Waldo0926/monash-hub/pull/120) Polish model Chinese: 课程单元, 门学分, 您
- [#119](https://github.com/Waldo0926/monash-hub/pull/119) Translate units: every Handbook year's English into the one row per code
- [#118](https://github.com/Waldo0926/monash-hub/pull/118) LLM engine: a translation that begins 这是 is a translation
- [#117](https://github.com/Waldo0926/monash-hub/pull/117) Translate: --workers for remote engines
- [#116](https://github.com/Waldo0926/monash-hub/pull/116) LLM engine: glossary in the prompt, and check what comes back
- [#115](https://github.com/Waldo0926/monash-hub/pull/115) Translate: --engine llm (free Zhipu glm-4-flash by default)
- [#114](https://github.com/Waldo0926/monash-hub/pull/114) Translate: --engine google-cloud (Cloud Translation API with a key)
- [#113](https://github.com/Waldo0926/monash-hub/pull/113) Google engine: pace at 1.5s and sit out a 429 for minutes
- [#112](https://github.com/Waldo0926/monash-hub/pull/112) Apply a map of renderings to stored machine rows
- [#111](https://github.com/Waldo0926/monash-hub/pull/111) Seed: one course code, two Handbook years, one row; opt-in Google engine
- [#110](https://github.com/Waldo0926/monash-hub/pull/110) Give degree structure and Handbook boilerplate one reviewed Chinese wording

### 2026-09-28

- [#109](https://github.com/Waldo0926/monash-hub/pull/109) Link previews for LinkedIn and other sites

### 2026-09-27

- [#108](https://github.com/Waldo0926/monash-hub/pull/108) Tell people to look in the spam folder for their code
- [#106](https://github.com/Waldo0926/monash-hub/pull/106) Faculty course maps, and notice when next year's Handbook is out
- [#105](https://github.com/Waldo0926/monash-hub/pull/105) Retire Handbook units and degrees that Monash has withdrawn
- [#104](https://github.com/Waldo0926/monash-hub/pull/104) Close your account, report with a reason, and a moderation queue
- [#103](https://github.com/Waldo0926/monash-hub/pull/103) Translate changed official pages after each scheduled refresh
- [#102](https://github.com/Waldo0926/monash-hub/pull/102) Account safety, anonymity leaks and forum integrity
- [#101](https://github.com/Waldo0926/monash-hub/pull/101) Fix FAQ mismatches and make search bilingual
- [#100](https://github.com/Waldo0926/monash-hub/pull/100) fix: recognise unit codes written against Chinese text

### 2026-09-23

- [#99](https://github.com/Waldo0926/monash-hub/pull/99) docs: sync README with current production stack

### 2026-09-17

- [#98](https://github.com/Waldo0926/monash-hub/pull/98) Fix upsert_unit crash on a content hash reverting to older history
- [#97](https://github.com/Waldo0926/monash-hub/pull/97) Scope crawler.translate.run to specific unit codes
- [#96](https://github.com/Waldo0926/monash-hub/pull/96) Fix Handbook enrolment_rules metadata leaking into rule text (FIT1055 self-prohibition)
- [#95](https://github.com/Waldo0926/monash-hub/pull/95) docs: align README intro with homepage hero copy

### 2026-09-15

- [#94](https://github.com/Waldo0926/monash-hub/pull/94) Deploy latest main before running production script
- [#93](https://github.com/Waldo0926/monash-hub/pull/93) Verify MTH2051 data repair during deploy
- [#92](https://github.com/Waldo0926/monash-hub/pull/92) Fix missing Handbook prerequisite graphs
- [#91](https://github.com/Waldo0926/monash-hub/pull/91) style: rebalance footer feature navigation
- [#90](https://github.com/Waldo0926/monash-hub/pull/90) style: rebalance desktop header navigation
- [#89](https://github.com/Waldo0926/monash-hub/pull/89) style: refine homepage hero and popular searches
- [#88](https://github.com/Waldo0926/monash-hub/pull/88) style: polish primary navigation and guide cards
- [#87](https://github.com/Waldo0926/monash-hub/pull/87) docs: add copyright notice to site footer
- [#86](https://github.com/Waldo0926/monash-hub/pull/86) docs: clarify proprietary copyright and usage terms
- [#85](https://github.com/Waldo0926/monash-hub/pull/85) chore: prepare repository for public release

### 2026-09-12

- [#84](https://github.com/Waldo0926/monash-hub/pull/84) chore: make English the default README, add status badges
- [#83](https://github.com/Waldo0926/monash-hub/pull/83) chore: add site status badges to README
- [#82](https://github.com/Waldo0926/monash-hub/pull/82) chore: add automatic production deployment

### 2026-09-01

- [#81](https://github.com/Waldo0926/monash-hub/pull/81) Rebalance header search and contributor credits / 优化页头搜索与贡献者署名
- [#80](https://github.com/Waldo0926/monash-hub/pull/80) Polish primary navigation and footer / 优化主导航与页脚

### 2026-08-31

- [#79](https://github.com/Waldo0926/monash-hub/pull/79) Audit Chinese translations across all official guides / 全面审查 45 篇官方指南的简体中文翻译，修复考试规则、成绩等级、日历日期及其他政策术语误译。

### 2026-08-30

- [#78](https://github.com/Waldo0926/monash-hub/pull/78) Review Chinese unit titles and degree categories / 为 2026 Handbook 全部课程名称提供完整简体中文基线，校正会计课程与高风险错译，并修复学位分类和语言切换不一致。
- [#77](https://github.com/Waldo0926/monash-hub/pull/77) Audit every Chinese degree title / 全面检查 503 条在用学位记录，人工校对 93 个中文名称并确保其覆盖旧机器译文。
- [#76](https://github.com/Waldo0926/monash-hub/pull/76) Make Chinese titles searchable and refresh answers after language changes / 支持用中文搜索课程、学位和官方指南，切换语言后刷新直达答案，并补齐 #68–#75 的 Changelog 记录。

### 2026-08-29

- [#75](https://github.com/Waldo0926/monash-hub/pull/75) Describe the half of the site the README never mentioned / 补全 README 中遗漏的核心功能说明。
- [#74](https://github.com/Waldo0926/monash-hub/pull/74) Do not compose a name around a full stop / 遇到完整句号时不再错误拼接课程名称。
- [#73](https://github.com/Waldo0926/monash-hub/pull/73) Put the brand blue back in the footer mark / 恢复页脚标志的品牌蓝色。
- [#72](https://github.com/Waldo0926/monash-hub/pull/72) Point the footer at the WeChat account, and sign it / 在页脚加入微信公众号说明和作者署名。
- [#71](https://github.com/Waldo0926/monash-hub/pull/71) Finish the degree and title composition / 完善学位名称与课程名称的组合翻译。
- [#70](https://github.com/Waldo0926/monash-hub/pull/70) Build a degree's name instead of translating it / 按中文语序组合学位名称，不再整句直译。
- [#69](https://github.com/Waldo0926/monash-hub/pull/69) A unit code is a request for the unit / 输入课程代码时直接展示对应课程答案。
- [#68](https://github.com/Waldo0926/monash-hub/pull/68) Stop a narrow pass from deleting a wide one / 防止局部翻译修正覆盖更完整的已有结果。
- [#67](https://github.com/Waldo0926/monash-hub/pull/67) Complete mobile navigation and clarify the home page / 补全手机导航，并明确首页主要与次要功能层级。
- [#66](https://github.com/Waldo0926/monash-hub/pull/66) Apply curated translations on every deploy / 每次部署时自动应用人工校对翻译。
- [#65](https://github.com/Waldo0926/monash-hub/pull/65) Fix long degree cards and add a bilingual PR template / 修复长学位卡片被挤成逐字竖排的问题，并新增中英文 PR 模板。
- [#64](https://github.com/Waldo0926/monash-hub/pull/64) Let people sign in with Google / 新增 Google 登录（尚未合并，需配置 OAuth 客户端后才会显示）。
- [#63](https://github.com/Waldo0926/monash-hub/pull/63) Count the units a free elective part is actually free to count / 让自由选修部分正确计算未被其他要求占用的课程。
- [#62](https://github.com/Waldo0926/monash-hub/pull/62) Blue header, black footer, and a mark that is not a monogram / 更新蓝色页眉、黑色页脚及新的品牌标志。
- [#61](https://github.com/Waldo0926/monash-hub/pull/61) Give someone a page of their own / 新增个人主页及相关账户展示。
- [#60](https://github.com/Waldo0926/monash-hub/pull/60) Credit a specialisation to the part that asks for one, and stop computers having buildings / 将专精方向计入正确的学位要求，并修正线上课程被误标为实体地点的问题。
- [#59](https://github.com/Waldo0926/monash-hub/pull/59) Screenshot import, the browser-translation note, and room for Chinese to breathe / 新增成绩截图导入、浏览器翻译提示，并改善中文界面排版空间。
- [#58](https://github.com/Waldo0926/monash-hub/pull/58) Let a Chinese query find something / 让中文关键词可以找到对应的英文官方内容及中文索引。
- [#57](https://github.com/Waldo0926/monash-hub/pull/57) A WAM and GPA calculator, and one row for the planner's filters / 新增 WAM/GPA 计算器，并整理选课规划器筛选栏。
- [#56](https://github.com/Waldo0926/monash-hub/pull/56) A hand-written paragraph was never being read / 修复人工翻译段落未被读取的问题。
- [#55](https://github.com/Waldo0926/monash-hub/pull/55) Let the hand-written sentence win / 让人工翻译句子优先于机器翻译结果。
- [#54](https://github.com/Waldo0926/monash-hub/pull/54) Anonymous posts, threaded replies, and a like button that works / 新增匿名发帖、嵌套回复，并修复点赞功能。
- [#53](https://github.com/Waldo0926/monash-hub/pull/53) Keep the nesting in a requisite rule / 保留先修规则的嵌套结构，避免复杂条件被错误扁平化。
- [#52](https://github.com/Waldo0926/monash-hub/pull/52) Fix the headings the full pass exposed / 修复完整翻译流程暴露出的标题问题。
- [#51](https://github.com/Waldo0926/monash-hub/pull/51) Refetch when the controls change / 在筛选条件变化时重新获取对应数据。

### 2026-08-28

- [#50](https://github.com/Waldo0926/monash-hub/pull/50) Pin the words a degree structure uses for itself / 固定学位结构中的关键术语，避免机器误译。
- [#49](https://github.com/Waldo0926/monash-hub/pull/49) Translate what the page shows, not what it stores / 只翻译页面显示值，不改动数据库中的官方原始值。
- [#48](https://github.com/Waldo0926/monash-hub/pull/48) Add the course map, and check it against the Handbook / 新增学位课程地图，并依据 Handbook 校验结构。
- [#47](https://github.com/Waldo0926/monash-hub/pull/47) Show a degree, in Chinese, marked for your campus / 以中文展示学位结构，并标明课程是否在所选校区开设。
- [#46](https://github.com/Waldo0926/monash-hub/pull/46) Widen `aqf_level`: a double degree carries two of them / 扩展 `aqf_level` 字段以支持双学位的两个 AQF 等级。
- [#45](https://github.com/Waldo0926/monash-hub/pull/45) Crawl what a degree is made of / 抓取并保存学位组成、要求组和专业方向。
- [#44](https://github.com/Waldo0926/monash-hub/pull/44) Write out the unit titles the machine cannot do / 为机器无法可靠处理的课程名称提供人工译文。
- [#43](https://github.com/Waldo0926/monash-hub/pull/43) Draw the prerequisite graph, scoped to a campus / 新增按校区筛选的先修课程关系图。
- [#42](https://github.com/Waldo0926/monash-hub/pull/42) Pin a term in the plural, not only in the singular / 让术语表同时保护单数和复数形式。
- [#41](https://github.com/Waldo0926/monash-hub/pull/41) Make a grade a whole value, not a word inside a sentence / 将成绩等级作为完整字段处理，避免被当成句中普通单词翻译。
- [#40](https://github.com/Waldo0926/monash-hub/pull/40) Scope the guides by category, fix credit, and close the blank-line gaps / 按类别限定指南搜索，修正学分显示并清理多余空行。
- [#39](https://github.com/Waldo0926/monash-hub/pull/39) Put the Malaysia systems in their own column, beside the others / 将马来西亚校区系统入口整理为独立页脚栏。
- [#38](https://github.com/Waldo0926/monash-hub/pull/38) Reject a mask the model repeated instead of copying / 拒绝机器重复占位符而未正确还原术语的翻译结果。

### 2026-08-27

- [#37](https://github.com/Waldo0926/monash-hub/pull/37) Give the footer columns the widths they each need / 根据内容为页脚各栏分配合适宽度。
- [#36](https://github.com/Waldo0926/monash-hub/pull/36) Find a unit by part of its code, and line the footer up / 支持按部分课程代码搜索，并对齐页脚布局。
- [#35](https://github.com/Waldo0926/monash-hub/pull/35) Let every grid column shrink below its content / 允许网格列缩小到内容最小宽度以下，防止页面横向溢出。
- [#34](https://github.com/Waldo0926/monash-hub/pull/34) Stop the page scrolling sideways, and scope the visa answers / 修复移动端横向滚动，并限制签证答案的适用范围。
- [#33](https://github.com/Waldo0926/monash-hub/pull/33) Malaysia pages translated, and the systems students log into / 翻译马来西亚校区页面，并加入学生常用系统入口。
- [#32](https://github.com/Waldo0926/monash-hub/pull/32) Put the campus migration back on the end of the chain / 修正校区数据库迁移的依赖顺序。
- [#31](https://github.com/Waldo0926/monash-hub/pull/31) Say which campus a guide page is for / 在指南页面明确标注适用校区。
- [#30](https://github.com/Waldo0926/monash-hub/pull/30) Give the Mamo Guide page its logo / 为马莫指南页面加入品牌标志。
- [#29](https://github.com/Waldo0926/monash-hub/pull/29) Every guide page written by a person / 为所有指南页面提供人工撰写的中文内容。
- [#28](https://github.com/Waldo0926/monash-hub/pull/28) Hand-written Chinese for the guides, and the Mamo Guide page / 为指南及马莫指南页面加入人工中文翻译。
- [#25](https://github.com/Waldo0926/monash-hub/pull/25) Full Chinese on the Chinese site, and a unit filter that means what it says / 完善中文站内容，并修复课程筛选条件与界面文字不一致的问题。

### 2026-08-26

- [#27](https://github.com/Waldo0926/monash-hub/pull/27) Add the production site link / 在 README 中加入生产网站链接。
- [#26](https://github.com/Waldo0926/monash-hub/pull/26) Add a multilingual user README / 新增面向用户的中、英、日、韩多语言 README。

### 2026-08-24

- [#24](https://github.com/Waldo0926/monash-hub/pull/24) Do not let the model sign its work with the name of a language / 清理机器翻译意外附加的语言名称。
- [#23](https://github.com/Waldo0926/monash-hub/pull/23) Keep the university's own name, and every date, out of the model's hands / 保护大学专名和日期，不交由机器翻译。
- [#22](https://github.com/Waldo0926/monash-hub/pull/22) Write the sentences the machine is not allowed to guess at / 为禁止机器猜测的关键句子提供人工译文。
- [#21](https://github.com/Waldo0926/monash-hub/pull/21) Only let a costly term hold a sentence back / 仅让真正影响学费或学业决定的术语阻止自动翻译。
- [#20](https://github.com/Waldo0926/monash-hub/pull/20) Stop the tidying from closing a paragraph break / 防止翻译清理过程吞掉段落换行。
- [#19](https://github.com/Waldo0926/monash-hub/pull/19) Tidy a string that was all terms and no translation / 正确处理完全由受保护术语组成的文本。
- [#18](https://github.com/Waldo0926/monash-hub/pull/18) Give the translation pass the cores, and take the sharding back out / 让翻译任务使用多核并移除不合适的分片方案。
- [#17](https://github.com/Waldo0926/monash-hub/pull/17) Let the units pass be split across several processes / 支持把课程翻译任务分配到多个进程。
- [#16](https://github.com/Waldo0926/monash-hub/pull/16) Full Chinese on the guide pages, with the codes left alone / 完整翻译指南页面，同时保持课程代码等标识不变。

### 2026-08-23

- [#15](https://github.com/Waldo0926/monash-hub/pull/15) Make switching to English actually show English / 修复切换到英文后仍显示中文内容的问题。
- [#14](https://github.com/Waldo0926/monash-hub/pull/14) Stop showing students the CMS's own comments / 过滤 CMS 内部注释，避免向学生展示维护信息。
- [#13](https://github.com/Waldo0926/monash-hub/pull/13) Say census date the way the reviewed translations already say it / 统一 census date 的人工审核中文译法。
- [#12](https://github.com/Waldo0926/monash-hub/pull/12) Translate the content, with the terms that matter taken off the machine / 在关键术语保护机制下翻译官方内容。
- [#11](https://github.com/Waldo0926/monash-hub/pull/11) Machine-translate official content under a protected glossary / 尝试在术语保护下机器翻译官方内容；此 PR 已关闭且未合并，由 #12 取代。
- [#10](https://github.com/Waldo0926/monash-hub/pull/10) Chinese content, readable guide pages, and an email that always arrives / 加入中文内容和结构化指南页，并修复注册邮件静默不发送的问题。
- [#9](https://github.com/Waldo0926/monash-hub/pull/9) Stop the home page and footer leaving half the width empty / 重排首页和页脚，消除大面积空白并完善社区空状态。
- [#8](https://github.com/Waldo0926/monash-hub/pull/8) Stop `deploy.sh` sourcing `.env` as a shell script / 避免部署脚本把 Compose `.env` 当作 Shell 脚本执行。
- [#7](https://github.com/Waldo0926/monash-hub/pull/7) Verified accounts, answer notifications, and four interface languages / 新增邮箱验证与密码恢复、回答通知、四语言界面及并发计数修复。
- [#6](https://github.com/Waldo0926/monash-hub/pull/6) Crawl every 2026 unit, not just the twenty fixtures / 将 Handbook 抓取从 20 个测试课程扩展到全部 2026 课程。
- [#5](https://github.com/Waldo0926/monash-hub/pull/5) Key API fetches by path so the SSR payload reaches the client / 统一 SSR 与浏览器的 API 缓存键，修复 hydration 丢失数据。
- [#4](https://github.com/Waldo0926/monash-hub/pull/4) Render “last checked” in UTC so the server and browser agree / 使用 UTC 渲染最后检查日期，避免服务端与浏览器 hydration 不一致。
- [#3](https://github.com/Waldo0926/monash-hub/pull/3) Resolve the search answer during SSR so hydration keeps the results / 在 SSR 阶段获取搜索答案，避免 hydration 后结果消失。
- [#2](https://github.com/Waldo0926/monash-hub/pull/2) Correct what the first production deploy exposed / 修复首次生产部署暴露的 nginx、证书、sitemap 和部署文档问题。
- [#1](https://github.com/Waldo0926/monash-hub/pull/1) Resolve the frontend lockfile so `npm ci` can install it / 修复前端 lockfile，使 CI 和 Docker 构建可以正常执行 `npm ci`。

### Foundation / 初始版本

- `81173a4` Stage 0 foundation: Handbook parser, official knowledge seed, zero-AI QA, and community / 建立 Handbook 解析器、官方知识种子、零 AI 问答和学生社区的项目基础。
