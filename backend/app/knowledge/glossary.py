"""The terms a translation is not allowed to get wrong.

Free machine translation is good enough for the shape of a sentence and bad
exactly where this product cannot afford it. Measured on the real pages: it
renders *census date* as 人口普查日期 (a population census), *unit* as 单位,
*credit points* as 信用点, *hurdle* as 阈值障碍, and *Programming paradigms* as
方案拟订模式. Those are the words a student acts on - the ones that cost money or
a semester when they are wrong.

So the terms below never reach the translator. Each occurrence is swapped for an
opaque placeholder first, the sentence is translated around it, and the agreed
wording is put back afterwards. What the machine contributes is grammar; what
the term means is decided here.

Placeholders are letters, not digits: ``Zqa``, ``Zqb``, … Digits get rewritten
by the model (``XX1XX`` came back as ``X22XX``), letter tokens survive intact.

Adding a term
-------------
Put it in ``TERMS`` with a translation for every locale, longest form first -
matching is longest-first, so "weighted average mark" wins over "mark". Keep the
English in brackets after the Chinese for anything a student will also meet in
English on an official page: they have to be able to match the two up.
"""
from __future__ import annotations

import functools
import re
from collections.abc import Callable
from dataclasses import dataclass

LOCALES = ("zh",)

# English term -> {locale: translation}
#
# Ordered roughly by how much damage a wrong rendering does, not alphabetically,
# because the top of this list is what a reviewer should read first.
TERMS: dict[str, dict[str, str]] = {
    # --- deadlines and money -------------------------------------------------
    "census date": {
        # English first, matching translations_seed.py: this is a term the
        # student will meet in English on every official page and in WES, and
        # the two have to be matchable.
        "zh": "census date（学籍统计日）",
    },
    "census dates": {
        "zh": "census dates（学籍统计日）",
    },
    "withdraw": {
        "zh": "退选",
    },
    "withdrawal": {
        "zh": "退选",
    },
    "discontinue": {
        "zh": "退课",
    },
    "intermission": {
        "zh": "休学（intermission）",
    },
    "tuition fees": {
        "zh": "学费",
    },
    "fee liability": {
        "zh": "学费责任",
    },
    "HECS-HELP": {
        "zh": "HECS-HELP 贷款",
    },
    "FEE-HELP": {
        "zh": "FEE-HELP 贷款",
    },
    "Commonwealth supported place": {
        "zh": "联邦资助学额（CSP）",
    },

    # --- marks and progression ----------------------------------------------
    "weighted average mark": {
        "zh": "加权平均分（WAM）",
    },
    "WAM": {
        "zh": "WAM（加权平均分）",
    },
    "grade point average": {
        "zh": "平均绩点（GPA）",
    },
    "GPA": {
        "zh": "GPA（平均绩点）",
    },
    "hurdle requirement": {
        "zh": "及格门槛要求",
    },
    "hurdle": {
        "zh": "及格门槛",
    },
    "pass mark": {
        "zh": "及格分数",
    },
    "marks": {
        "zh": "分数",
    },
    "mark": {
        "zh": "分数",
    },
    "grades": {
        "zh": "成绩等级",
    },
    "grade": {
        "zh": "成绩等级",
    },
    "results": {
        "zh": "成绩",
    },
    "academic progress": {
        "zh": "学业进度审查",
    },
    "unsatisfactory progress": {
        "zh": "学业进度不达标",
    },
    "exclusion": {
        "zh": "退学处理（exclusion）",
    },
    "academic misconduct": {
        "zh": "学术不端",
    },
    "Academic Progress Committee": {
        "zh": "学业进度委员会（APC）",
    },
    "Exclusion Appeals Panel": {
        "zh": "退学申诉委员会（EAP）",
    },
    "Student Misconduct Panel": {
        "zh": "学生违纪审理委员会",
    },
    "academic integrity": {
        "zh": "学术诚信",
    },
    "plagiarism": {
        "zh": "抄袭",
    },
    "collusion": {
        "zh": "合谋作弊",
    },

    # --- assessment ----------------------------------------------------------
    "special consideration": {
        "zh": "特殊考虑（special consideration）",
    },
    "deferred assessment": {
        "zh": "延期考核",
    },
    "supplementary assessment": {
        "zh": "补考",
    },
    # The grounds for intermission, a reduced load or leaving a course early
    # on a student visa. Taken word by word it came out as 有同情心或令人信服的情况.
    "compassionate or compelling circumstances": {
        "zh": "恩恤或特殊情况（compassionate or compelling circumstances）",
    },
    # The two kinds of hurdle Monash distinguishes, and what failing one is
    # called. "hurdle" alone is 及格门槛; these keep the English beside it
    # because the policy pages and Moodle only ever use the English names.
    "threshold hurdle": {
        "zh": "分数及格门槛（threshold hurdle）",
    },
    "competency hurdle": {
        "zh": "能力及格门槛（competency hurdle）",
    },
    "hurdle fail": {
        "zh": "未达及格门槛（Hurdle Fail）",
    },
    # A further attempt at a failed competency hurdle, within the teaching
    # period. Not a supplementary assessment (补考), and the two have different
    # rules - so not 补考 either.
    "additional assessment": {
        "zh": "额外考核（additional assessment）",
    },
    "final assessment": {
        "zh": "期末考核",
    },
    "assessment task": {
        "zh": "考核任务",
    },
    "assessment": {
        "zh": "考核",
    },
    "examination": {
        "zh": "考试",
    },
    "eExam": {
        "zh": "电子考试（eExam）",
    },
    "quiz": {
        "zh": "小测",
    },
    # Terms the model reached for an anatomy textbook to render. "in-semester
    # assessments" - the plural, which was not here - came back as 子宫内评估,
    # an intrauterine assessment, on the paragraph that says what it takes to
    # pass; "ductile versus brittle" as 阴道与刚性; "a cover letter" as 封面信,
    # a letter about a book jacket.
    "in-semester assessments": {
        "zh": "学期内考核",
    },
    "in-semester": {"zh": "学期内"},
    "cover letter": {"zh": "求职信"},
    "ductile": {"zh": "韧性"},
    "brittle": {"zh": "脆性"},
    "threshold mark hurdles": {
        "zh": "及格门槛分数要求",
    },
    "threshold mark": {"zh": "及格门槛分数"},
    "fail grade": {"zh": "不及格成绩"},

    # The field names a Handbook entry is most likely to use, and the ones a
    # general translator renders as ordinary words: "Deep learning" is a unit
    # title and came back as 深入学习, studying something in depth.
    "deep learning": {"zh": "深度学习"},
    "reinforcement learning": {"zh": "强化学习"},
    "supervised learning": {"zh": "监督学习"},
    "unsupervised learning": {"zh": "无监督学习"},
    "neural networks": {"zh": "神经网络"},
    "neural network": {"zh": "神经网络"},
    "natural language processing": {
        "zh": "自然语言处理",
    },
    "computer vision": {"zh": "计算机视觉"},
    "data science": {"zh": "数据科学"},
    "in-semester assessment": {
        "zh": "学期内考核",
    },
    "extension": {
        "zh": "延期",
    },

    # --- Handbook structure --------------------------------------------------
    "credit points": {
        "zh": "学分",
    },
    "credit point": {
        "zh": "学分",
    },
    # *Credit* is three different words here and only one of them is banking.
    # A bare "credit" is left out on purpose: on the finance units - credit
    # risk, credit scoring, consumer credit - 信贷 is right, and pinning the
    # word would break them. What is pinned is the phrases where it is not:
    # the exchange boilerplate that says 189 times over that fees and credit
    # are handled accurately, and the grade that sits between a pass and a
    # distinction.
    "fees and credit": {
        "zh": "学费与学分",
    },
    "academic credit": {
        "zh": "学分减免",
    },
    "credit for prior learning": {
        "zh": "既往学习的学分减免",
    },
    "Pass with Credit": {
        "zh": "Pass with Credit（良好通过）",
    },
    "credit card": {"zh": "信用卡"},
    "debit card": {"zh": "借记卡"},
    "credit transfer": {
        "zh": "学分减免",
    },
    "prerequisites": {
        "zh": "先修课程",
    },
    "prerequisite": {
        "zh": "先修课程",
    },
    "corequisite": {
        "zh": "同修课程",
    },
    "co-requisites": {
        "zh": "同修课程",
    },
    "co-requisite": {
        "zh": "同修课程",
    },
    "corequisites": {
        "zh": "同修课程",
    },
    # 禁修, not 互斥: a prohibition runs one way (ETW1001 lists ETW2001, not the
    # reverse), and 互斥 tells a student it runs both.
    "prohibition": {
        "zh": "禁修课程",
    },
    "prohibitions": {
        "zh": "禁修课程",
    },
    "enrolment rules": {
        "zh": "选课规则",
    },
    "teaching period": {
        "zh": "开课学期",
    },
    "teaching periods": {
        "zh": "开课学期",
    },
    "offering": {
        "zh": "开课信息",
    },
    "offerings": {
        "zh": "开课信息",
    },
    "attendance mode": {
        "zh": "授课方式",
    },
    "workload requirements": {
        "zh": "工作量要求",
    },
    "workload": {
        "zh": "工作量",
    },
    "learning outcomes": {
        "zh": "学习成果",
    },
    "learning outcome": {
        "zh": "学习成果",
    },
    "chief examiners": {
        "zh": "课程负责人",
    },
    "chief examiner": {
        "zh": "课程负责人",
    },
    "unit coordinators": {
        "zh": "课程协调人",
    },
    "unit coordinator": {
        "zh": "课程协调人",
    },
    "handbook": {
        "zh": "Handbook",
    },
    "unit code": {
        "zh": "课程代码",
    },
    "units": {
        "zh": "课程",
    },
    "unit": {
        "zh": "课程",
    },
    "course": {
        "zh": "学位课程",
    },
    # Longer than "course", so matched first: 学位课程的行动 was on a live page.
    "course of action": {
        "zh": "行动方案",
    },
    "courses": {
        "zh": "学位课程",
    },
    "elective": {
        "zh": "选修课",
    },
    "core unit": {
        "zh": "必修课程",
    },
    "specialisation": {
        "zh": "专业方向",
    },
    "area of study": {
        "zh": "学习方向",
    },
    "areas of study": {
        "zh": "学习方向",
    },

    # --- enrolment and admin -------------------------------------------------
    "enrolment": {
        "zh": "选课注册",
    },
    "enrol": {
        "zh": "选课注册",
    },
    # Longer first, or the hyphen lets *enrolment* match inside *Re-enrolment*
    # and WES's own menu came out as 选课注册/Re-选课注册.
    "re-enrolment": {
        "zh": "重新注册",
    },
    "re-enrol": {
        "zh": "重新注册",
    },
    "cross-institutional study": {
        "zh": "跨校修读",
    },
    "academic transcript": {
        "zh": "成绩单",
    },
    "transcript": {
        "zh": "成绩单",
    },
    "apply to graduate": {
        "zh": "申请毕业",
    },
    "graduation": {
        "zh": "毕业",
    },
    "timetable": {
        "zh": "课表",
    },
    "Allocate+": {
        "zh": "Allocate+（选课系统）",
    },
    "WES": {
        "zh": "WES（学生系统）",
    },
    "Moodle": {
        "zh": "Moodle",
    },
    # Monash's own name for where the rules live. Left to itself the model
    # reads "bank" as the financial kind and renders it 政策银行.
    "policy bank": {
        "zh": "政策库（policy bank）",
    },
    "policies and procedures": {
        "zh": "政策与流程",
    },

    # --- international students ---------------------------------------------
    "student visa": {
        "zh": "学生签证",
    },
    "Confirmation of Enrolment": {
        "zh": "入学确认书（CoE）",
    },
    "CoE": {
        "zh": "CoE（入学确认书）",
    },
    "Overseas Student Health Cover": {
        "zh": "留学生医疗保险（OSHC）",
    },
    "OSHC": {
        "zh": "OSHC（留学生医疗保险）",
    },
    "full-time study load": {
        "zh": "全日制学习负荷",
    },
    "full-time load": {
        "zh": "全日制学习负荷",
    },
    # The certificate itself.
    "testamur": {
        "zh": "毕业证书",
    },
    # Longer than "Department of", which would make it an academic department
    # (学科：内務省).
    "Department of Home Affairs": {
        "zh": "澳大利亚内政部",
    },

    # --- Monash Malaysia -----------------------------------------------------
    #
    # Malaysia's own vocabulary for the right to stay, which is not Australia's.
    # A student pass is issued by the Immigration Department through EMGS and
    # arrives as an eVAL; none of those words appear on the Australian pages,
    # and "student visa" does not appear on the Malaysian ones. Each keeps its
    # English, because it is what is written on the document the student holds
    # and on the portal they have to log into.
    "Electronic Visa Approval Letter": {
        "zh": "电子签证批准函（eVAL）",
    },
    "student pass": {"zh": "学生签证（student pass）"},
    "Student Pass": {"zh": "学生签证（Student Pass）"},
    "Special Pass": {"zh": "特别准证（Special Pass）"},
    "Immigration Department of Malaysia": {
        "zh": "马来西亚移民局",
    },
    "EMGS": {"zh": "EMGS"},
    "eVAL": {"zh": "eVAL"},
    "MPass": {"zh": "MPass"},
    "Release Letter": {"zh": "放行信（Release Letter）"},
    "medical screening": {"zh": "体检"},

    # The OSHC page is about the insurance a student visa is conditional on,
    # and unaided it was the worst page on the site. The insurer's name was
    # transliterated three different ways and none of them is a company a
    # student can find: "Allianz Care Australia Policy Wording Documents"
    # came back as 澳大利亚爱护组织 (an Australian caring organisation) and
    # "Once you've purchased your Allianz Care Australia OSHC policy" as
    # 澳洲爱心 (Australian loving heart). The name is kept, like Monash's own.
    "Allianz Care Australia": {
        "zh": "Allianz Care Australia",
    },
    "Allianz Care": {
        "zh": "Allianz Care",
    },
    # An insurance *policy* is a 保单, not a 政策 - the model chose the
    # government kind on every occurrence, on the page that tells a student
    # what their cover pays for. Longest form first, as always.
    "policy wording": {
        "zh": "保单条款",
    },
    "OSHC policy": {
        "zh": "OSHC（留学生医疗保险）保单",
    },
    "extras policy": {
        "zh": "附加保障保单",
    },
    "health cover": {
        "zh": "医疗保险保障",
    },
    "your cover": {
        # "get the most from your cover" came back as 你的封面 - a book cover.
        "zh": "你的保险保障",
    },
    # The extras a policy does not pay for, and the model's readings of them:
    # *chiropractic* became 脊髓灰质炎 (poliomyelitis), *osteopathy* 骨病 (bone
    # disease) and *optical* 光学 (the physics).
    "chiropractic": {
        "zh": "脊椎按摩治疗",
    },
    "osteopathy": {
        "zh": "整骨治疗",
    },
    "optical": {
        "zh": "验光配镜",
    },
    "international student": {
        "zh": "国际学生",
    },
    "domestic student": {
        "zh": "本地学生",
    },

    # A degree is *by coursework* or *by research*, and the pair decides which
    # rules a student is under. "a coursework student at Monash University"
    # came back as 教职员工 - a member of staff.
    "coursework students": {
        "zh": "授课型学生",
    },
    "coursework student": {
        "zh": "授课型学生",
    },
    "by coursework": {
        "zh": "授课型",
    },
    "by research": {
        "zh": "研究型",
    },

    # --- what a student does at a desk ---------------------------------------
    # All four came off the key dates page, where the model had a label and no
    # sentence to read it in: *course transfer* became 学位课程转账 (a bank
    # transfer), *change of preference* became 更改优惠 (a change of discount),
    # *faculty* became 教职员工 (the teaching staff) and "How to apply" became
    # 如何适用 (how it is applicable).
    "course transfers": {
        "zh": "转学位课程",
    },
    "course transfer": {
        "zh": "转学位课程",
    },
    "change of preference": {
        "zh": "更改志愿",
    },
    "How to apply": {
        "zh": "如何申请",
    },
    "faculties": {
        "zh": "学院",
    },
    "faculty": {
        "zh": "学院",
    },

    # --- the university's own names ------------------------------------------
    # Left to itself the model reads "Monash" as *money*. Monash Abroad, the
    # office a student goes to about exchange, was published as 国外货币
    # (foreign currency) and the unit code MON1001 as 货币1001. Where it does
    # not do that it transliterates - 莫纳什 - which no reviewed translation on
    # this site has ever used and which cannot be matched against the address
    # on the student's own email. So the name is kept and the bracket says what
    # it is, the way census date and WES already do: a student has to be able
    # to match what they read here against the office they walk into. "Monash"
    # on its own is left alone - a gloss on every occurrence would be noise.
    "Monash Abroad": {
        "zh": "Monash Abroad（海外学习与交换）",
    },
    "Monash Connect": {
        "zh": "Monash Connect（学生服务中心）",
    },
    "Monash College": {
        "zh": "Monash College（预科学院）",
    },
    "Monash Online": {
        "zh": "Monash Online（在线）",
    },
    "Monash Health": {
        "zh": "Monash Health（医疗服务机构）",
    },
    "Monash Indonesia": {
        "zh": "Monash Indonesia（印尼校区）",
    },
    "Monash Malaysia": {
        "zh": "Monash Malaysia（马来西亚校区）",
    },
    "Monash Prato": {
        "zh": "Monash Prato（意大利普拉托校区）",
    },
    "Monash": {
        "zh": "Monash",
    },
    "Monash University": {
        "zh": "Monash 大学",
    },

    # --- the faculties -------------------------------------------------------
    # Table labels on the dates pages, where the model has a name and no
    # sentence to put it in: "Faculty of Law" came back as 法学院： with the
    # colon copied off "School of", and "Faculty of Information Technology"
    # was split down the middle into 学院：信息技术.
    "Faculty of Art, Design and Architecture": {
        "zh": "艺术、设计与建筑学院",
    },
    "Faculty of Medicine, Nursing and Health Sciences": {
        "zh": "医学、护理与健康科学学院",
    },
    "Faculty of Pharmacy and Pharmaceutical Sciences": {
        "zh": "药学与制药科学学院",
    },
    "Faculty of Information Technology": {
        "zh": "信息技术学院",
    },
    "Faculty of Business and Economics": {
        "zh": "商学与经济学院",
    },
    "Faculty of Engineering": {
        "zh": "工程学院",
    },
    "Faculty of Education": {
        "zh": "教育学院",
    },
    "Faculty of Science": {
        "zh": "理学院",
    },
    "Faculty of Arts": {
        "zh": "文学院",
    },
    "Faculty of Law": {
        "zh": "法学院",
    },
    "Faculty of IT": {
        "zh": "信息技术学院（IT）",
    },

    # --- the period a date belongs to ----------------------------------------
    # The same periods ENUMS pins as whole field values, pinned again as
    # substrings: on the dates pages they arrive inside a label - "Trimester 1
    # (Faculty of Law units only)" - and the model, with nothing else to go
    # on, read Trimester 1 as 三月一日 (the first of March) and Semester 2 as
    # 学士2 (a bachelor's degree).
    "Semester 1": {
        "zh": "第一学期",
    },
    "Semester 2": {
        "zh": "第二学期",
    },
    "semester one": {
        "zh": "第一学期",
    },
    "semester two": {
        "zh": "第二学期",
    },
    "Trimester 1": {
        "zh": "第 1 学段",
    },
    "Trimester 2": {
        "zh": "第 2 学段",
    },
    "Trimester 3": {
        "zh": "第 3 学段",
    },
    "Term 1": {
        "zh": "第 1 学季",
    },
    "Term 2": {
        "zh": "第 2 学季",
    },
    "Term 3": {
        "zh": "第 3 学季",
    },
    "Term 4": {
        "zh": "第 4 学季",
    },
    "Teaching period 1": {
        "zh": "教学期 1",
    },
    "Teaching period 2": {
        "zh": "教学期 2",
    },
    "Teaching period 3": {
        "zh": "教学期 3",
    },
    "Teaching period 4": {
        "zh": "教学期 4",
    },
    "Teaching period 5": {
        "zh": "教学期 5",
    },
    "Teaching period 6": {
        "zh": "教学期 6",
    },

    # --- campuses and periods (enumerable, so pin them exactly) --------------
    "Clayton": {
        "zh": "Clayton 校区",
    },
    "Caulfield": {
        "zh": "Caulfield 校区",
    },
    "Peninsula": {
        "zh": "Peninsula 校区",
    },
    "Parkville": {
        "zh": "Parkville 校区",
    },
    # The country, in a sentence: "Bank Negara Malaysia", "study in Malaysia",
    # "a Malaysian student pass". As 马来西亚校区 it put the central bank and the
    # immigration department on campus. The campus is "Monash Malaysia" or
    # "Malaysia campus", and a campus label on its own is an ENUMS value.
    "Malaysia": {
        "zh": "马来西亚",
    },
    "Malaysia campus": {
        "zh": "马来西亚校区",
    },
    "Suzhou": {
        "zh": "苏州校区",
    },
    "First semester": {
        "zh": "第一学期",
    },
    "Second semester": {
        "zh": "第二学期",
    },
    "Full year": {
        "zh": "全学年",
    },
    # The dates pages name teaching periods in forms the Handbook does not use -
    # lower case, hyphenated, or an intake month - and a period name left in
    # English on the page that says when withdrawing stops being free is the one
    # word the reader needed.
    "and associated teaching periods": {"zh": "及相关开课学期"},
    "Faculty of Law units only": {"zh": "仅限法学院课程"},
    "Except Faculty of Law units": {"zh": "法学院课程除外"},
    "Except JD Law units": {"zh": "JD 法学课程除外"},
    "JD Law units only": {"zh": "仅限 JD 法学课程"},
    "October intake – Malaysia": {
        "zh": "10 月入学（马来西亚）",
    },
    "November intake – Australia": {
        "zh": "11 月入学（澳大利亚）",
    },
    "November intake (Australia)": {
        "zh": "11 月入学（澳大利亚）",
    },
    "October intake (Malaysia)": {
        "zh": "10 月入学（马来西亚）",
    },
    "Monash Indonesia term 5": {"zh": "Monash 印尼校区第 5 学季"},
    "Term 5": {"zh": "第 5 学季"},
    "term 5": {"zh": "第 5 学季"},
    "Australia Day": {"zh": "澳大利亚国庆日"},
    "Anzac Day": {"zh": "澳新军团日"},
    "Boxing Day": {"zh": "节礼日"},
    "Christmas Day": {"zh": "圣诞节"},
    "Christmas Eve": {"zh": "平安夜"},
    "New Year's Day": {"zh": "元旦"},
    "New Year's Eve": {"zh": "除夕"},
    "Easter Monday": {"zh": "复活节星期一"},
    "Easter Tuesday": {"zh": "复活节星期二"},
    "Easter Saturday": {"zh": "复活节星期六"},
    "Easter Sunday": {"zh": "复活节星期日"},
    "Good Friday": {"zh": "耶稣受难日"},
    "Grand Final Friday": {
        "zh": "总决赛星期五",
    },
    "Labour Day": {"zh": "劳动节"},
    "Queen's Birthday": {"zh": "女王诞辰日"},
    "King's Birthday": {"zh": "国王诞辰日"},
    "Melbourne Cup Day": {
        "zh": "墨尔本杯赛马日",
    },
    "Public holiday": {"zh": "公共假日"},
    "no replacement holiday": {"zh": "不另行补假"},
    "MBA 1": {"zh": "MBA 1"},
    "MBA 2": {"zh": "MBA 2"},
    "Full-year extended": {"zh": "全学年（延长）"},
    "Full-year": {"zh": "全学年"},
    "extended": {"zh": "延长"},
    "November intake": {"zh": "11 月入学"},
    "October intake": {"zh": "10 月入学"},
    "full-year extended": {"zh": "全学年（延长）"},
    "full-year": {"zh": "全学年"},
    "summer A": {"zh": "夏季学期 A"},
    "summer B": {"zh": "夏季学期 B"},
    "Summer A": {"zh": "夏季学期 A"},
    "Summer B": {"zh": "夏季学期 B"},
    "Research Q1": {"zh": "研究季度 1"},
    "Research Q2": {"zh": "研究季度 2"},
    "Research Q3": {"zh": "研究季度 3"},
    "Research Q4": {"zh": "研究季度 4"},
    "Winter teaching period": {
        "zh": "冬季开课学期",
    },
    "northern": {"zh": "北半球"},
    "swot vac": {"zh": "swot vac（复习周）"},
    "December round": {"zh": "12 月批次"},
    "October round": {"zh": "10 月批次"},
    "Australia": {"zh": "澳大利亚"},
    # glm-4.5-flash dropped the break three times in thirty paragraphs: "the
    # semester break" came back as 学期.
    "semester break": {"zh": "学期假期"},
    "mid-semester break": {"zh": "学期中假期"},
    "Summer semester": {
        "zh": "夏季学期",
    },
    "Winter semester": {
        "zh": "冬季学期",
    },

    # --- the words that make a unit title ------------------------------------
    "programming paradigms": {
        "zh": "编程范式",
    },
    "paradigms": {
        "zh": "范式",
    },
    "data structures": {
        "zh": "数据结构",
    },
    # "Architecture" is a building to a translator and a machine to us, and both
    # readings are right somewhere in this Handbook: ARC1002 really is about
    # buildings, FIT3159 is not. Bare "architecture" is therefore left alone -
    # it would break the ARC units - and the computing senses are pinned as
    # whole phrases instead, which longest-match-first resolves correctly.
    # FIT3159 was published as 电脑建筑学, a degree in computer buildings.
    "computer architecture": {
        "zh": "计算机体系结构",
    },
    "software architecture": {
        "zh": "软件架构",
    },
    "system architecture": {
        "zh": "系统架构",
    },
    "systems architecture": {
        "zh": "系统架构",
    },
    "network architecture": {
        "zh": "网络架构",
    },
    "enterprise architecture": {
        "zh": "企业架构",
    },
    "algorithms": {
        "zh": "算法",
    },
    "databases": {
        "zh": "数据库",
    },
    "machine learning": {
        "zh": "机器学习",
    },
    "artificial intelligence": {
        "zh": "人工智能",
    },
    "software engineering": {
        "zh": "软件工程",
    },
    "computer science": {
        "zh": "计算机科学",
    },
    "cyber security": {
        "zh": "网络安全",
    },
    "financial accounting": {
        "zh": "财务会计",
    },
    "management accounting": {
        "zh": "管理会计",
    },
    "accounting": {
        "zh": "会计",
    },
    "microeconomics": {
        "zh": "微观经济学",
    },
    "macroeconomics": {
        "zh": "宏观经济学",
    },
    "econometrics": {
        "zh": "计量经济学",
    },
    "business finance": {
        "zh": "公司理财",
    },
    "marketing": {
        "zh": "市场营销",
    },
    "nursing": {
        "zh": "护理学",
    },
    "pharmacy": {
        "zh": "药学",
    },
    "physiotherapy": {
        "zh": "物理治疗",
    },
    "radiography": {
        "zh": "放射医学影像",
    },
    "biochemistry": {
        "zh": "生物化学",
    },
    "pharmacology": {
        "zh": "药理学",
    },
    "physiology": {
        "zh": "生理学",
    },
    "anatomy": {
        "zh": "解剖学",
    },
    "epidemiology": {
        "zh": "流行病学",
    },
    "public health": {
        "zh": "公共卫生",
    },
    "civil engineering": {
        "zh": "土木工程",
    },
    "mechanical engineering": {
        "zh": "机械工程",
    },
    "chemical engineering": {
        "zh": "化学工程",
    },
    "electrical engineering": {
        "zh": "电气工程",
    },
    "engineering": {
        "zh": "工程",
    },
    "jurisprudence": {
        "zh": "法理学",
    },
    "criminology": {
        "zh": "犯罪学",
    },
    "psychology": {
        "zh": "心理学",
    },
    "sociology": {
        "zh": "社会学",
    },
    "linguistics": {
        "zh": "语言学",
    },
    "architecture": {
        "zh": "建筑学",
    },
    "honours": {
        "zh": "荣誉学位",
    },
    "research project": {
        "zh": "研究项目",
    },
    "professional practice": {
        "zh": "专业实践",
    },
    "clinical placement": {
        "zh": "临床实习",
    },
    "placement": {
        "zh": "实习",
    },
    "internship": {
        "zh": "实习",
    },
    "dissertation": {
        "zh": "学位论文",
    },
    # "Offer" alone came back as an admission offer: 贷款录取.
    "loan offer": {
        "zh": "贷款要约",
    },
    # Marked by examiners on paper. "Thesis examination" read as 论文考试, an exam
    # about a thesis.
    "thesis examination": {
        "zh": "学位论文评审",
    },
    "examination exhibition": {
        "zh": "评审展览",
    },
    "thesis": {
        "zh": "学位论文",
    },
    "seminar": {
        "zh": "研讨课",
    },
    "workshop": {
        "zh": "工作坊",
    },
    "tutorial": {
        "zh": "辅导课",
    },
    "lecture": {
        "zh": "讲座课",
    },
    "applied session": {
        "zh": "实践课",
    },
    "applied sessions": {
        "zh": "实践课",
    },
    "laboratory": {
        "zh": "实验课",
    },
    "field trip": {
        "zh": "实地考察",
    },
    "study abroad": {
        "zh": "海外学习",
    },
    "podiatry": {
        "zh": "足病医学",
    },
    "midwifery": {
        "zh": "助产学",
    },
    "paramedicine": {
        "zh": "院前急救医学",
    },
    "optometry": {
        "zh": "视光学",
    },
    "dietetics": {
        "zh": "营养治疗学",
    },
    "nutrition": {
        "zh": "营养学",
    },
    "occupational therapy": {
        "zh": "职业治疗",
    },
    "dentistry": {
        "zh": "牙医学",
    },
    "veterinary": {
        "zh": "兽医",
    },
    "immunology": {
        "zh": "免疫学",
    },
    "microbiology": {
        "zh": "微生物学",
    },
    "pathology": {
        "zh": "病理学",
    },
    "radiology": {
        "zh": "放射学",
    },
    "obstetrics": {
        "zh": "产科学",
    },
    "paediatrics": {
        "zh": "儿科学",
    },
    "psychiatry": {
        "zh": "精神医学",
    },
    "biostatistics": {
        "zh": "生物统计学",
    },
    "genomics": {
        "zh": "基因组学",
    },
    "neuroscience": {
        "zh": "神经科学",
    },
    "literature review": {
        "zh": "文献综述",
    },
    "research methods": {
        "zh": "研究方法",
    },
    "research methodology": {
        "zh": "研究方法论",
    },
    "foundation practice": {
        "zh": "基础实践",
    },
    "foundations": {
        "zh": "基础",
    },
    "fundamentals": {
        "zh": "基础",
    },
    "principles": {
        "zh": "原理",
    },
    "introduction": {
        "zh": "导论",
    },
    # --- degree names -------------------------------------------------------
    #
    # Chinese names a degree by putting the award last: "Master of Arts" is
    # 文学硕士, not 硕士文学. A translator that cannot reorder produces 艺术大师 -
    # a grand master of art - and it did, on 61 of the 503 degrees. It got the
    # other 131 Master titles right, which is worse than failing on all of
    # them: nobody would trust a page that is wrong a third of the time.
    #
    # Pinned whole, because the reordering is the translation. A degree the
    # Handbook adds next year is not covered and will need adding here.
    'Master of Accounting': {
        "zh": "会计硕士",
    },
    'Master of Addictive Behaviours': {
        "zh": "成瘾行为学硕士",
    },
    'Master of Advanced Clinical Nursing': {
        "zh": "高级临床护理硕士",
    },
    'Master of Advanced Engineering': {
        "zh": "高级工程硕士",
    },
    'Master of Advanced Finance': {
        "zh": "高级金融硕士",
    },
    'Master of Advanced Health Care Practice': {
        "zh": "高级医疗实践硕士",
    },
    'Master of Advanced Materials and Manufacturing Engineering': {
        "zh": "先进材料与制造工程硕士",
    },
    'Master of Advanced Nursing': {
        "zh": "高级护理硕士",
    },
    'Master of Advanced Study (Engineering Research)': {
        "zh": "高级研究硕士（工程研究）",
    },
    'Master of Analytics': {
        "zh": "分析学硕士",
    },
    'Master of Applied Data Science': {
        "zh": "应用数据科学硕士",
    },
    'Master of Applied Econometrics': {
        "zh": "应用计量经济学硕士",
    },
    'Master of Applied Engineering': {
        "zh": "应用工程硕士",
    },
    'Master of Applied Linguistics': {
        "zh": "应用语言学硕士",
    },
    'Master of Applied Marketing': {
        "zh": "应用市场营销硕士",
    },
    'Master of Architecture': {
        "zh": "建筑学硕士",
    },
    'Master of Artificial Intelligence': {
        "zh": "人工智能硕士",
    },
    'Master of Arts': {
        "zh": "文学硕士",
    },
    'Master of Bioethics': {
        "zh": "生命伦理学硕士",
    },
    'Master of Biostatistics': {
        "zh": "生物统计学硕士",
    },
    'Master of Business': {
        "zh": "商学硕士",
    },
    'Master of Business Innovation': {
        "zh": "商业创新硕士",
    },
    'Master of Cardiovascular Perfusion': {
        "zh": "体外循环硕士",
    },
    'Master of Civil Engineering': {
        "zh": "土木工程硕士",
    },
    'Master of Clinical Psychology': {
        "zh": "临床心理学硕士",
    },
    'Master of Commerce': {
        "zh": "商学硕士",
    },
    'Master of Computer Science': {
        "zh": "计算机科学硕士",
    },
    'Master of Critical Care Paramedicine': {
        "zh": "重症救护医学硕士",
    },
    'Master of Data Science': {
        "zh": "数据科学硕士",
    },
    'Master of Design': {
        "zh": "设计学硕士",
    },
    'Master of Design by Research (Monash – Southeast University)': {
        "zh": "设计学硕士（研究型，莫纳什–东南大学）",
    },
    'Master of Educational and Developmental Psychology': {
        "zh": "教育与发展心理学硕士",
    },
    'Master of Engineering': {
        "zh": "工程硕士",
    },
    'Master of Engineering Science (Research)': {
        "zh": "工程科学硕士（研究型）",
    },
    'Master of Fine Art': {
        "zh": "美术硕士",
    },
    'Master of Genome Analytics': {
        "zh": "基因组分析硕士",
    },
    'Master of Industrial Chemical Engineering': {
        "zh": "工业化学工程硕士",
    },
    'Master of Mathematics': {
        "zh": "数学硕士",
    },
    'Master of Nursing Practice': {
        "zh": "护理实践硕士",
    },
    'Master of Nutrition and Dietetics': {
        "zh": "营养与膳食学硕士",
    },
    'Master of Occupational Therapy Practice': {
        "zh": "职业治疗实践硕士",
    },
    'Doctor of Philosophy': {
        "zh": "哲学博士",
    },
    'Master of Philosophy': {
        "zh": "哲学硕士",
    },
    'Master of Professional Accounting': {
        "zh": "专业会计硕士",
    },
    'Master of Professional Engineering': {
        "zh": "专业工程硕士",
    },
    'Master of Professional Psychology': {
        "zh": "专业心理学硕士",
    },
    'Master of Public Health': {
        "zh": "公共卫生硕士",
    },
    'Master of Science': {
        "zh": "理学硕士",
    },
    'Master of Surgery': {
        "zh": "外科学硕士",
    },
    'Master of Wound Care': {
        "zh": "伤口护理硕士",
    },
    'Bachelor of Architectural Design and Master of Architecture': {
        "zh": "建筑设计学士与建筑学硕士",
    },
    # --- the names a degree gives its own parts ----------------------------
    #
    # The Part letter is pinned too, so that "Part A. Foundation studies" is
    # determined end to end rather than left half-translated with a stray
    # fullwidth stop where the model guessed at the label.
    "Part A": {
        "zh": "A 部分",
    },
    "Part B": {
        "zh": "B 部分",
    },
    "Part C": {
        "zh": "C 部分",
    },
    "Part D": {
        "zh": "D 部分",
    },
    "Part E": {
        "zh": "E 部分",
    },
    "Part F": {
        "zh": "F 部分",
    },
    "Part G": {
        "zh": "G 部分",
    },
    "Part H": {
        "zh": "H 部分",
    },

    #
    # "Part A. Foundation studies" and its siblings head almost every course
    # page, and the machine reads them as ordinary English: foundation became
    # 基金会 (a charitable trust), discipline became 纪律 (obedience), and
    # specialist became 专家 (an expert). They are pinned longest-first so the
    # two-word forms win over the single words inside them.
    # "studies" in a degree structure means courses, not research. "Core
    # studies" headed 194 requirement groups as 核心研究 - core *research*.
    "Level 0 units": {
        "zh": "第 0 级课程",
    },
    "Level 0 unit": {
        "zh": "第 0 级课程",
    },
    "Level 1 units": {
        "zh": "第 1 级课程",
    },
    "Level 1 unit": {
        "zh": "第 1 级课程",
    },
    "Level 2 units": {
        "zh": "第 2 级课程",
    },
    "Level 2 unit": {
        "zh": "第 2 级课程",
    },
    "Level 3 units": {
        "zh": "第 3 级课程",
    },
    "Level 3 unit": {
        "zh": "第 3 级课程",
    },
    "Level 4 units": {
        "zh": "第 4 级课程",
    },
    "Level 4 unit": {
        "zh": "第 4 级课程",
    },
    "Level 5 units": {
        "zh": "第 5 级课程",
    },
    "Level 5 unit": {
        "zh": "第 5 级课程",
    },
    # "Level 1" is a whole field value in ENUMS, which does not reach inside a
    # phrase - and "Level 1 gateway units" is a phrase. Pinned here too, so the
    # heading is determined end to end rather than half of it guessed.
    "Level 0": {
        "zh": "第 0 级",
    },
    "Level 1": {
        "zh": "第 1 级",
    },
    "Level 2": {
        "zh": "第 2 级",
    },
    "Level 3": {
        "zh": "第 3 级",
    },
    "Level 4": {
        "zh": "第 4 级",
    },
    "Level 5": {
        "zh": "第 5 级",
    },
    "Level 6": {
        "zh": "第 6 级",
    },
    "Level 7": {
        "zh": "第 7 级",
    },
    "Level 8": {
        "zh": "第 8 级",
    },
    "Level 9": {
        "zh": "第 9 级",
    },
    # An "entry point" is where a language sequence starts you. The machine
    # read it as 入境点 - a border crossing - on thirty-five headings.
    "entry point": {
        "zh": "入学起点",
    },
    # Not 课程工作. A coursework degree is one taught in units rather than by
    # research, and that distinction is the whole point of the word.
    "coursework studies": {
        "zh": "授课型课程",
    },
    # "coursework" and "course" are each right alone, and together they gave
    # 授课型课程学位课程 on the entry requirements page. The site's own
    # reviewed wording is 授课型学位课程.
    "coursework course": {
        "zh": "授课型学位课程",
    },
    "coursework degree": {
        "zh": "授课型学位",
    },
    "coursework pathway": {
        "zh": "授课型路径",
    },
    "coursework": {
        "zh": "授课型课程",
    },
    # "elective" is 选修课 and "units" is 课程, so the pair came out 选修课课程.
    "elective units": {
        "zh": "选修课程",
    },
    "elective unit": {
        "zh": "选修课程",
    },
    # Two levels in one heading: pinned whole, because with only "Level 2"
    # pinned the "and 3" loses its 级 and reads as a count of three.
    "Level 2 and 3 elective units": {
        "zh": "第 2、3 级选修课程",
    },
    "Level 2 and 3 units": {
        "zh": "第 2、3 级课程",
    },
    "Level 1 and 2 units": {
        "zh": "第 1、2 级课程",
    },
    "progression to honours": {
        "zh": "升入荣誉学位",
    },
    "double degree": {
        "zh": "双学位",
    },
    # The other half of a double degree. Read as 伴侣学位 - a spouse - in the
    # sentence that tells a student which of their units count as electives.
    "partner degree": {
        "zh": "另一个学位",
    },
    # --- the words on an assessment table -----------------------------------
    #
    # "Assignment 1 and Assignment 2" read 转让1和转让2 - a transfer of legal
    # rights. "class worksheet" read 班级工作表, a spreadsheet belonging to a
    # class. Both head the assessment section of thousands of units.
    "assignments": {
        "zh": "作业",
    },
    "assignment": {
        "zh": "作业",
    },
    "class worksheet": {
        "zh": "课堂练习",
    },
    "applied classwork": {
        "zh": "应用课堂练习",
    },
    "classwork": {
        "zh": "课堂练习",
    },
    "applied quizzes": {
        "zh": "应用小测",
    },
    # 连续考核 reads as "assessments held back to back"; this is the mark you
    # accumulate through the semester.
    "continuous assessment": {
        "zh": "平时考核",
    },
    "available marks": {
        "zh": "可得分数",
    },
    "maximum mark": {
        "zh": "最高分数",
    },
    "core studies": {
        "zh": "核心课程",
    },
    "specified elective studies": {
        "zh": "指定选修课程",
    },
    # Monash's own names for where a unit sits in a sequence.
    "gateway units": {
        "zh": "入门课程",
    },
    "gateway unit": {
        "zh": "入门课程",
    },
    "cornerstone units": {
        "zh": "核心进阶课程",
    },
    "cornerstone unit": {
        "zh": "核心进阶课程",
    },
    "capstone units": {
        "zh": "综合实践课程",
    },
    "capstone unit": {
        "zh": "综合实践课程",
    },
    "research pathway": {
        "zh": "研究路径",
    },
    "international study tours": {
        "zh": "海外研学",
    },
    "language units": {
        "zh": "语言课程",
    },
    "foundation studies": {
        "zh": "基础课程",
    },
    "discipline elective studies": {
        "zh": "学科选修课程",
    },
    "discipline electives": {
        "zh": "学科选修课",
    },
    "discipline studies": {
        "zh": "学科课程",
    },
    "specialist studies": {
        "zh": "专业方向课程",
    },
    "capstone studies": {
        "zh": "综合实践课程",
    },
    "free elective studies": {
        "zh": "自由选修课程",
    },
    "free electives": {
        "zh": "自由选修课",
    },
    "elective studies": {
        "zh": "选修课程",
    },
    "applied studies": {
        "zh": "应用课程",
    },
    "professional practice studies": {
        "zh": "专业实践课程",
    },
    "major studies": {
        "zh": "主修课程",
    },
    "minor studies": {
        "zh": "辅修课程",
    },
    # Spelled out as phrases because they are the academic sense wherever they
    # appear, including on the guides, where bare "major" is not (see
    # STRUCTURE_TERMS). Longest-first matching means these win over the bare
    # words when both are in play.
    "major or minor": {
        "zh": "主修或辅修专业",
    },
    "majors or minors": {
        "zh": "主修或辅修专业",
    },
    "minor or major": {
        "zh": "辅修或主修专业",
    },
    "extended major": {
        "zh": "扩展主修专业",
    },
    "specified studies": {
        "zh": "指定课程",
    },
    "studio practices": {
        "zh": "工作室实践",
    },
    "disciplinary practices": {
        "zh": "学科实践",
    },
    "critical contexts": {
        "zh": "批判性语境",
    },
    "core units": {
        "zh": "必修课程",
    },
    "advanced standing": {
        "zh": "学分减免",
    },
    "capstone": {
        "zh": "综合实践课程",
    },
    "clinical practice": {
        "zh": "临床实践",
    },
    "advanced": {
        "zh": "高级",
    },
    "intermediate": {
        "zh": "中级",
    },
    "minor thesis": {
        "zh": "小型学位论文",
    },
    "special topic": {
        "zh": "专题",
    },
    "industry project": {
        "zh": "产业项目",
    },
    "field work": {
        "zh": "田野调查",
    },
    "fieldwork": {
        "zh": "田野调查",
    },
    "study tour": {
        "zh": "海外研修",
    },
    "Japanese studies": {
        "zh": "日本研究",
    },
    "Chinese studies": {
        "zh": "中国研究",
    },
    "Korean studies": {
        "zh": "韩国研究",
    },
    "Indonesian studies": {
        "zh": "印尼研究",
    },
    "French studies": {
        "zh": "法国研究",
    },
    "German studies": {
        "zh": "德国研究",
    },
    "Italian studies": {
        "zh": "意大利研究",
    },
    "Spanish studies": {
        "zh": "西班牙研究",
    },
    "Ukrainian studies": {
        "zh": "乌克兰研究",
    },
    "Jewish civilisation": {
        "zh": "犹太文明",
    },
    "kanji": {
        "zh": "汉字",
    },
    "Faculty of": {
        "zh": "学院：",
    },
    "Department of": {
        "zh": "系：",
    },
    "School of": {
        "zh": "学院：",
    },
    "exchange": {
        "zh": "交换",
    },

    # --- words the offline model reads in the wrong field ----------------------
    #
    # Each of these was measured on the live site, where the model gave a
    # different wrong answer for the same word in every sentence:
    # mechatronics came back as 中程器, 中子医学, 中医药学, 中杂技 and 中转; curating
    # as 惩罚 and 诅咒; "cervical" as 子宫颈 (the cervix) in a sentence about the
    # cervical spine, which is 颈椎; "microcredential" as 微证据 (micro-evidence).
    "mechatronics": {"zh": "机电一体化"},
    "mechatronic": {"zh": "机电一体化"},
    "curating": {"zh": "策展"},
    "curate": {"zh": "策展"},
    "curatorial": {"zh": "策展"},
    "curator": {"zh": "策展人"},
    "cervical cancer": {"zh": "宫颈癌"},
    "cervical screening": {"zh": "宫颈筛查"},
    "cervical spine": {"zh": "颈椎"},
    "cervical": {"zh": "颈椎"},
    "lumbar spine": {"zh": "腰椎"},
    "lumbar": {"zh": "腰椎"},
    "thoracic spine": {"zh": "胸椎"},
    "microcredential": {
        "zh": "微证书（microcredential）",
    },
    "breadth study unit": {
        "zh": "通识课程（breadth study）",
    },
    "breadth study": {
        "zh": "通识课程（breadth study）",
    },
}

