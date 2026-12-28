/**
 * The four free study tools, written up in full.
 *
 * The facts come from docs.sxwen.com (repo Waldo0926/monash-tools-docs), which
 * also holds the step by step guides. When a tool changes there, change it here.
 * The units, marks and dates in the sample answers are made up.
 */
import type { Tint } from '~/composables/useSiteTools'

export interface Text { zh: string; en: string }
export interface Point { title: Text; text: Text }
export interface Shot extends Point { zh: string; en: string; width: number; height: number }
export interface SampleAnswer { chip: Text; question: Text; lead: Text; rows: { text: Text; source: Text }[]; note: Text }
export interface ToolAction { kind: 'open' | 'copy'; label: Text; value: Text }

export interface StudyTool {
  slug: 'study-kit' | 'attendance' | 'ed-web' | 'wechat-bot'
  icon: string
  tint: Tint
  name: Text
  tagline: Text
  summary: Text
  /** A few words, for the small cards on the home page. */
  hint: Text
  facts: Text[]
  actions: ToolAction[]
  /** Shows the WeChat account's QR code beside the introduction. */
  qr?: boolean
  answers?: SampleAnswer[]
  asks?: { title: Text; items: Point[] }[]
  shots?: Shot[]
  features: Point[]
  steps: Point[]
  needs: Point[]
  apps?: string[]
  limits: Point[]
  source?: string
}

const t = (zh: string, en: string): Text => ({ zh, en })
const p = (zh: string, en: string, zhText: string, enText: string): Point => ({ title: t(zh, en), text: t(zhText, enText) })
const row = (zh: string, en: string, zhFrom: string, enFrom: string) => ({ text: t(zh, en), source: t(zhFrom, enFrom) })
const link = (zh: string, en: string, url: string, enUrl = url): ToolAction => ({ kind: 'open', label: t(zh, en), value: t(url, enUrl) })

const DOCS = 'https://docs.sxwen.com'
export const docsUrl = (slug: string, zh: boolean) => `${DOCS}${zh ? '/zh-cn' : ''}/${slug ? `${slug}/` : ''}`

