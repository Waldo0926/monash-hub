"""Public read-only content snapshots shared with the China mainland site and mini program.

Served via ``/api/v1/public/mamo`` and ``/api/v1/public/parents`` so that
articles, rankings, entry highlights, living costs and official reference links
can be refreshed from this repository without republishing the WeChat Mini
Program binary.
"""
from __future__ import annotations

MAMO_PUBLIC_DATA: dict = {
    "updated": "2026-12-17",
    "account": {
        "name": "马莫百科",
        "region": "马来西亚",
        "channel": "马莫百科Waldo学长",
        "wechatId": "MonashGuide",
        "about": (
            "由马来西亚校区在读学生运营，专注分享新生申请、学分减免、选课学习、"
            "校园生活、国际交换及校园资讯等，内容结合个人真实经历与官方政策整理，"
            "希望帮你少走弯路、更快适应校园生活，欢迎关注、交流与咨询。"
        ),
    },
    "topics": [
        {"key": "all", "label": "全部"},
        {"key": "policy", "label": "政策制度"},
        {"key": "arrival", "label": "新生入学"},
        {"key": "visa", "label": "签证办理"},
        {"key": "exchange", "label": "国际交换"},
        {"key": "tools", "label": "实用系统"},
    ],
    "posts": [
        {
            "url": "https://mp.weixin.qq.com/s/FgNclgZffdhyWPR3fYLfuw",
            "date": "2026-12-17",
            "title": (
                "马莫百科｜学位证什么时候拿到？毕业新规细则："
                "不用申请，每月授予，附2027时间表"
            ),
            "topic": "policy",
            "topicLabel": "政策制度",
            "summary": "毕业4步、授予后一周拿电子证、2027各轮截止日期与三个校区典礼时间",
        },
        {
            "url": "https://mp.weixin.qq.com/s/DXwDRcdt0dtNzjMVlY0sgQ",
            "date": "2026-10-17",
            "title": "马莫百科｜重磅！毕业制度大改革：免申请、每月自动授予学位！",
            "topic": "policy",
            "topicLabel": "政策制度",
            "summary": "2026年12月起，毕业免申请、每月授予学位、先毕业再参加典礼",
        },
        {
            "url": "https://mp.weixin.qq.com/s/gUhzWBd5Q66N2rSf7auLnw",
            "date": "2026-09-01",
            "title": "马莫百科｜赴台必看：入台证申请条件、材料清单与完整办理指南",
            "topic": "visa",
            "topicLabel": "签证办理",
            "summary": "入台证申请条件、材料清单与完整办理流程",
        },
        {
            "url": "https://mp.weixin.qq.com/s/r_QD2P-dLUYyl0pQi2cgJw",
            "date": "2026-08-26",
            "title": "马莫同学专访｜在意大利上3周课、游玩欧洲6个国家后，我又踩了国际交换的坑",
            "topic": "exchange",
            "topicLabel": "国际交换",
            "summary": "意大利校区短期课程、欧洲旅行、真实花费与国际交换避坑经验",
        },
        {
            "url": "https://mp.weixin.qq.com/s/L_eLXcW_0MSQcpWlUCesTg",
            "date": "2026-08-17",
            "title": (
                "马莫百科｜学生签证快到期？续签完整指南："
                "时间、要求、SORS申请流程、EMGS节点及注意事项"
            ),
            "topic": "visa",
            "topicLabel": "签证办理",
            "summary": "续签时间窗口、SORS申请流程、EMGS审批节点与注意事项",
        },
        {
            "url": "https://mp.weixin.qq.com/s/gj3m9RCLm2GGcRa5a1lszQ",
            "date": "2026-08-06",
            "title": (
                "马莫百科｜想去海外交换？国际交换完整指南："
                "申请资格、时间线、选校志愿、学分与申请流程"
            ),
            "topic": "exchange",
            "topicLabel": "国际交换",
            "summary": "资格、选校、学分、费用与流程一站式整理",
        },
        {
            "url": "https://mp.weixin.qq.com/s/_E4j7ldLXni5RJLtgp_uwg",
            "date": "2026-07-27",
            "title": "马莫百科｜常用网站与系统指南：学习、选课、行政、支持",
            "topic": "tools",
            "topicLabel": "实用系统",
            "summary": "学生邮箱、学习平台、课程选课、课表系统与咨询支持",
        },
        {
            "url": "https://mp.weixin.qq.com/s/8TqQOmR9EMHwwtfFiHX-Dw",
            "date": "2026-07-20",
            "title": "马莫百科｜新生入境、报到、缴费、选课全流程指南",
            "topic": "arrival",
            "topicLabel": "新生入学",
            "summary": "入境指南、校园报到、缴费指南与选课排课",
        },
    ],
}