# ---------------------------------------------------------------------------
# The Handbook's faculties, schools and departments, as whole values.
#
# Every owning organisation named by a unit, degree or area of study in the
# 2025 to 2027 Handbooks. They are names, so the model has no sentence to read
# them from: "School of Mathematics" left in English beside 管理系 in the same
# filter list is what this table is for. Proper names (Jeffrey Cheah, Monash
# Health, Eastern Health) stay in English; only the generic words around them
# are translated.
_ORGS: dict[str, str] = {
    # name: Chinese
    # faculties
    "Faculty of Art, Design and Architecture": "艺术、设计与建筑学院",
    "Faculty of Arts": "文学院",
    "Faculty of Business and Economics": "商学与经济学院",
    "Faculty of Education": "教育学院",
    "Faculty of Engineering": "工程学院",
    "Faculty of Information Technology": "信息技术学院",
    "Faculty of Law": "法学院",
    "Faculty of Medicine, Nursing and Health Sciences": "医学、护理与健康科学学院",
    "Faculty of Pharmacy and Pharmaceutical Sciences": "药学与制药科学学院",
    "Faculty of Science": "理学院",
    # schools
    "School of Biological Sciences": "生物科学学院",
    "School of Biomedical Sciences": "生物医学科学学院",
    "School of Chemistry": "化学学院",
    "School of Clinical Sciences at Monash Health": "Monash Health 临床科学学院",
    "School of Earth, Atmosphere and Environment": "地球、大气与环境学院",
    "School of Languages, Literatures, Cultures and Linguistics": "语言、文学、文化与语言学学院",
    "School of Mathematics": "数学学院",
    "School of Media, Film and Journalism": "媒体、电影与新闻学院",
    "School of Nursing and Midwifery": "护理与助产学院",
    "School of Philosophical, Historical and Indigenous Studies": "哲学、历史与原住民研究学院",
    "School of Physics and Astronomy": "物理与天文学院",
    "School of Primary & Allied Health Care": "初级卫生与联合医疗学院",
    "School of Primary Health Care": "初级卫生保健学院",
    "School of Psychological Sciences": "心理科学学院",
    "School of Public Health and Preventive Medicine": "公共卫生与预防医学学院",
    "School of Rural Health": "乡村卫生学院",
    "School of Social Sciences": "社会科学学院",
    "School of Translational Medicine": "转化医学学院",
    "Sir Zelman Cowen School of Music and Performance": "Sir Zelman Cowen 音乐与表演学院",
    "Jeffrey Cheah School of Medicine and Health Sciences Malaysia":
        "马来西亚校区 Jeffrey Cheah 医学与健康科学学院",
    "Clayton School of Information Technology": "Clayton 信息技术学院",
    "FUA Gippsland School of Applied Science & Engineering": "FUA Gippsland 应用科学与工程学院",
    "Central Clinical School": "中央临床学院",
    "Eastern Health Clinical School": "Eastern Health 临床学院",
    # Malaysia
    "Malaysia School of Arts and Social Sciences": "马来西亚校区文学与社会科学学院",
    "Malaysia School of Engineering": "马来西亚校区工程学院",
    "Malaysia School of Science": "马来西亚校区理学院",
    "Malaysia School of Pathways & Immersion": "马来西亚校区衔接与沉浸式学习学院",
    "Malaysia Business Law & Taxation": "马来西亚校区商法与税法",
    # departments
    "Department of Accounting": "会计系",
    "Department of Anatomy and Development Biology": "解剖学与发育生物学系",
    "Department of Architecture": "建筑系",
    "Department of Banking and Finance": "银行与金融系",
    "Department of Biochemistry and Molecular Biology": "生物化学与分子生物学系",
    "Department of Business Law and Taxation": "商法与税法系",
    "Department of Chemical and Biological Engineering": "化学与生物工程系",
    "Department of Civil and Environmental Engineering": "土木与环境工程系",
    "Department of Design": "设计系",
    "Department of Econometrics and Business Statistics": "计量经济与商业统计系",
    "Department of Economics": "经济学系",
    "Department of Electrical and Computer Systems Engineering": "电气与计算机系统工程系",
    "Department of Epidemiology and Preventive Medicine": "流行病学与预防医学系",
    "Department of Fine Art": "美术系",
    "Department of Immunology": "免疫学系",
    "Department of Management": "管理系",
    "Department of Marketing": "市场营销系",
    "Department of Materials Science and Engineering": "材料科学与工程系",
    "Department of Mechanical and Aerospace Engineering": "机械与航空航天工程系",
    "Department of Microbiology": "微生物学系",
    "Department of Nutrition, Dietetics and Food": "营养、膳食与食品系",
    "Department of Obstetrics and Gynaecology": "妇产科学系",
    "Department of Occupational Therapy": "作业治疗系",
    "Department of Paramedicine": "院前急救系",
    "Department of Pharmacology": "药理学系",
    "Department of Physiology": "生理学系",
    "Department of Physiotherapy": "物理治疗系",
    "Department of Tourism": "旅游系",
    # disciplines named on their own
    "Anaesthesia Teaching and Research": "麻醉学教学与研究",
    "Anthropology": "人类学",
    "Archaeology and Ancient History": "考古学与古代史",
    "Chinese Studies": "汉学研究",
    "Communications": "传播学",
    "Criminology": "犯罪学",
    "Critical Performance Studies": "批判表演研究",
    "European Languages": "欧洲语言",
    "Film, Screen and Culture": "电影、影像与文化",
    "Forensic Medicine": "法医学",
    "History": "历史学",
    "Human Geography Anthropology & Development Studies": "人文地理、人类学与发展研究",
    "Indonesian Studies": "印尼研究",
    "Intercultural Studies": "跨文化研究",
    "Japanese Studies": "日本研究",
    "Journalism": "新闻学",
    "Korean Studies": "韩国研究",
    "Linguistics": "语言学",
    "Literary Studies": "文学研究",
    "Media": "媒体研究",
    "Medical Imaging and Radiation Sciences": "医学影像与放射科学",
    "Philosophy": "哲学",
    "Politics and International Relations": "政治学与国际关系",
    "Psychiatry Monash Health": "Monash Health 精神病学",
    "Psychology": "心理学",
    "Social Work": "社会工作",
    "Sociology": "社会学",
    "Sustainable Development Education": "可持续发展教育",
    "Translation Studies": "翻译研究",
    # centres and institutes
    "Australian Centre for Jewish Civilisation": "澳大利亚犹太文明研究中心",
    "Australian Regenerative Medicine Institute": "澳大利亚再生医学研究所",
    "Centre for Ancient Cultures": "古代文化研究中心",
    "Centre for Consciousness and Contemplative Studies": "意识与冥想研究中心",
    "Centre for Health Economics": "健康经济学研究中心",
    "Monash Bioethics Centre": "Monash 生物伦理中心",
    "Monash Centre for Financial Studies": "Monash 金融研究中心",
    "Monash Indigenous Studies Centre": "Monash 原住民研究中心",
    "Monash Sustainable Development Institute": "Monash 可持续发展研究院",
    "Monash University Accident Research Centre": "Monash 大学事故研究中心",
    "Victorian Heart Institute (VHI)": "维多利亚心脏研究所（VHI）",
    # the business school's programmes
    "Monash Business School GEMBA": "Monash 商学院 GEMBA",
    "Monash Business School MBA": "Monash 商学院 MBA",
    "Monash Business School Online": "Monash 商学院在线课程",
    "Monash Business School of Executive Education": "Monash 商学院高管教育",
    # offices and programme codes the Handbook uses as an owner
    "Office of the DVC Education and Senior VP": "教育副校长办公室",
    "Office of the DVC Student Experience and Senior VP": "学生体验副校长办公室",
    "BMedSc Md": "医学科学学士与医学博士（BMedSc MD）",
    "MFJ Graduate Studies": "媒体、电影与新闻研究生课程",
    "Capstone": "毕业项目（Capstone）",
    "Global Immersion Guarantee": "全球沉浸式学习保障项目",
    "Education Faculty Activities": "教育学院项目",
    "Education Psychology Activities": "教育心理学项目",
    "Rural Health Churchill": "乡村卫生（Churchill）",
}

