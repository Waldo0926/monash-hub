"""Public read-only content snapshots shared with the China mainland site and mini program.

Served via ``/api/v1/public/mamo`` and ``/api/v1/public/parents`` so that
articles, rankings, entry highlights, living costs and official reference links
can be refreshed from this repository without republishing the WeChat Mini
Program binary.
"""
from __future__ import annotations

MAMO_PUBLIC_DATA: dict = {
    "updated": "2026-12-06",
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
        "马来西亚校区属于澳洲主校的直属海外校区，与主校采用统一课程大纲与评分标准",
        "毕业颁发与澳洲主校一致的学位证书，可按中国教育部留学服务中心（中留服）规定办理国（境）外学历学位认证",
        "马来西亚校区具备自行审核课程资格，在马来西亚高教部SETARA评级中获评最高级Competitive",
    ],
    "rankings": [
        {"name": "QS世界大学排名", "year": "2027", "place": "第31位"},
        {"name": "U.S. News全球最佳大学排名", "year": "2026-2027", "place": "第38位"},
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
        {"item": "校外/校内房租", "amount": "每月RM500起"},
        {"item": "租房押金", "amount": "RM1,500起"},
        {"item": "日常餐饮", "amount": "每餐RM7至RM15"},
        {"item": "超市日用品", "amount": "每次RM30起"},
        {"item": "手机与宽带", "amount": "每月RM99起"},
    ],
    "transferHighlights": [
        (
            "校内转去澳大利亚校区：在马来西亚校区读满至少1至2个学期且达到目标专业均分要求，"
            "可提交校内转校区申请，已修学分按对应关系转移，转入后按澳洲校区澳币学费缴纳"
        ),
        (
            "澳洲一学期交换（Semester in Australia）：学籍留在马来西亚校区，"
            "到澳洲校区读1学期仍按马来西亚校区马币学费缴纳（每人限一次）"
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
            "name": "校内转校区申请说明",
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
