/**
 * The paid exchange application and course planning service, offered by
 * 星创途（厦门）教育咨询有限公司 and 马莫百科. Written from the service handbook
 * (second edition, revised 2026-12-05); prices and scope follow it.
 *
 * This is a paid service and the page says so: it is not Monash information,
 * and nothing on it is presented as official. Controlled independently via
 * `NUXT_PUBLIC_SHOW_CONSULTING_SERVICES` (defaults to true) so the China
 * mainland enterprise portal can display service scope and pricing while keeping
 * `CN_READONLY_MODE=true` strictly enforced.
 *
 * The mini program carries the same text (Waldo0926/monashhub-mini,
 * miniprogram/data/exchangeService.ts). Change both together.
 */

export interface ExchangePackage {
  name: string
  price: string
  visa: string
  forWhom: string
}

export interface ConsultingServiceItem {
  name: string
  price: string
  summary: string
  deliverables: string
}

export interface ConsultingProcessStep {
  step: string
  title: string
  body: string
}

export interface ExchangeServiceCopy {
  lead: string
  officialTitle: string
  officialLead: string
  officialGuides: string
  officialPosts: string
  paidTag: string
  paidTitle: string
  problemsTitle: string
  problems: { title: string; body: string }[]
  packagesTitle: string
  packageHead: { name: string; price: string; visa: string; forWhom: string }
  packages: ExchangePackage[]
  packagesNote: string
  includedTitle: string
  included: string[]
  processTitle: string
  process: ConsultingProcessStep[]
  trackingTitle: string
  tracking: string
  prepareTitle: string
  prepare: string
  boundaryTitle: string
  boundary: string[]
  otherServicesTitle: string
  otherServicesLead: string
  otherServices: ConsultingServiceItem[]
  otherServicesNote: string
  contactTitle: string
  contactLead: string
  emailLabel: string
  aboutLink: string
}

export const EXCHANGE_EMAIL = 'XCTadmissions@outlook.com'