ORG_NAMES: dict[str, dict[str, str]] = {
    name: {"zh": chinese} for name, chinese in _ORGS.items()
}


# ---------------------------------------------------------------------------
# Whole field values, matched exactly rather than as substrings.
#
# The Handbook draws these from closed lists - eight levels, nineteen assessment
# types, forty campuses, forty-four teaching periods - and they are printed on
# every unit card and every unit page. There are only a couple of hundred of
# them in a year of data, so none of them has any business being guessed:
# unaided the model returns 锻炼 (physical exercise) for the assessment type
# *Exercise* and 阈值 (a numeric threshold) for the hurdle type *Threshold*.
#
# The proper part of an institution's name stays in English and only the generic
# part is translated: "Walter and Eliza Hall 研究所". The name on the building is
# what a student has to find, and 研究所 tells them what kind of place it is.
ENUMS: dict[str, dict[str, str]] = {
    # --- a numbered choice in a degree structure ------------------------------
    #
    # A whole title, not prose: as prose "Option 1" came back 备选案文1, the
    # register of a UN working document, on a hundred requirement groups.
    "Option 1": {"zh": "选项 1"},
    "Option 2": {"zh": "选项 2"},
    "Option 3": {"zh": "选项 3"},
    "Option 4": {"zh": "选项 4"},
    "Option 5": {"zh": "选项 5"},
    "Option 6": {"zh": "选项 6"},
    "Option 7": {"zh": "选项 7"},
    "Option 8": {"zh": "选项 8"},

    # --- what kind of degree it is -------------------------------------------
    #
    # Whole values off a closed list, not terms: "UG specialist" as prose came
    # back 本科专家 - an expert - when it means a degree in one named field.
    "UG specialist": {
        "zh": "本科（单一专业）",
    },
    "UG comprehensive": {
        "zh": "本科（综合）",
    },
    "UG double": {
        "zh": "本科双学位",
    },
    "Vertical double": {
        "zh": "本硕连读双学位",
    },
    "PG coursework": {
        "zh": "研究生（授课型）",
    },
    "PG coursework double": {
        "zh": "研究生（授课型）双学位",
    },
    "PG specialist": {
        "zh": "研究生（单一专业）",
    },
    "Research": {"zh": "研究型"},
    "Honours - 1 yr": {"zh": "荣誉学位（1 年）"},
    "Honours": {"zh": "荣誉学位"},
    # Current 2026 course index values.  Earlier Handbook exports used the
    # shorter PG coursework / Research labels above; these exact replacements
    # keep the new abbreviations out of the translator too.
    "Doctorate by research": {
        "zh": "研究型博士学位",
    },
    "Higher doctorate": {
        "zh": "高级博士学位",
    },
    "Masters by research": {
        "zh": "研究型硕士学位",
    },
    "Non award pathway": {
        "zh": "非学位衔接课程",
    },
    "PG Grad Cert / Grad Dip": {
        "zh": "研究生证书／研究生文凭",
    },
    "PG Masters": {
        "zh": "授课型硕士学位",
    },
    "UG diploma": {
        "zh": "本科文凭",
    },

    # --- what kind of area of study it is -------------------------------------
    "UG specialisation": {"zh": "本科专业方向"},
    "PG specialisation": {"zh": "研究生专业方向"},
    "Major": {"zh": "主修"},
    "Minor": {"zh": "辅修"},
    "Extended major": {"zh": "扩展主修"},

    # --- level ---------------------------------------------------------------
    "Level 0": {"zh": "第 0 级"},
    "Level 1": {"zh": "第 1 级"},
    "Level 2": {"zh": "第 2 级"},
    "Level 3": {"zh": "第 3 级"},
    "Level 4": {"zh": "第 4 级"},
    "Level 5": {"zh": "第 5 级（研究生）"},
    "Level 6": {"zh": "第 6 级（研究生）"},
    "Level 9": {"zh": "第 9 级（研究）"},

    # --- grade ---------------------------------------------------------------
    #
    # Whole values, never terms. "Distinction" and "Credit" are ordinary English
    # words before they are grades, and as terms they reached inside sentences:
    # 战斗人员与平民之间的 Distinction（优等） on a unit about the laws of armed
    # conflict, and 信贷 - a bank's credit - for the grade itself. Matched as a
    # complete cell they are only ever the grade.
    "High distinction": {
        "zh": "High distinction（最高优等）",
    },
    "Distinction": {
        "zh": "Distinction（优等）",
    },
    "Credit": {"zh": "Credit（良好）"},
    "Pass": {"zh": "Pass（及格）"},
    "Fail": {"zh": "Fail（不及格）"},
    "Near pass": {
        "zh": "Near pass（接近及格）",
    },

    # --- assessment type -----------------------------------------------------
    "Examination": {"zh": "考试"},
    "Exam": {"zh": "考试"},
    "Quiz / Test": {"zh": "小测 / 测验"},
    "Assignment": {"zh": "作业"},
    "Research assignment": {"zh": "研究作业"},
    "Essay": {"zh": "论文写作"},
    "Report": {"zh": "报告"},
    "Project": {"zh": "项目作业"},
    "Exercise": {"zh": "练习"},
    "Presentation": {"zh": "口头报告"},
    "Performance": {"zh": "表演"},
    "Demonstration": {"zh": "操作演示"},
    "Portfolio": {"zh": "作品集"},
    "Folio": {"zh": "作品集"},
    "Artefact": {"zh": "作品成果"},
    "Attendance": {"zh": "出勤"},
    # *Written* and *Examination* are separate types on the same closed list -
    # 4,718 assessments against 1,311 - so 笔试 (a written *exam*) said something
    # the Handbook did not, on a site that also offers a has-an-exam filter.
    "Written": {"zh": "书面考核"},
    "Work integrated": {"zh": "工作实践"},
    "Other": {"zh": "其他"},

    # --- hurdle type ---------------------------------------------------------
    "Threshold": {"zh": "分数门槛"},
    "Competency": {"zh": "能力达标"},

    # --- teaching activity ---------------------------------------------------
    "Lectures": {"zh": "讲座课"},
    "Tutorials": {"zh": "辅导课"},
    "Workshops": {"zh": "工作坊"},
    "Seminars": {"zh": "研讨课"},
    "Laboratories": {"zh": "实验课"},
    "Applied sessions": {"zh": "实践课"},
    "Practical activities": {"zh": "实操活动"},
    "Studio activities": {"zh": "工作室课"},
    "Assessments": {"zh": "考核"},

    # --- teaching period -----------------------------------------------------
    "First semester": {"zh": "第一学期"},
    "Second semester": {"zh": "第二学期"},
    "First semester (extended)": {
        "zh": "第一学期（延长）",
    },
    "Second semester (extended)": {
        "zh": "第二学期（延长）",
    },
    "First semester - alternate": {
        "zh": "第一学期（备选安排）",
    },
    "Second semester - alternate": {
        "zh": "第二学期（备选安排）",
    },
    "First semester (Northern)": {
        "zh": "第一学期（北半球）",
    },
    "Second semester (Northern)": {
        "zh": "第二学期（北半球）",
    },
    "First semester (Northern) - alternate": {
        "zh": "第一学期（北半球，备选安排）",
    },
    "Full year": {"zh": "全学年"},
    "Full year extended": {"zh": "全学年（延长）"},
    "Summer semester A": {"zh": "夏季学期 A"},
    "Summer semester B": {"zh": "夏季学期 B"},
    "Summer semester A - alternate": {
        "zh": "夏季学期 A（备选安排）",
    },
    "Summer semester B - alternate": {
        "zh": "夏季学期 B（备选安排）",
    },
    "Winter semester": {"zh": "冬季学期"},
    "Winter semester - alternate": {
        "zh": "冬季学期（备选安排）",
    },
    "November teaching period": {"zh": "11 月教学期"},
    "Teaching period 1": {"zh": "教学期 1"},
    "Teaching period 2": {"zh": "教学期 2"},
    "Teaching period 3": {"zh": "教学期 3"},
    "Teaching period 4": {"zh": "教学期 4"},
    "Teaching period 5": {"zh": "教学期 5"},
    "Teaching period 6": {"zh": "教学期 6"},
    "Term 1": {"zh": "第 1 学季"},
    "Term 2": {"zh": "第 2 学季"},
    "Term 3": {"zh": "第 3 学季"},
    "Term 4": {"zh": "第 4 学季"},
    "Trimester 1": {"zh": "第 1 学段"},
    "Trimester 2": {"zh": "第 2 学段"},
    "Trimester 3": {"zh": "第 3 学段"},
    "Research quarter 1": {"zh": "研究季度 1"},
    "Research quarter 2": {"zh": "研究季度 2"},
    "Research quarter 3": {"zh": "研究季度 3"},
    "Research quarter 4": {"zh": "研究季度 4"},

    # --- who published an official guide -------------------------------------
    "Monash University": {"zh": "Monash 大学"},
    "Monash University Malaysia": {
        "zh": "Monash 大学马来西亚校区",
    },

    # --- campus --------------------------------------------------------------
    "Clayton": {"zh": "Clayton 校区"},
    "Caulfield": {"zh": "Caulfield 校区"},
    "Peninsula": {"zh": "Peninsula 校区"},
    "Parkville": {"zh": "Parkville 校区"},
    "Malaysia": {"zh": "马来西亚校区"},
    "Malaysia (Off-shore)": {
        "zh": "马来西亚校区（境外授课）",
    },
    "Malaysia (Other)": {
        "zh": "马来西亚（其他地点）",
    },
    "Suzhou": {"zh": "苏州校区"},
    "Suzhou (SEU)": {"zh": "苏州（东南大学）"},
    "Monash Online": {
        "zh": "Monash Online（在线）",
    },
    "City (Melbourne)": {"zh": "墨尔本市区"},
    "Southbank": {"zh": "Southbank 校区"},
    "Overseas": {"zh": "海外"},
    "Australia (Other)": {
        "zh": "澳大利亚（其他地点）",
    },
    "Hong Kong": {"zh": "香港"},
    "Singapore": {"zh": "新加坡"},
    "Indonesia": {"zh": "印度尼西亚"},
    "Macau": {"zh": "澳门"},
    "Prato": {"zh": "普拉托（意大利）"},
    "Perth": {"zh": "珀斯"},
    "Bendigo": {"zh": "Bendigo"},
    "Gippsland": {"zh": "Gippsland"},
    "Mildura": {"zh": "Mildura"},
    "Warragul": {"zh": "Warragul"},
    "Box Hill": {"zh": "Box Hill"},
    "Notting Hill": {"zh": "Notting Hill"},
    "Moe": {"zh": "Moe"},

    # --- attendance mode -----------------------------------------------------
    "Teaching activities are on-campus (ON-CAMPUS)": {
        "zh": "校内授课（ON-CAMPUS）",
    },
    "Teaching is all online (ONLINE)": {
        "zh": "全线上授课（ONLINE）",
    },
    "Activities scheduled as a mix of on-campus and online activities (BLENDED)": {
        "zh": "线上线下混合授课（BLENDED）",
    },
    "Some activities have a choice of on-campus or online teaching activities (FLEXIBLE)": {
        "zh": "部分课程可自选线上或校内（FLEXIBLE）",
    },
    "Flexible (FLEXIBLE)": {
        "zh": "弹性授课（FLEXIBLE）",
    },
    "Evening (EVENING)": {
        "zh": "晚间授课（EVENING）",
    },
    "Monash Online (MO)": {
        "zh": "Monash Online（MO）",
    },
    "Teaching activities are on-campus and held in the evening (ON-EV)": {
        "zh": "校内晚间授课（ON-EV）",
    },
    "Teaching activities are on-campus and in a block period (ON-BLK)": {
        "zh": "校内集中授课（ON-BLK）",
    },
    "On-campus block of classes (BLOCK-ON)": {
        "zh": "校内集中授课（BLOCK-ON）",
    },
    "Off-campus block of classes (BLOCK-OFF)": {
        "zh": "校外集中授课（BLOCK-OFF）",
    },
    "Off-campus Day (DAY-OFF)": {
        "zh": "校外日间授课（DAY-OFF）",
    },
    "External Candidature (EXT-CAND)": {
        "zh": "校外研究生身份（EXT-CAND）",
    },
    # --- more teaching periods ------------------------------------------------
    "October intake teaching period, Malaysia campus": {
        "zh": "10 月入学教学期（马来西亚校区）",
    },
    "Monash Indonesia semester 1": {
        "zh": "印尼校区第一学期",
    },
    "Monash Indonesia semester 2": {
        "zh": "印尼校区第二学期",
    },
    "Monash Indonesia term 1": {
        "zh": "印尼校区第 1 学季",
    },
    "Monash Indonesia term 2": {
        "zh": "印尼校区第 2 学季",
    },
    "Monash Indonesia term 3": {
        "zh": "印尼校区第 3 学季",
    },
    "Monash Indonesia term 4": {
        "zh": "印尼校区第 4 学季",
    },
    "Monash Indonesia term 5": {
        "zh": "印尼校区第 5 学季",
    },
    # A unit that starts in one period and finishes in the next.
    "Second semester to First semester": {
        "zh": "第二学期至第一学期",
    },
    "Summer semester A to First semester": {
        "zh": "夏季学期 A 至第一学期",
    },
    "Second semester to Summer semester A": {
        "zh": "第二学期至夏季学期 A",
    },

    # --- more campuses and teaching sites -------------------------------------
    "Alfred Hospital": {"zh": "Alfred 医院"},
    "Monash Medical Centre": {
        "zh": "Monash Medical Centre（医疗中心）",
    },
    "Monash Medical School - Alfred Hospital": {
        "zh": "Monash 医学院 · Alfred 医院",
    },
    "Monash Law Chambers": {
        "zh": "Monash Law Chambers（法学院市区教学楼）",
    },
    "Monash Suzhou Research Institute": {
        "zh": "Monash 苏州研究院",
    },
    "Hudson Institute of Medical Research": {
        "zh": "Hudson 医学研究所",
    },
    "Burnet Institute": {"zh": "Burnet 研究所"},
    "Baker Institute": {"zh": "Baker 研究所"},
    "Walter and Eliza Hall Institute": {
        "zh": "Walter and Eliza Hall 研究所",
    },
    "Peter MacCallum Cancer Centre": {
        "zh": "Peter MacCallum 癌症中心",
    },
    "Murdoch Children's Research Institute": {
        "zh": "Murdoch 儿童研究所",
    },
    "Victorian Heart Hospital": {
        "zh": "维多利亚心脏医院",
    },
    "King's College London": {
        "zh": "伦敦国王学院",
    },
    "University of the Philippines": {
        "zh": "菲律宾大学",
    },
    "Sri Lanka": {"zh": "斯里兰卡"},
    "Bairnsdale": {"zh": "Bairnsdale"},
    "Wonthaggi": {"zh": "Wonthaggi"},

    # --- more assessment types -------------------------------------------------
    "Participation": {"zh": "课堂参与"},
    "Take home exam": {"zh": "居家考试"},
    "Thesis": {"zh": "学位论文"},
    "In class test": {"zh": "课堂测验"},

    # --- more kinds of area of study, and study levels --------------------------
    "Honours research area": {
        "zh": "荣誉学位研究方向",
    },
    "HDR program": {
        "zh": "研究型学位项目（HDR）",
    },
    "Undergraduate": {"zh": "本科"},
    "Postgraduate": {"zh": "研究生"},
    "Undergraduate and Postgraduate": {
        "zh": "本科与研究生",
    },
    "Both": {"zh": "本科与研究生"},
    "Enrolment Rule": {"zh": "选课规则"},

    # --- AQF level of a degree --------------------------------------------------
    #
    # A double degree lists one per half, "Level 7 - Bachelor Degree / Level 9 -
    # Master's Degree (Extended)"; ``whole_value`` translates each half.
    "Level 5 - Diploma": {
        "zh": "第 5 级 · 文凭",
    },
    "Level 7 - Bachelor Degree": {
        "zh": "第 7 级 · 学士学位",
    },
    "Level 8 - Bachelor Honours Degree": {
        "zh": "第 8 级 · 荣誉学士学位",
    },
    "Level 8 - Graduate Certificate": {
        "zh": "第 8 级 · 研究生证书",
    },
    "Level 8 - Graduate Diploma": {
        "zh": "第 8 级 · 研究生文凭",
    },
    "Level 9 - Master's Degree (Coursework)": {
        "zh": "第 9 级 · 硕士学位（授课型）",
    },
    # The Handbook writes this one with a curly apostrophe.
    "Level 9 - Master’s Degree (Research)": {
        "zh": "第 9 级 · 硕士学位（研究型）",
    },
    "Level 9 - Master's Degree (Research)": {
        "zh": "第 9 级 · 硕士学位（研究型）",
    },
    "Level 9 - Master's Degree (Extended)": {
        "zh": "第 9 级 · 硕士学位（扩展型）",
    },
    "Level 10 - Doctoral Degree": {
        "zh": "第 10 级 · 博士学位",
    },
    "Level 10 - Higher Doctoral Degree": {
        "zh": "第 10 级 · 高级博士学位",
    },

    # --- faculties, schools and departments --------------------------------------
    #
    # The Handbook's owning organisation for a unit, degree or area of study,
    # every value in the 2025 to 2027 data. The filter on /units lists them, so
    # a missing one shows up as an English line among Chinese ones.
    **ORG_NAMES,
}