const STUDY_KIT: StudyTool = {
  slug: 'study-kit',
  icon: 'sparkles',
  tint: 'sky',
  name: t('Study Kit', 'Study Kit'),
  tagline: t('让电脑上的AI直接读你的Moodle和Ed', 'Let the AI on your computer read your Moodle and Ed'),
  summary: t('问AI这周要交什么、哪页讲了什么', 'Ask your AI what is due and which slide covers a topic'),
  hint: t('AI读你的Moodle和Ed', 'AI for your Moodle and Ed'),
  facts: [t('免费开源', 'Free and open source'), t('Windows、macOS、Linux', 'Windows, macOS, Linux'), t('手机也能问', 'Works from a phone')],
  actions: [{
    kind: 'copy',
    label: t('复制安装的话，发给AI', 'Copy the install message for your AI'),
    value: t(`帮我安装 Monash Study Kit，步骤在这里：${DOCS}/agents/study-kit.md`, `Install Monash Study Kit for me. The steps are here: ${DOCS}/agents/study-kit.md`)
  }],
  answers: [
    {
      chip: t('作业要求', 'Assignment'),
      question: t('Assignment 2的要求和评分标准是什么？', 'What does Assignment 2 ask for, and how is it marked?'),
      lead: t('我读了作业说明、评分细则和Ed上老师的回复：', 'From the brief, the rubric and staff replies on Ed:'),
      rows: [
        row('交一份报告PDF和代码压缩包', 'Submit a report PDF and a zip of your code', '作业说明', 'Brief'),
        row('正确性40%、代码30%、报告30%', 'Correctness 40%, code 30%, report 30%', '评分细则', 'Rubric'),
        row('截止改到第12周周五23:55', 'Due date moved to Friday of week 12, 11:55 pm', 'Ed老师', 'Ed, staff'),
        row('参考文献和附录不算字数', 'References and appendix do not count', 'Ed助教', 'Ed, tutor')
      ],
      note: t('两边说法不一致时都会列出来，建议你去问老师', 'If two sources disagree it lists both and suggests asking staff')
    },
    {
      chip: t('找知识点', 'Find a topic'),
      question: t('回归分析是哪周讲的？在讲义第几页？', 'Which week covered regression, and which page?'),
      lead: t('ETW1001第10周讲的：', 'ETW1001, week 10:'),
      rows: [
        row('讲义第12到18页', 'Lecture slides, pages 12 to 18', '讲义', 'Slides'),
        row('第3题就是练这个', 'Question 3 practises it', 'Tutorial', 'Tutorial'),
        row('23:15开始讲例题', 'Worked example starts at 23:15', '录播', 'Recording')
      ],
      note: t('录播要先转成字幕才搜得到，这一步可选', 'Recordings need a transcript first, which is optional')
    },
    {
      chip: t('Ed新回复', 'New on Ed'),
      question: t('老师和助教在Ed上补充了什么？', 'What have staff added on Ed?'),
      lead: t('这周FIT2102有3条新回复：', 'FIT2102 has 3 new replies this week:'),
      rows: [
        row('Assignment 2可以用自带的测试文件', 'You can use the supplied tests for Assignment 2', '老师', 'Lecturer'),
        row('报告里的图可以手画拍照', 'Hand-drawn figures are fine in the report', '助教', 'Tutor'),
        row('第11周的workshop改到线上', 'The week 11 workshop is now online', '老师', 'Lecturer')
      ],
      note: t('同学的回答也会列出来，只当线索', 'Student answers are listed too, as leads only')
    },
    {
      chip: t('OnTrack', 'OnTrack'),
      question: t('我FIT2115的OnTrack任务做到哪了？', 'Where am I with my FIT2115 OnTrack tasks?'),
      lead: t('FIT2115在OnTrack上：', 'FIT2115 on OnTrack:'),
      rows: [
        row('1.1P已完成', '1.1P is done', 'Complete', 'Complete'),
        row('2.1P要改了再交，1条未读评论', '2.1P needs a resubmission, 1 unread comment', 'Resubmit', 'Resubmit'),
        row('3.1P还没开始，周五截止', '3.1P not started, due Friday', 'Not Started', 'Not Started')
      ],
      note: t('任务书PDF也能转成文字读给你', 'It can read the task sheet PDF to you as well')
    }
  ],
  asks: [
    {
      title: t('这周要做什么', 'This week'),
      items: [
        p('这周我有什么要做的？', 'What do I need to do this week?', '截止日期、可能漏交的、没做完的lesson', 'Deadlines, possibly missed work, unfinished lessons'),
        p('我有没有漏交什么作业？', 'Did I forget to submit something?', '查每份作业的提交状态', 'Checks the status of each assignment'),
        p('这周我的课有什么变化？', 'What changed in my units this week?', '新文件、改了的截止时间、老师回复', 'New files, moved deadlines, staff replies'),
        p('接下来两周有什么要交？', 'What is due in the next two weeks?', 'Moodle登录过期了也能查', 'Works even when the Moodle login has expired')
      ]
    },
    {
      title: t('课件和复习', 'Course files and revision'),
      items: [
        p('哪一周讲了monad？第几页？', 'Which week covered monads, on which page?', '搜课件、Ed lesson和录播字幕', 'Searches slides, Ed lessons and transcripts'),
        p('带我过一遍第3周的pre-class', 'Walk me through the week 3 pre-class', '正文、阅读、PDF和测验题按顺序来', 'Text, readings, PDFs and quiz questions in order'),
        p('用第3周的测验题考考我', 'Quiz me on week 3', '一题一题来，做完讲解', 'One question at a time, then explains'),
        p('把整门课的资料打包给我', 'Zip up all my unit materials', '按周整理好，存到电脑上', 'Sorted by week and saved to your computer')
      ]
    },
    {
      title: t('Ed论坛', 'Ed forum'),
      items: [
        p('Ed上有什么新消息？', 'What is new on Ed?', '上次看过之后的新帖和新回复', 'Posts and replies since you last looked'),
        p('我上次问的问题有人回了吗？', 'Has anyone answered my question?', '你发的和关注的帖子', 'Threads you posted or follow'),
        p('有没有人问过A1能不能用lodash？', 'Has anyone asked if A1 allows lodash?', '搜帖子，读完整的回复', 'Searches threads and reads the full replies')
      ]
    },
    {
      title: t('成绩和反馈', 'Marks and feedback'),
      items: [
        p('我ECW1101现在成绩多少？', 'What is my grade in ECW1101 so far?', '总分、每项得分和反馈', 'Total, each item and its feedback'),
        p('对照老师评语，看看A1哪里扣分', 'Go through the marker\'s comments on A1', '读你交的作业和完整反馈', 'Reads your submission and the full feedback'),
        p('最近有什么公告？', 'Any recent announcements?', 'Moodle公告和私信，只读', 'Moodle announcements and messages, read only')
      ]
    },
    {
      title: t('课表与成绩，可选', 'Classes and results, optional'),
      items: [
        p('打开我的Monash', 'Open My study', '把下一节课、本周课表、作业、考试、WAM、GPA和CGPA放在一页', 'Puts next class, weekly classes, assignments, exams, WAM, GPA and CGPA on one page'),
        p('这周我有哪些课？', 'What classes do I have this week?', '从Allocate+读每周课表、教室和老师，跨年时两年一起读', 'Reads weekly classes, rooms and teachers from Allocate+, across both years around New Year'),
        p('我的WAM和GPA是多少？', 'What is my WAM and GPA?', '从WES读每门课成绩并算出WAM、GPA和CGPA', 'Reads your WES results and calculates WAM, GPA and CGPA')
      ]
    },
    {
      title: t('学校邮箱，可选', 'School mail, optional'),
      items: [
        p('邮箱里有什么要处理的？', 'Anything in my school mail to deal with?', '最近没读的邮件，推广已经去掉', 'Recent unread mail without the promotions'),
        p('找一下交换申请的邮件', 'Find the emails about my exchange', '整个对话和附件里的文字都能读', 'Reads whole threads and text in attachments'),
        p('帮我起草一封延期申请', 'Draft an extension request', '先给你看草稿，你确认了才创建', 'Shows you the draft before creating it')
      ]
    },
    {
      title: t('考勤，可选，马来西亚校区', 'Attendance, optional, Malaysia campus'),
      items: [
        p('这周还有哪节课没签到？', 'Which classes have I not checked in to?', '读考勤网站上的签到状态', 'Reads your status on the attendance site'),
        p('今天lab的签到码是多少？', 'What is the code for today\'s lab?', '从Moodle、Ed和邮件里找，标出处', 'Looks in Moodle, Ed and mail, with the source')
      ]
    }
  ],
  shots: [
    { ...p('我的Monash', 'My study', '课表、作业、考试、成绩和CGPA放在一页，可切换浅色或深色', 'Classes, assignments, exams, results and CGPA on one page, with light and dark modes'), zh: '/img/tools/kit-my-zh.webp', en: '/img/tools/kit-my-en.webp', width: 1000, height: 1241 },
    { ...p('本周待办', 'This week', '截止日期、可能漏交的和没做的lesson', 'Deadlines, possibly missed work and lessons not started'), zh: '/img/tools/kit-todo-zh.webp', en: '/img/tools/kit-todo-en.webp', width: 1000, height: 1289 },
    { ...p('Lesson进度', 'Lesson progress', '每周做完几个，没做的可以直接点', 'How many are done each week, with a button on the rest'), zh: '/img/tools/kit-progress-zh.webp', en: '/img/tools/kit-progress-en.webp', width: 1000, height: 596 },
    { ...p('测验练习', 'Quiz practice', '选好答案，交给AI讲解，不会提交到Ed', 'Pick answers and let the AI explain, nothing goes to Ed'), zh: '/img/tools/kit-quiz-zh.webp', en: '/img/tools/kit-quiz-en.webp', width: 1000, height: 596 }
  ],
  features: [
    p('我的Monash和课表成绩，可选', 'My study, Allocate+ and WES, optional', '只读同步Allocate+每周课表（跨年时两年一起读）和WES成绩，用一页汇总下一节课、作业、考试、WAM、GPA和CGPA，只存在本机，不对远程客户端开放', 'Read only sync for Allocate+ classes (both years around New Year) and WES results, shown with assignments and exams on one page. Stays on your computer and is not exposed to remote clients.'),
    p('整门课打包', 'Export a whole unit', 'Moodle文件、作业说明、Ed Lessons和课程里链接的Google文件放进一个包，存成PDF或Markdown。没下载到的会列在索引里，你交的作业、成绩和邮件不会放进去', 'Moodle files, assignment briefs, Ed Lessons and linked Google files go into one package, as PDF or Markdown. Anything it could not download is listed. Your submissions, marks and mail are left out.'),
    p('不用反复登录Moodle', 'Stay signed in to Moodle', 'Moodle闲置4小时就会退出。打开后台续期后，电脑每20分钟续一次，关了AI软件也不掉线', 'Moodle signs you out after 4 idle hours. With background renewal on, your computer renews it every 20 minutes, even with the AI app closed.'),
    p('录播转成字幕，可选', 'Recording transcripts, optional', '把YouTube和Zoom录播转成带时间的字幕，就能搜到老师上课讲了什么。两小时的Zoom录播，普通笔记本要转二三十分钟', 'Turns YouTube and Zoom recordings into timed transcripts you can search. A two hour Zoom recording takes 20 to 30 minutes on an ordinary laptop.'),
    p('查OnTrack任务，可选', 'OnTrack tasks, optional', '看每个任务的状态、截止日期和未读评论，也会并进本周待办。AI不能替你交作业文件。这部分还没在真实账号上完整测过', 'Shows the status, due date and unread comments of each task, and adds them to your week. The AI cannot submit files. Not fully tested on a real account yet.'),
    p('学校邮箱，可选', 'School mail, optional', '离线搜邮件、读附件、起草回复。发送前一定先给你看完整内容，也可以设成只读', 'Search mail offline, read attachments and draft replies. You always see the full message before it is sent, or you can connect it as read only.'),
    p('考勤和签到码，可选', 'Attendance, optional', '看哪节课还没签到，找老师发的签到码。你说自己到课了它才会准备签到，提交前要你确认。提交这一步还没在真实账号上测过', 'Shows classes you have not checked in to and finds the codes staff posted. It prepares a check-in only after you say you attended, and you confirm it. Submitting has not been tested on a real account yet.'),
    p('不用AI也能用', 'Works without an AI app', '同步下来的课件可以在自己电脑的浏览器里翻和下载，也能在终端里查截止日期、成绩和Ed', 'Browse and download synced files in your own browser, or check deadlines, marks and Ed in the terminal.'),
    p('自动同步和更新提醒', 'Syncs by itself', 'AI软件开着的时候，每小时同步一次Moodle和Ed。有新版本时会告诉你更新了什么', 'While the AI app is open it syncs Moodle and Ed every hour, and tells you what changed when there is a new version.')
  ],
  steps: [
    p('把安装的话发给AI', 'Send the install message to your AI', '能跑命令的AI会帮你装好，也可以自己用一条命令装', 'An AI app that can run commands installs it, or run one command yourself'),
    p('登录Moodle，用Ed的再贴令牌', 'Sign in to Moodle and paste your Ed token', '登录窗口在你自己的电脑上打开，课不用Ed就跳过', 'The login window opens on your own computer. Skip Ed if your units do not use it'),
    p('像聊天一样直接问', 'Ask in your own words', '先试一句：这周我有什么要交的？', 'Try this first: what is due this week?')
  ],
  needs: [
    p('电脑', 'Computer', 'Windows、macOS或Linux', 'Windows, macOS or Linux'),
    p('浏览器', 'Browser', 'Chrome、Edge或Brave，用来登录Moodle', 'Chrome, Edge or Brave, for the Moodle login'),
    p('手机', 'Phone', '电脑开着远程模式，用ChatGPT或Claude App来问', 'Turn on remote mode on the computer, then ask in the ChatGPT or Claude app'),
    p('账号', 'Account', 'Monash账号', 'Your Monash account')
  ],
  apps: ['Claude Desktop', 'Claude Code', 'ChatGPT', 'Codex', 'Cursor', 'VS Code', 'Windsurf', 'Gemini CLI', 'Hermes'],
  limits: [
    p('对Moodle和Ed只读', 'Read only on Moodle and Ed', '不会交作业、做测验，也不会在Ed上发帖', 'It never submits work, attempts quizzes or posts on Ed'),
    p('资料留在自己电脑里', 'Your files stay on your computer', '不存密码。你提问时查到的内容，会发给你用的那个AI', 'No password is stored. What it finds for a question is sent to the AI app you use'),
    p('可以删干净', 'Easy to remove', '一条命令卸载，会问你要不要把数据一起删掉', 'One command uninstalls it and asks whether to delete the data too')
  ],
  source: 'https://github.com/Waldo0926/monash-study-kit'
}

