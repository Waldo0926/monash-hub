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

LOCALES = ("zh", "ja", "ko")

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
        "ja": "履修取消期限（census date）",
        "ko": "수강 철회 마감일(census date)",
    },
    "census dates": {
        "zh": "census dates（学籍统计日）",
        "ja": "履修取消期限（census dates）",
        "ko": "수강 철회 마감일(census dates)",
    },
    # Japanese and Korean get the noun, not the verb: the model conjugates
    # whatever stands in the verb's place, and 履修取消する came back as
    # 履修取消するする, 철회하다 as 철회하다할수있는.
    "withdraw": {
        "zh": "退选",
        "ja": "履修取消",
        "ko": "철회",
    },
    "withdrawal": {
        "zh": "退选",
        "ja": "履修取消",
        "ko": "철회",
    },
    "discontinue": {
        "zh": "退课",
        "ja": "履修を取りやめる",
        "ko": "수강 중단",
    },
    "intermission": {
        "zh": "休学（intermission）",
        "ja": "休学（intermission）",
        "ko": "휴학(intermission)",
    },
    "tuition fees": {
        "zh": "学费",
        "ja": "授業料",
        "ko": "학비",
    },
    "fee liability": {
        "zh": "学费责任",
        "ja": "授業料の支払い義務",
        "ko": "학비 납부 의무",
    },
    "HECS-HELP": {
        "zh": "HECS-HELP 贷款",
        "ja": "HECS-HELP ローン",
        "ko": "HECS-HELP 대출",
    },
    "FEE-HELP": {
        "zh": "FEE-HELP 贷款",
        "ja": "FEE-HELP ローン",
        "ko": "FEE-HELP 대출",
    },
    "Commonwealth supported place": {
        "zh": "联邦资助学额（CSP）",
        "ja": "連邦政府支援枠（CSP）",
        "ko": "연방 지원 정원(CSP)",
    },

    # --- marks and progression ----------------------------------------------
    "weighted average mark": {
        "zh": "加权平均分（WAM）",
        "ja": "加重平均点（WAM）",
        "ko": "가중 평균 점수(WAM)",
    },
    "WAM": {
        "zh": "WAM（加权平均分）",
        "ja": "WAM（加重平均点）",
        "ko": "WAM(가중 평균 점수)",
    },
    "grade point average": {
        "zh": "平均绩点（GPA）",
        "ja": "成績評価平均（GPA）",
        "ko": "평균 평점(GPA)",
    },
    "GPA": {
        "zh": "GPA（平均绩点）",
        "ja": "GPA（成績評価平均）",
        "ko": "GPA(평균 평점)",
    },
    "hurdle requirement": {
        "zh": "及格门槛要求",
        "ja": "必須到達要件",
        "ko": "필수 통과 요건",
    },
    "hurdle": {
        "zh": "及格门槛",
        "ja": "必須到達要件",
        "ko": "필수 통과 요건",
    },
    "pass mark": {
        "zh": "及格分数",
        "ja": "合格点",
        "ko": "합격 점수",
    },
    "marks": {
        "zh": "分数",
        "ja": "点数",
        "ko": "점수",
    },
    "mark": {
        "zh": "分数",
        "ja": "点数",
        "ko": "점수",
    },
    "grades": {
        "zh": "成绩等级",
        "ja": "成績評価",
        "ko": "성적 등급",
    },
    "grade": {
        "zh": "成绩等级",
        "ja": "成績評価",
        "ko": "성적 등급",
    },
    "results": {
        "zh": "成绩",
        "ja": "成績",
        "ko": "성적",
    },
    "academic progress": {
        "zh": "学业进度审查",
        "ja": "学業進捗審査",
        "ko": "학업 진도 심사",
    },
    "unsatisfactory progress": {
        "zh": "学业进度不达标", "ja": "学業進捗不良", "ko": "학업 진도 미달",
    },
    "exclusion": {
        "zh": "退学处理（exclusion）",
        "ja": "除籍（exclusion）",
        "ko": "제적(exclusion)",
    },
    "academic misconduct": {
        "zh": "学术不端",
        "ja": "学術不正行為",
        "ko": "학업 부정행위",
    },
    "Academic Progress Committee": {
        "zh": "学业进度委员会（APC）",
        "ja": "学業進捗委員会（APC）",
        "ko": "학업 진도 위원회(APC)",
    },
    "Exclusion Appeals Panel": {
        "zh": "退学申诉委员会（EAP）",
        "ja": "除籍不服審査委員会（EAP）",
        "ko": "제적 이의 심사위원회(EAP)",
    },
    "Student Misconduct Panel": {
        "zh": "学生违纪审理委员会",
        "ja": "学生不正行為審査委員会",
        "ko": "학생 부정행위 심사위원회",
    },
    "academic integrity": {
        "zh": "学术诚信",
        "ja": "学術的誠実性",
        "ko": "학문적 진실성",
    },
    "plagiarism": {
        "zh": "抄袭",
        "ja": "剽窃",
        "ko": "표절",
    },
    "collusion": {
        "zh": "合谋作弊",
        "ja": "共謀不正",
        "ko": "공모 부정행위",
    },

    # --- assessment ----------------------------------------------------------
    "special consideration": {
        "zh": "特殊考虑（special consideration）",
        "ja": "特別配慮（special consideration）",
        "ko": "특별 고려(special consideration)",
    },
    "deferred assessment": {
        "zh": "延期考核",
        "ja": "追試",
        "ko": "추후 평가",
    },
    "supplementary assessment": {
        "zh": "补考",
        "ja": "再評価",
        "ko": "보충 평가",
    },
    # The grounds for intermission, a reduced load or leaving a course early
    # on a student visa. Taken word by word it came out as 有同情心或令人信服的情况.
    "compassionate or compelling circumstances": {
        "zh": "恩恤或特殊情况（compassionate or compelling circumstances）",
        "ja": "やむを得ない事情（compassionate or compelling circumstances）",
        "ko": "인도적 또는 불가피한 사정(compassionate or compelling circumstances)",
    },
    # The two kinds of hurdle Monash distinguishes, and what failing one is
    # called. "hurdle" alone is 及格门槛; these keep the English beside it
    # because the policy pages and Moodle only ever use the English names.
    "threshold hurdle": {
        "zh": "分数及格门槛（threshold hurdle）",
        "ja": "最低点要件（threshold hurdle）",
        "ko": "최저 점수 통과 요건(threshold hurdle)",
    },
    "competency hurdle": {
        "zh": "能力及格门槛（competency hurdle）",
        "ja": "能力到達要件（competency hurdle）",
        "ko": "역량 통과 요건(competency hurdle)",
    },
    "hurdle fail": {
        "zh": "未达及格门槛（Hurdle Fail）",
        "ja": "必須要件不合格（Hurdle Fail）",
        "ko": "필수 요건 불합격(Hurdle Fail)",
    },
    # A further attempt at a failed competency hurdle, within the teaching
    # period. Not a supplementary assessment (补考), and the two have different
    # rules - so not 补考 either.
    "additional assessment": {
        "zh": "额外考核（additional assessment）",
        "ja": "追加評価（additional assessment）",
        "ko": "추가 평가(additional assessment)",
    },
    "final assessment": {
        "zh": "期末考核",
        "ja": "期末評価",
        "ko": "기말 평가",
    },
    "assessment task": {
        "zh": "考核任务",
        "ja": "評価課題",
        "ko": "평가 과제",
    },
    "assessment": {
        "zh": "考核",
        "ja": "評価",
        "ko": "평가",
    },
    "examination": {
        "zh": "考试",
        "ja": "試験",
        "ko": "시험",
    },
    "eExam": {
        "zh": "电子考试（eExam）",
        "ja": "eExam（電子試験）",
        "ko": "eExam(전자 시험)",
    },
    "quiz": {
        "zh": "小测",
        "ja": "小テスト",
        "ko": "퀴즈",
    },
    # Terms the model reached for an anatomy textbook to render. "in-semester
    # assessments" - the plural, which was not here - came back as 子宫内评估,
    # an intrauterine assessment, on the paragraph that says what it takes to
    # pass; "ductile versus brittle" as 阴道与刚性; "a cover letter" as 封面信,
    # a letter about a book jacket.
    "in-semester assessments": {
        "zh": "学期内考核", "ja": "学期中の評価", "ko": "학기 중 평가",
    },
    "in-semester": {"zh": "学期内", "ja": "学期中", "ko": "학기 중"},
    "cover letter": {"zh": "求职信", "ja": "カバーレター", "ko": "자기소개서"},
    "ductile": {"zh": "韧性", "ja": "延性", "ko": "연성"},
    "brittle": {"zh": "脆性", "ja": "脆性", "ko": "취성"},
    "threshold mark hurdles": {
        "zh": "及格门槛分数要求", "ja": "最低到達点の要件", "ko": "최저 통과 점수 요건",
    },
    "threshold mark": {"zh": "及格门槛分数", "ja": "最低到達点", "ko": "최저 통과 점수"},
    "fail grade": {"zh": "不及格成绩", "ja": "不合格の成績", "ko": "불합격 성적"},

    # The field names a Handbook entry is most likely to use, and the ones a
    # general translator renders as ordinary words: "Deep learning" is a unit
    # title and came back as 深入学习, studying something in depth.
    "deep learning": {"zh": "深度学习", "ja": "深層学習", "ko": "딥러닝"},
    "reinforcement learning": {"zh": "强化学习", "ja": "強化学習", "ko": "강화학습"},
    "supervised learning": {"zh": "监督学习", "ja": "教師あり学習", "ko": "지도학습"},
    "unsupervised learning": {"zh": "无监督学习", "ja": "教師なし学習", "ko": "비지도학습"},
    "neural networks": {"zh": "神经网络", "ja": "ニューラルネットワーク", "ko": "신경망"},
    "neural network": {"zh": "神经网络", "ja": "ニューラルネットワーク", "ko": "신경망"},
    "natural language processing": {
        "zh": "自然语言处理", "ja": "自然言語処理", "ko": "자연어 처리",
    },
    "computer vision": {"zh": "计算机视觉", "ja": "コンピュータビジョン", "ko": "컴퓨터 비전"},
    "data science": {"zh": "数据科学", "ja": "データサイエンス", "ko": "데이터 사이언스"},
    "in-semester assessment": {
        "zh": "学期内考核",
        "ja": "学期中の評価",
        "ko": "학기 중 평가",
    },
    "extension": {
        "zh": "延期",
        "ja": "提出期限延長",
        "ko": "제출 기한 연장",
    },

    # --- Handbook structure --------------------------------------------------
    "credit points": {
        "zh": "学分",
        "ja": "単位数",
        "ko": "학점",
    },
    "credit point": {
        "zh": "学分",
        "ja": "単位数",
        "ko": "학점",
    },
    # *Credit* is three different words here and only one of them is banking.
    # A bare "credit" is left out on purpose: on the finance units - credit
    # risk, credit scoring, consumer credit - 信贷 is right, and pinning the
    # word would break them. What is pinned is the phrases where it is not:
    # the exchange boilerplate that says 189 times over that fees and credit
    # are handled accurately, and the grade that sits between a pass and a
    # distinction.
    "fees and credit": {
        "zh": "学费与学分", "ja": "授業料と単位", "ko": "학비와 학점",
    },
    "academic credit": {
        "zh": "学分减免", "ja": "単位認定", "ko": "학점 인정",
    },
    "credit for prior learning": {
        "zh": "既往学习的学分减免", "ja": "既修学習の単位認定", "ko": "기존 학습 학점 인정",
    },
    "Pass with Credit": {
        "zh": "Pass with Credit（良好通过）",
        "ja": "Pass with Credit（良）",
        "ko": "Pass with Credit(양호)",
    },
    "credit card": {"zh": "信用卡", "ja": "クレジットカード", "ko": "신용카드"},
    "debit card": {"zh": "借记卡", "ja": "デビットカード", "ko": "체크카드"},
    "credit transfer": {
        "zh": "学分减免",
        "ja": "単位認定",
        "ko": "학점 인정",
    },
    "prerequisites": {
        "zh": "先修课程",
        "ja": "履修前提科目",
        "ko": "선수 과목",
    },
    "prerequisite": {
        "zh": "先修课程",
        "ja": "履修前提科目",
        "ko": "선수 과목",
    },
    "corequisite": {
        "zh": "同修课程",
        "ja": "同時履修科目",
        "ko": "동시 수강 과목",
    },
    "co-requisites": {
        "zh": "同修课程",
        "ja": "同時履修科目",
        "ko": "동시 수강 과목",
    },
    "co-requisite": {
        "zh": "同修课程",
        "ja": "同時履修科目",
        "ko": "동시 수강 과목",
    },
    "corequisites": {
        "zh": "同修课程",
        "ja": "同時履修科目",
        "ko": "동시 수강 과목",
    },
    # 禁修, not 互斥: a prohibition runs one way (ETW1001 lists ETW2001, not the
    # reverse), and 互斥 tells a student it runs both.
    "prohibition": {
        "zh": "禁修课程",
        "ja": "履修不可科目",
        "ko": "중복 수강 불가 과목",
    },
    "prohibitions": {
        "zh": "禁修课程",
        "ja": "履修不可科目",
        "ko": "중복 수강 불가 과목",
    },
    "enrolment rules": {
        "zh": "选课规则",
        "ja": "履修規則",
        "ko": "수강 규정",
    },
    "teaching period": {
        "zh": "开课学期",
        "ja": "開講期",
        "ko": "개설 학기",
    },
    "teaching periods": {
        "zh": "开课学期",
        "ja": "開講期",
        "ko": "개설 학기",
    },
    "offering": {
        "zh": "开课信息",
        "ja": "開講情報",
        "ko": "개설 정보",
    },
    "offerings": {
        "zh": "开课信息",
        "ja": "開講情報",
        "ko": "개설 정보",
    },
    "attendance mode": {
        "zh": "授课方式",
        "ja": "受講形態",
        "ko": "수업 방식",
    },
    "workload requirements": {
        "zh": "工作量要求",
        "ja": "学習時間の目安",
        "ko": "학습량 요건",
    },
    "workload": {
        "zh": "工作量",
        "ja": "学習時間",
        "ko": "학습량",
    },
    "learning outcomes": {
        "zh": "学习成果",
        "ja": "学習成果",
        "ko": "학습 성과",
    },
    "learning outcome": {
        "zh": "学习成果",
        "ja": "学習成果",
        "ko": "학습 성과",
    },
    "chief examiners": {
        "zh": "课程负责人",
        "ja": "科目責任者",
        "ko": "과목 책임자",
    },
    "chief examiner": {
        "zh": "课程负责人",
        "ja": "科目責任者",
        "ko": "과목 책임자",
    },
    "unit coordinators": {
        "zh": "课程协调人",
        "ja": "科目コーディネーター",
        "ko": "과목 코디네이터",
    },
    "unit coordinator": {
        "zh": "课程协调人",
        "ja": "科目コーディネーター",
        "ko": "과목 코디네이터",
    },
    "handbook": {
        "zh": "Handbook",
        "ja": "Handbook",
        "ko": "Handbook",
    },
    "unit code": {
        "zh": "课程代码",
        "ja": "科目コード",
        "ko": "과목 코드",
    },
    "units": {
        "zh": "课程",
        "ja": "科目",
        "ko": "과목",
    },
    "unit": {
        "zh": "课程",
        "ja": "科目",
        "ko": "과목",
    },
    "course": {
        "zh": "学位课程",
        "ja": "コース（学位課程）",
        "ko": "학위 과정",
    },
    # Longer than "course", so matched first: 学位课程的行动 was on a live page.
    "course of action": {
        "zh": "行动方案",
        "ja": "対応策",
        "ko": "조치 방안",
    },
    "courses": {
        "zh": "学位课程",
        "ja": "コース（学位課程）",
        "ko": "학위 과정",
    },
    "elective": {
        "zh": "选修课",
        "ja": "選択科目",
        "ko": "선택 과목",
    },
    "core unit": {
        "zh": "必修课程",
        "ja": "必修科目",
        "ko": "필수 과목",
    },
    "specialisation": {
        "zh": "专业方向",
        "ja": "専攻分野",
        "ko": "전공 분야",
    },
    "area of study": {
        "zh": "学习方向",
        "ja": "学習領域",
        "ko": "학습 영역",
    },
    "areas of study": {
        "zh": "学习方向",
        "ja": "学習領域",
        "ko": "학습 영역",
    },

    # --- enrolment and admin -------------------------------------------------
    "enrolment": {
        "zh": "选课注册",
        "ja": "履修登録",
        "ko": "수강 신청",
    },
    "enrol": {
        "zh": "选课注册",
        "ja": "履修登録",
        "ko": "수강 신청",
    },
    # Longer first, or the hyphen lets *enrolment* match inside *Re-enrolment*
    # and WES's own menu came out as 选课注册/Re-选课注册.
    "re-enrolment": {
        "zh": "重新注册",
        "ja": "再履修登録",
        "ko": "재등록",
    },
    "re-enrol": {
        "zh": "重新注册",
        "ja": "再履修登録",
        "ko": "재등록",
    },
    "cross-institutional study": {
        "zh": "跨校修读", "ja": "他大学での履修", "ko": "타 대학 수강",
    },
    "academic transcript": {
        "zh": "成绩单",
        "ja": "成績証明書",
        "ko": "성적 증명서",
    },
    "transcript": {
        "zh": "成绩单",
        "ja": "成績証明書",
        "ko": "성적 증명서",
    },
    # Left to the model, "apply to graduate" in Japanese was applying to
    # graduate school (大学院).
    "apply to graduate": {
        "zh": "申请毕业",
        "ja": "卒業申請",
        "ko": "졸업 신청",
    },
    "graduation": {
        "zh": "毕业",
        "ja": "卒業",
        "ko": "졸업",
    },
    "timetable": {
        "zh": "课表",
        "ja": "時間割",
        "ko": "시간표",
    },
    "Allocate+": {
        "zh": "Allocate+（选课系统）",
        "ja": "Allocate+（時間割システム）",
        "ko": "Allocate+(수강 시스템)",
    },
    "WES": {
        "zh": "WES（学生系统）",
        "ja": "WES（学生システム）",
        "ko": "WES(학생 시스템)",
    },
    "Moodle": {
        "zh": "Moodle",
        "ja": "Moodle",
        "ko": "Moodle",
    },
    # Monash's own name for where the rules live. Left to itself the model
    # reads "bank" as the financial kind and renders it 政策银行.
    "policy bank": {
        "zh": "政策库（policy bank）",
        "ja": "ポリシーバンク（policy bank）",
        "ko": "정책 모음(policy bank)",
    },
    "policies and procedures": {
        "zh": "政策与流程",
        "ja": "ポリシーと手続き",
        "ko": "정책 및 절차",
    },

    # --- international students ---------------------------------------------
    "student visa": {
        "zh": "学生签证",
        "ja": "学生ビザ",
        "ko": "학생 비자",
    },
    "Confirmation of Enrolment": {
        "zh": "入学确认书（CoE）", "ja": "在学証明（CoE）", "ko": "입학 확인서(CoE)",
    },
    "CoE": {
        "zh": "CoE（入学确认书）",
        "ja": "CoE（在学証明）",
        "ko": "CoE(입학 확인서)",
    },
    "Overseas Student Health Cover": {
        "zh": "留学生医疗保险（OSHC）",
        "ja": "留学生健康保険（OSHC）",
        "ko": "유학생 의료보험(OSHC)",
    },
    "OSHC": {
        "zh": "OSHC（留学生医疗保险）",
        "ja": "OSHC（留学生健康保険）",
        "ko": "OSHC(유학생 의료보험)",
    },
    "full-time study load": {
        "zh": "全日制学习负荷",
        "ja": "フルタイムの履修量",
        "ko": "전일제 수강 부담",
    },
    "full-time load": {
        "zh": "全日制学习负荷",
        "ja": "フルタイムの履修量",
        "ko": "전일제 수강 부담",
    },
    # The certificate itself. Korean got a transliteration, 테스트아머.
    "testamur": {
        "zh": "毕业证书",
        "ja": "学位記",
        "ko": "학위증",
    },
    # Longer than "Department of", which would make it an academic department
    # (学科：内務省).
    "Department of Home Affairs": {
        "zh": "澳大利亚内政部",
        "ja": "オーストラリア内務省",
        "ko": "호주 내무부",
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
        "ja": "電子ビザ承認レター（eVAL）",
        "ko": "전자 비자 승인서(eVAL)",
    },
    "student pass": {"zh": "学生签证（student pass）", "ja": "学生パス（student pass）",
                     "ko": "학생 패스(student pass)"},
    "Student Pass": {"zh": "学生签证（Student Pass）", "ja": "学生パス（Student Pass）",
                     "ko": "학생 패스(Student Pass)"},
    "Special Pass": {"zh": "特别准证（Special Pass）", "ja": "特別パス（Special Pass）",
                     "ko": "특별 패스(Special Pass)"},
    "Immigration Department of Malaysia": {
        "zh": "马来西亚移民局", "ja": "マレーシア移民局", "ko": "말레이시아 이민국",
    },
    "EMGS": {"zh": "EMGS", "ja": "EMGS", "ko": "EMGS"},
    "eVAL": {"zh": "eVAL", "ja": "eVAL", "ko": "eVAL"},
    "MPass": {"zh": "MPass", "ja": "MPass", "ko": "MPass"},
    "Release Letter": {"zh": "放行信（Release Letter）", "ja": "リリースレター（Release Letter）",
                       "ko": "릴리스 레터(Release Letter)"},
    "medical screening": {"zh": "体检", "ja": "健康診断", "ko": "건강검진"},

    # The OSHC page is about the insurance a student visa is conditional on,
    # and unaided it was the worst page on the site. The insurer's name was
    # transliterated three different ways and none of them is a company a
    # student can find: "Allianz Care Australia Policy Wording Documents"
    # came back as 澳大利亚爱护组织 (an Australian caring organisation) and
    # "Once you've purchased your Allianz Care Australia OSHC policy" as
    # 澳洲爱心 (Australian loving heart). The name is kept, like Monash's own.
    "Allianz Care Australia": {
        "zh": "Allianz Care Australia", "ja": "Allianz Care Australia",
        "ko": "Allianz Care Australia",
    },
    "Allianz Care": {
        "zh": "Allianz Care", "ja": "Allianz Care", "ko": "Allianz Care",
    },
    # An insurance *policy* is a 保单, not a 政策 - the model chose the
    # government kind on every occurrence, on the page that tells a student
    # what their cover pays for. Longest form first, as always.
    "policy wording": {
        "zh": "保单条款", "ja": "保険約款", "ko": "보험 약관",
    },
    "OSHC policy": {
        "zh": "OSHC（留学生医疗保险）保单",
        "ja": "OSHC（留学生健康保険）の保険",
        "ko": "OSHC(유학생 의료보험) 보험",
    },
    "extras policy": {
        "zh": "附加保障保单", "ja": "追加保障の保険", "ko": "부가 보장 보험",
    },
    "health cover": {
        "zh": "医疗保险保障", "ja": "医療保険", "ko": "의료보험 보장",
    },
    "your cover": {
        # "get the most from your cover" came back as 你的封面 - a book cover.
        "zh": "你的保险保障", "ja": "あなたの保障", "ko": "보장 내용",
    },
    # The extras a policy does not pay for, and the model's readings of them:
    # *chiropractic* became 脊髓灰质炎 (poliomyelitis), *osteopathy* 骨病 (bone
    # disease) and *optical* 光学 (the physics).
    "chiropractic": {
        "zh": "脊椎按摩治疗", "ja": "カイロプラクティック", "ko": "척추 교정 치료",
    },
    "osteopathy": {
        "zh": "整骨治疗", "ja": "オステオパシー", "ko": "정골 치료",
    },
    "optical": {
        "zh": "验光配镜", "ja": "眼鏡・検眼", "ko": "안경·검안",
    },
    "international student": {
        "zh": "国际学生",
        "ja": "留学生",
        "ko": "유학생",
    },
    "domestic student": {
        "zh": "本地学生",
        "ja": "国内学生",
        "ko": "자국 학생",
    },

    # A degree is *by coursework* or *by research*, and the pair decides which
    # rules a student is under. "a coursework student at Monash University"
    # came back as 教职员工 - a member of staff.
    "coursework students": {
        "zh": "授课型学生",
        "ja": "コースワークの学生",
        "ko": "코스워크 학생",
    },
    "coursework student": {
        "zh": "授课型学生",
        "ja": "コースワークの学生",
        "ko": "코스워크 학생",
    },
    "by coursework": {
        "zh": "授课型",
        "ja": "コースワーク型",
        "ko": "코스워크형",
    },
    "by research": {
        "zh": "研究型",
        "ja": "研究型",
        "ko": "연구형",
    },

    # --- what a student does at a desk ---------------------------------------
    # All four came off the key dates page, where the model had a label and no
    # sentence to read it in: *course transfer* became 学位课程转账 (a bank
    # transfer), *change of preference* became 更改优惠 (a change of discount),
    # *faculty* became 教职员工 (the teaching staff) and "How to apply" became
    # 如何适用 (how it is applicable).
    "course transfers": {
        "zh": "转学位课程",
        "ja": "コース変更",
        "ko": "학위 과정 변경",
    },
    "course transfer": {
        "zh": "转学位课程",
        "ja": "コース変更",
        "ko": "학위 과정 변경",
    },
    "change of preference": {
        "zh": "更改志愿",
        "ja": "志望変更",
        "ko": "지망 변경",
    },
    "How to apply": {
        "zh": "如何申请",
        "ja": "申請方法",
        "ko": "신청 방법",
    },
    "faculties": {
        "zh": "学院",
        "ja": "学部",
        "ko": "단과대학",
    },
    "faculty": {
        "zh": "学院",
        "ja": "学部",
        "ko": "단과대학",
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
        "ja": "Monash Abroad（海外留学・交換留学）",
        "ko": "Monash Abroad(해외 유학·교환)",
    },
    "Monash Connect": {
        "zh": "Monash Connect（学生服务中心）",
        "ja": "Monash Connect（学生サービス窓口）",
        "ko": "Monash Connect(학생 서비스 센터)",
    },
    "Monash College": {
        "zh": "Monash College（预科学院）",
        "ja": "Monash College（進学準備カレッジ）",
        "ko": "Monash College(예비 과정 칼리지)",
    },
    "Monash Online": {
        "zh": "Monash Online（在线）",
        "ja": "Monash Online（オンライン）",
        "ko": "Monash Online(온라인)",
    },
    "Monash Health": {
        "zh": "Monash Health（医疗服务机构）",
        "ja": "Monash Health（医療機関）",
        "ko": "Monash Health(의료 기관)",
    },
    "Monash Indonesia": {
        "zh": "Monash Indonesia（印尼校区）",
        "ja": "Monash Indonesia（インドネシアキャンパス）",
        "ko": "Monash Indonesia(인도네시아 캠퍼스)",
    },
    "Monash Malaysia": {
        "zh": "Monash Malaysia（马来西亚校区）",
        "ja": "Monash Malaysia（マレーシアキャンパス）",
        "ko": "Monash Malaysia(말레이시아 캠퍼스)",
    },
    "Monash Prato": {
        "zh": "Monash Prato（意大利普拉托校区）",
        "ja": "Monash Prato（イタリア・プラートキャンパス）",
        "ko": "Monash Prato(이탈리아 프라토 캠퍼스)",
    },
    "Monash": {
        "zh": "Monash",
        "ja": "Monash",
        "ko": "Monash",
    },
    "Monash University": {
        "zh": "Monash 大学",
        "ja": "Monash 大学",
        "ko": "Monash 대학교",
    },

    # --- the faculties -------------------------------------------------------
    # Table labels on the dates pages, where the model has a name and no
    # sentence to put it in: "Faculty of Law" came back as 法学院： with the
    # colon copied off "School of", and "Faculty of Information Technology"
    # was split down the middle into 学院：信息技术.
    "Faculty of Art, Design and Architecture": {
        "zh": "艺术、设计与建筑学院",
        "ja": "芸術・デザイン・建築学部",
        "ko": "예술·디자인·건축대학",
    },
    "Faculty of Medicine, Nursing and Health Sciences": {
        "zh": "医学、护理与健康科学学院",
        "ja": "医学・看護・健康科学部",
        "ko": "의학·간호·보건과학대학",
    },
    "Faculty of Pharmacy and Pharmaceutical Sciences": {
        "zh": "药学与制药科学学院",
        "ja": "薬学・薬科学部",
        "ko": "약학·제약과학대학",
    },
    "Faculty of Information Technology": {
        "zh": "信息技术学院",
        "ja": "情報技術学部",
        "ko": "정보기술대학",
    },
    "Faculty of Business and Economics": {
        "zh": "商学与经济学院",
        "ja": "ビジネス・経済学部",
        "ko": "경영·경제대학",
    },
    "Faculty of Engineering": {
        "zh": "工程学院",
        "ja": "工学部",
        "ko": "공과대학",
    },
    "Faculty of Education": {
        "zh": "教育学院",
        "ja": "教育学部",
        "ko": "교육대학",
    },
    "Faculty of Science": {
        "zh": "理学院",
        "ja": "理学部",
        "ko": "이과대학",
    },
    "Faculty of Arts": {
        "zh": "文学院",
        "ja": "文学部",
        "ko": "인문대학",
    },
    "Faculty of Law": {
        "zh": "法学院",
        "ja": "法学部",
        "ko": "법과대학",
    },
    "Faculty of IT": {
        "zh": "信息技术学院（IT）",
        "ja": "情報技術学部（IT）",
        "ko": "정보기술대학(IT)",
    },

    # --- the period a date belongs to ----------------------------------------
    # The same periods ENUMS pins as whole field values, pinned again as
    # substrings: on the dates pages they arrive inside a label - "Trimester 1
    # (Faculty of Law units only)" - and the model, with nothing else to go
    # on, read Trimester 1 as 三月一日 (the first of March) and Semester 2 as
    # 学士2 (a bachelor's degree).
    "Semester 1": {
        "zh": "第一学期",
        "ja": "第1学期",
        "ko": "1학기",
    },
    "Semester 2": {
        "zh": "第二学期",
        "ja": "第2学期",
        "ko": "2학기",
    },
    "semester one": {
        "zh": "第一学期",
        "ja": "第1学期",
        "ko": "1학기",
    },
    "semester two": {
        "zh": "第二学期",
        "ja": "第2学期",
        "ko": "2학기",
    },
    "Trimester 1": {
        "zh": "第 1 学段",
        "ja": "第1トライメスター",
        "ko": "1트라이메스터",
    },
    "Trimester 2": {
        "zh": "第 2 学段",
        "ja": "第2トライメスター",
        "ko": "2트라이메스터",
    },
    "Trimester 3": {
        "zh": "第 3 学段",
        "ja": "第3トライメスター",
        "ko": "3트라이메스터",
    },
    "Term 1": {
        "zh": "第 1 学季",
        "ja": "第1ターム",
        "ko": "1텀",
    },
    "Term 2": {
        "zh": "第 2 学季",
        "ja": "第2ターム",
        "ko": "2텀",
    },
    "Term 3": {
        "zh": "第 3 学季",
        "ja": "第3ターム",
        "ko": "3텀",
    },
    "Term 4": {
        "zh": "第 4 学季",
        "ja": "第4ターム",
        "ko": "4텀",
    },
    "Teaching period 1": {
        "zh": "教学期 1",
        "ja": "開講期 1",
        "ko": "수업 기간 1",
    },
    "Teaching period 2": {
        "zh": "教学期 2",
        "ja": "開講期 2",
        "ko": "수업 기간 2",
    },
    "Teaching period 3": {
        "zh": "教学期 3",
        "ja": "開講期 3",
        "ko": "수업 기간 3",
    },
    "Teaching period 4": {
        "zh": "教学期 4",
        "ja": "開講期 4",
        "ko": "수업 기간 4",
    },
    "Teaching period 5": {
        "zh": "教学期 5",
        "ja": "開講期 5",
        "ko": "수업 기간 5",
    },
    "Teaching period 6": {
        "zh": "教学期 6",
        "ja": "開講期 6",
        "ko": "수업 기간 6",
    },

    # --- campuses and periods (enumerable, so pin them exactly) --------------
    "Clayton": {
        "zh": "Clayton 校区",
        "ja": "Clayton キャンパス",
        "ko": "Clayton 캠퍼스",
    },
    "Caulfield": {
        "zh": "Caulfield 校区",
        "ja": "Caulfield キャンパス",
        "ko": "Caulfield 캠퍼스",
    },
    "Peninsula": {
        "zh": "Peninsula 校区",
        "ja": "Peninsula キャンパス",
        "ko": "Peninsula 캠퍼스",
    },
    "Parkville": {
        "zh": "Parkville 校区",
        "ja": "Parkville キャンパス",
        "ko": "Parkville 캠퍼스",
    },
    # The country, in a sentence: "Bank Negara Malaysia", "study in Malaysia",
    # "a Malaysian student pass". As 马来西亚校区 it put the central bank and the
    # immigration department on campus. The campus is "Monash Malaysia" or
    # "Malaysia campus", and a campus label on its own is an ENUMS value.
    "Malaysia": {
        "zh": "马来西亚",
        "ja": "マレーシア",
        "ko": "말레이시아",
    },
    "Malaysia campus": {
        "zh": "马来西亚校区",
        "ja": "マレーシアキャンパス",
        "ko": "말레이시아 캠퍼스",
    },
    "Suzhou": {
        "zh": "苏州校区",
        "ja": "蘇州キャンパス",
        "ko": "쑤저우 캠퍼스",
    },
    "First semester": {
        "zh": "第一学期",
        "ja": "第1学期",
        "ko": "1학기",
    },
    "Second semester": {
        "zh": "第二学期",
        "ja": "第2学期",
        "ko": "2학기",
    },
    "Full year": {
        "zh": "全学年",
        "ja": "通年",
        "ko": "연간",
    },
    # The dates pages name teaching periods in forms the Handbook does not use -
    # lower case, hyphenated, or an intake month - and a period name left in
    # English on the page that says when withdrawing stops being free is the one
    # word the reader needed.
    "and associated teaching periods": {"zh": "及相关开课学期", "ja": "および関連する教育期間",
                                        "ko": "및 관련 교육 기간"},
    "Faculty of Law units only": {"zh": "仅限法学院课程", "ja": "法学部ユニットのみ",
                                  "ko": "법학부 과목만"},
    "Except Faculty of Law units": {"zh": "法学院课程除外", "ja": "法学部ユニットを除く",
                                    "ko": "법학부 과목 제외"},
    "Except JD Law units": {"zh": "JD 法学课程除外", "ja": "JD法学ユニットを除く",
                            "ko": "JD 법학 과목 제외"},
    "JD Law units only": {"zh": "仅限 JD 法学课程", "ja": "JD法学ユニットのみ",
                          "ko": "JD 법학 과목만"},
    "October intake – Malaysia": {
        "zh": "10 月入学（马来西亚）",
        "ja": "10月入学（マレーシア）",
        "ko": "10월 입학(말레이시아)",
    },
    "November intake – Australia": {
        "zh": "11 月入学（澳大利亚）",
        "ja": "11月入学（オーストラリア）",
        "ko": "11월 입학(호주)",
    },
    "November intake (Australia)": {
        "zh": "11 月入学（澳大利亚）",
        "ja": "11月入学（オーストラリア）",
        "ko": "11월 입학(호주)",
    },
    "October intake (Malaysia)": {
        "zh": "10 月入学（马来西亚）",
        "ja": "10月入学（マレーシア）",
        "ko": "10월 입학(말레이시아)",
    },
    "Monash Indonesia term 5": {"zh": "Monash 印尼校区第 5 学季",
                                "ja": "Monash インドネシア校 第5ターム",
                                "ko": "Monash 인도네시아 5학기"},
    "Term 5": {"zh": "第 5 学季", "ja": "第5ターム", "ko": "5학기"},
    "term 5": {"zh": "第 5 学季", "ja": "第5ターム", "ko": "5학기"},
    "Australia Day": {"zh": "澳大利亚国庆日", "ja": "オーストラリア・デー", "ko": "호주의 날"},
    "Anzac Day": {"zh": "澳新军团日", "ja": "アンザック・デー", "ko": "안작 데이"},
    "Boxing Day": {"zh": "节礼日", "ja": "ボクシング・デー", "ko": "박싱 데이"},
    "Christmas Day": {"zh": "圣诞节", "ja": "クリスマス", "ko": "크리스마스"},
    "Christmas Eve": {"zh": "平安夜", "ja": "クリスマスイブ", "ko": "크리스마스 이브"},
    "New Year's Day": {"zh": "元旦", "ja": "元日", "ko": "새해 첫날"},
    "New Year's Eve": {"zh": "除夕", "ja": "大晦日", "ko": "섣달그믐"},
    "Easter Monday": {"zh": "复活节星期一", "ja": "イースターマンデー", "ko": "부활절 월요일"},
    "Easter Tuesday": {"zh": "复活节星期二", "ja": "イースターチューズデー", "ko": "부활절 화요일"},
    "Easter Saturday": {"zh": "复活节星期六", "ja": "イースターサタデー", "ko": "부활절 토요일"},
    "Easter Sunday": {"zh": "复活节星期日", "ja": "イースターサンデー", "ko": "부활절 일요일"},
    "Good Friday": {"zh": "耶稣受难日", "ja": "聖金曜日", "ko": "성금요일"},
    "Grand Final Friday": {
        "zh": "总决赛星期五",
        "ja": "グランドファイナル・フライデー",
        "ko": "그랜드 파이널 금요일",
    },
    "Labour Day": {"zh": "劳动节", "ja": "レイバー・デー", "ko": "노동절"},
    "Queen's Birthday": {"zh": "女王诞辰日", "ja": "女王誕生日", "ko": "여왕 탄신일"},
    "King's Birthday": {"zh": "国王诞辰日", "ja": "国王誕生日", "ko": "국왕 탄신일"},
    "Melbourne Cup Day": {
        "zh": "墨尔本杯赛马日",
        "ja": "メルボルンカップ・デー",
        "ko": "멜버른컵 데이",
    },
    "Public holiday": {"zh": "公共假日", "ja": "祝日", "ko": "공휴일"},
    "no replacement holiday": {"zh": "不另行补假", "ja": "振替休日なし", "ko": "대체 휴일 없음"},
    "MBA 1": {"zh": "MBA 1", "ja": "MBA 1", "ko": "MBA 1"},
    "MBA 2": {"zh": "MBA 2", "ja": "MBA 2", "ko": "MBA 2"},
    "Full-year extended": {"zh": "全学年（延长）", "ja": "通年（延長）", "ko": "연간(연장)"},
    "Full-year": {"zh": "全学年", "ja": "通年", "ko": "연간"},
    "extended": {"zh": "延长", "ja": "延長", "ko": "연장"},
    "November intake": {"zh": "11 月入学", "ja": "11月入学", "ko": "11월 입학"},
    "October intake": {"zh": "10 月入学", "ja": "10月入学", "ko": "10월 입학"},
    "full-year extended": {"zh": "全学年（延长）", "ja": "通年（延長）", "ko": "연간(연장)"},
    "full-year": {"zh": "全学年", "ja": "通年", "ko": "연간"},
    "summer A": {"zh": "夏季学期 A", "ja": "サマーセメスター A", "ko": "여름 학기 A"},
    "summer B": {"zh": "夏季学期 B", "ja": "サマーセメスター B", "ko": "여름 학기 B"},
    "Summer A": {"zh": "夏季学期 A", "ja": "サマーセメスター A", "ko": "여름 학기 A"},
    "Summer B": {"zh": "夏季学期 B", "ja": "サマーセメスター B", "ko": "여름 학기 B"},
    "Research Q1": {"zh": "研究季度 1", "ja": "研究四半期 1", "ko": "연구 분기 1"},
    "Research Q2": {"zh": "研究季度 2", "ja": "研究四半期 2", "ko": "연구 분기 2"},
    "Research Q3": {"zh": "研究季度 3", "ja": "研究四半期 3", "ko": "연구 분기 3"},
    "Research Q4": {"zh": "研究季度 4", "ja": "研究四半期 4", "ko": "연구 분기 4"},
    "Winter teaching period": {
        "zh": "冬季开课学期",
        "ja": "冬期の教育期間",
        "ko": "겨울 교육 기간",
    },
    "northern": {"zh": "北半球", "ja": "北半球", "ko": "북반구"},
    "swot vac": {"zh": "swot vac（复习周）", "ja": "swot vac（試験前復習期間）",
                 "ko": "swot vac(시험 전 복습 기간)"},
    "December round": {"zh": "12 月批次", "ja": "12月ラウンド", "ko": "12월 라운드"},
    "October round": {"zh": "10 月批次", "ja": "10月ラウンド", "ko": "10월 라운드"},
    "Australia": {"zh": "澳大利亚", "ja": "オーストラリア", "ko": "호주"},
    # glm-4.5-flash dropped the break three times in thirty paragraphs: "the
    # semester break" came back as 学期.
    "semester break": {"zh": "学期假期", "ja": "学期休み", "ko": "학기 방학"},
    "mid-semester break": {"zh": "学期中假期", "ja": "学期中の休み", "ko": "학기 중 방학"},
    "Summer semester": {
        "zh": "夏季学期",
        "ja": "サマーセメスター",
        "ko": "여름 학기",
    },
    "Winter semester": {
        "zh": "冬季学期",
        "ja": "ウィンターセメスター",
        "ko": "겨울 학기",
    },

    # --- the words that make a unit title ------------------------------------
    "programming paradigms": {
        "zh": "编程范式",
        "ja": "プログラミングパラダイム",
        "ko": "프로그래밍 패러다임",
    },
    "paradigms": {
        "zh": "范式",
        "ja": "パラダイム",
        "ko": "패러다임",
    },
    "data structures": {
        "zh": "数据结构",
        "ja": "データ構造",
        "ko": "자료 구조",
    },
    # "Architecture" is a building to a translator and a machine to us, and both
    # readings are right somewhere in this Handbook: ARC1002 really is about
    # buildings, FIT3159 is not. Bare "architecture" is therefore left alone -
    # it would break the ARC units - and the computing senses are pinned as
    # whole phrases instead, which longest-match-first resolves correctly.
    # FIT3159 was published as 电脑建筑学, a degree in computer buildings.
    "computer architecture": {
        "zh": "计算机体系结构",
        "ja": "コンピュータアーキテクチャ",
        "ko": "컴퓨터 구조",
    },
    "software architecture": {
        "zh": "软件架构",
        "ja": "ソフトウェアアーキテクチャ",
        "ko": "소프트웨어 아키텍처",
    },
    "system architecture": {
        "zh": "系统架构",
        "ja": "システムアーキテクチャ",
        "ko": "시스템 아키텍처",
    },
    "systems architecture": {
        "zh": "系统架构",
        "ja": "システムアーキテクチャ",
        "ko": "시스템 아키텍처",
    },
    "network architecture": {
        "zh": "网络架构",
        "ja": "ネットワークアーキテクチャ",
        "ko": "네트워크 아키텍처",
    },
    "enterprise architecture": {
        "zh": "企业架构",
        "ja": "エンタープライズアーキテクチャ",
        "ko": "엔터프라이즈 아키텍처",
    },
    "algorithms": {
        "zh": "算法",
        "ja": "アルゴリズム",
        "ko": "알고리즘",
    },
    "databases": {
        "zh": "数据库",
        "ja": "データベース",
        "ko": "데이터베이스",
    },
    "machine learning": {
        "zh": "机器学习",
        "ja": "機械学習",
        "ko": "기계 학습",
    },
    "artificial intelligence": {
        "zh": "人工智能",
        "ja": "人工知能",
        "ko": "인공지능",
    },
    "software engineering": {
        "zh": "软件工程",
        "ja": "ソフトウェア工学",
        "ko": "소프트웨어 공학",
    },
    "computer science": {
        "zh": "计算机科学",
        "ja": "コンピュータサイエンス",
        "ko": "컴퓨터 과학",
    },
    "cyber security": {
        "zh": "网络安全",
        "ja": "サイバーセキュリティ",
        "ko": "사이버 보안",
    },
    "financial accounting": {
        "zh": "财务会计",
        "ja": "財務会計",
        "ko": "재무회계",
    },
    "management accounting": {
        "zh": "管理会计",
        "ja": "管理会計",
        "ko": "관리회계",
    },
    "accounting": {
        "zh": "会计",
        "ja": "会計",
        "ko": "회계",
    },
    "microeconomics": {
        "zh": "微观经济学",
        "ja": "ミクロ経済学",
        "ko": "미시경제학",
    },
    "macroeconomics": {
        "zh": "宏观经济学",
        "ja": "マクロ経済学",
        "ko": "거시경제학",
    },
    "econometrics": {
        "zh": "计量经济学",
        "ja": "計量経済学",
        "ko": "계량경제학",
    },
    "business finance": {
        "zh": "公司理财",
        "ja": "企業ファイナンス",
        "ko": "기업 재무",
    },
    "marketing": {
        "zh": "市场营销",
        "ja": "マーケティング",
        "ko": "마케팅",
    },
    "nursing": {
        "zh": "护理学",
        "ja": "看護学",
        "ko": "간호학",
    },
    "pharmacy": {
        "zh": "药学",
        "ja": "薬学",
        "ko": "약학",
    },
    "physiotherapy": {
        "zh": "物理治疗",
        "ja": "理学療法",
        "ko": "물리치료",
    },
    "radiography": {
        "zh": "放射医学影像",
        "ja": "放射線技術",
        "ko": "방사선학",
    },
    "biochemistry": {
        "zh": "生物化学",
        "ja": "生化学",
        "ko": "생화학",
    },
    "pharmacology": {
        "zh": "药理学",
        "ja": "薬理学",
        "ko": "약리학",
    },
    "physiology": {
        "zh": "生理学",
        "ja": "生理学",
        "ko": "생리학",
    },
    "anatomy": {
        "zh": "解剖学",
        "ja": "解剖学",
        "ko": "해부학",
    },
    "epidemiology": {
        "zh": "流行病学",
        "ja": "疫学",
        "ko": "역학",
    },
    "public health": {
        "zh": "公共卫生",
        "ja": "公衆衛生",
        "ko": "공중보건",
    },
    "civil engineering": {
        "zh": "土木工程",
        "ja": "土木工学",
        "ko": "토목공학",
    },
    "mechanical engineering": {
        "zh": "机械工程",
        "ja": "機械工学",
        "ko": "기계공학",
    },
    "chemical engineering": {
        "zh": "化学工程",
        "ja": "化学工学",
        "ko": "화학공학",
    },
    "electrical engineering": {
        "zh": "电气工程",
        "ja": "電気工学",
        "ko": "전기공학",
    },
    "engineering": {
        "zh": "工程",
        "ja": "工学",
        "ko": "공학",
    },
    "jurisprudence": {
        "zh": "法理学",
        "ja": "法理学",
        "ko": "법이학",
    },
    "criminology": {
        "zh": "犯罪学",
        "ja": "犯罪学",
        "ko": "범죄학",
    },
    "psychology": {
        "zh": "心理学",
        "ja": "心理学",
        "ko": "심리학",
    },
    "sociology": {
        "zh": "社会学",
        "ja": "社会学",
        "ko": "사회학",
    },
    "linguistics": {
        "zh": "语言学",
        "ja": "言語学",
        "ko": "언어학",
    },
    "architecture": {
        "zh": "建筑学",
        "ja": "建築学",
        "ko": "건축학",
    },
    "honours": {
        "zh": "荣誉学位",
        "ja": "オナーズ",
        "ko": "우등 학위",
    },
    "research project": {
        "zh": "研究项目",
        "ja": "研究プロジェクト",
        "ko": "연구 프로젝트",
    },
    "professional practice": {
        "zh": "专业实践",
        "ja": "専門実務",
        "ko": "전문 실무",
    },
    "clinical placement": {
        "zh": "临床实习",
        "ja": "臨床実習",
        "ko": "임상 실습",
    },
    "placement": {
        "zh": "实习",
        "ja": "実習",
        "ko": "실습",
    },
    "internship": {
        "zh": "实习",
        "ja": "インターンシップ",
        "ko": "인턴십",
    },
    "dissertation": {
        "zh": "学位论文",
        "ja": "学位論文",
        "ko": "학위 논문",
    },
    "thesis": {
        "zh": "学位论文",
        "ja": "学位論文",
        "ko": "학위 논문",
    },
    "seminar": {
        "zh": "研讨课",
        "ja": "セミナー",
        "ko": "세미나",
    },
    "workshop": {
        "zh": "工作坊",
        "ja": "ワークショップ",
        "ko": "워크숍",
    },
    "tutorial": {
        "zh": "辅导课",
        "ja": "チュートリアル",
        "ko": "튜토리얼",
    },
    "lecture": {
        "zh": "讲座课",
        "ja": "講義",
        "ko": "강의",
    },
    "applied session": {
        "zh": "实践课",
        "ja": "実習セッション",
        "ko": "실습 세션",
    },
    "applied sessions": {
        "zh": "实践课",
        "ja": "実習セッション",
        "ko": "실습 세션",
    },
    "laboratory": {
        "zh": "实验课",
        "ja": "実験",
        "ko": "실험",
    },
    "field trip": {
        "zh": "实地考察",
        "ja": "実地見学",
        "ko": "현장 학습",
    },
    "study abroad": {
        "zh": "海外学习",
        "ja": "海外留学",
        "ko": "해외 유학",
    },
    "podiatry": {
        "zh": "足病医学",
        "ja": "足病学",
        "ko": "발 의학",
    },
    "midwifery": {
        "zh": "助产学",
        "ja": "助産学",
        "ko": "조산학",
    },
    "paramedicine": {
        "zh": "院前急救医学",
        "ja": "救急救命学",
        "ko": "응급구조학",
    },
    "optometry": {
        "zh": "视光学",
        "ja": "検眼学",
        "ko": "검안학",
    },
    "dietetics": {
        "zh": "营养治疗学",
        "ja": "臨床栄養学",
        "ko": "임상영양학",
    },
    "nutrition": {
        "zh": "营养学",
        "ja": "栄養学",
        "ko": "영양학",
    },
    "occupational therapy": {
        "zh": "职业治疗",
        "ja": "作業療法",
        "ko": "작업치료",
    },
    "dentistry": {
        "zh": "牙医学",
        "ja": "歯学",
        "ko": "치의학",
    },
    "veterinary": {
        "zh": "兽医",
        "ja": "獣医学",
        "ko": "수의학",
    },
    "immunology": {
        "zh": "免疫学",
        "ja": "免疫学",
        "ko": "면역학",
    },
    "microbiology": {
        "zh": "微生物学",
        "ja": "微生物学",
        "ko": "미생물학",
    },
    "pathology": {
        "zh": "病理学",
        "ja": "病理学",
        "ko": "병리학",
    },
    "radiology": {
        "zh": "放射学",
        "ja": "放射線医学",
        "ko": "영상의학",
    },
    "obstetrics": {
        "zh": "产科学",
        "ja": "産科学",
        "ko": "산과학",
    },
    "paediatrics": {
        "zh": "儿科学",
        "ja": "小児科学",
        "ko": "소아과학",
    },
    "psychiatry": {
        "zh": "精神医学",
        "ja": "精神医学",
        "ko": "정신의학",
    },
    "biostatistics": {
        "zh": "生物统计学",
        "ja": "生物統計学",
        "ko": "생물통계학",
    },
    "genomics": {
        "zh": "基因组学",
        "ja": "ゲノミクス",
        "ko": "유전체학",
    },
    "neuroscience": {
        "zh": "神经科学",
        "ja": "神経科学",
        "ko": "신경과학",
    },
    "literature review": {
        "zh": "文献综述",
        "ja": "文献レビュー",
        "ko": "문헌 고찰",
    },
    "research methods": {
        "zh": "研究方法",
        "ja": "研究方法",
        "ko": "연구 방법",
    },
    "research methodology": {
        "zh": "研究方法论",
        "ja": "研究方法論",
        "ko": "연구 방법론",
    },
    "foundation practice": {
        "zh": "基础实践",
        "ja": "基礎実習",
        "ko": "기초 실습",
    },
    "foundations": {
        "zh": "基础",
        "ja": "基礎",
        "ko": "기초",
    },
    "fundamentals": {
        "zh": "基础",
        "ja": "基礎",
        "ko": "기초",
    },
    "principles": {
        "zh": "原理",
        "ja": "原理",
        "ko": "원리",
    },
    "introduction": {
        "zh": "导论",
        "ja": "入門",
        "ko": "입문",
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
        "ja": "会計学修士",
        "ko": "회계학 석사",
    },
    'Master of Addictive Behaviours': {
        "zh": "成瘾行为学硕士",
        "ja": "嗜癖行動学修士",
        "ko": "중독행동학 석사",
    },
    'Master of Advanced Clinical Nursing': {
        "zh": "高级临床护理硕士",
        "ja": "上級臨床看護学修士",
        "ko": "고급 임상간호학 석사",
    },
    'Master of Advanced Engineering': {
        "zh": "高级工程硕士",
        "ja": "上級工学修士",
        "ko": "고급 공학 석사",
    },
    'Master of Advanced Finance': {
        "zh": "高级金融硕士",
        "ja": "上級ファイナンス修士",
        "ko": "고급 금융학 석사",
    },
    'Master of Advanced Health Care Practice': {
        "zh": "高级医疗实践硕士",
        "ja": "上級ヘルスケア実践修士",
        "ko": "고급 보건의료 실무 석사",
    },
    'Master of Advanced Materials and Manufacturing Engineering': {
        "zh": "先进材料与制造工程硕士",
        "ja": "先端材料・製造工学修士",
        "ko": "첨단소재·제조공학 석사",
    },
    'Master of Advanced Nursing': {
        "zh": "高级护理硕士",
        "ja": "上級看護学修士",
        "ko": "고급 간호학 석사",
    },
    'Master of Advanced Study (Engineering Research)': {
        "zh": "高级研究硕士（工程研究）",
        "ja": "上級研究修士（工学研究）",
        "ko": "고급 연구 석사(공학 연구)",
    },
    'Master of Analytics': {
        "zh": "分析学硕士",
        "ja": "アナリティクス修士",
        "ko": "애널리틱스 석사",
    },
    'Master of Applied Data Science': {
        "zh": "应用数据科学硕士",
        "ja": "応用データサイエンス修士",
        "ko": "응용 데이터과학 석사",
    },
    'Master of Applied Econometrics': {
        "zh": "应用计量经济学硕士",
        "ja": "応用計量経済学修士",
        "ko": "응용 계량경제학 석사",
    },
    'Master of Applied Engineering': {
        "zh": "应用工程硕士",
        "ja": "応用工学修士",
        "ko": "응용공학 석사",
    },
    'Master of Applied Linguistics': {
        "zh": "应用语言学硕士",
        "ja": "応用言語学修士",
        "ko": "응용언어학 석사",
    },
    'Master of Applied Marketing': {
        "zh": "应用市场营销硕士",
        "ja": "応用マーケティング修士",
        "ko": "응용 마케팅 석사",
    },
    'Master of Architecture': {
        "zh": "建筑学硕士",
        "ja": "建築学修士",
        "ko": "건축학 석사",
    },
    'Master of Artificial Intelligence': {
        "zh": "人工智能硕士",
        "ja": "人工知能修士",
        "ko": "인공지능 석사",
    },
    'Master of Arts': {
        "zh": "文学硕士",
        "ja": "文学修士",
        "ko": "문학 석사",
    },
    'Master of Bioethics': {
        "zh": "生命伦理学硕士",
        "ja": "生命倫理学修士",
        "ko": "생명윤리학 석사",
    },
    'Master of Biostatistics': {
        "zh": "生物统计学硕士",
        "ja": "生物統計学修士",
        "ko": "생물통계학 석사",
    },
    'Master of Business': {
        "zh": "商学硕士",
        "ja": "ビジネス修士",
        "ko": "경영학 석사",
    },
    'Master of Business Innovation': {
        "zh": "商业创新硕士",
        "ja": "ビジネスイノベーション修士",
        "ko": "비즈니스 혁신 석사",
    },
    'Master of Cardiovascular Perfusion': {
        "zh": "体外循环硕士",
        "ja": "体外循環技術修士",
        "ko": "체외순환학 석사",
    },
    'Master of Civil Engineering': {
        "zh": "土木工程硕士",
        "ja": "土木工学修士",
        "ko": "토목공학 석사",
    },
    'Master of Clinical Psychology': {
        "zh": "临床心理学硕士",
        "ja": "臨床心理学修士",
        "ko": "임상심리학 석사",
    },
    'Master of Commerce': {
        "zh": "商学硕士",
        "ja": "商学修士",
        "ko": "상학 석사",
    },
    'Master of Computer Science': {
        "zh": "计算机科学硕士",
        "ja": "コンピュータサイエンス修士",
        "ko": "컴퓨터과학 석사",
    },
    'Master of Critical Care Paramedicine': {
        "zh": "重症救护医学硕士",
        "ja": "救急集中治療修士",
        "ko": "중환자 응급구조학 석사",
    },
    'Master of Data Science': {
        "zh": "数据科学硕士",
        "ja": "データサイエンス修士",
        "ko": "데이터과학 석사",
    },
    'Master of Design': {
        "zh": "设计学硕士",
        "ja": "デザイン学修士",
        "ko": "디자인학 석사",
    },
    'Master of Design by Research (Monash – Southeast University)': {
        "zh": "设计学硕士（研究型，莫纳什–东南大学）",
        "ja": "デザイン学修士（研究型、モナシュ–東南大学）",
        "ko": "디자인학 석사(연구형, 모나시–동남대학)",
    },
    'Master of Educational and Developmental Psychology': {
        "zh": "教育与发展心理学硕士",
        "ja": "教育発達心理学修士",
        "ko": "교육발달심리학 석사",
    },
    'Master of Engineering': {
        "zh": "工程硕士",
        "ja": "工学修士",
        "ko": "공학 석사",
    },
    'Master of Engineering Science (Research)': {
        "zh": "工程科学硕士（研究型）",
        "ja": "工学修士（研究型）",
        "ko": "공학 석사(연구형)",
    },
    'Master of Fine Art': {
        "zh": "美术硕士",
        "ja": "美術修士",
        "ko": "미술 석사",
    },
    'Master of Genome Analytics': {
        "zh": "基因组分析硕士",
        "ja": "ゲノム解析修士",
        "ko": "유전체 분석 석사",
    },
    'Master of Industrial Chemical Engineering': {
        "zh": "工业化学工程硕士",
        "ja": "工業化学工学修士",
        "ko": "산업화학공학 석사",
    },
    'Master of Mathematics': {
        "zh": "数学硕士",
        "ja": "数学修士",
        "ko": "수학 석사",
    },
    'Master of Nursing Practice': {
        "zh": "护理实践硕士",
        "ja": "看護実践修士",
        "ko": "간호실무 석사",
    },
    'Master of Nutrition and Dietetics': {
        "zh": "营养与膳食学硕士",
        "ja": "栄養・食事学修士",
        "ko": "영양·식이학 석사",
    },
    'Master of Occupational Therapy Practice': {
        "zh": "职业治疗实践硕士",
        "ja": "作業療法実践修士",
        "ko": "작업치료 실무 석사",
    },
    'Doctor of Philosophy': {
        "zh": "哲学博士",
        "ja": "哲学博士",
        "ko": "철학 박사",
    },
    'Master of Philosophy': {
        "zh": "哲学硕士",
        "ja": "哲学修士",
        "ko": "철학 석사",
    },
    'Master of Professional Accounting': {
        "zh": "专业会计硕士",
        "ja": "専門会計修士",
        "ko": "전문 회계 석사",
    },
    'Master of Professional Engineering': {
        "zh": "专业工程硕士",
        "ja": "専門工学修士",
        "ko": "전문 공학 석사",
    },
    'Master of Professional Psychology': {
        "zh": "专业心理学硕士",
        "ja": "専門心理学修士",
        "ko": "전문 심리학 석사",
    },
    'Master of Public Health': {
        "zh": "公共卫生硕士",
        "ja": "公衆衛生学修士",
        "ko": "공중보건학 석사",
    },
    'Master of Science': {
        "zh": "理学硕士",
        "ja": "理学修士",
        "ko": "이학 석사",
    },
    'Master of Surgery': {
        "zh": "外科学硕士",
        "ja": "外科学修士",
        "ko": "외과학 석사",
    },
    'Master of Wound Care': {
        "zh": "伤口护理硕士",
        "ja": "創傷ケア修士",
        "ko": "상처치료 석사",
    },
    'Bachelor of Architectural Design and Master of Architecture': {
        "zh": "建筑设计学士与建筑学硕士",
        "ja": "建築デザイン学士・建築学修士",
        "ko": "건축디자인 학사 및 건축학 석사",
    },
    # --- the names a degree gives its own parts ----------------------------
    #
    # The Part letter is pinned too, so that "Part A. Foundation studies" is
    # determined end to end rather than left half-translated with a stray
    # fullwidth stop where the model guessed at the label.
    "Part A": {
        "zh": "A 部分",
        "ja": "パートA",
        "ko": "파트 A",
    },
    "Part B": {
        "zh": "B 部分",
        "ja": "パートB",
        "ko": "파트 B",
    },
    "Part C": {
        "zh": "C 部分",
        "ja": "パートC",
        "ko": "파트 C",
    },
    "Part D": {
        "zh": "D 部分",
        "ja": "パートD",
        "ko": "파트 D",
    },
    "Part E": {
        "zh": "E 部分",
        "ja": "パートE",
        "ko": "파트 E",
    },
    "Part F": {
        "zh": "F 部分",
        "ja": "パートF",
        "ko": "파트 F",
    },
    "Part G": {
        "zh": "G 部分",
        "ja": "パートG",
        "ko": "파트 G",
    },
    "Part H": {
        "zh": "H 部分",
        "ja": "パートH",
        "ko": "파트 H",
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
        "ja": "レベル 0 科目",
        "ko": "레벨 0 과목",
    },
    "Level 0 unit": {
        "zh": "第 0 级课程",
        "ja": "レベル 0 科目",
        "ko": "레벨 0 과목",
    },
    "Level 1 units": {
        "zh": "第 1 级课程",
        "ja": "レベル 1 科目",
        "ko": "레벨 1 과목",
    },
    "Level 1 unit": {
        "zh": "第 1 级课程",
        "ja": "レベル 1 科目",
        "ko": "레벨 1 과목",
    },
    "Level 2 units": {
        "zh": "第 2 级课程",
        "ja": "レベル 2 科目",
        "ko": "레벨 2 과목",
    },
    "Level 2 unit": {
        "zh": "第 2 级课程",
        "ja": "レベル 2 科目",
        "ko": "레벨 2 과목",
    },
    "Level 3 units": {
        "zh": "第 3 级课程",
        "ja": "レベル 3 科目",
        "ko": "레벨 3 과목",
    },
    "Level 3 unit": {
        "zh": "第 3 级课程",
        "ja": "レベル 3 科目",
        "ko": "레벨 3 과목",
    },
    "Level 4 units": {
        "zh": "第 4 级课程",
        "ja": "レベル 4 科目",
        "ko": "레벨 4 과목",
    },
    "Level 4 unit": {
        "zh": "第 4 级课程",
        "ja": "レベル 4 科目",
        "ko": "레벨 4 과목",
    },
    "Level 5 units": {
        "zh": "第 5 级课程",
        "ja": "レベル 5 科目",
        "ko": "레벨 5 과목",
    },
    "Level 5 unit": {
        "zh": "第 5 级课程",
        "ja": "レベル 5 科目",
        "ko": "레벨 5 과목",
    },
    # "Level 1" is a whole field value in ENUMS, which does not reach inside a
    # phrase - and "Level 1 gateway units" is a phrase. Pinned here too, so the
    # heading is determined end to end rather than half of it guessed.
    "Level 0": {
        "zh": "第 0 级",
        "ja": "レベル 0",
        "ko": "레벨 0",
    },
    "Level 1": {
        "zh": "第 1 级",
        "ja": "レベル 1",
        "ko": "레벨 1",
    },
    "Level 2": {
        "zh": "第 2 级",
        "ja": "レベル 2",
        "ko": "레벨 2",
    },
    "Level 3": {
        "zh": "第 3 级",
        "ja": "レベル 3",
        "ko": "레벨 3",
    },
    "Level 4": {
        "zh": "第 4 级",
        "ja": "レベル 4",
        "ko": "레벨 4",
    },
    "Level 5": {
        "zh": "第 5 级",
        "ja": "レベル 5",
        "ko": "레벨 5",
    },
    "Level 6": {
        "zh": "第 6 级",
        "ja": "レベル 6",
        "ko": "레벨 6",
    },
    "Level 7": {
        "zh": "第 7 级",
        "ja": "レベル 7",
        "ko": "레벨 7",
    },
    "Level 8": {
        "zh": "第 8 级",
        "ja": "レベル 8",
        "ko": "레벨 8",
    },
    "Level 9": {
        "zh": "第 9 级",
        "ja": "レベル 9",
        "ko": "레벨 9",
    },
    # An "entry point" is where a language sequence starts you. The machine
    # read it as 入境点 - a border crossing - on thirty-five headings.
    "entry point": {
        "zh": "入学起点",
        "ja": "開始レベル",
        "ko": "시작 단계",
    },
    # Not 课程工作. A coursework degree is one taught in units rather than by
    # research, and that distinction is the whole point of the word.
    "coursework studies": {
        "zh": "授课型课程",
        "ja": "コースワーク科目",
        "ko": "수업 중심 과목",
    },
    # "coursework" and "course" are each right alone, and together they gave
    # 授课型课程学位课程 on the entry requirements page. The site's own
    # reviewed wording is 授课型学位课程.
    "coursework course": {
        "zh": "授课型学位课程",
        "ja": "コースワーク課程",
        "ko": "수업 중심 학위 과정",
    },
    "coursework degree": {
        "zh": "授课型学位",
        "ja": "コースワーク型学位",
        "ko": "수업 중심 학위",
    },
    "coursework pathway": {
        "zh": "授课型路径",
        "ja": "コースワーク課程",
        "ko": "수업 중심 과정",
    },
    "coursework": {
        "zh": "授课型课程",
        "ja": "コースワーク",
        "ko": "수업 중심 과정",
    },
    # "elective" is 选修课 and "units" is 课程, so the pair came out 选修课课程.
    "elective units": {
        "zh": "选修课程",
        "ja": "選択科目",
        "ko": "선택 과목",
    },
    "elective unit": {
        "zh": "选修课程",
        "ja": "選択科目",
        "ko": "선택 과목",
    },
    # Two levels in one heading: pinned whole, because with only "Level 2"
    # pinned the "and 3" loses its 级 and reads as a count of three.
    "Level 2 and 3 elective units": {
        "zh": "第 2、3 级选修课程",
        "ja": "レベル 2・3 選択科目",
        "ko": "레벨 2·3 선택 과목",
    },
    "Level 2 and 3 units": {
        "zh": "第 2、3 级课程",
        "ja": "レベル 2・3 科目",
        "ko": "레벨 2·3 과목",
    },
    "Level 1 and 2 units": {
        "zh": "第 1、2 级课程",
        "ja": "レベル 1・2 科目",
        "ko": "레벨 1·2 과목",
    },
    "progression to honours": {
        "zh": "升入荣誉学位",
        "ja": "オナーズへの進学",
        "ko": "우등 학위 진학",
    },
    "double degree": {
        "zh": "双学位",
        "ja": "ダブルディグリー",
        "ko": "복수학위",
    },
    # The other half of a double degree. Read as 伴侣学位 - a spouse - in the
    # sentence that tells a student which of their units count as electives.
    "partner degree": {
        "zh": "另一个学位",
        "ja": "もう一方の学位",
        "ko": "다른 한쪽 학위",
    },
    # --- the words on an assessment table -----------------------------------
    #
    # "Assignment 1 and Assignment 2" read 转让1和转让2 - a transfer of legal
    # rights. "class worksheet" read 班级工作表, a spreadsheet belonging to a
    # class. Both head the assessment section of thousands of units.
    "assignments": {
        "zh": "作业",
        "ja": "課題",
        "ko": "과제",
    },
    "assignment": {
        "zh": "作业",
        "ja": "課題",
        "ko": "과제",
    },
    "class worksheet": {
        "zh": "课堂练习",
        "ja": "授業ワークシート",
        "ko": "수업 워크시트",
    },
    "applied classwork": {
        "zh": "应用课堂练习",
        "ja": "応用授業課題",
        "ko": "응용 수업 과제",
    },
    "classwork": {
        "zh": "课堂练习",
        "ja": "授業内課題",
        "ko": "수업 과제",
    },
    "applied quizzes": {
        "zh": "应用小测",
        "ja": "応用クイズ",
        "ko": "응용 퀴즈",
    },
    # 连续考核 reads as "assessments held back to back"; this is the mark you
    # accumulate through the semester.
    "continuous assessment": {
        "zh": "平时考核",
        "ja": "平常点評価",
        "ko": "상시 평가",
    },
    "available marks": {
        "zh": "可得分数",
        "ja": "配点",
        "ko": "배점",
    },
    "maximum mark": {
        "zh": "最高分数",
        "ja": "上限点",
        "ko": "최고 점수",
    },
    "core studies": {
        "zh": "核心课程",
        "ja": "コア科目",
        "ko": "핵심 과목",
    },
    "specified elective studies": {
        "zh": "指定选修课程",
        "ja": "指定選択科目",
        "ko": "지정 선택 과목",
    },
    # Monash's own names for where a unit sits in a sequence.
    "gateway units": {
        "zh": "入门课程",
        "ja": "導入科目",
        "ko": "입문 과목",
    },
    "gateway unit": {
        "zh": "入门课程",
        "ja": "導入科目",
        "ko": "입문 과목",
    },
    "cornerstone units": {
        "zh": "核心进阶课程",
        "ja": "基幹科目",
        "ko": "기간 과목",
    },
    "cornerstone unit": {
        "zh": "核心进阶课程",
        "ja": "基幹科目",
        "ko": "기간 과목",
    },
    "capstone units": {
        "zh": "综合实践课程",
        "ja": "キャップストーン科目",
        "ko": "캡스톤 과목",
    },
    "capstone unit": {
        "zh": "综合实践课程",
        "ja": "キャップストーン科目",
        "ko": "캡스톤 과목",
    },
    "research pathway": {
        "zh": "研究路径",
        "ja": "研究コース",
        "ko": "연구 경로",
    },
    "international study tours": {
        "zh": "海外研学",
        "ja": "海外研修",
        "ko": "해외 연수",
    },
    "language units": {
        "zh": "语言课程",
        "ja": "語学科目",
        "ko": "언어 과목",
    },
    "foundation studies": {
        "zh": "基础课程",
        "ja": "基礎科目",
        "ko": "기초 과목",
    },
    "discipline elective studies": {
        "zh": "学科选修课程",
        "ja": "分野選択科目",
        "ko": "학문 선택 과목",
    },
    "discipline electives": {
        "zh": "学科选修课",
        "ja": "分野選択科目",
        "ko": "학문 선택 과목",
    },
    "discipline studies": {
        "zh": "学科课程",
        "ja": "分野科目",
        "ko": "학문 과목",
    },
    "specialist studies": {
        "zh": "专业方向课程",
        "ja": "専門科目",
        "ko": "전공 과목",
    },
    "capstone studies": {
        "zh": "综合实践课程",
        "ja": "キャップストーン科目",
        "ko": "캡스톤 과목",
    },
    "free elective studies": {
        "zh": "自由选修课程",
        "ja": "自由選択科目",
        "ko": "자유 선택 과목",
    },
    "free electives": {
        "zh": "自由选修课",
        "ja": "自由選択科目",
        "ko": "자유 선택 과목",
    },
    "elective studies": {
        "zh": "选修课程",
        "ja": "選択科目",
        "ko": "선택 과목",
    },
    "applied studies": {
        "zh": "应用课程",
        "ja": "応用科目",
        "ko": "응용 과목",
    },
    "professional practice studies": {
        "zh": "专业实践课程",
        "ja": "専門実践科目",
        "ko": "전문 실무 과목",
    },
    "major studies": {
        "zh": "主修课程",
        "ja": "主専攻科目",
        "ko": "주전공 과목",
    },
    "minor studies": {
        "zh": "辅修课程",
        "ja": "副専攻科目",
        "ko": "부전공 과목",
    },
    # Spelled out as phrases because they are the academic sense wherever they
    # appear, including on the guides, where bare "major" is not (see
    # STRUCTURE_TERMS). Longest-first matching means these win over the bare
    # words when both are in play.
    "major or minor": {
        "zh": "主修或辅修专业",
        "ja": "主専攻または副専攻",
        "ko": "주전공 또는 부전공",
    },
    "majors or minors": {
        "zh": "主修或辅修专业",
        "ja": "主専攻または副専攻",
        "ko": "주전공 또는 부전공",
    },
    "minor or major": {
        "zh": "辅修或主修专业",
        "ja": "副専攻または主専攻",
        "ko": "부전공 또는 주전공",
    },
    "extended major": {
        "zh": "扩展主修专业",
        "ja": "拡張主専攻",
        "ko": "확장 주전공",
    },
    "specified studies": {
        "zh": "指定课程",
        "ja": "指定科目",
        "ko": "지정 과목",
    },
    "studio practices": {
        "zh": "工作室实践",
        "ja": "スタジオ実践",
        "ko": "스튜디오 실습",
    },
    "disciplinary practices": {
        "zh": "学科实践",
        "ja": "分野実践",
        "ko": "학문 실습",
    },
    "critical contexts": {
        "zh": "批判性语境",
        "ja": "批評的文脈",
        "ko": "비평적 맥락",
    },
    "core units": {
        "zh": "必修课程",
        "ja": "必修科目",
        "ko": "필수 과목",
    },
    "advanced standing": {
        "zh": "学分减免",
        "ja": "既修得単位認定",
        "ko": "학점 인정",
    },
    "capstone": {
        "zh": "综合实践课程",
        "ja": "キャップストーン",
        "ko": "캡스톤",
    },
    "clinical practice": {
        "zh": "临床实践",
        "ja": "臨床実習",
        "ko": "임상 실습",
    },
    "advanced": {
        "zh": "高级",
        "ja": "上級",
        "ko": "고급",
    },
    "intermediate": {
        "zh": "中级",
        "ja": "中級",
        "ko": "중급",
    },
    "minor thesis": {
        "zh": "小型学位论文",
        "ja": "小論文",
        "ko": "소논문",
    },
    "special topic": {
        "zh": "专题",
        "ja": "特別研究",
        "ko": "특별 주제",
    },
    "industry project": {
        "zh": "产业项目",
        "ja": "産学プロジェクト",
        "ko": "산업 프로젝트",
    },
    "field work": {
        "zh": "田野调查",
        "ja": "フィールドワーク",
        "ko": "현장 조사",
    },
    "fieldwork": {
        "zh": "田野调查",
        "ja": "フィールドワーク",
        "ko": "현장 조사",
    },
    "study tour": {
        "zh": "海外研修",
        "ja": "研修旅行",
        "ko": "연수 여행",
    },
    "Japanese studies": {
        "zh": "日本研究",
        "ja": "日本研究",
        "ko": "일본학",
    },
    "Chinese studies": {
        "zh": "中国研究",
        "ja": "中国研究",
        "ko": "중국학",
    },
    "Korean studies": {
        "zh": "韩国研究",
        "ja": "韓国研究",
        "ko": "한국학",
    },
    "Indonesian studies": {
        "zh": "印尼研究",
        "ja": "インドネシア研究",
        "ko": "인도네시아학",
    },
    "French studies": {
        "zh": "法国研究",
        "ja": "フランス研究",
        "ko": "프랑스학",
    },
    "German studies": {
        "zh": "德国研究",
        "ja": "ドイツ研究",
        "ko": "독일학",
    },
    "Italian studies": {
        "zh": "意大利研究",
        "ja": "イタリア研究",
        "ko": "이탈리아학",
    },
    "Spanish studies": {
        "zh": "西班牙研究",
        "ja": "スペイン研究",
        "ko": "스페인학",
    },
    "Ukrainian studies": {
        "zh": "乌克兰研究",
        "ja": "ウクライナ研究",
        "ko": "우크라이나학",
    },
    "Jewish civilisation": {
        "zh": "犹太文明",
        "ja": "ユダヤ文明",
        "ko": "유대 문명",
    },
    "kanji": {
        "zh": "汉字",
        "ja": "漢字",
        "ko": "한자",
    },
    "Faculty of": {
        "zh": "学院：",
        "ja": "学部：",
        "ko": "학부:",
    },
    "Department of": {
        "zh": "系：",
        "ja": "学科：",
        "ko": "학과:",
    },
    "School of": {
        "zh": "学院：",
        "ja": "スクール：",
        "ko": "학부:",
    },
    "exchange": {
        "zh": "交换",
        "ja": "交換留学",
        "ko": "교환학생",
    },

    # --- words the offline model reads in the wrong field ----------------------
    #
    # Each of these was measured on the live site, where the model gave a
    # different wrong answer for the same word in every sentence:
    # mechatronics came back as 中程器, 中子医学, 中医药学, 中杂技 and 中转; curating
    # as 惩罚 and 诅咒; "cervical" as 子宫颈 (the cervix) in a sentence about the
    # cervical spine, which is 颈椎; "microcredential" as 微证据 (micro-evidence).
    "mechatronics": {"zh": "机电一体化", "ja": "メカトロニクス", "ko": "메카트로닉스"},
    "mechatronic": {"zh": "机电一体化", "ja": "メカトロニクス", "ko": "메카트로닉스"},
    "curating": {"zh": "策展", "ja": "キュレーション", "ko": "큐레이팅"},
    "curate": {"zh": "策展", "ja": "キュレーション", "ko": "큐레이팅"},
    "curatorial": {"zh": "策展", "ja": "キュレーション", "ko": "큐레이팅"},
    "curator": {"zh": "策展人", "ja": "キュレーター", "ko": "큐레이터"},
    "cervical cancer": {"zh": "宫颈癌", "ja": "子宮頸がん", "ko": "자궁경부암"},
    "cervical screening": {"zh": "宫颈筛查", "ja": "子宮頸がん検診", "ko": "자궁경부 검진"},
    "cervical spine": {"zh": "颈椎", "ja": "頸椎", "ko": "경추"},
    "cervical": {"zh": "颈椎", "ja": "頸椎", "ko": "경추"},
    "lumbar spine": {"zh": "腰椎", "ja": "腰椎", "ko": "요추"},
    "lumbar": {"zh": "腰椎", "ja": "腰椎", "ko": "요추"},
    "thoracic spine": {"zh": "胸椎", "ja": "胸椎", "ko": "흉추"},
    "microcredential": {
        "zh": "微证书（microcredential）", "ja": "マイクロクレデンシャル",
        "ko": "마이크로크리덴셜",
    },
    "breadth study unit": {
        "zh": "通识课程（breadth study）", "ja": "教養科目（breadth study）",
        "ko": "교양 과목(breadth study)",
    },
    "breadth study": {
        "zh": "通识课程（breadth study）", "ja": "教養科目（breadth study）",
        "ko": "교양 과목(breadth study)",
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
_ORGS: dict[str, tuple[str, str, str]] = {
    # name: (zh, ja, ko)
    # faculties
    "Faculty of Art, Design and Architecture": (
        "艺术、设计与建筑学院", "芸術・デザイン・建築学部", "예술·디자인·건축대학",
    ),
    "Faculty of Arts": ("文学院", "文学部", "인문대학"),
    "Faculty of Business and Economics": ("商学与经济学院", "ビジネス・経済学部", "경영·경제대학"),
    "Faculty of Education": ("教育学院", "教育学部", "교육대학"),
    "Faculty of Engineering": ("工程学院", "工学部", "공과대학"),
    "Faculty of Information Technology": ("信息技术学院", "情報技術学部", "정보기술대학"),
    "Faculty of Law": ("法学院", "法学部", "법과대학"),
    "Faculty of Medicine, Nursing and Health Sciences": (
        "医学、护理与健康科学学院", "医学・看護・健康科学部", "의학·간호·보건과학대학",
    ),
    "Faculty of Pharmacy and Pharmaceutical Sciences": (
        "药学与制药科学学院", "薬学・薬科学部", "약학·제약과학대학",
    ),
    "Faculty of Science": ("理学院", "理学部", "이과대학"),
    # schools
    "School of Biological Sciences": ("生物科学学院", "生物科学スクール", "생명과학부"),
    "School of Biomedical Sciences": ("生物医学科学学院", "生物医科学スクール", "의생명과학부"),
    "School of Chemistry": ("化学学院", "化学スクール", "화학부"),
    "School of Clinical Sciences at Monash Health": (
        "Monash Health 临床科学学院", "Monash Health 臨床科学スクール", "Monash Health 임상과학부",
    ),
    "School of Earth, Atmosphere and Environment": (
        "地球、大气与环境学院", "地球・大気・環境スクール", "지구·대기·환경학부",
    ),
    "School of Languages, Literatures, Cultures and Linguistics": (
        "语言、文学、文化与语言学学院",
        "言語・文学・文化・言語学スクール",
        "언어·문학·문화·언어학부",
    ),
    "School of Mathematics": ("数学学院", "数学スクール", "수학부"),
    "School of Media, Film and Journalism": (
        "媒体、电影与新闻学院",
        "メディア・映画・ジャーナリズムスクール",
        "미디어·영화·저널리즘학부",
    ),
    "School of Nursing and Midwifery": ("护理与助产学院", "看護・助産スクール", "간호·조산학부"),
    "School of Philosophical, Historical and Indigenous Studies": (
        "哲学、历史与原住民研究学院", "哲学・歴史・先住民研究スクール", "철학·역사·원주민학부",
    ),
    "School of Physics and Astronomy": (
        "物理与天文学院", "物理学・天文学スクール", "물리·천문학부",
    ),
    "School of Primary & Allied Health Care": (
        "初级卫生与联合医疗学院", "プライマリ・連携医療スクール", "1차·연합보건의료학부",
    ),
    "School of Primary Health Care": (
        "初级卫生保健学院", "プライマリヘルスケアスクール", "1차보건의료학부",
    ),
    "School of Psychological Sciences": ("心理科学学院", "心理科学スクール", "심리과학부"),
    "School of Public Health and Preventive Medicine": (
        "公共卫生与预防医学学院", "公衆衛生・予防医学スクール", "공중보건·예방의학부",
    ),
    "School of Rural Health": ("乡村卫生学院", "地域医療スクール", "농촌보건학부"),
    "School of Social Sciences": ("社会科学学院", "社会科学スクール", "사회과학부"),
    "School of Translational Medicine": (
        "转化医学学院", "トランスレーショナル医学スクール", "중개의학부",
    ),
    "Sir Zelman Cowen School of Music and Performance": (
        "Sir Zelman Cowen 音乐与表演学院",
        "Sir Zelman Cowen 音楽・パフォーマンススクール",
        "Sir Zelman Cowen 음악·공연학부",
    ),
    "Jeffrey Cheah School of Medicine and Health Sciences Malaysia": (
        "马来西亚校区 Jeffrey Cheah 医学与健康科学学院",
        "マレーシア校 Jeffrey Cheah 医学・健康科学スクール",
        "말레이시아 캠퍼스 Jeffrey Cheah 의학·보건과학부",
    ),
    "Clayton School of Information Technology": (
        "Clayton 信息技术学院", "Clayton 情報技術スクール", "Clayton 정보기술학부",
    ),
    "FUA Gippsland School of Applied Science & Engineering": (
        "FUA Gippsland 应用科学与工程学院",
        "FUA Gippsland 応用科学・工学スクール",
        "FUA Gippsland 응용과학·공학부",
    ),
    "Central Clinical School": ("中央临床学院", "セントラル臨床スクール", "중앙임상학부"),
    "Eastern Health Clinical School": (
        "Eastern Health 临床学院", "Eastern Health 臨床スクール", "Eastern Health 임상학부",
    ),
    # Malaysia
    "Malaysia School of Arts and Social Sciences": (
        "马来西亚校区文学与社会科学学院",
        "マレーシア校 文学・社会科学スクール",
        "말레이시아 캠퍼스 인문사회과학부",
    ),
    "Malaysia School of Engineering": (
        "马来西亚校区工程学院", "マレーシア校 工学スクール", "말레이시아 캠퍼스 공학부",
    ),
    "Malaysia School of Science": (
        "马来西亚校区理学院", "マレーシア校 理学スクール", "말레이시아 캠퍼스 이학부",
    ),
    "Malaysia School of Pathways & Immersion": (
        "马来西亚校区衔接与沉浸式学习学院",
        "マレーシア校 進学準備・体験学習スクール",
        "말레이시아 캠퍼스 진학·몰입 학습부",
    ),
    "Malaysia Business Law & Taxation": (
        "马来西亚校区商法与税法",
        "マレーシア校 ビジネス法・税法",
        "말레이시아 캠퍼스 비즈니스법·조세",
    ),
    # departments
    "Department of Accounting": ("会计系", "会計学科", "회계학과"),
    "Department of Anatomy and Development Biology": (
        "解剖学与发育生物学系", "解剖学・発生生物学科", "해부학·발생생물학과",
    ),
    "Department of Architecture": ("建筑系", "建築学科", "건축학과"),
    "Department of Banking and Finance": ("银行与金融系", "銀行・金融学科", "은행·금융학과"),
    "Department of Biochemistry and Molecular Biology": (
        "生物化学与分子生物学系", "生化学・分子生物学科", "생화학·분자생물학과",
    ),
    "Department of Business Law and Taxation": (
        "商法与税法系", "ビジネス法・税法学科", "비즈니스법·조세학과",
    ),
    "Department of Chemical and Biological Engineering": (
        "化学与生物工程系", "化学・生物工学科", "화학생물공학과",
    ),
    "Department of Civil and Environmental Engineering": (
        "土木与环境工程系", "土木・環境工学科", "토목환경공학과",
    ),
    "Department of Design": ("设计系", "デザイン学科", "디자인학과"),
    "Department of Econometrics and Business Statistics": (
        "计量经济与商业统计系", "計量経済学・ビジネス統計学科", "계량경제·경영통계학과",
    ),
    "Department of Economics": ("经济学系", "経済学科", "경제학과"),
    "Department of Electrical and Computer Systems Engineering": (
        "电气与计算机系统工程系", "電気・コンピュータシステム工学科", "전기·컴퓨터시스템공학과",
    ),
    "Department of Epidemiology and Preventive Medicine": (
        "流行病学与预防医学系", "疫学・予防医学科", "역학·예방의학과",
    ),
    "Department of Fine Art": ("美术系", "美術学科", "미술학과"),
    "Department of Immunology": ("免疫学系", "免疫学科", "면역학과"),
    "Department of Management": ("管理系", "経営学科", "경영학과"),
    "Department of Marketing": ("市场营销系", "マーケティング学科", "마케팅학과"),
    "Department of Materials Science and Engineering": (
        "材料科学与工程系", "材料科学工学科", "재료공학과",
    ),
    "Department of Mechanical and Aerospace Engineering": (
        "机械与航空航天工程系", "機械・航空宇宙工学科", "기계항공공학과",
    ),
    "Department of Microbiology": ("微生物学系", "微生物学科", "미생물학과"),
    "Department of Nutrition, Dietetics and Food": (
        "营养、膳食与食品系", "栄養・食事療法・食品学科", "영양·식이·식품학과",
    ),
    "Department of Obstetrics and Gynaecology": ("妇产科学系", "産婦人科学教室", "산부인과학교실"),
    "Department of Occupational Therapy": ("作业治疗系", "作業療法学科", "작업치료학과"),
    "Department of Paramedicine": ("院前急救系", "救急救命学科", "응급구조학과"),
    "Department of Pharmacology": ("药理学系", "薬理学科", "약리학과"),
    "Department of Physiology": ("生理学系", "生理学科", "생리학과"),
    "Department of Physiotherapy": ("物理治疗系", "理学療法学科", "물리치료학과"),
    "Department of Tourism": ("旅游系", "観光学科", "관광학과"),
    # disciplines named on their own
    "Anaesthesia Teaching and Research": (
        "麻醉学教学与研究", "麻酔学教育・研究", "마취학 교육·연구",
    ),
    "Anthropology": ("人类学", "人類学", "인류학"),
    "Archaeology and Ancient History": ("考古学与古代史", "考古学・古代史", "고고학·고대사"),
    "Chinese Studies": ("汉学研究", "中国研究", "중국학"),
    "Communications": ("传播学", "コミュニケーション学", "커뮤니케이션학"),
    "Criminology": ("犯罪学", "犯罪学", "범죄학"),
    "Critical Performance Studies": ("批判表演研究", "批判的パフォーマンス研究", "비판적 공연학"),
    "European Languages": ("欧洲语言", "ヨーロッパ言語", "유럽 언어"),
    "Film, Screen and Culture": ("电影、影像与文化", "映画・映像・文化", "영화·영상·문화"),
    "Forensic Medicine": ("法医学", "法医学", "법의학"),
    "History": ("历史学", "歴史学", "역사학"),
    "Human Geography Anthropology & Development Studies": (
        "人文地理、人类学与发展研究", "人文地理学・人類学・開発研究", "인문지리·인류학·개발학",
    ),
    "Indonesian Studies": ("印尼研究", "インドネシア研究", "인도네시아학"),
    "Intercultural Studies": ("跨文化研究", "異文化研究", "상호문화연구"),
    "Japanese Studies": ("日本研究", "日本研究", "일본학"),
    "Journalism": ("新闻学", "ジャーナリズム", "저널리즘"),
    "Korean Studies": ("韩国研究", "韓国研究", "한국학"),
    "Linguistics": ("语言学", "言語学", "언어학"),
    "Literary Studies": ("文学研究", "文学研究", "문학 연구"),
    "Media": ("媒体研究", "メディア研究", "미디어학"),
    "Medical Imaging and Radiation Sciences": (
        "医学影像与放射科学", "医用画像・放射線科学", "의료영상·방사선과학",
    ),
    "Philosophy": ("哲学", "哲学", "철학"),
    "Politics and International Relations": (
        "政治学与国际关系", "政治学・国際関係", "정치학·국제관계",
    ),
    "Psychiatry Monash Health": (
        "Monash Health 精神病学", "Monash Health 精神医学", "Monash Health 정신의학",
    ),
    "Psychology": ("心理学", "心理学", "심리학"),
    "Social Work": ("社会工作", "ソーシャルワーク", "사회복지학"),
    "Sociology": ("社会学", "社会学", "사회학"),
    "Sustainable Development Education": (
        "可持续发展教育", "持続可能な開発のための教育", "지속가능발전교육",
    ),
    "Translation Studies": ("翻译研究", "翻訳研究", "번역학"),
    # centres and institutes
    "Australian Centre for Jewish Civilisation": (
        "澳大利亚犹太文明研究中心", "オーストラリア・ユダヤ文明センター", "호주 유대 문명 센터",
    ),
    "Australian Regenerative Medicine Institute": (
        "澳大利亚再生医学研究所", "オーストラリア再生医学研究所", "호주 재생의학연구소",
    ),
    "Centre for Ancient Cultures": ("古代文化研究中心", "古代文化センター", "고대문화 센터"),
    "Centre for Consciousness and Contemplative Studies": (
        "意识与冥想研究中心", "意識・瞑想研究センター", "의식·명상 연구 센터",
    ),
    "Centre for Health Economics": ("健康经济学研究中心", "医療経済学センター", "보건경제학 센터"),
    "Monash Bioethics Centre": (
        "Monash 生物伦理中心", "Monash 生命倫理センター", "Monash 생명윤리 센터",
    ),
    "Monash Centre for Financial Studies": (
        "Monash 金融研究中心", "Monash 金融研究センター", "Monash 금융연구센터",
    ),
    "Monash Indigenous Studies Centre": (
        "Monash 原住民研究中心", "Monash 先住民研究センター", "Monash 원주민 연구 센터",
    ),
    "Monash Sustainable Development Institute": (
        "Monash 可持续发展研究院", "Monash 持続可能な開発研究所", "Monash 지속가능발전연구소",
    ),
    "Monash University Accident Research Centre": (
        "Monash 大学事故研究中心", "Monash 大学 事故研究センター", "Monash 대학교 사고연구센터",
    ),
    "Victorian Heart Institute (VHI)": (
        "维多利亚心脏研究所（VHI）", "ビクトリア心臓研究所（VHI）", "빅토리아 심장연구소(VHI)",
    ),
    # the business school's programmes
    "Monash Business School GEMBA": (
        "Monash 商学院 GEMBA", "Monash ビジネススクール GEMBA", "Monash 경영대학원 GEMBA",
    ),
    "Monash Business School MBA": (
        "Monash 商学院 MBA", "Monash ビジネススクール MBA", "Monash 경영대학원 MBA",
    ),
    "Monash Business School Online": (
        "Monash 商学院在线课程", "Monash ビジネススクール オンライン", "Monash 경영대학 온라인",
    ),
    "Monash Business School of Executive Education": (
        "Monash 商学院高管教育",
        "Monash ビジネススクール エグゼクティブ教育",
        "Monash 경영대학원 경영자 교육",
    ),
    # offices and programme codes the Handbook uses as an owner
    "Office of the DVC Education and Senior VP": (
        "教育副校长办公室", "教育担当副学長室", "교육 담당 부총장실",
    ),
    "Office of the DVC Student Experience and Senior VP": (
        "学生体验副校长办公室", "学生体験担当副学長室", "학생 경험 담당 부총장실",
    ),
    "BMedSc Md": (
        "医学科学学士与医学博士（BMedSc MD）",
        "医科学士・医学博士（BMedSc MD）",
        "의과학사·의학박사(BMedSc MD)",
    ),
    "MFJ Graduate Studies": (
        "媒体、电影与新闻研究生课程",
        "メディア・映画・ジャーナリズム大学院課程",
        "미디어·영화·저널리즘 대학원 과정",
    ),
    "Capstone": ("毕业项目（Capstone）", "キャップストーン", "캡스톤"),
    "Global Immersion Guarantee": (
        "全球沉浸式学习保障项目",
        "グローバル体験学習保証プログラム",
        "글로벌 몰입 학습 보장 프로그램",
    ),
    "Education Faculty Activities": ("教育学院项目", "教育学部プログラム", "교육대학 프로그램"),
    "Education Psychology Activities": (
        "教育心理学项目", "教育心理学プログラム", "교육심리학 프로그램",
    ),
    "Rural Health Churchill": (
        "乡村卫生（Churchill）", "地域医療（Churchill）", "농촌보건(Churchill)",
    ),
}

ORG_NAMES: dict[str, dict[str, str]] = {
    name: dict(zip(LOCALES, names, strict=True)) for name, names in _ORGS.items()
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
    "Option 1": {"zh": "选项 1", "ja": "選択肢 1", "ko": "선택 1"},
    "Option 2": {"zh": "选项 2", "ja": "選択肢 2", "ko": "선택 2"},
    "Option 3": {"zh": "选项 3", "ja": "選択肢 3", "ko": "선택 3"},
    "Option 4": {"zh": "选项 4", "ja": "選択肢 4", "ko": "선택 4"},
    "Option 5": {"zh": "选项 5", "ja": "選択肢 5", "ko": "선택 5"},
    "Option 6": {"zh": "选项 6", "ja": "選択肢 6", "ko": "선택 6"},
    "Option 7": {"zh": "选项 7", "ja": "選択肢 7", "ko": "선택 7"},
    "Option 8": {"zh": "选项 8", "ja": "選択肢 8", "ko": "선택 8"},

    # --- what kind of degree it is -------------------------------------------
    #
    # Whole values off a closed list, not terms: "UG specialist" as prose came
    # back 本科专家 - an expert - when it means a degree in one named field.
    "UG specialist": {
        "zh": "本科（单一专业）", "ja": "学部（専門）", "ko": "학부(전공 특화)",
    },
    "UG comprehensive": {
        "zh": "本科（综合）", "ja": "学部（総合）", "ko": "학부(종합)",
    },
    "UG double": {
        "zh": "本科双学位", "ja": "学部ダブルディグリー", "ko": "학부 복수학위",
    },
    "Vertical double": {
        "zh": "本硕连读双学位",
        "ja": "学部・大学院連携ダブルディグリー",
        "ko": "학·석사 연계 복수학위",
    },
    "PG coursework": {
        "zh": "研究生（授课型）", "ja": "大学院（コースワーク）", "ko": "대학원(수업 중심)",
    },
    "PG coursework double": {
        "zh": "研究生（授课型）双学位", "ja": "大学院（コースワーク）ダブルディグリー",
        "ko": "대학원(수업 중심) 복수학위",
    },
    "PG specialist": {
        "zh": "研究生（单一专业）", "ja": "大学院（専門）", "ko": "대학원(전공 특화)",
    },
    "Research": {"zh": "研究型", "ja": "研究型", "ko": "연구 중심"},
    "Honours - 1 yr": {"zh": "荣誉学位（1 年）", "ja": "オナーズ（1 年）", "ko": "우등 학위(1년)"},
    "Honours": {"zh": "荣誉学位", "ja": "オナーズ", "ko": "우등 학위"},
    # Current 2026 course index values.  Earlier Handbook exports used the
    # shorter PG coursework / Research labels above; these exact replacements
    # keep the new abbreviations out of the translator too.
    "Doctorate by research": {
        "zh": "研究型博士学位", "ja": "研究博士課程", "ko": "연구 박사과정",
    },
    "Higher doctorate": {
        "zh": "高级博士学位", "ja": "上位博士号", "ko": "고등 박사학위",
    },
    "Masters by research": {
        "zh": "研究型硕士学位", "ja": "研究修士課程", "ko": "연구 석사과정",
    },
    "Non award pathway": {
        "zh": "非学位衔接课程", "ja": "非学位進学課程", "ko": "비학위 진학과정",
    },
    "PG Grad Cert / Grad Dip": {
        "zh": "研究生证书／研究生文凭",
        "ja": "大学院サーティフィケート／ディプロマ",
        "ko": "대학원 수료증 / 디플로마",
    },
    "PG Masters": {
        "zh": "授课型硕士学位", "ja": "授業型修士課程", "ko": "수업형 석사과정",
    },
    "UG diploma": {
        "zh": "本科文凭", "ja": "学部ディプロマ", "ko": "학부 디플로마",
    },

    # --- what kind of area of study it is -------------------------------------
    "UG specialisation": {"zh": "本科专业方向", "ja": "学部専門分野", "ko": "학부 세부전공"},
    "PG specialisation": {"zh": "研究生专业方向", "ja": "大学院専門分野", "ko": "대학원 세부전공"},
    "Major": {"zh": "主修", "ja": "主専攻", "ko": "주전공"},
    "Minor": {"zh": "辅修", "ja": "副専攻", "ko": "부전공"},
    "Extended major": {"zh": "扩展主修", "ja": "拡張主専攻", "ko": "확장 주전공"},

    # --- level ---------------------------------------------------------------
    "Level 0": {"zh": "第 0 级", "ja": "レベル 0", "ko": "레벨 0"},
    "Level 1": {"zh": "第 1 级", "ja": "レベル 1", "ko": "레벨 1"},
    "Level 2": {"zh": "第 2 级", "ja": "レベル 2", "ko": "레벨 2"},
    "Level 3": {"zh": "第 3 级", "ja": "レベル 3", "ko": "레벨 3"},
    "Level 4": {"zh": "第 4 级", "ja": "レベル 4", "ko": "레벨 4"},
    "Level 5": {"zh": "第 5 级（研究生）", "ja": "レベル 5（大学院）", "ko": "레벨 5(대학원)"},
    "Level 6": {"zh": "第 6 级（研究生）", "ja": "レベル 6（大学院）", "ko": "레벨 6(대학원)"},
    "Level 9": {"zh": "第 9 级（研究）", "ja": "レベル 9（研究）", "ko": "레벨 9(연구)"},

    # --- grade ---------------------------------------------------------------
    #
    # Whole values, never terms. "Distinction" and "Credit" are ordinary English
    # words before they are grades, and as terms they reached inside sentences:
    # 战斗人员与平民之间的 Distinction（优等） on a unit about the laws of armed
    # conflict, and 信贷 - a bank's credit - for the grade itself. Matched as a
    # complete cell they are only ever the grade.
    "High distinction": {
        "zh": "High distinction（最高优等）",
        "ja": "High distinction（最優秀）",
        "ko": "High distinction(최우수)",
    },
    "Distinction": {
        "zh": "Distinction（优等）", "ja": "Distinction（優）", "ko": "Distinction(우수)",
    },
    "Credit": {"zh": "Credit（良好）", "ja": "Credit（良）", "ko": "Credit(양호)"},
    "Pass": {"zh": "Pass（及格）", "ja": "Pass（合格）", "ko": "Pass(합격)"},
    "Fail": {"zh": "Fail（不及格）", "ja": "Fail（不合格）", "ko": "Fail(불합격)"},
    "Near pass": {
        "zh": "Near pass（接近及格）", "ja": "Near pass（準合格）", "ko": "Near pass(준합격)",
    },

    # --- assessment type -----------------------------------------------------
    "Examination": {"zh": "考试", "ja": "試験", "ko": "시험"},
    "Exam": {"zh": "考试", "ja": "試験", "ko": "시험"},
    "Quiz / Test": {"zh": "小测 / 测验", "ja": "小テスト", "ko": "퀴즈 / 테스트"},
    "Assignment": {"zh": "作业", "ja": "課題", "ko": "과제"},
    "Research assignment": {"zh": "研究作业", "ja": "研究課題", "ko": "연구 과제"},
    "Essay": {"zh": "论文写作", "ja": "エッセイ", "ko": "에세이"},
    "Report": {"zh": "报告", "ja": "レポート", "ko": "보고서"},
    "Project": {"zh": "项目作业", "ja": "プロジェクト", "ko": "프로젝트"},
    "Exercise": {"zh": "练习", "ja": "演習", "ko": "연습 과제"},
    "Presentation": {"zh": "口头报告", "ja": "プレゼンテーション", "ko": "발표"},
    "Performance": {"zh": "表演", "ja": "実演", "ko": "실연"},
    "Demonstration": {"zh": "操作演示", "ja": "実技デモ", "ko": "실기 시연"},
    "Portfolio": {"zh": "作品集", "ja": "ポートフォリオ", "ko": "포트폴리오"},
    "Folio": {"zh": "作品集", "ja": "作品集", "ko": "작품집"},
    "Artefact": {"zh": "作品成果", "ja": "制作物", "ko": "제작물"},
    "Attendance": {"zh": "出勤", "ja": "出席", "ko": "출석"},
    # *Written* and *Examination* are separate types on the same closed list -
    # 4,718 assessments against 1,311 - so 笔试 (a written *exam*) said something
    # the Handbook did not, on a site that also offers a has-an-exam filter.
    "Written": {"zh": "书面考核", "ja": "筆記", "ko": "필기"},
    "Work integrated": {"zh": "工作实践", "ja": "実務連携", "ko": "현장 연계"},
    "Other": {"zh": "其他", "ja": "その他", "ko": "기타"},

    # --- hurdle type ---------------------------------------------------------
    "Threshold": {"zh": "分数门槛", "ja": "最低到達点", "ko": "최저 점수 요건"},
    "Competency": {"zh": "能力达标", "ja": "能力要件", "ko": "역량 요건"},

    # --- teaching activity ---------------------------------------------------
    "Lectures": {"zh": "讲座课", "ja": "講義", "ko": "강의"},
    "Tutorials": {"zh": "辅导课", "ja": "チュートリアル", "ko": "튜토리얼"},
    "Workshops": {"zh": "工作坊", "ja": "ワークショップ", "ko": "워크숍"},
    "Seminars": {"zh": "研讨课", "ja": "セミナー", "ko": "세미나"},
    "Laboratories": {"zh": "实验课", "ja": "実験", "ko": "실험"},
    "Applied sessions": {"zh": "实践课", "ja": "実習セッション", "ko": "실습 세션"},
    "Practical activities": {"zh": "实操活动", "ja": "実技活動", "ko": "실기 활동"},
    "Studio activities": {"zh": "工作室课", "ja": "スタジオ活動", "ko": "스튜디오 활동"},
    "Assessments": {"zh": "考核", "ja": "評価", "ko": "평가"},

    # --- teaching period -----------------------------------------------------
    "First semester": {"zh": "第一学期", "ja": "第1学期", "ko": "1학기"},
    "Second semester": {"zh": "第二学期", "ja": "第2学期", "ko": "2학기"},
    "First semester (extended)": {
        "zh": "第一学期（延长）",
        "ja": "第1学期（延長）",
        "ko": "1학기(연장)",
    },
    "Second semester (extended)": {
        "zh": "第二学期（延长）",
        "ja": "第2学期（延長）",
        "ko": "2학기(연장)",
    },
    "First semester - alternate": {
        "zh": "第一学期（备选安排）",
        "ja": "第1学期（別日程）",
        "ko": "1학기(대체 일정)",
    },
    "Second semester - alternate": {
        "zh": "第二学期（备选安排）",
        "ja": "第2学期（別日程）",
        "ko": "2학기(대체 일정)",
    },
    "First semester (Northern)": {
        "zh": "第一学期（北半球）",
        "ja": "第1学期（北半球）",
        "ko": "1학기(북반구)",
    },
    "Second semester (Northern)": {
        "zh": "第二学期（北半球）",
        "ja": "第2学期（北半球）",
        "ko": "2학기(북반구)",
    },
    "First semester (Northern) - alternate": {
        "zh": "第一学期（北半球，备选安排）",
        "ja": "第1学期（北半球・別日程）",
        "ko": "1학기(북반구, 대체 일정)",
    },
    "Full year": {"zh": "全学年", "ja": "通年", "ko": "연간"},
    "Full year extended": {"zh": "全学年（延长）", "ja": "通年（延長）", "ko": "연간(연장)"},
    "Summer semester A": {"zh": "夏季学期 A", "ja": "サマーセメスター A", "ko": "여름 학기 A"},
    "Summer semester B": {"zh": "夏季学期 B", "ja": "サマーセメスター B", "ko": "여름 학기 B"},
    "Summer semester A - alternate": {
        "zh": "夏季学期 A（备选安排）",
        "ja": "サマーセメスター A（別日程）",
        "ko": "여름 학기 A(대체 일정)",
    },
    "Summer semester B - alternate": {
        "zh": "夏季学期 B（备选安排）",
        "ja": "サマーセメスター B（別日程）",
        "ko": "여름 학기 B(대체 일정)",
    },
    "Winter semester": {"zh": "冬季学期", "ja": "ウィンターセメスター", "ko": "겨울 학기"},
    "Winter semester - alternate": {
        "zh": "冬季学期（备选安排）",
        "ja": "ウィンターセメスター（別日程）",
        "ko": "겨울 학기(대체 일정)",
    },
    "November teaching period": {"zh": "11 月教学期", "ja": "11月開講期", "ko": "11월 학기"},
    "Teaching period 1": {"zh": "教学期 1", "ja": "開講期 1", "ko": "수업 기간 1"},
    "Teaching period 2": {"zh": "教学期 2", "ja": "開講期 2", "ko": "수업 기간 2"},
    "Teaching period 3": {"zh": "教学期 3", "ja": "開講期 3", "ko": "수업 기간 3"},
    "Teaching period 4": {"zh": "教学期 4", "ja": "開講期 4", "ko": "수업 기간 4"},
    "Teaching period 5": {"zh": "教学期 5", "ja": "開講期 5", "ko": "수업 기간 5"},
    "Teaching period 6": {"zh": "教学期 6", "ja": "開講期 6", "ko": "수업 기간 6"},
    "Term 1": {"zh": "第 1 学季", "ja": "第1ターム", "ko": "1텀"},
    "Term 2": {"zh": "第 2 学季", "ja": "第2ターム", "ko": "2텀"},
    "Term 3": {"zh": "第 3 学季", "ja": "第3ターム", "ko": "3텀"},
    "Term 4": {"zh": "第 4 学季", "ja": "第4ターム", "ko": "4텀"},
    "Trimester 1": {"zh": "第 1 学段", "ja": "第1トライメスター", "ko": "1트라이메스터"},
    "Trimester 2": {"zh": "第 2 学段", "ja": "第2トライメスター", "ko": "2트라이메스터"},
    "Trimester 3": {"zh": "第 3 学段", "ja": "第3トライメスター", "ko": "3트라이메스터"},
    "Research quarter 1": {"zh": "研究季度 1", "ja": "研究クォーター 1", "ko": "연구 분기 1"},
    "Research quarter 2": {"zh": "研究季度 2", "ja": "研究クォーター 2", "ko": "연구 분기 2"},
    "Research quarter 3": {"zh": "研究季度 3", "ja": "研究クォーター 3", "ko": "연구 분기 3"},
    "Research quarter 4": {"zh": "研究季度 4", "ja": "研究クォーター 4", "ko": "연구 분기 4"},

    # --- who published an official guide -------------------------------------
    "Monash University": {"zh": "Monash 大学", "ja": "Monash 大学", "ko": "Monash 대학교"},
    "Monash University Malaysia": {
        "zh": "Monash 大学马来西亚校区",
        "ja": "Monash 大学マレーシアキャンパス",
        "ko": "Monash 대학교 말레이시아 캠퍼스",
    },

    # --- campus --------------------------------------------------------------
    "Clayton": {"zh": "Clayton 校区", "ja": "Clayton キャンパス", "ko": "Clayton 캠퍼스"},
    "Caulfield": {"zh": "Caulfield 校区", "ja": "Caulfield キャンパス", "ko": "Caulfield 캠퍼스"},
    "Peninsula": {"zh": "Peninsula 校区", "ja": "Peninsula キャンパス", "ko": "Peninsula 캠퍼스"},
    "Parkville": {"zh": "Parkville 校区", "ja": "Parkville キャンパス", "ko": "Parkville 캠퍼스"},
    "Malaysia": {"zh": "马来西亚校区", "ja": "マレーシアキャンパス", "ko": "말레이시아 캠퍼스"},
    "Malaysia (Off-shore)": {
        "zh": "马来西亚校区（境外授课）",
        "ja": "マレーシアキャンパス（海外実施）",
        "ko": "말레이시아 캠퍼스(해외 실시)",
    },
    "Malaysia (Other)": {
        "zh": "马来西亚（其他地点）",
        "ja": "マレーシア（その他）",
        "ko": "말레이시아(기타)",
    },
    "Suzhou": {"zh": "苏州校区", "ja": "蘇州キャンパス", "ko": "쑤저우 캠퍼스"},
    "Suzhou (SEU)": {"zh": "苏州（东南大学）", "ja": "蘇州（東南大学）", "ko": "쑤저우(둥난대)"},
    "Monash Online": {
        "zh": "Monash Online（在线）",
        "ja": "Monash Online（オンライン）",
        "ko": "Monash Online(온라인)",
    },
    "City (Melbourne)": {"zh": "墨尔本市区", "ja": "メルボルン市内", "ko": "멜버른 시티"},
    "Southbank": {"zh": "Southbank 校区", "ja": "Southbank キャンパス", "ko": "Southbank 캠퍼스"},
    "Overseas": {"zh": "海外", "ja": "海外", "ko": "해외"},
    "Australia (Other)": {
        "zh": "澳大利亚（其他地点）",
        "ja": "オーストラリア（その他）",
        "ko": "호주(기타)",
    },
    "Hong Kong": {"zh": "香港", "ja": "香港", "ko": "홍콩"},
    "Singapore": {"zh": "新加坡", "ja": "シンガポール", "ko": "싱가포르"},
    "Indonesia": {"zh": "印度尼西亚", "ja": "インドネシア", "ko": "인도네시아"},
    "Macau": {"zh": "澳门", "ja": "マカオ", "ko": "마카오"},
    "Prato": {"zh": "普拉托（意大利）", "ja": "プラート（イタリア）", "ko": "프라토(이탈리아)"},
    "Perth": {"zh": "珀斯", "ja": "パース", "ko": "퍼스"},
    "Bendigo": {"zh": "Bendigo", "ja": "Bendigo", "ko": "Bendigo"},
    "Gippsland": {"zh": "Gippsland", "ja": "Gippsland", "ko": "Gippsland"},
    "Mildura": {"zh": "Mildura", "ja": "Mildura", "ko": "Mildura"},
    "Warragul": {"zh": "Warragul", "ja": "Warragul", "ko": "Warragul"},
    "Box Hill": {"zh": "Box Hill", "ja": "Box Hill", "ko": "Box Hill"},
    "Notting Hill": {"zh": "Notting Hill", "ja": "Notting Hill", "ko": "Notting Hill"},
    "Moe": {"zh": "Moe", "ja": "Moe", "ko": "Moe"},

    # --- attendance mode -----------------------------------------------------
    "Teaching activities are on-campus (ON-CAMPUS)": {
        "zh": "校内授课（ON-CAMPUS）",
        "ja": "対面授業（ON-CAMPUS）",
        "ko": "대면 수업(ON-CAMPUS)",
    },
    "Teaching is all online (ONLINE)": {
        "zh": "全线上授课（ONLINE）",
        "ja": "全てオンライン授業（ONLINE）",
        "ko": "전면 온라인 수업(ONLINE)",
    },
    "Activities scheduled as a mix of on-campus and online activities (BLENDED)": {
        "zh": "线上线下混合授课（BLENDED）",
        "ja": "対面とオンラインの併用（BLENDED）",
        "ko": "대면·온라인 혼합 수업(BLENDED)",
    },
    "Some activities have a choice of on-campus or online teaching activities (FLEXIBLE)": {
        "zh": "部分课程可自选线上或校内（FLEXIBLE）",
        "ja": "一部は対面かオンラインを選択可（FLEXIBLE）",
        "ko": "일부 활동은 대면·온라인 선택 가능(FLEXIBLE)",
    },
    "Flexible (FLEXIBLE)": {
        "zh": "弹性授课（FLEXIBLE）",
        "ja": "フレキシブル（FLEXIBLE）",
        "ko": "유연 수업(FLEXIBLE)",
    },
    "Evening (EVENING)": {
        "zh": "晚间授课（EVENING）",
        "ja": "夜間授業（EVENING）",
        "ko": "야간 수업(EVENING)",
    },
    "Monash Online (MO)": {
        "zh": "Monash Online（MO）",
        "ja": "Monash Online（MO）",
        "ko": "Monash Online(MO)",
    },
    "Teaching activities are on-campus and held in the evening (ON-EV)": {
        "zh": "校内晚间授课（ON-EV）",
        "ja": "対面・夜間授業（ON-EV）",
        "ko": "대면 야간 수업(ON-EV)",
    },
    "Teaching activities are on-campus and in a block period (ON-BLK)": {
        "zh": "校内集中授课（ON-BLK）",
        "ja": "対面・集中授業（ON-BLK）",
        "ko": "대면 집중 수업(ON-BLK)",
    },
    "On-campus block of classes (BLOCK-ON)": {
        "zh": "校内集中授课（BLOCK-ON）",
        "ja": "対面・集中授業（BLOCK-ON）",
        "ko": "대면 집중 수업(BLOCK-ON)",
    },
    "Off-campus block of classes (BLOCK-OFF)": {
        "zh": "校外集中授课（BLOCK-OFF）",
        "ja": "学外・集中授業（BLOCK-OFF）",
        "ko": "교외 집중 수업(BLOCK-OFF)",
    },
    "Off-campus Day (DAY-OFF)": {
        "zh": "校外日间授课（DAY-OFF）",
        "ja": "学外・昼間授業（DAY-OFF）",
        "ko": "교외 주간 수업(DAY-OFF)",
    },
    "External Candidature (EXT-CAND)": {
        "zh": "校外研究生身份（EXT-CAND）",
        "ja": "学外在籍（EXT-CAND）",
        "ko": "교외 등록(EXT-CAND)",
    },
    # --- more teaching periods ------------------------------------------------
    "October intake teaching period, Malaysia campus": {
        "zh": "10 月入学教学期（马来西亚校区）",
        "ja": "10月入学開講期（マレーシアキャンパス）",
        "ko": "10월 입학 학기(말레이시아 캠퍼스)",
    },
    "Monash Indonesia semester 1": {
        "zh": "印尼校区第一学期", "ja": "インドネシア校 第1学期", "ko": "인도네시아 캠퍼스 1학기",
    },
    "Monash Indonesia semester 2": {
        "zh": "印尼校区第二学期", "ja": "インドネシア校 第2学期", "ko": "인도네시아 캠퍼스 2학기",
    },
    "Monash Indonesia term 1": {
        "zh": "印尼校区第 1 学季", "ja": "インドネシア校 第1ターム", "ko": "인도네시아 캠퍼스 1텀",
    },
    "Monash Indonesia term 2": {
        "zh": "印尼校区第 2 学季", "ja": "インドネシア校 第2ターム", "ko": "인도네시아 캠퍼스 2텀",
    },
    "Monash Indonesia term 3": {
        "zh": "印尼校区第 3 学季", "ja": "インドネシア校 第3ターム", "ko": "인도네시아 캠퍼스 3텀",
    },
    "Monash Indonesia term 4": {
        "zh": "印尼校区第 4 学季", "ja": "インドネシア校 第4ターム", "ko": "인도네시아 캠퍼스 4텀",
    },
    "Monash Indonesia term 5": {
        "zh": "印尼校区第 5 学季", "ja": "インドネシア校 第5ターム", "ko": "인도네시아 캠퍼스 5텀",
    },
    # A unit that starts in one period and finishes in the next.
    "Second semester to First semester": {
        "zh": "第二学期至第一学期", "ja": "第2学期〜第1学期", "ko": "2학기 ~ 1학기",
    },
    "Summer semester A to First semester": {
        "zh": "夏季学期 A 至第一学期",
        "ja": "サマーセメスター A〜第1学期",
        "ko": "여름 학기 A ~ 1학기",
    },
    "Second semester to Summer semester A": {
        "zh": "第二学期至夏季学期 A",
        "ja": "第2学期〜サマーセメスター A",
        "ko": "2학기 ~ 여름 학기 A",
    },

    # --- more campuses and teaching sites -------------------------------------
    "Alfred Hospital": {"zh": "Alfred 医院", "ja": "Alfred 病院", "ko": "Alfred 병원"},
    "Monash Medical Centre": {
        "zh": "Monash Medical Centre（医疗中心）",
        "ja": "Monash Medical Centre（医療センター）",
        "ko": "Monash Medical Centre(의료 센터)",
    },
    "Monash Medical School - Alfred Hospital": {
        "zh": "Monash 医学院 · Alfred 医院",
        "ja": "Monash 医学部・Alfred 病院",
        "ko": "Monash 의과대학 · Alfred 병원",
    },
    "Monash Law Chambers": {
        "zh": "Monash Law Chambers（法学院市区教学楼）",
        "ja": "Monash Law Chambers（法学部の市内校舎）",
        "ko": "Monash Law Chambers(법과대학 시내 강의동)",
    },
    "Monash Suzhou Research Institute": {
        "zh": "Monash 苏州研究院", "ja": "Monash 蘇州研究院", "ko": "Monash 쑤저우 연구원",
    },
    "Hudson Institute of Medical Research": {
        "zh": "Hudson 医学研究所", "ja": "Hudson 医学研究所", "ko": "Hudson 의학연구소",
    },
    "Burnet Institute": {"zh": "Burnet 研究所", "ja": "Burnet 研究所", "ko": "Burnet 연구소"},
    "Baker Institute": {"zh": "Baker 研究所", "ja": "Baker 研究所", "ko": "Baker 연구소"},
    "Walter and Eliza Hall Institute": {
        "zh": "Walter and Eliza Hall 研究所",
        "ja": "Walter and Eliza Hall 研究所",
        "ko": "Walter and Eliza Hall 연구소",
    },
    "Peter MacCallum Cancer Centre": {
        "zh": "Peter MacCallum 癌症中心",
        "ja": "Peter MacCallum がんセンター",
        "ko": "Peter MacCallum 암센터",
    },
    "Murdoch Children's Research Institute": {
        "zh": "Murdoch 儿童研究所", "ja": "Murdoch 小児研究所", "ko": "Murdoch 아동연구소",
    },
    "Victorian Heart Hospital": {
        "zh": "维多利亚心脏医院", "ja": "ビクトリア心臓病院", "ko": "빅토리아 심장병원",
    },
    "King's College London": {
        "zh": "伦敦国王学院", "ja": "キングス・カレッジ・ロンドン", "ko": "킹스 칼리지 런던",
    },
    "University of the Philippines": {
        "zh": "菲律宾大学", "ja": "フィリピン大学", "ko": "필리핀 대학교",
    },
    "Sri Lanka": {"zh": "斯里兰卡", "ja": "スリランカ", "ko": "스리랑카"},
    "Bairnsdale": {"zh": "Bairnsdale", "ja": "Bairnsdale", "ko": "Bairnsdale"},
    "Wonthaggi": {"zh": "Wonthaggi", "ja": "Wonthaggi", "ko": "Wonthaggi"},

    # --- more assessment types -------------------------------------------------
    "Participation": {"zh": "课堂参与", "ja": "授業参加", "ko": "수업 참여"},
    "Take home exam": {"zh": "居家考试", "ja": "持ち帰り試験", "ko": "재택 시험"},
    "Thesis": {"zh": "学位论文", "ja": "論文", "ko": "학위 논문"},
    "In class test": {"zh": "课堂测验", "ja": "授業内テスト", "ko": "수업 중 테스트"},

    # --- more kinds of area of study, and study levels --------------------------
    "Honours research area": {
        "zh": "荣誉学位研究方向", "ja": "オナーズ研究分野", "ko": "우등 학위 연구 분야",
    },
    "HDR program": {
        "zh": "研究型学位项目（HDR）",
        "ja": "研究学位プログラム（HDR）",
        "ko": "연구 학위 과정(HDR)",
    },
    "Undergraduate": {"zh": "本科", "ja": "学部", "ko": "학부"},
    "Postgraduate": {"zh": "研究生", "ja": "大学院", "ko": "대학원"},
    "Undergraduate and Postgraduate": {
        "zh": "本科与研究生", "ja": "学部・大学院", "ko": "학부 및 대학원",
    },
    "Both": {"zh": "本科与研究生", "ja": "学部・大学院", "ko": "학부 및 대학원"},
    "Enrolment Rule": {"zh": "选课规则", "ja": "履修規則", "ko": "수강 규정"},

    # --- AQF level of a degree --------------------------------------------------
    #
    # A double degree lists one per half, "Level 7 - Bachelor Degree / Level 9 -
    # Master's Degree (Extended)"; ``whole_value`` translates each half.
    "Level 5 - Diploma": {
        "zh": "第 5 级 · 文凭", "ja": "レベル 5・ディプロマ", "ko": "레벨 5 · 디플로마",
    },
    "Level 7 - Bachelor Degree": {
        "zh": "第 7 级 · 学士学位", "ja": "レベル 7・学士", "ko": "레벨 7 · 학사 학위",
    },
    "Level 8 - Bachelor Honours Degree": {
        "zh": "第 8 级 · 荣誉学士学位",
        "ja": "レベル 8・オナーズ学士",
        "ko": "레벨 8 · 우등 학사 학위",
    },
    "Level 8 - Graduate Certificate": {
        "zh": "第 8 级 · 研究生证书",
        "ja": "レベル 8・大学院サーティフィケート",
        "ko": "레벨 8 · 대학원 수료증",
    },
    "Level 8 - Graduate Diploma": {
        "zh": "第 8 级 · 研究生文凭",
        "ja": "レベル 8・大学院ディプロマ",
        "ko": "레벨 8 · 대학원 디플로마",
    },
    "Level 9 - Master's Degree (Coursework)": {
        "zh": "第 9 级 · 硕士学位（授课型）",
        "ja": "レベル 9・修士（授業型）",
        "ko": "레벨 9 · 석사 학위(수업형)",
    },
    # The Handbook writes this one with a curly apostrophe.
    "Level 9 - Master’s Degree (Research)": {
        "zh": "第 9 级 · 硕士学位（研究型）",
        "ja": "レベル 9・修士（研究型）",
        "ko": "레벨 9 · 석사 학위(연구형)",
    },
    "Level 9 - Master's Degree (Research)": {
        "zh": "第 9 级 · 硕士学位（研究型）",
        "ja": "レベル 9・修士（研究型）",
        "ko": "레벨 9 · 석사 학위(연구형)",
    },
    "Level 9 - Master's Degree (Extended)": {
        "zh": "第 9 级 · 硕士学位（扩展型）",
        "ja": "レベル 9・修士（拡張型）",
        "ko": "레벨 9 · 석사 학위(확장형)",
    },
    "Level 10 - Doctoral Degree": {
        "zh": "第 10 级 · 博士学位", "ja": "レベル 10・博士", "ko": "레벨 10 · 박사 학위",
    },
    "Level 10 - Higher Doctoral Degree": {
        "zh": "第 10 级 · 高级博士学位",
        "ja": "レベル 10・上位博士",
        "ko": "레벨 10 · 고등 박사 학위",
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
        "ja": "主専攻",
        "ko": "주전공",
    },
    "minor": {
        "zh": "辅修专业",
        "ja": "副専攻",
        "ko": "부전공",
    },
    # A Handbook "stream" is a track through a specialisation - the model's
    # 溪流 (a brook) and 流 (a flow) were both on live pages. Structure pages only:
    # in a unit overview the word is usually about data.
    "stream": {"zh": "方向", "ja": "コース", "ko": "트랙"},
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
    "Malaysia": {"zh": "马来西亚校区", "ja": "マレーシアキャンパス", "ko": "말레이시아 캠퍼스"},
    "discipline": {"zh": "学科", "ja": "学問分野", "ko": "학문 분야"},
    "disciplinary": {"zh": "学科", "ja": "学問分野", "ko": "학문 분야"},
    # The Handbook's attendance modes. On a guide the words are ordinary
    # English: "off-campus accommodation" came back as 校外授课住宿.
    "On-campus": {"zh": "校内授课", "ja": "対面授業", "ko": "대면 수업"},
    "Off-campus": {"zh": "校外授课", "ja": "遠隔授業", "ko": "원격 수업"},
}

# "Exclusion" is a student being removed from the University only when the
# sentence is about that. Pinned everywhere, it turned "racisms and exclusion"
# into 种族主义和退学处理, the inclusion-exclusion principle into 容斥原理-退学处理,
# and a visa's three-year exclusion period into time expelled. Measured over the
# 66 live strings with the word in them, about half meant something else, every
# one on a unit page included. So it is pinned only beside a sign of the
# disciplinary or progress process, and left to the model otherwise.
_EXCLUDED_STUDENT = re.compile(
    r"\b(?:suspen(?:ded|sion)|appeals?|hearings?|penalt(?:y|ies)|unsatisfactory|"
    r"your exclusion|risk of exclusion|exclusion, discipline|recommended actions)\b"
    r"|\bexclusion from (?:the |your )?(?:university|monash|course|degree)\b"
    r"|^\W*exclusion\W*(?:$|:)",
    re.IGNORECASE,
)
_OTHER_EXCLUSION = re.compile(
    r"\binclusion\b|\bexclusion (?:of|period)\b", re.IGNORECASE)
_SENTENCE_END = re.compile(r"[.!?]\s|\n")


def _other_sense(match: re.Match[str]) -> bool:
    """Whether this is the everyday word rather than the agreed term."""
    if match.group(1).lower() not in _EXCLUSION_FORMS:
        return False
    text = match.string
    start = max((m.end() for m in _SENTENCE_END.finditer(text, 0, match.start())), default=0)
    end = _SENTENCE_END.search(text, match.end())
    sentence = text[start:end.start() if end else len(text)]
    return bool(_OTHER_EXCLUSION.search(sentence)) or not _EXCLUDED_STUDENT.search(sentence)


_EXCLUSION_FORMS = frozenset({"exclusion", "exclusion's", "exclusion\u2019s"})


def misread_exclusion(source: str, translated: str) -> bool:
    """Whether a translation expels a student the English does not mention."""
    agreed = set(TERMS["exclusion"].values())
    if not any(wording in translated for wording in agreed):
        return False
    return not any(
        wording in agreed
        for locale in LOCALES
        for _written, wording in terms_in(source, locale)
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
_TO = {"zh": "至", "ja": "〜", "ko": "~"}


def has_verbatim(text: str) -> bool:
    """Whether this string carries a date, a time or a code.

    The caller uses it to decide that a sentence is not worth a second attempt
    with nothing masked: unmasked is how "1 Aug 2024" acquired a New York.
    """
    return bool(VERBATIM.search(text))


def _written_date(day: int, month: int, year: str | None, locale: str) -> str:
    if locale == "ko":
        return f"{year}년 {month}월 {day}일" if year else f"{month}월 {day}일"
    return f"{year}年{month}月{day}日" if year else f"{month}月{day}日"


def _written_day(day: int, locale: str) -> str:
    return f"{day}일" if locale == "ko" else f"{day}日"


# Written after the date rather than before it, which is the order all three
# languages use.
_WEEKDAYS = {
    "mon": {"zh": "周一", "ja": "月", "ko": "월"},
    "tue": {"zh": "周二", "ja": "火", "ko": "화"},
    "wed": {"zh": "周三", "ja": "水", "ko": "수"},
    "thu": {"zh": "周四", "ja": "木", "ko": "목"},
    "fri": {"zh": "周五", "ja": "金", "ko": "금"},
    "sat": {"zh": "周六", "ja": "土", "ko": "토"},
    "sun": {"zh": "周日", "ja": "日", "ko": "일"},
}


def _written_weekday(written: str, locale: str) -> str:
    day = _WEEKDAYS[written.lower()[:3]][locale]
    return f"({day})" if locale == "ko" else f"（{day}）"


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
        # 24-hour, which all three languages write without an am or a pm to get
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
        if not translated or _other_sense(match):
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
        if agreed and written.lower() not in seen and not _other_sense(match):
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
# translated side lists the ways the three languages write each currency.
_CURRENCY_SOURCE = {
    "MYR": re.compile(r"(?<![A-Za-z])(?:RM\s?\d|RM(?=\s*\))|MYR(?![A-Za-z]))|(?i:\bringgit)"),
    "AUD": re.compile(r"(?<![A-Za-z])(?:AUD(?![A-Za-z])|AU?\$)|(?i:\bAustralian dollars?)"),
    "USD": re.compile(r"(?<![A-Za-z])(?:USD(?![A-Za-z])|US\$)|(?i:\bUS dollars?)"),
}
_DOLLAR_SIGN = re.compile(r"(?<![A-Za-z$])\$\s?\d")
_DOLLAR_WORD = re.compile(r"\bdollars?\b", re.IGNORECASE)
_CURRENCY_TARGET = {
    "MYR": re.compile(
        r"(?<![A-Za-z-])(?:RM|MYR)(?![A-Za-z])|令吉|林吉特|马币|马来西亚币|马来西亚元|リンギット|링깃"
    ),
    "AUD": re.compile(
        r"(?<![A-Za-z])(?:AUD(?![A-Za-z])|AU?\$)"
        r"|澳元|澳币|澳幣|澳大利亚元|豪ドル|オーストラリアドル|호주\s?달러"
    ),
    # 去美元化 is de-dollarisation, a word and not an amount.
    "USD": re.compile(r"(?<![A-Za-z])(?:USD(?![A-Za-z])|US\$)|美元(?!化)|美金|米ドル|미국\s?달러"),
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
    r"|作为(?:一个)?(?:AI|人工智能)|申し訳(?:ありません|ございません)|できかねます"
    r"|죄송합니다|번역할 수 없|(?i:\bI(?:['’]m| am) sorry\b|\bI (?:cannot|can['’]t)\b|\bas an AI\b)"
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
    r"|リンギット|ドル|링깃|달러"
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