# Names a student meets in English everywhere else - on the official site, in
# the app's own navigation, printed on the building. Translating them would make
# the two impossible to match up, so these map to themselves on purpose.
KEEP_IN_ENGLISH = frozenset({
    "handbook", "Moodle",
    # The university's own name. It is on the student's enrolment email, on the
    # building and on every official page, and the model reads it as *money*.
    # The services that carry it - Monash Abroad, Monash Connect - keep the
    # English too, with a bracket saying what they are.
    "Monash",
    # The OSHC insurer, for the same reason: a student has to be able to match
    # the name here against the policy documents and the card in their wallet,
    # and every reading the model invented for it - 爱护组织, 爱心, 爱丽安兹 -
    # is a company that does not exist.
    "Allianz Care Australia", "Allianz Care",
    # Malaysia's own systems and bodies, named on the documents themselves.
    "EMGS", "eVAL", "MPass",
    # The Handbook's own labels for the MBA teaching periods. There is nothing
    # to translate in "MBA 1" and a rendering of it would not match Allocate+.
    "MBA 1", "MBA 2",
})


# Sorted longest-first so "weighted average mark" is matched before "mark".
# The terms that are allowed to stop a sentence being published.
#
# Every term here is substituted the same way. The difference is what happens
# when the substitution cannot be made - when the model rendered the term some
# third way in context and there is nothing to find and replace. For a term on
# this list the sentence keeps its English, because a student acting on a wrong
# census date or a reversed unit/course pays for it. For anything else the
# model's own wording stands: Moodle read as 面条 is embarrassing, and a page
# left in English because of it is worse.
#
# 159 sentences across the guides were being held back by a term off this list
# - results, teaching period, Moodle, enrolment - none of which decides
# anything a student spends money on.
CRITICAL: frozenset[str] = frozenset({
    # deadlines and money - the whole section
    "census date", "census dates", "withdraw", "withdrawal", "discontinue",
    "intermission", "tuition fees", "fee liability", "HECS-HELP", "FEE-HELP",
    "Commonwealth supported place",
    # what decides progression
    "weighted average mark", "WAM", "grade point average", "GPA",
    "hurdle requirement", "hurdle", "pass mark", "academic progress",
    "unsatisfactory progress", "exclusion", "academic integrity", "plagiarism",
    "collusion", "threshold hurdle", "competency hurdle", "hurdle fail",
    "additional assessment", "academic misconduct",
    # a second chance, or not
    "special consideration", "deferred assessment", "supplementary assessment",
    "final assessment", "extension",
    # the pair every general translator reverses, and what enrolment turns on
    "unit", "units", "course", "courses", "credit points", "credit point",
    "credit transfer", "prerequisites", "prerequisite", "corequisite",
    "prohibition", "prohibitions", "enrolment rules",
    # a visa depends on these being right
    "student visa", "Confirmation of Enrolment", "CoE",
    "Overseas Student Health Cover", "OSHC", "full-time study load",
    "international student", "domestic student",
})