PARENTS_PUBLIC_DATA: dict = {
    "updated": "2026-12-06",
    "aboutFacts": [
        {"label": "建校年份", "value": "1998年"},
        {"label": "在校学生", "value": "约13,800人"},
        {"label": "生源分布", "value": "91个国家和地区"},
        {"label": "海外合作校", "value": "140所"},
    ],
    "degreePoints": [
        "马来西亚校区属于澳洲主校的直属海外校区，所有校区采用统一课程大纲与评分标准",
        "毕业证书写的是Monash University，不写Malaysia，由澳洲TEQSA质量保证并获马来西亚MQA认可",
        "回国可按中国教育部留学服务中心（中留服）规定办理国（境）外学历学位认证",
        "马来西亚校区具备自行审核课程资格，在马来西亚高教部SETARA评级中获评最高级Competitive",
    ],
    "rankings": [
        {"name": "QS世界大学排名", "year": "2027", "place": "第31位"},
        {"name": "U.S. News全球最佳大学排名", "year": "2026至2027", "place": "第38位"},
        {"name": "泰晤士高等教育世界大学排名（THE）", "year": "2027", "place": "第61位"},
        {"name": "软科世界大学学术排名（ARWU）", "year": "2026", "place": "第76位"},
    ],
    "subjectRankings": [
        {"name": "QS药学与药理学", "year": "2026", "place": "世界第2位"},
        {"name": "软科工商管理", "year": "2026", "place": "世界第11位"},
        {"name": "软科管理学", "year": "2026", "place": "世界第15位"},
    ],
    "ielts": [
        {"who": "大部分本科专业", "overall": "6.5", "each": "听力、阅读、写作、口语每项不低于6.0"},
        {
            "who": "人类营养学士",
            "overall": "6.5",
            "each": "听力、阅读不低于6.5，写作、口语不低于6.0",
        },
        {
            "who": "医学学士与医学博士",
            "overall": "7.0",
            "each": "听力、阅读、写作、口语每项不低于6.5",
        },
    ],
    "englishTests": [
        {
            "who": "大部分本科专业",
            "ieltsOverall": "6.5",
            "ieltsEach": "听、读、写、说每项不低于6.0",
            "pteOverall": "58",
            "pteEach": "听、读、写、说每项不低于50",
            "toeflOverall": "4（旧制79）",
            "toeflEach": "2026年1月21日起：听3、读3.5、写4.5、说3.5",
        },
        {
            "who": "人类营养学士",
            "ieltsOverall": "6.5",
            "ieltsEach": "听、读不低于6.5；写、说不低于6.0",
            "pteOverall": "58",
            "pteEach": "听、读不低于58；写、说不低于50",
            "toeflOverall": "4（旧制79）",
            "toeflEach": "2026年1月21日起：听4.5、读4、写4.5、说3.5",
        },
        {
            "who": "医学学士与医学博士",
            "ieltsOverall": "7.0",
            "ieltsEach": "听、读、写、说每项不低于6.5",
            "pteOverall": "65",
            "pteEach": "听、读、写、说每项不低于58",
            "toeflOverall": "4.5（旧制94）",
            "toeflEach": "2026年1月21日起：听4.5、读4、写5、说4",
        },
    ],
    "englishNotes": [
        "除雅思外，同样认可PTE Academic、托福iBT与剑桥C1/C2，并非只能考雅思",
        "重要提醒：不接受PTE Academic Online与托福家庭版（Home Edition），仅认线下考点机考",
        "学校层面成绩有效期3年；马来西亚政府/签证层面按2年核对，具体以申请时学校通知为准",
        "也可通过全英文高中/大学学历或读完Monash English语言班满足英语要求",
    ],
    "schoolPrograms": [
        {
            "school": "商学院",
            "years": "3至4年",
            "majors": (
                "商务与商业（会计、金融、商业分析等10个方向）、"
                "数字商务、精算分析、商科+计算机/传媒双学位"
            ),
        },
        {
            "school": "信息技术学院",
            "years": "3年",
            "majors": "计算机科学（高级计算机、数据科学、网络安全等方向）",
        },
        {
            "school": "工程学院",
            "years": "4年荣誉",
            "majors": (
                "软件、电气与计算机、机器人与机电、"
                "机械、土木、化学、材料、生物医学工程"
            ),
        },
        {
            "school": "科学学院",
            "years": "3年",
            "majors": (
                "应用数据科学、理学（生物/化学/心理等方向）、"
                "食品科学与技术、医学生物科学"
            ),
        },
        {
            "school": "药剂学院",
            "years": "3至4年",
            "majors": "药学（荣誉，QS学科世界第2）、制药科学",
        },
        {
            "school": "医学和健康科学学院",
            "years": "3至5年",
            "majors": "心理学、人类营养、医学学士与医学博士（5年本博）",
        },
        {
            "school": "艺术与社会科学学院",
            "years": "3年",
            "majors": "文学与社会科学（5个方向）、数字媒体与传播",
        },
    ],
    "intakeTimeline": [
        {
            "intake": "2月入学",
            "tag": "专业最全",
            "note": (
                "全部本科专业均开放。药学（荣誉）、制药科学、"
                "生物医学工程全年仅2月一季招生，错过需等次年2月"
            ),
        },
        {
            "intake": "7月入学",
            "tag": "主入学季",
            "note": (
                "除上述仅2月招生的3个专业外，其余本科基本都开放。"
                "医学、数字商务、精算分析、人类营养不设10月批次，需申请2月或7月"
            ),
        },
        {
            "intake": "10月入学",
            "tag": "高考当年衔接",
            "note": (
                "商科、计算机、文科与多数工程/理学开放（不含药学、制药、医学、"
                "生物医学工程、数字商务、精算分析与人类营养），高三生出分后可衔接当年10月或次年2月"
            ),
        },
    ],
    "pathways": [
        {
            "name": "大学预科（MUFY）",
            "duration": "9至11个月",
            "note": "相当于澳洲12年级，在双威学院吉隆坡/新山及国内成都均有开设，读完按成绩升读本科",
        },
        {
            "name": "高等教育文凭（国际大一 DHES）",
            "duration": "1年制",
            "note": (
                "高考60%起，校内修读大一课程，"
                "达标衔接文科、商科、计算机或理学本科二年级（不含工程）"
            ),
        },
    ],
    "budgetSummary": [
        {
            "label": "商科 / 文科 / 计算机（3年）",
            "annualTotal": "约14至17万元/年",
            "fullTotal": "3年约42至51万元",
            "detail": "含6%服务税学费约9.4至10.1万/年 + 双威食宿生活费约4.5至7万/年",
        },
        {
            "label": "工程学士（4年荣誉学位）",
            "annualTotal": "约16.5至19万元/年",
            "fullTotal": "4年约66至76万元",
            "detail": "含6%服务税学费约11.9万/年 + 双威食宿生活费约4.5至7万/年",
        },
    ],
    "scholarships": [
        {
            "name": "High Achiever Award",
            "amount": "每年减RM10,000",
            "note": "高中成绩优异新生自动评估（免单独申请），医学与药学不适用",
        },
        {
            "name": "Female in Engineering Scholarship",
            "amount": "首年减RM6,000",
            "note": "面向工程学士女生，自动评估，每季名额有限（2/7月各7名、10月6名）",
        },
        {
            "name": "Pharmacy Excellence Scholarship",
            "amount": "减免25%或50%",
            "note": "面向药学（荣誉）新生，需单独申请，每年1月31日截止",
        },
    ],
    "campusSafety": {
        "residences": (
            "Waterfront Residence、Sun-U Residence、Sun-U Apartment"
            "（双威集团管理，步行可达）"
        ),
        "healthNote": "校内健康中心周一至周五8:30至17:30有注册护士，另配免费保密心理咨询师",
        "insuranceNote": "全体学生含团体意外险，持学生签的国际生统一配备医疗保险",
        "securityHotline": "+603 5514 6333",
        "privacyNote": (
            "依马来西亚PDPA个人资料保护法，未经学生授权学校不会向第三方（含家长）"
            "披露成绩与学业进度；如需查询可由学生签署披露授权书"
        ),
    },
    "entryHighlights": [
        {
            "school": "商科 / 文学与传媒",
            "gaokao": "60%（约450分）",
            "alevel": "7",
            "ib": "25",
            "note": "商科需高考数学60%或高二数学及格",
        },
        {
            "school": "计算机科学",
            "gaokao": "70%（约525分）",
            "alevel": "9",
            "ib": "28",
            "note": "需高考数学60%",
        },
        {
            "school": "理学 / 应用数据科学 / 心理学",
            "gaokao": "65%（约488分）",
            "alevel": "8至9",
            "ib": "26至28",
            "note": "需对应理科或数学单科60%",
        },
        {
            "school": "工程学士（荣誉，4年）",
            "gaokao": "75%（约563分）",
            "alevel": "10",
            "ib": "30",
            "note": "需高考数学60%及物理或化学60%",
        },
        {
            "school": "药学（荣誉）/ 制药科学",
            "gaokao": "65%至70%",
            "alevel": "9.5至12",
            "ib": "29至33",
            "note": "仅2月入学，需数学或化学60%",
        },
        {
            "school": "国际大一文凭（DHES）",
            "gaokao": "60%（约450分）",
            "alevel": "6",
            "ib": "24",
            "note": "1年制，达标衔接本科二年级",
        },
    ],
    "costMeta": {
        "myrToCny": 1.65,
        "sstRate": 0.06,
        "sstNote": "2025年7月1日起，马来西亚对国际生学费加收6%服务税（SST），预算建议一并计入",
        "visaAmount": 2515,
        "visaNote": "首次学生签证（EMGS）约RM2,515（含12个月医疗保险）",
    },
    "livingItems": [
        {"item": "学生公寓（空调双人间）", "amount": "RM850至1,200/月"},
        {"item": "独立单人间（公寓/校外）", "amount": "RM1,200至1,850/月"},
        {"item": "租房押金（2至2.5个月）", "amount": "约RM2,000至4,500"},
        {"item": "日常餐饮（校园/食阁/外卖）", "amount": "RM12至25/餐"},
        {"item": "水电、手机卡与日杂交通", "amount": "RM250至500/月"},
        {"item": "月生活费合计（含房租）", "amount": "约RM2,300至3,800/月"},
    ],
    "transferHighlights": [
        (
            "转学去澳洲校区：在马来西亚校区读满1至2个学期且均分达标后，"
            "可申请转到澳洲主校继续就读，已修学分按对应关系转移，转入后按澳洲校区澳币学费缴纳"
        ),
        (
            "去澳洲交换一学期（Semester in Australia）：学籍仍留在马来西亚校区，"
            "到澳洲主校读1个学期，学费继续按马来西亚校区马币标准缴纳（每人限一次）"
        ),
    ],
    "officialLinks": [
        {
            "name": "马来西亚校区官网介绍",
            "url": "https://www.monash.edu.my/about/welcome",
        },
        {
            "name": "本科入学学术要求",
            "url": "https://www.monash.edu.my/study/entry-requirements/academic/undergraduate",
        },
        {
            "name": "本科英语要求",
            "url": "https://www.monash.edu.my/study/entry-requirements/english/tests",
        },
        {
            "name": "国际生学费服务税（SST）说明",
            "url": "https://www.monash.edu.my/finance/sst-info",
        },
        {
            "name": "跨校区转学申请说明",
            "url": "https://www.monash.edu.my/study/apply/internal-course-transfer",
        },
        {
            "name": "教育部留学服务中心",
            "url": "https://www.cscse.edu.cn",
        },
    ],
}