export const EXCHANGE_SERVICE: Record<'zh' | 'en', ExchangeServiceCopy> = {
  zh: {
    lead: '交换最麻烦的往往不是申请本身，而是回来之后学分转不过来、先修接不上、毕业被推迟。这一页先列免费的官方资料，再介绍星创途（厦门）教育咨询有限公司与马莫百科的付费咨询服务展示',
    officialTitle: '先看官方资料',
    officialLead: '申请条件、合作院校、截止日期和学分认定，以 Monash Abroad 和接收院校的当期公告为准',
    officialGuides: '站内收录的官方交换指南',
    officialPosts: '马莫百科的交换攻略',
    paidTag: '付费服务展示 · 由星创途（厦门）教育咨询有限公司与马莫百科提供，非Monash官方服务',
    paidTitle: '交换申请与课程规划服务',
    problemsTitle: '主要帮你解决四件事',
    problems: [
      {
        title: '哪些学校真的申得上',
        body: '不按排名推荐。看你的均分在同专业里的位置、对方开不开你需要的课、开在哪个学期、学分能不能转回来、会不会影响毕业，几件事都对得上才进候选清单'
      },
      {
        title: '三个志愿怎么排',
        body: '名额按志愿顺序分配，同一所学校报的人超过名额时再按成绩排。所以要根据你的背景、成绩、以后的打算，以及每所学校今年热不热门、多少人申请，把三个志愿拉开梯度，而且每个志愿都要有能匹配的课'
      },
      {
        title: '课怎么排才不影响毕业',
        body: '按交换之前、交换学期、返校之后直到毕业分段排课，分清哪些课必须留在校内修、哪些适合出去修。剩余学分紧张的同学会单独算一次会不会延毕'
      },
      {
        title: 'CourseMap 怎么交更容易过',
        body: '逐门比对接收院校课程的大纲、学习目标、考核和学分，给出可以直接提交院系的匹配方案，并备好替换课。被驳回或对方停开，服务期内免费更新'
      }
    ],
    packagesTitle: '服务与费用',
    packageHead: { name: '服务', price: '费用', visa: '签证办理', forWhom: '适用' },
    packages: [
      { name: '交换项目咨询', price: '¥500', visa: '不包含', forWhom: '大一大二提前规划：资格评估、流程答疑、简易院校筛选' },
      { name: 'GIP 澳洲交换', price: '¥3,990', visa: '包含', forWhom: '申请 Monash 澳洲校区跨校交换' },
      { name: '国际学期交换', price: '¥3,990', visa: '不包含', forWhom: '签证由本人或家庭自行办理' },
      { name: '国际学期交换（含签证）', price: '¥4,990', visa: '包含', forWhom: '需要办理美国、英国、欧洲等交换地签证' }
    ],
    packagesNote: '三档全流程服务在方案规划、选课与学分、提名申请和全程跟进上完全一样，只差签证。先选不含签证的，之后想代办，递交签证前补 1,000 元即可。¥500 的交换项目咨询包括资格评估、申请时间轴和节点提醒、材料准备指导和一对一答疑，不包括课程匹配方案、志愿排序和申请进度追踪。付款安排和双方权责以《留学服务协议》为准',
    includedTitle: '包含哪些内容',
    included: [
      '交换方案规划：目标学期、专业方向、三个志愿的梯度和顺序',
      '课程与学分规划：结合 CourseMap 梳理已修、在读和剩余课程，排查延毕风险',
      '申请、分配与提名：校内申请材料、分配结果解读、提名和接收院校申请跟进',
      '签证办理与合规：签证材料、递交和进度跟进、体检和保险（按所选档位及目的地合规要求核实）',
      '行前与后续：住宿、行前准备、Monash 端选课和注册信息更新提醒'
    ],
    processTitle: '服务办理流程',
    process: [
      {
        step: '01',
        title: '查阅官方公开资料',
        body: '先通过站内官方指南与马莫百科文章了解交换资格、校历截止日期和基础规则'
      },
      {
        step: '02',
        title: '微信或邮件初步沟通',
        body: '说明在读专业、入学年份、当前WAM及目标方向，由顾问初步核对适用服务范围'
      },
      {
        step: '03',
        title: '确认服务档位与范围',
        body: '根据是否需要课程匹配、全流程跟进及签证协助确认对应方案，并核实签证地合规要求'
      },
      {
        step: '04',
        title: '独立渠道签约与付款',
        body: '本站不提供在线下单或收款；确认合作后通过星创途（厦门）教育咨询有限公司独立业务渠道签署《留学服务协议》并完成付款'
      },
      {
        step: '05',
        title: '建群推进与节点跟进',
        body: '按协议进入专属服务群推进选校、CourseMap、校内提名与后续行前提醒'
      }
    ],
    trackingTitle: '全流程服务的申请进度跟进',
    tracking: '签约全流程服务的同学会进入专属服务群，同一位顾问全程跟进，志愿截止、CourseMap、分配结果、提名、海外院校申请通道、签证和保险这些节点由顾问主动提醒。独立客户交换进度追踪系统不部署在本站（mumguide.cn）内，本站不收集客户个人资料或提供个人进度查询，仅在全流程签约后通过独立业务渠道向签约客户提供。',
    prepareTitle: '咨询前可以先准备',
    prepare: '最新成绩单和 WAM、已修与在读课程、入学年份和打算交换的学期、以后的打算（直接工作还是读研、去哪个地区）、想去的国家或学校。之前和学校的邮件往来或课程审核被驳回的记录也一起带上',
    boundaryTitle: '需要提前知道',
    boundary: [
      '本站仅作服务内容、价格、范围与办理流程展示，不提供在线下单、在线支付、在线签约或个人资料收集；实际咨询、协议签署与费用支付均通过独立业务渠道开展',
      '交换提名、院校录取、CourseMap 审批、学分认定和签证结果，分别由 Monash、接收院校和对应签证/入境审批机构决定，我们不承诺结果，只帮你提高通过率、避开能避开的风险',
      '涉及签证材料协助或签证代办服务的适用范围、办理方式及额外合规要求，须按交换目的地国家或地区的现行规定在签约前单独核实，不能仅凭营业执照认定已满足全部签证代办要求',
      '学校、签证、体检、保险、住宿等第三方费用由学生本人承担，不在服务费里',
      '项目政策、开课学期和名额会变，一切以申请当期的官方信息为准'
    ],
    otherServicesTitle: '其他一对一付费咨询服务',
    otherServicesLead: '同样由星创途（厦门）教育咨询有限公司与马莫百科提供，非学校官方服务。除了国际交换之外，以下三类常见学业规划与申请问题也支持一对一评估',
    otherServices: [
      {
        name: '学分减免评估（初评）',
        price: '¥500',
        summary: '适合国内高校转学、大专/本科衔接或双学位同学。根据你的成绩单与原课程教学大纲，逐门评估可能申请减免的目标课程',
        deliverables: '输出建议申报的课程对应清单、减免策略与递交材料清单'
      },
      {
        name: '学分减免申诉',
        price: '按情况评估',
        summary: '适合首次学分减免被驳回，或只批了泛选修学分想争取指定课程豁免的同学',
        deliverables: '核查驳回原因，协助补充原课程大纲、学习目标对照说明与申诉阐述材料'
      },
      {
        name: '校内转专业与转澳洲校区规划',
        price: '按情况评估',
        summary: '梳理马来西亚校区校内转专业或转去澳洲校区的WAM门槛、先修条件与已修学分折算',
        deliverables: '给出转入前后剩余学期排课方案、延毕风险排查与申请时间节点提醒'
      }
    ],
    otherServicesNote: '学分减免、申诉及转校区审批结果均由学校院系决定，我们不承诺通过率。咨询前请准备最新成绩单、原课程英文大纲及目标专业代码',
    contactTitle: '联系我们',
    contactLead: '加马莫百科微信，或者发邮件，说明你的专业、入学年份和需要咨询的方向（交换、学分减免、申诉或转专业/转澳洲校区）',
    emailLabel: '邮箱',
    aboutLink: '查看运营主体（星创途（厦门）教育咨询有限公司）与合规说明 →'
  },
  en: {
    lead: 'The hard part of an exchange is usually not the application but what happens after it: credit that does not transfer, prerequisites that no longer line up, a graduation pushed back a semester. This page lists the official information first, then the paid consulting services offered by Xingchuang (Xiamen) Education Consulting Co., Ltd. and MUM Guide.',
    officialTitle: 'Start with the official information',
    officialLead: 'Eligibility, partner universities, deadlines and credit are set by Monash Abroad and each host university. Their current notices are what counts.',
    officialGuides: 'Official exchange guides indexed on this site',
    officialPosts: 'MUM Guide exchange articles (Chinese)',
    paidTag: 'Paid service showcase · provided by Xingchuang (Xiamen) Education Consulting Co., Ltd. with MUM Guide, not by Monash',
    paidTitle: 'Exchange application and course planning service',
    problemsTitle: 'What it sorts out',
    problems: [
      {
        title: 'Which universities you can realistically get',
        body: 'Not a ranking. Where your WAM sits in your course, whether the host teaches the units you need in your semester, whether the credit comes back, and whether it delays graduation.'
      },
      {
        title: 'How to order your three preferences',
        body: 'Places go by preference order, then by marks when a university is oversubscribed. The order is built from your background, marks and plans, and how popular each university is this round, and every preference needs units that match.'
      },
      {
        title: 'Which units to take when',
        body: 'Before, during and after the exchange semester up to graduation, separating the units you must take at Monash from those worth taking abroad, with a check on whether you would graduate late.'
      },
      {
        title: 'A course map that gets approved',
        body: 'Each host unit compared with yours on syllabus, outcomes, assessment and credit, ready to submit, with replacements. Updated free during the service if it is rejected or a unit is withdrawn.'
      }
    ],
    packagesTitle: 'Packages and fees',
    packageHead: { name: 'Package', price: 'Fee', visa: 'Visa handled', forWhom: 'For' },
    packages: [
      { name: 'Exchange consultation', price: 'CNY 500', visa: 'No', forWhom: 'First and second years planning ahead: eligibility, process questions, a first shortlist' },
      { name: 'GIP exchange to Australia', price: 'CNY 3,990', visa: 'Yes', forWhom: 'Monash Australia campus exchange' },
      { name: 'International semester exchange', price: 'CNY 3,990', visa: 'No', forWhom: 'You arrange your own visa' },
      { name: 'International semester exchange with visa', price: 'CNY 4,990', visa: 'Yes', forWhom: 'US, UK, European and other student visas' }
    ],
    packagesNote: 'The three full-service packages cover the same planning, units and credit, nomination and follow-up; only the visa differs. You can add visa handling later for CNY 1,000 before the visa is lodged. The CNY 500 consultation covers eligibility, your application timeline and deadlines, document guidance and one-to-one questions; it does not include a course map, preference ordering or application tracking. Payment and responsibilities are set out in the service agreement.',
    includedTitle: 'What is included',
    included: [
      'Exchange plan: target semester, field, and the order of your three preferences',
      'Units and credit: your course map, completed and remaining units, the risk of graduating late',
      'Application, allocation and nomination: the Monash application, allocation results, nomination and the host application',
      'Visa and compliance: documents, lodgement and follow-up, medical and insurance (subject to package and destination compliance checks)',
      'Before you leave: accommodation, departure checklist, reminders to update your Monash enrolment'
    ],
    processTitle: 'How the service works',
    process: [
      {
        step: '01',
        title: 'Read the official guides',
        body: 'Review Monash Abroad eligibility, calendar deadlines and core rules on this site first.'
      },
      {
        step: '02',
        title: 'Initial enquiry',
        body: 'Message via WeChat or email with your degree, intake year, current WAM and target direction.'
      },
      {
        step: '03',
        title: 'Confirm scope and package',
        body: 'Agree on the package scope and verify destination-specific visa compliance requirements if applicable.'
      },
      {
        step: '04',
        title: 'Agreement and payment via external channel',
        body: 'This website does not take online orders, payments or contracts; agreements and payments are handled separately with Xingchuang (Xiamen) Education Consulting Co., Ltd.'
      },
      {
        step: '05',
        title: 'Delivery and milestone follow-up',
        body: 'Work with your adviser through course mapping, nomination, host application and departure.'
      }
    ],
    trackingTitle: 'Application follow-up with the full service',
    tracking: 'Full-service students get a private service group with one adviser throughout and proactive reminders for deadlines, course map, allocation, nomination, host applications, visa and insurance. The separate client application tracker is NOT hosted on mumguide.cn and this website collects no client data; external tracking access is provided only to signed full-service clients via separate channels.',
    prepareTitle: 'Before you get in touch',
    prepare: 'Latest transcript and WAM, completed and current units, start year and the semester you want to go, your plans after graduating, and the countries or universities you have in mind. Bring any earlier emails with Monash or rejected course map reviews.',
    boundaryTitle: 'Good to know',
    boundary: [
      'This page is an informational showcase of scope, pricing and process only. No online checkout, payment, contract signing or personal data collection takes place on this website.',
      'Nomination, admission, course map approval, credit and visas are decided by Monash, the host university and the relevant visa and immigration authorities. Results are not guaranteed.',
      'Destination-specific visa assistance eligibility and compliance requirements are verified separately before contract signing and are not assumed solely from a business licence.',
      'University, visa, medical, insurance and accommodation fees are paid by the student and are not part of the service fee.',
      'Programme rules, unit offerings and places change. The official notices for your round are what count.'
    ],
    otherServicesTitle: 'Other one-to-one paid consulting',
    otherServicesLead: 'Also provided by Xingchuang (Xiamen) Education Consulting Co., Ltd. and MUM Guide, independent of Monash. One-to-one support is available for credit exemptions, appeals and internal transfers.',
    otherServices: [
      {
        name: 'Credit exemption assessment',
        price: 'CNY 500',
        summary: 'For students transferring from prior university or diploma study. Reviews your transcript and prior syllabi against target Monash units.',
        deliverables: 'Unit-by-unit target list, exemption strategy and submission document checklist.'
      },
      {
        name: 'Credit exemption appeal',
        price: 'Custom quote',
        summary: 'For rejected credit applications or cases where only unspecified elective credit was granted.',
        deliverables: 'Reviews refusal reasons and prepares structured syllabus alignment and appeal notes.'
      },
      {
        name: 'Internal course or Australia campus transfer',
        price: 'Custom quote',
        summary: 'Maps WAM and prerequisite thresholds, credit carry-over and remaining semesters when switching majors or transferring from Malaysia to Australia.',
        deliverables: 'Semester-by-semester progression plan, graduation timing check and key intake deadlines.'
      }
    ],
    otherServicesNote: 'All credit, appeal and transfer decisions are made solely by the university faculty. Bring your transcript, English syllabi and target course code when reaching out.',
    contactTitle: 'Get in touch',
    contactLead: 'Add MUM Guide on WeChat or send an email with your course, start year and what you need help with (exchange, credit exemption, appeal or campus transfer).',
    emailLabel: 'Email',
    aboutLink: 'View operator details & compliance notice →'
  }
}