def is_critical(written: str) -> bool:
    """Whether getting this term wrong is worse than leaving the page English."""
    canonical = _LOOKUP.get(written.lower())
    return canonical in CRITICAL


# Terms whose plural is a different word in Monash prose. Pinning these would
# read "reactive intermediates" as 中级, "computer architectures" as 建筑学,
# "the pathologies driving the EU" as 病理学, and the econometrics sense of
# "extensions" as 延期. The singular stays pinned; the plural is left to the
# model, which reads it from context.
AMBIGUOUS_PLURALS = frozenset(
    {"intermediate", "exchange", "introduction", "extension", "pathology", "architecture",
     # "Eligibility criteria and exclusions": never a student being removed.
     "exclusion"}
)


def _is_monash_name(term: str) -> bool:
    """Monash Connect, Monash Abroad, Monash College: a name, not a countable noun."""
    words = term.split()
    return len(words) > 1 and words[0] == "Monash"


def _inflected(term: str) -> tuple[str, ...]:
    """The plural and possessive of a term, by English spelling rules.

    A term pinned in the singular went unrecognised in the plural: "cover
    letter" was masked and "cover letters" was not, so BPS3072 advised
    students to write a 封面信. Chinese does not mark number, so every form
    carries the same translation and the suffix is simply dropped.

    The rules are spelled out rather than approximated with a loose ``e?s``
    suffix in the pattern, which would read "unites" as the plural of "unit".
    """
    if not term[-1:].isalpha() or term.lower() in AMBIGUOUS_PLURALS:
        return ()
    if _is_monash_name(term):
        # A Monash service or campus is never plural, and the plural form is
        # often a verb: "Graduating from Monash connects you to..." was masked
        # as Monash Connect and came back as a student services centre.
        return (term + "'s", term + "’s")
    if re.search(r"[^aeiou]y$", term, re.IGNORECASE):
        plural = term[:-1] + "ies"
    elif re.search(r"(s|x|z|ch|sh)$", term, re.IGNORECASE):
        plural = term + "es"
    else:
        plural = term + "s"
    return (plural, term + "'s", term + "\u2019s")