TOOLS_PUBLIC_DATA: dict = {
    "updated": "2026-12-06",
    "docsSite": {
        "title": "Monash免费开源工具文档",
        "miniTitle": "免费开源工具使用文档",
        "subtitle": (
            "涵盖Windows、macOS、iPhone/iPad、Android与ChatGPT配置，"
            "全部开源免费，纯本地或个人自部署使用"
        ),
        "url": "https://docs.secureview.tech/zh-cn/",
        "urlEn": "https://docs.secureview.tech/",
    },
    "tools": [
        {
            "id": "study-kit",
            "name": "Study Kit",
            "badge": "AI学习助手",
            "platforms": "Windows / macOS / 手机ChatGPT",
            "summary": (
                "让AI读取你自己的Moodle、Ed与可选OnTrack/Doubtfire，"
                "查截止日期、Ed新帖、课程更新、已交作业与老师评语，支持全文检索与整课导出"
            ),
            "highlights": [
                "一句话粘贴给Claude、ChatGPT或Codex即可自动安装配置",
                "数据仅保存在自己设备，不经过第三方服务器",
            ],
            "docUrl": "https://docs.secureview.tech/zh-cn/study-kit/",
            "docUrlEn": "https://docs.secureview.tech/study-kit/",
            "aiSetupUrl": "https://docs.secureview.tech/zh-cn/ai-setup/",
            "aiPrompt": (
                "请打开 https://docs.secureview.tech/zh-cn/ai-setup/ "
                "并按页面里的步骤帮我安装和配置 Study Kit。"
            ),
        },
        {
            "id": "attendance-helper",
            "name": "签到助手（Chrome扩展）",
            "badge": "浏览器插件",
            "platforms": "Chrome / Edge 桌面端",
            "summary": (
                "自动识别课堂签到码，仅提交你本人确认过的课程，"
                "已上架Chrome应用商店，也提供免商店离线zip安装包"
            ),
            "highlights": [
                "支持Chrome商店一键安装与国内离线zip包安装",
                "只在你手动确认后提交签到，避免误签",
            ],
            "docUrl": "https://docs.secureview.tech/zh-cn/attendance/",
            "docUrlEn": "https://docs.secureview.tech/attendance/",
        },
        {
            "id": "ed-web",
            "name": "Ed Web",
            "badge": "论坛阅读器",
            "platforms": "桌面与移动浏览器",
            "summary": "在浏览器中更清爽地浏览和搜索Ed课程讨论区帖子，方便期末集中查答疑",
            "highlights": [
                "界面简洁，适合快速按关键词翻找老师和助教回复",
                "完全开源免费，开箱即用",
            ],
            "docUrl": "https://docs.secureview.tech/zh-cn/ed-web/",
            "docUrlEn": "https://docs.secureview.tech/ed-web/",
        },
        {
            "id": "wechat-bot",
            "name": "马莫百科公众号问答",
            "badge": "微信内直达",
            "platforms": "微信（手机与电脑）",
            "summary": (
                "关注「马莫百科」公众号直接发消息问选课、签证、特殊考虑与校历，"
                "中文回复并附官方来源链接，复杂问题可转真人"
            ),
            "highlights": [
                "无需安装任何软件，在微信聊天窗口直接提问",
                "回答标注出处链接，方便二次核对官网原文",
            ],
            "docUrl": "https://docs.secureview.tech/zh-cn/wechat-bot/",
            "docUrlEn": "https://docs.secureview.tech/wechat-bot/",
            "tabUrl": "/pages/mamo/index",
        },
    ],
}

