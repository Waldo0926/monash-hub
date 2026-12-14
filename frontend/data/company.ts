/**
 * Mainland operating entity metadata and compliance disclosures for mumguide.cn.
 *
 * Only verified public registration facts are included here; do not invent
 * unverified license numbers, street addresses, or institutional agency
 * authorisations.
 */

export interface CompanyInfoCopy {
  metaTitle: string
  metaDescription: string
  title: string
  lead: string
  entityTitle: string
  entityRows: { label: string; value: string }[]
  introTitle: string
  introParagraphs: string[]
  scopeTitle: string
  scopeItems: { name: string; desc: string; to?: string; linkText?: string; requiresConsulting?: boolean }[]
  disclaimerTitle: string
  disclaimerItems: string[]
  isolationTitle: string
  isolationLead: string
  isolationItems: string[]
  contactTitle: string
  contactLead: string
  emailBusinessLabel: string
  emailTechLabel: string
}

export const COMPANY_NAME = '星创途（厦门）教育咨询有限公司'
export const COMPANY_EMAIL_BUSINESS = 'XCTadmissions@outlook.com'
export const COMPANY_EMAIL_TECH = 'wensx0926@gmail.com'

export const COMPANY_INFO: Record<'zh' | 'en', CompanyInfoCopy> = {
  zh: {
    metaTitle: '关于我们与运营主体',
    metaDescription: '星创途（厦门）教育咨询有限公司简介、经营范围、网站业务展示、非官方平台声明与安全隔离说明',
    title: '关于我们与运营主体',
    lead: '本网站国内站（mumguide.cn）由星创途（厦门）教育咨询有限公司运营，面向关注莫纳什大学及马来西亚校区的学生与家长提供公开教育资讯展示、学业查询工具与自费留学咨询服务介绍',
    entityTitle: '企业基本信息',
    entityRows: [
      { label: '运营主体名称', value: '星创途（厦门）教育咨询有限公司' },
      { label: '注册所在地', value: '中国福建省厦门市' },
      { label: '工商登记经营范围', value: '教育咨询服务（不含涉许可审批的教育培训活动）、自费出国留学中介服务、咨询策划服务、翻译服务等（具体以市场监督管理部门登记为准）' },
      { label: '平台定位', value: '独立第三方教育资讯与自费留学咨询展示门户（非高校官方网站）' },
      { label: '业务咨询邮箱', value: COMPANY_EMAIL_BUSINESS },
      { label: '纠错与技术联系', value: COMPANY_EMAIL_TECH }
    ],
    introTitle: '公司与平台简介',
    introParagraphs: [
      '星创途（厦门）教育咨询有限公司专注于海外高校学习信息整理与自费出国留学咨询服务。国内站结合「马莫百科」专栏内容与公开官方课程手册数据，帮助学生与家长更清晰地查阅课程设置、先修规则、学位结构、重要校历、公开学费及入学参考信息。',
      '针对有进一步需求的学生与家庭，公司与马莫百科共同展示国际交换申请与课程规划、学分减免初评与申诉指导、校内转专业及转澳洲校区规划等一对一付费咨询服务，并明确列明服务范围、套餐价格、办理流程与合规边界。'
    ],
    scopeTitle: '网站功能与业务展示板块',
    scopeItems: [
      {
        name: '公开课程、专业与政策资讯',
        desc: '同步莫纳什大学公开课程手册与官网指南的中文整理，提供课程详情、考核方式、主考官/课程协调人联系信息、专业结构、重要校历与马来西亚学费查询',
        to: '/units',
        linkText: '进入课程查询'
      },
      {
        name: '学业规划与本地计算工具',
        desc: '提供学期排课与先修检查、课程先修关系图、选修课筛选与WAM/GPA计算器，计算及规划数据均保存在访客本地浏览器',
        to: '/plan',
        linkText: '进入选课规划'
      },
      {
        name: '家长参考与入学资讯',
        desc: '面向中国家长整理学校概况、世界排名、学位认证、高考/国际课程录取线、英语要求、预算奖学金与校园安全信息，并附官网原页链接',
        to: '/parents',
        linkText: '查看家长参考'
      },
      {
        name: '国际交换与一对一付费留学咨询展示',
        desc: '展示交换项目咨询、GIP澳洲交换、国际学期交换（含或不含签证）、学分减免评估与申诉、校内转专业与转澳洲校区规划的套餐价格与办理流程',
        to: '/exchange',
        linkText: '查看咨询服务与价格',
        requiresConsulting: true
      },
      {
        name: '马莫百科微信公众号与专栏文章',
        desc: '聚合马莫百科原创文章目录（新生报到、签证续签、国际交换、毕业改革等）与免费开源学习工具介绍',
        to: '/mamo',
        linkText: '浏览马莫百科'
      }
    ],
    disclaimerTitle: '非学校官方平台与合规声明',
    disclaimerItems: [
      '非学校官方声明：Monash Hub及马莫百科均为独立第三方平台，与莫纳什大学（Monash University）不存在官方隶属、主办或背书关系。所有课程、学位、学费、校历与签证政策均以学校官网及官方手册最新公告为准。',
      '招生代理与资质声明：本站不作未经证实的院校官方授权招生代理宣传。涉及具体院校申请渠道或合作安排时，以签约前向学生及家长书面核实确认的真实资质与协议为准。',
      '无结果承诺声明：任何院校录取、交换提名、CourseMap审批、学分减免、校内转学或签证审批结果均由对应高校及官方签证/入境审批机构独立决定，本公司不作包过或结果承诺。',
      '签证业务合规边界：如咨询方案涉及境外签证材料协助或签证代办服务，其具体适用范围、办理方式及额外合规要求须按目的地国家或地区规定在签约前单独核实，不能仅凭营业执照认定已满足全部签证代办要求。'
    ],
    isolationTitle: '国内只读站安全隔离措施',
    isolationLead: '为保障信息展示安全与合规边界，国内站（mumguide.cn）在技术与业务层面严格保持只读展示模式，已禁用以下全部交互与资料收集功能：',
    isolationItems: [
      '禁用用户注册、账号登录及Google等第三方登录',
      '禁用社区发帖、回复评论及课程评分评价',
      '禁用AI互动问答面板及站内对话机器人',
      '禁用用户文件、成绩单截图及头像图片上传',
      '禁用在线下单、在线支付及在线签约（收费业务仅作内容展示，实际咨询、签约与付款均通过独立业务渠道完成）',
      '禁用客户个人资料收集及个人申请进度查询（独立客户交换进度追踪系统不部署在本站内）'
    ],
    contactTitle: '联系方式',
    contactLead: '如需进一步了解公开资讯纠错或留学咨询服务，可通过以下方式联系我们：',
    emailBusinessLabel: '留学咨询邮箱',
    emailTechLabel: '网站纠错与联系'
  },
  en: {
    metaTitle: 'About & Site Operator',
    metaDescription: 'Operating entity details, business scope, non-official platform notice and read-only safeguards for mumguide.cn',
    title: 'About & Site Operator',
    lead: 'The China mainland site (mumguide.cn) is operated by Xingchuang (Xiamen) Education Consulting Co., Ltd. (星创途（厦门）教育咨询有限公司), providing public study lookup tools, parent reference guides and consulting service disclosures.',
    entityTitle: 'Operator Details',
    entityRows: [
      { label: 'Operating entity', value: '星创途（厦门）教育咨询有限公司 (Xingchuang (Xiamen) Education Consulting Co., Ltd.)' },
      { label: 'Registration location', value: 'Xiamen, Fujian, China' },
      { label: 'Registered scope', value: 'Education consulting (excluding licensed tutoring), self-funded overseas study agency services, consulting planning and translation services (subject to official business registration)' },
      { label: 'Platform role', value: 'Independent third-party education information and study-abroad consulting portal (not a university website)' },
      { label: 'Consulting email', value: COMPANY_EMAIL_BUSINESS },
      { label: 'Technical / corrections', value: COMPANY_EMAIL_TECH }
    ],
    introTitle: 'About the company and portal',
    introParagraphs: [
      'Xingchuang (Xiamen) Education Consulting Co., Ltd. provides overseas study planning and education consulting services. On mumguide.cn, it pairs curated public Handbook and official policy guides with MUM Guide articles so students and families can inspect units, degrees, key dates and tuition clearly.',
      'For students seeking structured support, the site displays transparent scope, fees and process details for international exchange planning, credit exemption assessments and appeals, and internal or Australia campus transfer planning.'
    ],
    scopeTitle: 'Site modules & displayed services',
    scopeItems: [
      {
        name: 'Public Handbook & official guides',
        desc: 'Structured Monash unit, CE/UC contact, degree, key date and Malaysia fee lookups with source links and Chinese translation support.',
        to: '/units',
        linkText: 'Browse units'
      },
      {
        name: 'Browser-local planning & calculators',
        desc: 'Semester course map, prerequisite graph, elective filters and WAM/GPA calculator stored locally in your browser.',
        to: '/plan',
        linkText: 'Open course map'
      },
      {
        name: 'Parents reference guide',
        desc: 'Rankings, degree recognition, entry thresholds, English test scores, budgets, scholarships and campus safety with official source links.',
        to: '/parents',
        linkText: 'View parents guide'
      },
      {
        name: 'Consulting packages & pricing',
        desc: 'Exchange consultation, GIP Australia exchange, international semester exchange (with/without visa), credit exemption assessment/appeals and transfer planning.',
        to: '/exchange',
        linkText: 'View services & fees',
        requiresConsulting: true
      },
      {
        name: 'MUM Guide WeChat & articles',
        desc: 'Original WeChat articles on arrival, visa renewal, exchange and graduation reform plus open-source study tools.',
        to: '/mamo',
        linkText: 'Open MUM Guide'
      }
    ],
    disclaimerTitle: 'Non-official notice & compliance',
    disclaimerItems: [
      'Not affiliated with Monash University: Monash Hub and MUM Guide are independent third-party platforms. Enrolment, fees, academic rules and visas follow official university notices.',
      'No unverified agency claims: This site does not make unverified official admissions-agent claims.',
      'No outcome guarantees: Admissions, exchange nominations, CourseMap approvals, credit exemptions and visas are decided solely by universities and government authorities.',
      'Visa-service compliance: Any visa assistance scope and destination-specific compliance requirements are verified separately prior to contract signing and are not assumed solely from a general business licence.'
    ],
    isolationTitle: 'Mainland read-only isolation',
    isolationLead: 'To preserve strict read-only safety on mumguide.cn, all interactive, UGC and transaction features remain disabled:',
    isolationItems: [
      'Account registration, sign-in and third-party OAuth login are disabled',
      'Community posts, replies and unit reviews are disabled',
      'AI Ask panels and interactive chatbots are disabled',
      'User file, transcript image and avatar uploads are disabled',
      'Online ordering, payment and contract signing are disabled (consulting is displayed for information only; enquiries and agreements occur offline/externally)',
      'Client personal data collection and individual application progress tracking are excluded from this site'
    ],
    contactTitle: 'Contact',
    contactLead: 'Reach us for consulting enquiries or content corrections:',
    emailBusinessLabel: 'Consulting email',
    emailTechLabel: 'Corrections & technical'
  }
}