# Terms that are safe to pin only in the prose describing how a degree is put
# together - a course's parts, an area of study's rules. Everywhere else the
# same word is usually a different word.
#
# "major" is the case that forced this. Measured over the live corpus:
#
#   * in course and container descriptions, all 105 "major and", 52 "major in",
#     43 "major or", 40 "major at" ... are the academic sense. Every occurrence
#     is followed by a preposition or a verb; there is not one adjective use.
#   * in unit overviews it is the adjective almost every time - major research,
#     major themes, major issues, major outcomes, major challenges.
#
# So pinning it outright would fix the course pages and break several hundred
# unit overviews, and leaving it unpinned reads "complete a major or minor from
# other courses" as 完成一个少校或未成年人 - an army rank and a child. The sense
# is decided by which kind of page the sentence is on, so that is what selects
# it. Phrases that are unambiguous everywhere ("major or minor", "extended
# major") live in TERMS instead and apply on every page.
STRUCTURE_TERMS: dict[str, dict[str, str]] = {
    "major": {
        "zh": "主修专业",
    },
    "minor": {
        "zh": "辅修专业",
    },
    # A Handbook "stream" is a track through a specialisation - the model's
    # 溪流 (a brook) and 流 (a flow) were both on live pages. Structure pages only:
    # in a unit overview the word is usually about data.
    "stream": {"zh": "方向"},
}

# Words that mean one thing in any Handbook page - unit overviews included - and
# another on the guides, where they belong to policy. "Discipline" is the case:
# 纪律 (conduct, punishment) on a live unit page, for "discipline-specific
# methodologies", on 50 distinct strings; on a policy page it is usually
# "disciplinary action", which the model gets right. So it is pinned for units
# and degrees and left alone for the guides.
HANDBOOK_TERMS: dict[str, dict[str, str]] = {
    # In the Handbook "Malaysia" is where a unit is taught: "Part C. Applied
    # studies - Malaysia". On a guide it is the country.
    "Malaysia": {"zh": "马来西亚校区"},
    "discipline": {"zh": "学科"},
    "disciplinary": {"zh": "学科"},
    # The Handbook's attendance modes. On a guide the words are ordinary
    # English: "off-campus accommodation" came back as 校外授课住宿.
    "On-campus": {"zh": "校内授课"},
    "Off-campus": {"zh": "校外授课"},
}

@dataclass(frozen=True)
class Sense:
    """When an English word is the agreed term, and when it is everyday English.

    A term is pinned to one Chinese wording wherever it is found. For a word
    with a second meaning that put the wrong one in the sentence: "mark you as
    course complete" became 以便分数你, "examination of the principles" 对原理的考试.
    A word left unpinned is not left in English. The model translates it from
    the sentence, which it does well when nothing forces its hand.

    ``everyday``: wording around the word itself. A match that covers the word
    means it is not the term.
    ``everyday_sentence``: the same, found anywhere in its sentence.
    ``term_sentence``: when given, the word is the term only if its sentence
    matches this. Without it the word is the term unless shown otherwise.

    Keep the patterns to wording seen on the site, and add each with a test.
    Patterns ignore case; write ``(?-i:...)`` around a part that must not.
    """

    everyday: re.Pattern[str] | None = None
    everyday_sentence: re.Pattern[str] | None = None
    term_sentence: re.Pattern[str] | None = None


def _words(*patterns: str) -> re.Pattern[str]:
    return re.compile("|".join(rf"(?:{pattern})" for pattern in patterns), re.IGNORECASE)


#: After "offering" the noun: "the S1 offering will", "offering (S2-01)". Any
#: other word after it is what somebody is offering.
_AFTER_OFFERING = (
    r"in|within|will|to|based|is|are|was|at|of|for|from|and|or|on|as|only|dates?|information|details?|"
    r"codes?|differs?|may|must|that|with|by|via|where|which|during|can|has|have|under|pages?|"
    r"sections?|lists?|listing|periods?|semesters?|years?|if|when|but|s|[a-z]\d?"
)

#: By glossary entry. Plurals and possessives follow their entry.
SENSES: dict[str, Sense] = {
    # Expulsion only beside a sign of the disciplinary or progress process.
    # Of the 66 live strings with the word, about half meant something else:
    # "racisms and exclusion", inclusion-exclusion, a visa's exclusion period.
    "exclusion": Sense(
        everyday_sentence=_words(r"\binclusion\b", r"\bexclusion (?:of|period)\b"),
        term_sentence=_words(
            r"\b(?:suspen(?:ded|sion)|appeals?|hearings?|penalt(?:y|ies)|unsatisfactory|"
            r"your exclusion|risk of exclusion|exclusion, discipline|recommended actions)\b",
            r"\bexclusion from (?:the |your )?(?:university|monash|course|degree)\b",
            r"^\W*exclusion\W*(?:$|:)",
        ),
    ),
    "mark": Sense(everyday=_words(
        # "Marks you as course complete". Not "the marks you achieve".
        r"\bmarks? (?:you|them|him|her|it) (?:as|course|complete|present|absent|off|down)\b",
        r"\bmarks? (?:[\w'’-]+ ){0,3}as (?:complete|read|done|attended|present|absent)\b",
        r"\b(?:trade|bite|question|quotation|suction|punctuation|exclamation|speech|tick|check|"
        r"stretch|water)[- ]?marks?\b",
        r"\bmarks?[- ](?:making|ups?\b)",
        r"\bmarks, channels\b",
        # "marks the beginning of", "marks 25 years". Not "marks the tutor gave".
        r"\bmarks? (?:the|a|an|our|its) (?:[\w'’-]+ ){0,2}(?:start|beginning|end|anniversary|"
        r"milestone|occasion|completion|launch|opening|transition|first|importance)\b",
        r"\bmarks \d+ years\b",
        r"\b(?:make|makes|made|making|leave|left) (?:a|an|his|her|its|our|their|your) "
        r"(?:\w+ )?mark\b",
        # The verb: "examiners have 4-6 weeks to mark the submission".
        r"\b(?:to|will|must|should|may|can|cannot|who|staff|examiners?|tutors?|lecturers?) "
        r"mark (?:the|a|an|your|their|each|all|this|these|any|and grade)\b",
        # A person. Title case alone is not enough: "Mark Requirements".
        r"\b(?:Dr|Prof|Professor|Mr)\.? (?-i:Mark)\b",
        r"(?-i:\bMark (?:Balnaves|Gabriel)\b)",
        # A day or an event: "mark World Mental Health Day", "mark these events".
        r"\bmark (?:various )?world\b",
        r"\bmark (?:these|this) (?:events?|dates?|occasions?|\d+[- ]year)\b",
        r"\bmarks not (?:just|only)\b",
        r"\bmark the recipients\b",
        r"\bevery second marks\b",
    )),
    "offering": Sense(everyday=_words(
        r"\b(?:is|are|be|been|was|were|by|while|thus|began|begin|begins|start|starts|started|stop|"
        r"stopped|currently|now|also|['’]re) offering(?= \w)",
        r"(?<!\bunit )(?<!\bone )(?<!\btwo )(?<!\beach )(?<!\bthis )(?<!\bfinal )(?<!\bsemester )"
        rf"\boffering (?!(?:{_AFTER_OFFERING})\b)[a-z]",
        r"\b(?:services?|products?|digital|security|technology|customers?|market|exceptional|"
        r"experience|competing|commercial|business|sellers['’]?|value|executive|supermarket|"
        r"world-class|tailored|study) offerings?\b",
        # "City offering a rich culture". Not "Summer offering A".
        r"(?-i:\boffering an? [a-z]{2})",
        r"\b(?:services|sessions|models),? (?:and )?offerings\b",
        r"\bdisposing of offerings\b",
        r"\bofferings, companies\b",
        r"\b(?:deliver|delivering|exchanging|communicating)(?: and \w+)? offerings\b",
        r"\bofferings that (?:meet|have|create|add)\b",
    )),
    "examination": Sense(everyday=_words(
        # "An examination of the principles", but not "of theses" or "of units".
        r"\b(?<!membership )examinations? of (?!(?:(?:the|a|an|your|this|these|all|each|any) )?"
        r"(?:[\w'’-]+ )?(?:thes[ie]s|units?|candidates?|students?|coursework|subjects?)\b)",
        r"\b(?<!structured )(?<!written and )(?<!apex )"
        r"(?:physical|clinical|critical|ultrasound|ct|mri|medical|health|dental|forensic|"
        r"radiographic|sonographic|radiological|imaging|detailed|close|careful|thorough|"
        r"scientific|documents?|post-?mortem|otoscopic|neurological|musculoskeletal|abdominal|"
        r"breast|chest|eye|patient|mental stat(?:e|us)|musculo-skeletal|vascular|fluoroscopic|"
        r"firearms|sexual assault|empirical|indicated|state|fraud|self|doctor['’]s|microscopic|"
        r"cross|re)[- ]examinations?\b(?!\s*\((?:osce|approx|\d))",
        r"\bexaminations? (?:techniques?|findings|procedures?|couch|gloves)\b",
        r"\b(?:ct|mri)[- ]pre-examination\b",
        r"\b(?:performing|performance of) examinations\b",
        r"\bexamination on contemporary\b",
        r"\bexamination, (?:identification|and documentation)\b",
        r"\bculture under examination\b",
    )),
    # Grades when the sentence is about a student's record, findings otherwise.
    "results": Sense(
        everyday=_words(
            r"\b(?<!employers )(?:interpret|analys|analyz|communicat|disseminat|present|report|"
            r"discuss|evaluat|"
            r"synthesi[sz]|summari[sz]|visuali[sz]|integrat|translat|relat|generat|produc|"
            r"combin|critiqu)(?:e|es|ed|s|ing|ation|ations|ation of)? "
            r"(?:(?!exam|semester|unit|official|final|academic|ielts|toefl|school)[\w'’-]+,? ){0,4}"
            r"results\b(?! released)",
            r"\b(?:preliminary|experimental|research|statistical|laboratory|lab|"
            r"mathematical|approximation|theoretical|key|main|analysis|scientific|diagnostic|"
            r"models?|biostatistical|unexpected|fundamental|legal|search|survey|pathology|imaging|"
            r"numerical|empirical|quantitative|qualitative|study|project|investigation|"
            r"computational|simulation|clinical|negative|positive|significant|business) results\b",
            r"\bresults of (?:(?:the|a|an|their|these|this|such|your|any) )?(?:[\w'’-]+ ){0,2}"
            r"(?:analys[ei]s|experiments?|research|stud(?:y|ies)|investigations?|surveys?|tests?|"
            r"projects?|data|models?|calculations?|simulations?|measurements?|searches|evaluation)\b",
            r"\bresults (?:suggest|show|indicate|demonstrate|reveal|obtained from|will appear|"
            r"to (?:a|an|the|both|specific|specialist|various|different) )",
            # The verb: "a late form that results in a fail".
            r"\b(?:that|which|this|it|often|usually|typically|and|also) results (?:in|from)\b"
            r"(?! the host institution)",
            r"\bresults in (?:a|an|the (?:loss|formation|production|development|creation|"
            r"submission))\b",
        ),
        term_sentence=_words(
            r"\b(?:exams?|examinations?|semesters?|released?|transcripts?|gpa|wam|grades?|grading|"
            r"marks?|assessments?|academic|official|unofficial|thesis|mba|school|university|ielts|"
            r"toefl|pte|atar|vce|spm|stpm|uec|a-levels?|ib|qualifications?|units?|enrol\w*|"
            r"deferred|supplementary|withheld|wes|publish\w*|scored|graded|statement|applications?|admissions?|entry|"
            r"teaching periods?|progress|credit|graduat\w*|scholarships?|students?|applicants?|"
            r"tafe|certificates?|host institution|marking|employers)\b",
            r"\benglish (?:language )?tests?\b",
            r"\bget better results\b",
            r"\bachieving excellent results\b",
            r"\bresults come out\b",
            r"^\W*results (?:cancelled|and course completion|\(monash malaysia\))",
            r"^\W*provision of [\w'’]+ results\W*$",
            r"\b(?:my|your|their|final) results\b",
            r"^\W*(?:[\w'’-]+\W+){0,2}results\W*$",
        ),
    ),
}
_MONEY_OR_CARE = _words(
    r"\bwithdraw(?:s|ing|als?)?\W+(?:[\w'’-]+\W+){0,3}(?:cash|money|funds?|savings|consent|atms?)\b",
    r"\b(?:cash|epf|kwsp|drug|alcohol|opioid|nicotine|substance|atm|daily|overseas|safe|social) "
    r"withdrawals?\b",
    r"\bwithdrawals? (?:limits?|symptoms?|management|syndrome|disbursement)\b",
    r"\bwithdraw(?:s|ing)? (?:(?:the|your|an?|this|any|my|their|its) )?(?:new |previous )?"
    r"(?:offers?|applications?|submissions?|complaints?|appeals?|requests?|scholarships?|"
    r"loans?|participation)\b",
    # A special arrangements application, on the exams page.
    r"\bwithdraw it, select\b",
    r"\bdetox \(withdrawal\b",
    # An event a survival model waits for.
    r"\bwithdrawal, sickness\b",
    # The University taking something away, not a student leaving it.
    r"\bright to (?:[\w'’-]+,? ){0,6}withdraw\b",
)
#: "Withdrawing" is not a form of the term, but the model gave it the same wording.
_TAKING_BACK = _words(
    r"\bwithdrawing (?:(?:the|your|an?|their) )?(?:applications?|offers?|consent)\b")