COMPANY_PUBLIC_DATA: dict = {
    "name": "星创途（厦门）教育咨询有限公司",
    "region": "中国福建省厦门市",
    "businessScope": [
        "教育咨询服务（不含涉许可审批的教育培训活动）",
        "自费出国留学中介服务",
        "咨询策划服务",
        "翻译服务",
    ],
    "wechatId": "MonashGuide",
    "officialAccount": "马莫百科",
    "emailBusiness": "XCTadmissions@outlook.com",
    "emailTech": "wensx0926@gmail.com",
    "nonOfficialNotice": (
        "Monash Hub及马莫百科均为独立第三方平台，非莫纳什大学（Monash University）官方网站，"
        "与学校无官方隶属、主办或背书关系；所有院校录取、学分减免、校内转学及签证结果"
        "均由高校与官方审批机构独立决定，不作结果承诺。"
    ),
    "readonlyIsolation": [
        "禁用用户注册、账号登录及第三方登录",
        "禁用社区发帖、评论与课程评价",
        "禁用AI互动问答与站内对话机器人",
        "禁用用户文件及头像上传",
        "禁用在线下单、支付及签约",
        "禁用客户个人资料收集及个人申请进度查询",
    ],
}

CONSULTING_PUBLIC_DATA: dict = {
    "updated": "2026-12-14",
    "email": "XCTadmissions@outlook.com",
    "wechatId": "MonashGuide",
    "lead": (
        "交换最麻烦的往往不是申请本身，而是回来之后学分转不过来、先修接不上、毕业被推迟。"
        "这一页先列免费的官方资料，再介绍星创途（厦门）教育咨询有限公司与马莫百科的付费咨询服务展示"
    ),
    "officialTitle": "先看官方资料",
    "officialLead": (
        "申请条件、合作院校、截止日期和学分认定，"
        "以 Monash Abroad 和接收院校的当期公告为准"
    ),
    "officialGuides": "站内收录的官方交换指南",
    "officialPosts": "马莫百科的交换攻略",
    "paidTag": "付费服务展示 · 由星创途（厦门）教育咨询有限公司与马莫百科提供，非Monash官方服务",
    "paidTitle": "交换申请与课程规划服务",
    "problemsTitle": "主要帮你解决四件事",
    "problems": [
        {
            "title": "哪些学校真的申得上",
            "body": (
                "不按排名推荐。看你的均分在同专业里的位置、对方开不开你需要的课、开在哪个学期、"
                "学分能不能转回来、会不会影响毕业，几件事都对得上才进候选清单"
            ),
        },
        {
            "title": "三个志愿怎么排",
            "body": (
                "名额按志愿顺序分配，同一所学校报的人超过名额时再按成绩排。所以要根据你的背景、"
                "成绩、以后的打算，以及每所学校今年热不热门、多少人申请，把三个志愿拉开梯度，"
                "而且每个志愿都要有能匹配的课"
            ),
        },
        {
            "title": "课怎么排才不影响毕业",
            "body": (
                "按交换之前、交换学期、返校之后直到毕业分段排课，分清哪些课必须留在校内修、"
                "哪些适合出去修。剩余学分紧张的同学会单独算一次会不会延毕"
            ),
        },
        {
            "title": "CourseMap 怎么交更容易过",
            "body": (
                "逐门比对接收院校课程的大纲、学习目标、考核和学分，给出可以直接提交院系的匹配方案，"
                "并备好替换课。被驳回或对方停开，服务期内免费更新"
            ),
        },
    ],
    "packagesTitle": "服务与费用",
    "packageHead": {"name": "服务", "price": "费用", "visa": "签证办理", "forWhom": "适用"},
    "packages": [
        {
            "name": "交换项目咨询",
            "price": "¥500",
            "visa": "不包含",
            "forWhom": "大一大二提前规划：资格评估、流程答疑、简易院校筛选",
        },
        {
            "name": "GIP 澳洲交换",
            "price": "¥3,990",
            "visa": "包含",
            "forWhom": "申请 Monash 澳洲校区跨校交换",
        },
        {
            "name": "国际学期交换",
            "price": "¥3,990",
            "visa": "不包含",
            "forWhom": "签证由本人或家庭自行办理",
        },
        {
            "name": "国际学期交换（含签证）",
            "price": "¥4,990",
            "visa": "包含",
            "forWhom": "需要办理美国、英国、欧洲等交换地签证",
        },
    ],
    "packagesNote": (
        "三档全流程服务在方案规划、选课与学分、提名申请和全程跟进上完全一样，只差签证。"
        "先选不含签证的，之后想代办，递交签证前补 1,000 元即可。¥500 的交换项目咨询包括资格评估、"
        "申请时间轴和节点提醒、材料准备指导和一对一答疑，不包括课程匹配方案、志愿排序和申请进度追踪。"
        "付款安排和双方权责以《留学服务协议》为准"
    ),
    "includedTitle": "包含哪些内容",
    "included": [
        "交换方案规划：目标学期、专业方向、三个志愿的梯度和顺序",
        "课程与学分规划：结合 CourseMap 梳理已修、在读和剩余课程，排查延毕风险",
        "申请、分配与提名：校内申请材料、分配结果解读、提名和接收院校申请跟进",
        "签证办理与合规：签证材料、递交和进度跟进、体检和保险（按所选档位及目的地合规要求核实）",
        "行前与后续：住宿、行前准备、Monash 端选课和注册信息更新提醒",
    ],
    "processTitle": "服务办理流程",
    "process": [
        {
            "step": "01",
            "title": "查阅官方公开资料",
            "body": "先通过站内官方指南与马莫百科文章了解交换资格、校历截止日期和基础规则",
        },
        {
            "step": "02",
            "title": "微信或邮件初步沟通",
            "body": "说明在读专业、入学年份、当前WAM及目标方向，由顾问初步核对适用服务范围",
        },
        {
            "step": "03",
            "title": "确认服务档位与范围",
            "body": "根据是否需要课程匹配、全流程跟进及签证协助确认对应方案，并核实签证地合规要求",
        },
        {
            "step": "04",
            "title": "独立渠道签约与付款",
            "body": (
                "本站不提供在线下单或收款；确认合作后通过星创途（厦门）教育咨询有限公司"
                "独立业务渠道签署《留学服务协议》并完成付款"
            ),
        },
        {
            "step": "05",
            "title": "建群推进与节点跟进",
            "body": "按协议进入专属服务群推进选校、CourseMap、校内提名与后续行前提醒",
        },
    ],
    "trackingTitle": "全流程服务的申请进度跟进",
    "tracking": (
        "签约全流程服务的同学会进入专属服务群，同一位顾问全程跟进，志愿截止、CourseMap、"
        "分配结果、提名、海外院校申请通道、签证和保险这些节点由顾问主动提醒。"
        "独立客户交换进度追踪系统不部署在本站（mumguide.cn）内，本站不收集客户个人资料或提供个人进度查询，"
        "仅在全流程签约后通过独立业务渠道向签约客户提供。"
    ),
    "prepareTitle": "咨询前可以先准备",
    "prepare": (
        "最新成绩单和 WAM、已修与在读课程、入学年份和打算交换的学期、"
        "以后的打算（直接工作还是读研、去哪个地区）、想去的国家或学校。"
        "之前和学校的邮件往来或课程审核被驳回的记录也一起带上"
    ),
    "boundaryTitle": "需要提前知道",
    "boundary": [
        (
            "本站仅作服务内容、价格、范围与办理流程展示，不提供在线下单、在线支付、在线签约或个人资料收集；"
            "实际咨询、协议签署与费用支付均通过独立业务渠道开展"
        ),
        (
            "交换提名、院校录取、CourseMap 审批、学分认定和签证结果，分别由 Monash、接收院校和"
            "对应签证/入境审批机构决定，我们不承诺结果，只帮你提高通过率、避开能避开的风险"
        ),
        (
            "涉及签证材料协助或签证代办服务的适用范围、办理方式及额外合规要求，"
            "须按交换目的地国家或地区的现行规定在签约前单独核实，不能仅凭营业执照认定已满足全部签证代办要求"
        ),
        "学校、签证、体检、保险、住宿等第三方费用由学生本人承担，不在服务费里",
        "项目政策、开课学期和名额会变，一切以申请当期的官方信息为准",
    ],
    "otherServicesTitle": "其他一对一付费咨询服务",
    "otherServicesLead": (
        "同样由星创途（厦门）教育咨询有限公司与马莫百科提供，非学校官方服务。"
        "除了国际交换之外，以下三类常见学业规划与申请问题也支持一对一评估"
    ),
    "otherServices": [
        {
            "name": "学分减免评估（初评）",
            "price": "¥500",
            "summary": (
                "适合国内高校转学、大专/本科衔接或双学位同学。"
                "根据你的成绩单与原课程教学大纲，逐门评估可能申请减免的目标课程"
            ),
            "deliverables": "输出建议申报的课程对应清单、减免策略与递交材料清单",
        },
        {
            "name": "学分减免申诉",
            "price": "按情况评估",
            "summary": "适合首次学分减免被驳回，或只批了泛选修学分想争取指定课程豁免的同学",
            "deliverables": "核查驳回原因，协助补充原课程大纲、学习目标对照说明与申诉阐述材料",
        },
        {
            "name": "校内转专业与转澳洲校区规划",
            "price": "按情况评估",
            "summary": "梳理马来西亚校区校内转专业或转去澳洲校区的WAM门槛、先修条件与已修学分折算",
            "deliverables": "给出转入前后剩余学期排课方案、延毕风险排查与申请时间节点提醒",
        },
    ],
    "otherServicesNote": (
        "学分减免、申诉及转校区审批结果均由学校院系决定，我们不承诺通过率。"
        "咨询前请准备最新成绩单、原课程英文大纲及目标专业代码"
    ),
    "contactTitle": "联系我们",
    "contactLead": (
        "加马莫百科微信，或者发邮件，说明你的专业、入学年份和需要咨询的方向"
        "（交换、学分减免、申诉或转专业/转澳洲校区）"
    ),
    "emailLabel": "邮箱",
}