const ATTENDANCE: StudyTool = {
  slug: 'attendance',
  icon: 'check',
  tint: 'peach',
  name: t('签到助手', 'Attendance Helper'),
  tagline: t('本周的签到码聚到一页，核对后再提交', 'This week\'s attendance codes on one page, checked before you submit'),
  summary: t('找齐本周的签到码，只提交你确认的课', 'Finds this week\'s codes and submits only what you confirm'),
  hint: t('找齐本周的签到码', 'Finds this week\'s codes'),
  facts: [t('免费开源', 'Free and open source'), t('电脑上的Chrome', 'Chrome on a computer'), t('设置约2分钟', 'About 2 minutes to set up')],
  actions: [link('去Chrome商店安装', 'Get it from the Chrome Web Store', 'https://chromewebstore.google.com/detail/monash-attendance-helper/mnbkcmgkjmfngcifndchaidndhdfafcd'), link('打不开商店，下载安装包', 'Install from a zip instead', `${DOCS}/zh-cn/attendance/install/`, `${DOCS}/attendance/install/`)],
  shots: [
    { ...p('点图标看找到几个', 'See how many were found', '弹窗里写着本周找到几个签到码', 'The popup shows how many codes it has this week'), zh: '/img/tools/attendance-popup.webp', en: '/img/tools/attendance-popup.webp', width: 844, height: 462 },
    { ...p('逐节核对再提交', 'Check each class, then submit', '勾选真正上过的课，再勾选声明才能提交', 'Tick the classes you attended and the declaration first'), zh: '/img/tools/attendance-confirm.webp', en: '/img/tools/attendance-confirm.webp', width: 1200, height: 958 }
  ],
  features: [
    p('一次找齐签到码', 'Finds the codes for you', '依次找Gmail、Ed和Moodle，每周板块、签到活动和Word文件都会看', 'Looks through Gmail, Ed and Moodle, including week sections, attendance activities and Word files'),
    p('截图里的码也能认', 'Reads codes in screenshots', '文字识别在你自己的电脑上完成，拿不准的会标成需核对', 'Text recognition runs on your computer, and unclear codes are marked for review'),
    p('每节课标好状态', 'A status for every class', '已完成、未开始、高可信、需核对、未找到，也注明是本周还是上周', 'Completed, not started, high confidence, needs review or not found, for this week or last week'),
    p('到点提醒', 'Reminders', '在你选的时间直接打开确认页，不用自己记着', 'Opens the confirm page at the times you choose'),
    p('提交后再核对一遍', 'Checks again after submitting', '逐节填码提交，再回去确认真的显示完成，没成功的留给你手动输入', 'Submits class by class, then confirms each one shows as completed. Any that failed are left for you'),
    p('导出整学期记录', 'Semester history', '担心之前漏签时，从第1周扫到今天，存成表格', 'If you think you missed one, it scans from week 1 to today and saves a spreadsheet')
  ],
  steps: [
    p('安装扩展', 'Install the extension', '装好后把它固定到Chrome工具栏', 'Then pin it to the Chrome toolbar'),
    p('登录学校账号', 'Sign in to your accounts', '在同一个Chrome里登录Attendance、Gmail和Moodle，用Ed的也登录Ed', 'Attendance, Gmail and Moodle in the same Chrome, plus Ed if you use it'),
    p('填第1周的周一，开始找码', 'Set the Monday of week 1 and scan', '在设置里选好提醒时间，点保存后立即测试', 'Choose reminder times in Settings, then save and test')
  ],
  needs: [
    p('适合谁', 'Who it is for', '用attendance.monash.edu.my签到的同学', 'Students who check in at attendance.monash.edu.my'),
    p('浏览器', 'Browser', '电脑上的Chrome，Windows、macOS、Linux都行', 'Chrome on Windows, macOS or Linux'),
    p('手机', 'Phone', '手机上的Chrome装不了扩展', 'Chrome on a phone cannot install extensions')
  ],
  limits: [
    p('不会自动签到', 'Not an auto check-in bot', '只给真正上过的课签到，已完成和还没开始的课不能提交', 'Only for classes you attended. Completed and future classes cannot be submitted'),
    p('没有服务器', 'No server', '没有账号、统计和广告，记录都在你的Chrome里，删掉扩展就一起删除', 'No account, analytics or ads. Everything stays in Chrome and goes when you remove the extension'),
    p('有些码可能找不到', 'It can miss a code', '不读PDF里的签到码，补交一般只能在一周左右内', 'It does not read codes in PDFs. Late check-in usually closes after about a week')
  ],
  source: 'https://github.com/Waldo0926/monash-attendance-reminder'
}