SENSES["withdraw"] = SENSES["withdrawal"] = Sense(everyday=_MONEY_OR_CARE)
SENSES["marks"] = SENSES["mark"]
SENSES["offerings"] = SENSES["offering"]

#: Not the full stop of "Dr. Mark Ng" or "e.g. results".
_SENTENCE_END = re.compile(
    r"(?<!\bDr)(?<!\bMr)(?<!\bProf)(?<!\be\.g)(?<!\bi\.e)[.!?]\s|\n", re.IGNORECASE)
_WORD = re.compile(r"[a-z]+")
_PLURALS_NOT_TERMS = frozenset(f"{term}s" for term in SENSES if term in AMBIGUOUS_PLURALS)


_SENSE_WORD = re.compile(rf"\b(?:{'|'.join(SENSES)})", re.IGNORECASE)
_SENSE_WORDING = re.compile("|".join(
    sorted({re.escape(wording) for term in SENSES for wording in TERMS[term].values()})))


def _everyday(match: re.Match[str], forms: dict[str, str]) -> bool:
    """Whether this is the everyday word rather than the agreed term."""
    sense = SENSES.get(forms.get(match.group(1).lower(), ""))
    if sense is None:
        return False
    text = match.string
    start = max((m.end() for m in _SENTENCE_END.finditer(text, 0, match.start())), default=0)
    end = _SENTENCE_END.search(text, match.end())
    sentence = text[start:end.start() if end else len(text)]
    at, to = match.start(1) - start, match.end(1) - start
    if sense.everyday and any(
        m.start() < to and m.end() > at for m in sense.everyday.finditer(sentence)
    ):
        return True
    if sense.everyday_sentence and sense.everyday_sentence.search(sentence):
        return True
    return sense.term_sentence is not None and not sense.term_sentence.search(sentence)


def misread_sense(source: str, translated: str) -> bool:
    """Whether a translation has the agreed wording of a term for an everyday word.

    Only when nothing in the English asks for that wording: a sentence with the
    word in both senses is right to have it once.
    """
    # Every stored string is asked this every night, and the full pattern is the
    # whole glossary: first whether the wording and the word are there at all.
    if not _SENSE_WORDING.search(translated) or not _SENSE_WORD.search(source):
        return False
    forms, pattern, terms = _matcher(GENERAL)
    everyday: set[str] = set()
    for match in pattern.finditer(source):
        if _everyday(match, forms):
            everyday.update(terms[forms[match.group(1).lower()]].values())
    for word in _WORD.findall(source.lower()):
        # "Exclusions": a plural that is never the term, so it is not a form.
        if word in _PLURALS_NOT_TERMS:
            everyday.update(terms[word[:-1]].values())
    if _TAKING_BACK.search(source):
        everyday.update(terms["withdraw"].values())
    if not any(wording in translated for wording in everyday):
        return False
    wanted = [agreed for locale in LOCALES for _written, agreed in terms_in(source, locale)]
    return any(
        wording in translated and not any(wording in agreed for agreed in wanted)
        for wording in everyday
    )


#: Scope names accepted by ``protect`` and ``terms_in``.
GENERAL = "general"
STRUCTURE = "structure"
HANDBOOK = "handbook"

_ALL_TERMS: dict[str, dict[str, dict[str, str]]] = {
    GENERAL: TERMS,
    HANDBOOK: {**TERMS, **HANDBOOK_TERMS},
    STRUCTURE: {**TERMS, **HANDBOOK_TERMS, **STRUCTURE_TERMS},
}


def _compile(terms: dict[str, dict[str, str]]) -> tuple[dict[str, str], re.Pattern[str]]:
    """The lookup and the matcher for one set of terms.

    A form that is itself a listed term keeps its own entry: "credit points" is
    学分 whether or not "credit point" is.
    """
    forms: dict[str, str] = {term.lower(): term for term in terms}
    for term in terms:
        for form in _inflected(term):
            forms.setdefault(form.lower(), term)
    ordered = sorted(forms, key=lambda t: (-len(t), t))
    pattern = re.compile(
        r"(?<![A-Za-z0-9])(" + "|".join(re.escape(t) for t in ordered) + r")(?![A-Za-z0-9])",
        re.IGNORECASE,
    )
    return forms, pattern


_COMPILED = {scope: _compile(terms) for scope, terms in _ALL_TERMS.items()}

_FORMS, _PATTERN = _COMPILED[GENERAL]
_LOOKUP = _FORMS


def _matcher(scope: str) -> tuple[dict[str, str], re.Pattern[str], dict[str, dict[str, str]]]:
    """The forms, pattern and terms for a scope. An unknown scope is general."""
    forms, pattern = _COMPILED.get(scope, _COMPILED[GENERAL])
    return forms, pattern, _ALL_TERMS.get(scope, TERMS)

# Letter placeholders: the model rewrites digits (XX1XX came back as X22XX) but
# passes an unknown capitalised token through untouched.
_ALPHABET = "abcdefghijklmnopqrstuvwxyz"

# "Untouched" turned out to be a property of the particular token, not of
# invented tokens in general. Zqa survives most sentences and is transliterated
# in some - "What is Zqa?" came back as 什么是兹卡? - and reading the sentence
# does not tell you which. Measured over the 59 sentences that were actually
# failing on the live guides, with the token varied and nothing else:
#
#     #a#  32/59      <a>  28/59      Zqa  0/59 (this is the population it lost)
#     Qxa  30/59      Xya  20/59      a PUA character, or 〇a〇: 0/59
#
# No token carries them all, and the sentences each one loses are largely
# different sentences, so the caller works down this list until one comes back
# whole: 50 of the 59 are recovered that way. Zq stays at the front because
# every translation already stored was made with it and it is right about the
# other 99% of strings; the rest are in order of what they add after it.
MASKS: tuple[tuple[str, str], ...] = (
    ("Zq", ""),
    ("#", "#"),
    ("Qx", ""),
    ("<", ">"),
    ("Xy", ""),
)

_ANY_PLACEHOLDER = re.compile(
    "|".join(re.escape(pre) + "[a-z]+" + re.escape(suf) for pre, suf in MASKS)
)


def placeholder(index: int, mask: tuple[str, str] = MASKS[0]) -> str:
    """Zqa, Zqb, … Zqaa. Distinct, letters only, and not a real English word."""
    prefix, suffix = mask
    token = ""
    index += 1
    while index:
        index, remainder = divmod(index - 1, 26)
        token = _ALPHABET[remainder] + token
    return prefix + token + suffix


def whole_value(text: str, locale: str) -> str | None:
    """The agreed translation of a complete field value, if there is one.

    Checked before anything else: these are closed lists, so an exact match is
    both safer and better than translating them as prose.
    """
    entry = ENUMS.get(text.strip())
    if entry:
        return entry.get(locale)
    # A double degree names one value per half: "Level 7 - Bachelor Degree /
    # Level 9 - Master's Degree (Extended)". Both halves have to be known; one
    # half in English beside one in Chinese reads as a bug. The Handbook also
    # writes "X / X" for a double degree whose halves are the same level, and
    # that is said once.
    parts = [part.strip() for part in text.split(" / ")]
    if len(parts) < 2 or not all(part in ENUMS for part in parts):
        return None
    looked_up = [ENUMS[part].get(locale) for part in parts]
    done = [part for part in looked_up if part]
    if len(done) != len(looked_up):
        return None
    return done[0] if len(set(done)) == 1 else " / ".join(done)


# ---------------------------------------------------------------------------
# Values whose meaning is in their digits: dates, times of day, and codes.
#
# There is no grammar here for the model to contribute and everything to lose.
# On the census dates page "1 Aug 2024" was published as 2024年8月1日纽约 (New
# York), "1 Apr 2026" as 2026年4月1日（英语）, and "1 Jul – 30 Sep 2026" lost
# its start date altogether and became 2026年9月30日 - on the page that says
# when withdrawing stops being free. "before 5am" came back as 下午5点前,
# twelve hours out, and the unit code ATS1192 as 1192奥地利先令: ATS was the
# Austrian schilling, and the model would rather read a currency than a unit.
#
# So these are lifted out of the sentence the way a glossary term is, and put
# back either exactly as they arrived (a code) or in a form arithmetic decided
# (a date, a span of dates, a clock time). The model never sees one.

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
_MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
_DASH = r"\s*[-–—]\s*"
# The census dates page writes the weekday in front of the date, and a weekday
# left outside the mask is a weekday handed to the model: "Sat 28 Feb 2026" kept
# its Sat and so the whole row stayed English. It is arithmetic like the rest -
# the day is already in the date, so nothing needs looking up.
_WEEKDAY = r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.?"

# The month has to be capitalised, so that "3 may be enough" stays a sentence
# and does not become the third of May.
#
# Three shapes, longest first, because the dates pages are mostly spans and a
# span matched as its end date alone is how "1 Jul – 30 Sep 2026" came to be
# published as a single day in September.
_SPAN = (                                        # 1 Jul – 30 Sep 2026
    rf"(?P<sday>\d{{1,2}})\s+(?P<smonth>{_MONTH})(?:\s+(?P<syear>\d{{4}}))?"
    rf"{_DASH}"
    rf"(?P<eday>\d{{1,2}})\s+(?P<emonth>{_MONTH})(?:\s+(?P<eyear>\d{{4}}))?"
)
_DAY_SPAN = (                                    # 3–7 Jun 2026
    rf"(?P<rday>\d{{1,2}}){_DASH}(?P<rlast>\d{{1,2}})\s+"
    rf"(?P<rmonth>{_MONTH})(?:\s+(?P<ryear>\d{{4}}))?"
)
_DATE = (                                        # Sat 28 Feb 2026
    rf"(?:(?P<wday>{_WEEKDAY})\s+)?"
    rf"(?P<day>\d{{1,2}})\s+(?P<month>{_MONTH})(?:\s+(?P<year>\d{{4}}))?"
)
# "11.55pm", "12.30am", "5am". Monash writes the minutes after a full stop.
_CLOCK = r"(?P<hour>\d{1,2})(?:[.:](?P<minute>\d{2}))?\s?(?P<half>[ap]m|[AP]M)"
# An email address. "servicedesk@Monash.edu" was published as
# 服务台@Monash.edu on the academic integrity page - the address a student is
# told to write to when they cannot finish the compulsory module, translated
# into an address that does not exist. There is no grammar in an address.
_EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
# A web address. The glossary keeps "Monash" as written, and matched without
# regard to case it rewrote www.monash.edu as www.Monash.edu in 1,174 stored
# translations - and a path such as /mon2750-monash-innovation-guarantee is
# case-sensitive. Either a scheme or a www., or a bare host on a domain Monash
# links to; trailing punctuation belongs to the sentence.
_URL = (
    r"(?:https?://|www\.)[^\s<>\"'()\[\]]*[^\s<>\"'()\[\].,;:!?。，；：！？]"
    r"|[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:edu|com|org|net|gov)(?:\.(?:my|au))?"
    r"(?:/[^\s<>\"'()\[\]]*[^\s<>\"'()\[\].,;:!?。，；：！？])?"
)
# A unit code (ATS1192, MON1001), and the codes the dates pages hang off
# (S2-01, MO-TP1-01).
# An amount of money with its currency: RM1.10, RM 45,000, A$50, $31. The
# Malaysia printing page's "RM1.10 per page / per side" was published as
# 每页/每面 1.10 澳元 - the right number in the wrong country's dollars. The
# number check passed it. Kept as written, the amount reads the same in every
# language, and ``currencies_kept`` below catches a currency put next to it.
_MONEY = (
    r"(?:RM|MYR|AUD|USD|A\$|AU\$|US\$|\$)\s?\d+(?:,\d{3})*(?:\.\d+)?"
    r"(?:\s?(?:million|billion|bn|m|k)(?![A-Za-z]))?"
)
_UNIT_CODE = r"[A-Z]{2,4}\d{4}"
_PERIOD_CODE = r"[A-Z]{1,3}\d?-[A-Z0-9]{1,4}(?:-\d{1,2})?"

VERBATIM = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    + "|".join((_EMAIL, _URL, _SPAN, _DAY_SPAN, _DATE, _CLOCK, _MONEY, _UNIT_CODE, _PERIOD_CODE))
    + r")(?![A-Za-z0-9])"
)
_SPAN_ONLY = re.compile(rf"^{_SPAN}$")
_DAY_SPAN_ONLY = re.compile(rf"^{_DAY_SPAN}$")
_DATE_ONLY = re.compile(rf"^{_DATE}$")
_CLOCK_ONLY = re.compile(rf"^{_CLOCK}$")

# What separates the two ends of a span, once it is in the target language.
_TO = {"zh": "至"}


def has_verbatim(text: str) -> bool:
    """Whether this string carries a date, a time or a code.

    The caller uses it to decide that a sentence is not worth a second attempt
    with nothing masked: unmasked is how "1 Aug 2024" acquired a New York.
    """
    return bool(VERBATIM.search(text))


def _written_date(day: int, month: int, year: str | None, locale: str) -> str:
    return f"{year}年{month}月{day}日" if year else f"{month}月{day}日"


def _written_day(day: int, locale: str) -> str:
    return f"{day}日"


# Written after the date rather than before it, which is the order
# Chinese uses.
_WEEKDAYS = {
    "mon": {"zh": "周一"},
    "tue": {"zh": "周二"},
    "wed": {"zh": "周三"},
    "thu": {"zh": "周四"},
    "fri": {"zh": "周五"},
    "sat": {"zh": "周六"},
    "sun": {"zh": "周日"},
}


def _written_weekday(written: str, locale: str) -> str:
    day = _WEEKDAYS[written.lower()[:3]][locale]
    return f"（{day}）"


def _month_number(written: str) -> int:
    return _MONTHS[written.lower()[:3]]


def rendered_verbatim(value: str, locale: str) -> str:
    """What a date, span, time or code should read as. Arithmetic, not translation."""
    span = _SPAN_ONLY.match(value)
    if span:
        # One year written at the end covers both ends of the span, which is
        # how the Handbook and the dates pages write it.
        start_year = span["syear"] or span["eyear"]
        first = _written_date(
            int(span["sday"]), _month_number(span["smonth"]), start_year, locale
        )
        second = _written_date(
            int(span["eday"]), _month_number(span["emonth"]), span["eyear"], locale
        )
        if span["eyear"] and span["eyear"] == start_year and not span["syear"]:
            # Both ends in the same year: say the year once, at the front.
            second = _written_date(
                int(span["eday"]), _month_number(span["emonth"]), None, locale
            )
        return f"{first}{_TO[locale]}{second}"
    days = _DAY_SPAN_ONLY.match(value)
    if days:
        first = _written_date(
            int(days["rday"]), _month_number(days["rmonth"]), days["ryear"], locale
        )
        return f"{first}{_TO[locale]}{_written_day(int(days['rlast']), locale)}"
    date = _DATE_ONLY.match(value)
    if date:
        written = _written_date(
            int(date["day"]), _month_number(date["month"]), date["year"], locale
        )
        if date["wday"]:
            written += _written_weekday(date["wday"], locale)
        return written
    clock = _CLOCK_ONLY.match(value)
    if clock:
        # 24-hour, which Chinese writes without an am or a pm to get
        # wrong: 11.55pm is 23:55 and 12.30am is 00:30.
        hour = int(clock["hour"]) % 12 + (12 if clock["half"].lower() == "pm" else 0)
        return f"{hour:02d}:{int(clock['minute'] or 0):02d}"
    return value  # a code, and the code is what a student matches against


def protect(
    text: str, locale: str, mask: tuple[str, str] = MASKS[0], *, scope: str = GENERAL
) -> tuple[str, list[str]]:
    """Replace every known term, date, time and code with a placeholder.

    Returns the masked text and the replacements, in placeholder order. The
    ``mask`` is the retry handle: the same sentence masked with a different
    token is a different problem to the model, and often an easier one.

    ``scope`` picks which terms are in play - see ``STRUCTURE_TERMS`` for the
    handful whose sense depends on the kind of page they are on.
    """
    forms, pattern, terms = _matcher(scope)
    replacements: list[str] = []

    def keep(match: re.Match[str]) -> str:
        replacements.append(rendered_verbatim(match.group(0), locale))
        return placeholder(len(replacements) - 1, mask)

    text = VERBATIM.sub(keep, text)

    def swap(match: re.Match[str]) -> str:
        translated = terms[forms[match.group(1).lower()]].get(locale)
        if not translated or _everyday(match, forms):
            return match.group(0)
        replacements.append(translated)
        return placeholder(len(replacements) - 1, mask)

    return pattern.sub(swap, text), replacements


def terms_in(text: str, locale: str, *, scope: str = GENERAL) -> list[tuple[str, str]]:
    """The reserved terms this string uses: (English as written, agreed wording).

    ``protect`` returns only the agreed side, which is all a placeholder needs.
    Repairing a translation needs the English too: to find what the model made
    of a term, you have to be able to ask it to translate that term.
    """
    forms, pattern, terms = _matcher(scope)
    found: list[tuple[str, str]] = []
    seen: set[str] = set()

    def note(match: re.Match[str]) -> str:
        written = match.group(1)
        agreed = terms[forms[written.lower()]].get(locale)
        if agreed and written.lower() not in seen and not _everyday(match, forms):
            seen.add(written.lower())
            found.append((written, agreed))
        return match.group(0)

    # Not inside an address: "monash" in www.monash.edu is not a term, and
    # listing it told the model to write Monash there.
    pattern.sub(note, VERBATIM.sub(" ", text))
    return found


def addresses_kept(source: str, translated: str) -> str:
    """Put back any address the translation changed only the case of.

    A model, or a term restored inside a link, can turn www.monash.edu into
    www.Monash.edu. The host still works; the path may not. Also used on
    stored translations, which were made before addresses were masked.
    """
    for found in re.finditer(_URL + "|" + _EMAIL, source):
        written = found.group(0)
        translated = re.sub(
            r"(?<![A-Za-z0-9])" + re.escape(written) + r"(?![A-Za-z0-9])",
            _literal(written), translated, flags=re.IGNORECASE,
        )
    return translated


def _literal(text: str) -> Callable[[re.Match[str]], str]:
    """A re.sub replacement that puts back `text` as written, backslashes and all."""
    return lambda _match: text


def addresses_lost(source: str, translated: str) -> bool:
    """Whether a web or email address in ``source`` is not in the translation
    as written, even after ``addresses_kept``. Translations stored before
    addresses were masked had the glossary inside the path:
    forms.monash.edu/enrolment-amendment became forms.Monash.edu/选课注册-amendment,
    an address that does not exist."""
    kept = addresses_kept(source, translated)
    return any(found.group(0) not in kept for found in re.finditer(_URL + "|" + _EMAIL, source))


# Which currencies a text is in. On the English side "RM" counts only in front
# of a number or as a column's unit, "Fee (RM)" (it is also a room, and a
# person's initials), and the codes only in capitals ("for aud" is not money).
# "$" in front of an amount is how the Australian pages write Australian
# dollars, so 澳元 is a fair rendering of it and 美元 is not; the word "dollars"
# alone can be either ("billions of dollars invested through foreign aid"). The
# translated side lists the ways Chinese writes each currency.
_CURRENCY_SOURCE = {
    "MYR": re.compile(r"(?<![A-Za-z])(?:RM\s?\d|RM(?=\s*\))|MYR(?![A-Za-z]))|(?i:\bringgit)"),
    "AUD": re.compile(r"(?<![A-Za-z])(?:AUD(?![A-Za-z])|AU?\$)|(?i:\bAustralian dollars?)"),
    "USD": re.compile(r"(?<![A-Za-z])(?:USD(?![A-Za-z])|US\$)|(?i:\bUS dollars?)"),
}
_DOLLAR_SIGN = re.compile(r"(?<![A-Za-z$])\$\s?\d")
_DOLLAR_WORD = re.compile(r"\bdollars?\b", re.IGNORECASE)
_CURRENCY_TARGET = {
    "MYR": re.compile(
        r"(?<![A-Za-z-])(?:RM|MYR)(?![A-Za-z])|令吉|林吉特|马币|马来西亚币|马来西亚元"
    ),
    "AUD": re.compile(
        r"(?<![A-Za-z])(?:AUD(?![A-Za-z])|AU?\$)"
        r"|澳元|澳币|澳幣|澳大利亚元"
    ),
    # 去美元化 is de-dollarisation, a word and not an amount.
    "USD": re.compile(r"(?<![A-Za-z])(?:USD(?![A-Za-z])|US\$)|美元(?!化)|美金"),
}


def currencies_kept(source: str, translated: str) -> bool:
    """Whether a translation is in the same currencies as its English.

    Fails when it names a currency the English does not (1.10 澳元 for
    RM1.10), or drops one the English has (1.10 元). A failed string is not
    used: the reader gets the English, which at least has the right money.
    """
    have = {name for name, rx in _CURRENCY_SOURCE.items() if rx.search(source)}
    allowed = set(have)
    if _DOLLAR_SIGN.search(source):
        allowed.add("AUD")
    if _DOLLAR_WORD.search(source):
        allowed |= {"AUD", "USD"}
    named = {name for name, rx in _CURRENCY_TARGET.items() if rx.search(translated)}
    if named - allowed:
        return False
    return all(
        name in named or _CURRENCY_SOURCE[name].search(translated) for name in have
    )



# A number of three digits or more - a year, a phone number, a meeting ID, an
# amount - is copied as written, so one the translation does not have was
# changed or dropped. February 2021 intake came back as 2022年2月, July 2026 as
# 2027年7月, a Zoom ID 89367936761 as an apology, and +61 3 990 59987 was left
# out. Grouping is not a change (45,000 and 45000), nor is a magnitude written
# the Chinese way (250 million is 2.5亿), nor a decade (the 1980s is 20 世纪 80 年代).
_LONG_NUMBER = re.compile(r"(?<![\d.])\d{3,}(?![\d]|['’]?s\b)")
_GROUPED = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")
_MAGNITUDE = re.compile(r"\s?(?:million|billion|thousand|bn|m|k)(?![A-Za-z])", re.IGNORECASE)
_ADDRESS = re.compile(_URL + "|" + _EMAIL)


def numbers_kept(source: str, translated: str) -> bool:
    """Whether every long number in the English is in the translation."""
    text = _GROUPED.sub("", _ADDRESS.sub(" ", source))
    target = _GROUPED.sub("", translated)
    # Spaces inside a number are layout: 990 59987 and 99059987.
    joined = re.sub(r"(?<=\d)\s+(?=\d)", "", target)
    for found in _LONG_NUMBER.finditer(text):
        if _MAGNITUDE.match(text, found.end()):
            continue
        if found.group(0) == "101" and "入门" in translated:
            continue  # "Economics 101" is 经济学入门
        if found.group(0) not in target and found.group(0) not in joined:
            return False
    return True


# The model saying it will not translate, stored as the translation:
# 很抱歉，我无法提供该会议的链接 in place of a Zoom meeting ID.
_REFUSAL = re.compile(
    r"很抱歉|抱歉[，,]?\s?我|我(?:无法|不能)|无法为您(?:翻译|提供|协助|处理)"
    r"|作为(?:一个)?(?:AI|人工智能)"
    r"|(?i:\bI(?:['’]m| am) sorry\b|\bI (?:cannot|can['’]t)\b|\bas an AI\b)"
)
# Monash writes the apostrophe curly ("I can’t log in"), so both spellings: a
# straight-only match threw away every rendering of those FAQ questions.
_APOLOGY = re.compile(
    r"\b(?:sorry|apologi[sz]e|unable|cannot|can['’]?t|can not|could(?:n['’]?t| not)"
    r"|not able|won['’]?t be able|regret)\b",
    re.IGNORECASE,
)


# 无法提供 without a "we" or a "sorry" is also how Chinese says that something is
# not available. "Opportunities to make up missed scheduled CLEs may not be
# available" is 可能无法提供补课机会, and the attendance rules of 14 units stayed
# English over it. So it only counts when the English denies nothing.
_BARE_REFUSAL = re.compile(r"无法(?:翻译|提供|协助|处理)")
_NEGATION = re.compile(
    r"\b(?:not|no|never|neither|nor|without|unavailable|fail(?:s|ed|ing|ure)?)\b|n['’]t\b",
    re.IGNORECASE,
)


def refused(source: str, translated: str) -> bool:
    """Whether the translation is the model declining, not a translation."""
    if _APOLOGY.search(source):
        return False
    if _REFUSAL.search(translated):
        return True
    return bool(_BARE_REFUSAL.search(translated)) and not _NEGATION.search(source)


@functools.lru_cache(maxsize=100_000)
def facts_kept(source: str, translated: str) -> bool:
    """Everything a translation copies as written is still there: the money in
    its currency, every web and email address, every long number. And it is a
    translation, not the model declining. Checked when a string is translated,
    when a stored one is reused, and when a machine one is read, so a string
    that fails is shown in English until it is translated again."""
    return fact_lost(source, translated) is None


def fact_lost(source: str, translated: str) -> str | None:
    """Which check of ``facts_kept`` a translation fails, or ``None``."""
    # Read for every machine string on every page, so the slow checks only
    # where they can fail.
    if _MAY_BE_MONEY.search(source + translated) and not currencies_kept(source, translated):
        return "currency"
    if _HAS_LONG_NUMBER.search(source) and not numbers_kept(source, translated):
        return "long number"
    if _MAY_BE_ADDRESS.search(source) and addresses_lost(source, translated):
        return "address"
    return "refusal" if refused(source, translated) else None


_MAY_BE_MONEY = re.compile(
    r"RM|MYR|AUD|USD|\$|(?i:ringgit|dollar)|令吉|林吉特|马币|马来西亚[币元]|澳[元币幣]|澳大利亚元|美[元金]"
)
_HAS_LONG_NUMBER = re.compile(r"\d{3}")
_MAY_BE_ADDRESS = re.compile(r"@|://|www\.|\.(?:edu|com|org|net|gov)\b", re.IGNORECASE)

def restore(
    text: str, replacements: list[str], mask: tuple[str, str] = MASKS[0]
) -> str:
    """Put the agreed wording back where the placeholders are.

    Longest placeholder first: without it ``Zqa`` matches inside ``Zqaa``.
    """
    for index in sorted(
        range(len(replacements)), key=lambda i: -len(placeholder(i, mask))
    ):
        text = text.replace(placeholder(index, mask), replacements[index])
    return text


def placeholders_survived(
    text: str, count: int, mask: tuple[str, str] = MASKS[0]
) -> bool:
    """Whether every placeholder made it through a translation intact.

    The model usually copies these tokens and occasionally transliterates one:
    "What is Zqa?" came back from a live page as 什么是兹卡?. Restoring cannot
    find a token that is no longer there, so the reader would be shown a
    nonsense word where a term should be. The caller keeps the English instead.
    """
    return all(placeholder(index, mask) in text for index in range(count))


def is_only_placeholders(text: str) -> bool:
    """True when nothing is left for the translator to do.

    A string that is entirely a known term - most unit titles, every campus
    name - must not be sent to the model: asked to translate the bare token
    ``Zqa`` it returns 兹卡.
    """
    return not re.search(r"[A-Za-z]", _ANY_PLACEHOLDER.sub("", text))