const ED_WEB: StudyTool = {
  slug: 'ed-web',
  icon: 'page',
  tint: 'pink',
  name: t('Ed Web', 'Ed Web'),
  tagline: t('更快地看和搜Ed论坛，课件一键打包', 'Read and search Ed faster, and download a whole unit\'s files'),
  summary: t('每条帖子提一句重点，还能把整门课的课件打包', 'A one line takeaway for each post, and one zip of the lesson files'),
  hint: t('更快地看和搜Ed', 'A faster way to read Ed'),
  facts: [t('免费开源', 'Free and open source'), t('不用安装', 'Nothing to install'), t('电脑浏览器', 'Desktop browsers')],
  actions: [link('打开Ed Web', 'Open Ed Web', 'https://monashed.secureview.tech/app/'), link('备用网址', 'Mirror', 'https://waldo0926.github.io/ed-web/')],
  shots: [
    { ...p('帖子', 'Threads', '每条下面写着老师怎么答', 'Each post shows what staff answered'), zh: '/img/tools/ed-threads.webp', en: '/img/tools/ed-threads.webp', width: 1200, height: 769 },
    { ...p('课程内容', 'Lessons', '按周看进度、截止时间和附件', 'Progress, due dates and files by week'), zh: '/img/tools/ed-lessons.webp', en: '/img/tools/ed-lessons.webp', width: 1200, height: 769 }
  ],
  features: [
    p('一眼看到老师怎么答', 'See the staff answer at once', '每条帖子取一句重点，分清是老师答还是同学答。按规则提取，不用AI', 'Each post shows one line and says whether staff or a student wrote it. It follows fixed rules, no AI'),
    p('搜索和筛选', 'Search and filter', '帖子和回复一起搜，可以只看公告、待解答、未读回复、我发的和收藏', 'Searches posts and replies. Filter by announcements, unanswered, unread, mine or starred'),
    p('只看有变化的', 'Only what changed', '刷新后标出新帖和多了几条回复', 'After a refresh, new posts and the number of new replies are marked'),
    p('重要变更会打标签', 'Tags for important changes', '截止延期、换时间换教室、出分和考试安排都有标签', 'Moved deadlines, time and room changes, grade releases and exam news'),
    p('一键打包课件', 'Download the unit\'s files', 'PDF、附件和链接按周编号，整理成一个压缩包', 'PDFs, attachments and links in one zip, numbered by week'),
    p('换电脑也能接着看', 'Move to another computer', '导出成JSON文件，在另一台电脑上载入', 'Export a JSON file and load it on the other computer')
  ],
  steps: [
    p('在电脑浏览器里打开Ed Web', 'Open Ed Web on a computer', '不用注册账号', 'No sign-up needed'),
    p('贴入自己的Ed令牌', 'Paste your Ed token', '在Ed的设置页创建，教程里有图', 'Create one on Ed\'s settings page, the guide shows how'),
    p('选好课程，开始抓取', 'Pick your units and fetch', '抓完就能搜索和筛选', 'Then search and filter')
  ],
  needs: [
    p('设备', 'Device', '电脑浏览器，手机屏幕太小，没有适配', 'A desktop browser. It is not made for phone screens'),
    p('账号', 'Account', '你自己的Ed令牌', 'Your own Ed token'),
    p('界面语言', 'Language', '中文', 'Chinese only')
  ],
  limits: [
    p('令牌关掉标签页就清除', 'The token goes when you close the tab', '它只发给Ed自己的接口', 'It is sent only to Ed itself'),
    p('帖子只存在你的浏览器里', 'Posts stay in your browser', '没有后端服务器，不会上传', 'There is no backend and nothing is uploaded'),
    p('令牌要保管好', 'Look after your token', '它能做你账号能做的事，用完可以在Ed设置页删掉', 'It can do anything your account can. Delete it on Ed\'s settings page when you are done')
  ],
  source: 'https://github.com/Waldo0926/ed-web'
}

const WECHAT_BOT: StudyTool = {
  slug: 'wechat-bot',
  icon: 'chat',
  tint: 'lime',
  name: t('公众号问答', 'WeChat Q&A bot'),
  tagline: t('在微信里用中文提问，答案附官网链接', 'Ask in Chinese on WeChat and get the official link with the answer'),
  summary: t('给马莫百科公众号发消息，问选课、学费和签证', 'Message the 马莫百科 account about units, fees and visas'),
  hint: t('微信里问选课和签证', 'Ask on WeChat'),
  facts: [t('免费', 'Free'), t('不用安装', 'Nothing to install'), t('学生和家长都能用', 'For students and parents')],
  actions: [],
  qr: true,
  asks: [
    {
      title: t('学生常问', 'Students ask'),
      items: [
        p('FIT2115的先修课是什么', 'Requisites of FIT2115', '回答附Handbook链接', 'Answers with the Handbook link'),
        p('哪些选修课没有考试', 'Electives with no exam', '直接给你筛好条件的页面', 'Sends you the page with the filters set'),
        p('27S2什么时候退课截止', 'Withdrawal deadline for 27S2', '写清年份和学期会更准', 'Include the year and semester'),
        p('怎么申请special consideration', 'How to apply for special consideration', '附官网的申请页面', 'Links the official page')
      ]
    },
    {
      title: t('新生和家长常问', 'New students and parents ask'),
      items: [
        p('学费和服务税是多少', 'Tuition and service tax', '按公布的学费回答', 'From the published fees'),
        p('学生签证怎么办', 'Student pass', '附官方说明', 'With the official guide'),
        p('到了马来西亚先做什么', 'What to do after arriving', '落地报到的步骤', 'Steps for the first days'),
        p('入学分数和雅思要求', 'Entry scores and IELTS', '写明出处', 'With the source')
      ]
    }
  ],
  features: [
    p('只引用，不编', 'Quotes, never makes things up', '答案来自Handbook、官网、马莫百科文章和工具教程，AI摘的句子要和原文逐字对上才会发', 'Answers come from the Handbook, official pages, 马莫百科 articles and the tool guides, and any sentence an AI picks must match its source word for word'),
    p('不知道会直说', 'Says when it does not know', '正经问题会转给公众号作者，想直接找真人也可以发「转人工」加上你的问题，你下一次发消息时能收到回答', 'Real questions go to the account owner, or start with 转人工 followed by your question to reach them directly. You get the answer the next time you message'),
    p('群里也能问', 'Works in group chats', '在马莫百科交流群里@MonashGuide，加上你的问题', 'Mention @MonashGuide in a 马莫百科 group with your question'),
    p('会教你用这些工具', 'Helps with these tools', 'Study Kit、签到助手和Ed Web怎么装、怎么用、出错怎么办都能问', 'Ask how to install, use or fix Study Kit, Attendance Helper and Ed Web')
  ],
  steps: [
    p('扫码关注马莫百科', 'Follow 马莫百科', '也可以在微信里搜索公众号名字', 'Scan the code or search the name in WeChat'),
    p('像聊天一样发问题', 'Send your question', '简短具体的更准，带上课号更好', 'Short and specific works best, add the unit code'),
    p('点开链接确认', 'Open the link to confirm', '选课、签证和毕业以官网为准', 'For enrolment, visas and graduation the official page decides')
  ],
  needs: [
    p('设备', 'Device', '有微信就能用，手机电脑都行', 'Anything with WeChat'),
    p('语言', 'Language', '用中文提问', 'Ask in Chinese')
  ],
  limits: [
    p('由学生运营', 'Run by a student', '不是Monash University官方账号', 'Not an official Monash University account'),
    p('答不上的会转给作者', 'Unanswered questions are passed on', '别在消息里写密码和证件号', 'Do not send passwords or ID numbers')
  ]
}

export const STUDY_TOOLS: StudyTool[] = [STUDY_KIT, ATTENDANCE, ED_WEB, WECHAT_BOT]
export const findStudyTool = (slug: string) => STUDY_TOOLS.find(tool => tool.slug === slug)

/** "I want to ..." and the tool for it. */
export const TOOL_PICKS: { want: Text; slug: StudyTool['slug'] }[] = [
  { want: t('问AI要交什么、知识点在哪页', 'Ask an AI what is due or where a topic is covered'), slug: 'study-kit' },
  { want: t('对照老师评语看作业哪里扣分', 'See where I lost marks from the marker\'s comments'), slug: 'study-kit' },
  { want: t('把整门课的Moodle和Ed资料存下来', 'Save everything from a unit on Moodle and Ed'), slug: 'study-kit' },
  { want: t('不装软件，快速过一遍Ed论坛', 'Skim the Ed forum without installing anything'), slug: 'ed-web' },
  { want: t('找老师发的签到码', 'Find the attendance codes staff posted'), slug: 'attendance' },
  { want: t('用中文问学校政策，拿到官网链接', 'Ask about policies in Chinese and get the official link'), slug: 'wechat-bot' }
]
