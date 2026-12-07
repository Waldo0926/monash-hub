/**
 * Facts on the /parents page, each with the official page it was read from and
 * the day it was checked.
 *
 * Typed in by hand for now. Every page here is an official seed (in
 * crawler/official/seeds.py or seeds_coverage.py), so these can be read from
 * the harvested pages later instead. Collapsed FAQ answers were opened and read
 * in a browser on 2026-10-30.
 */
export interface ParentSource {
  url: string
  checked: string
}

/** About the Malaysia campus, from the campus welcome page. */
export const ABOUT = {
  url: 'https://www.monash.edu.my/about/welcome',
  checked: '2026-10-30',
  facts: [
    { label: '建校', value: '1998 年' },
    { label: '在校学生', value: '约 13,800 人' },
    { label: '学生来自', value: '91 个国家和地区' },
    { label: '海外合作大学', value: '140 所' }
  ]
}

export const SETARA_SOURCE: ParentSource = {
  url: 'https://www.monash.edu.my/about/top-university-in-malaysia',
  checked: '2026-10-30'
}

export const RANKINGS_SOURCE: ParentSource = {
  url: 'https://www.monash.edu/about/our-rankings',
  checked: '2026-10-30'
}

export const RANKINGS = [
  { name: 'QS 世界大学排名', year: '2027', place: '第 31 位' },
  { name: 'U.S. News 全球最佳大学排名', year: '2026-2027', place: '第 38 位' },
  { name: '泰晤士高等教育世界大学排名（THE）', year: '2027', place: '第 61 位' },
  { name: '软科世界大学学术排名（ARWU）', year: '2026', place: '第 76 位' }
]

/** World top 30 subjects that the Malaysia campus also teaches. */
export const SUBJECT_RANKINGS = [
  { name: 'QS 学科排名 药学与药理学', year: '2026', place: '世界第 2 位' },
  { name: '软科学科排名 工商管理', year: '2026', place: '世界第 11 位' },
  { name: '软科学科排名 管理学', year: '2026', place: '世界第 15 位' }
]

export const DEGREE_SOURCE: ParentSource = {
  url: 'https://www.monash.edu.my/about/welcome',
  checked: '2026-10-30'
}

/** The FAQ under "Is a Monash Malaysia degree the same as an Australian Monash degree?" */
export const DEGREE_FAQ_URL = 'https://www.monash.edu.my/about/top-university-in-malaysia'

export const CSCSE_URL = 'https://www.cscse.edu.cn'

export const ENTRY_SOURCE: ParentSource = {
  url: 'https://www.monash.edu.my/study/entry-requirements/academic/undergraduate',
  checked: '2026-10-29'
}

export const SCORE_METHOD_URL =
  'https://www.monash.edu.my/study/entry-requirements/academic/undergraduate/calculating-entry-scores'

export const ENGLISH_SOURCE: ParentSource = {
  url: 'https://www.monash.edu.my/study/entry-requirements/english',
  checked: '2026-10-28'
}

/**
 * English proficiency test scores for undergraduate entry, verified from the
 * official Monash Malaysia English Proficiency Tests page.
 * Includes IELTS Academic, PTE Academic, and TOEFL iBT (from 21 January 2026).
 */
export interface EnglishTestRow {
  who: string
  ieltsOverall: string
  ieltsEach: string
  pteOverall: string
  pteEach: string
  toeflOverall: string
  toeflEach: string
}

export const ENGLISH_TESTS = {
  url: 'https://www.monash.edu.my/study/entry-requirements/english/tests',
  checked: '2026-11-16',
  ielts: [
    { who: '大部分本科专业', overall: '6.5', each: '听力、阅读、写作、口语每项不低于6.0' },
    { who: '人类营养学士', overall: '6.5', each: '听力、阅读不低于6.5，写作、口语不低于6.0' },
    { who: '医学学士和医学博士', overall: '7.0', each: '听力、阅读、写作、口语每项不低于6.5' }
  ],
  pte: [
    { who: '大部分本科专业', overall: '58', each: '听力、阅读、写作、口语每项不低于50' },
    { who: '人类营养学士', overall: '58', each: '听力、阅读不低于58，写作、口语不低于50' },
    { who: '医学学士和医学博士', overall: '65', each: '听力、阅读、写作、口语每项不低于58' }
  ],
  rows: [
    {
      who: '大部分本科专业',
      ieltsOverall: '6.5',
      ieltsEach: '听、读、写、说每项不低于6.0',
      pteOverall: '58',
      pteEach: '听、读、写、说每项不低于50',
      toeflOverall: '4（旧制79）',
      toeflEach: '2026年1月21日起：听3、读3.5、写4.5、说3.5（旧制听12、读13、写21、说18）'
    },
    {
      who: '人类营养学士',
      ieltsOverall: '6.5',
      ieltsEach: '听、读不低于6.5；写、说不低于6.0',
      pteOverall: '58',
      pteEach: '听、读不低于58；写、说不低于50',
      toeflOverall: '4（旧制79）',
      toeflEach: '2026年1月21日起：听4.5、读4、写4.5、说3.5（旧制听20、读19、写21、说18）'
    },
    {
      who: '医学学士和医学博士',
      ieltsOverall: '7.0',
      ieltsEach: '听、读、写、说每项不低于6.5',
      pteOverall: '65',
      pteEach: '听、读、写、说每项不低于58',
      toeflOverall: '4.5（旧制94）',
      toeflEach: '2026年1月21日起：听4.5、读4、写5、说4（旧制听20、读19、写24、说20）'
    }
  ] as EnglishTestRow[]
}

export const SCHOOL_PROGRAMS = [
  {
    school: '商学院',
    years: '3至4年',
    majors: '商务与商业（会计、金融、商业分析等10个方向）、数字商务、精算分析、商科+计算机/传媒双学位'
  },
  {
    school: '信息技术学院',
    years: '3年',
    majors: '计算机科学（高级计算机、数据科学、网络安全等方向）'
  },
  {
    school: '工程学院',
    years: '4年荣誉',
    majors: '软件、电气与计算机、机器人与机电、机械、土木、化学、材料、生物医学工程'
  },
  {
    school: '科学学院',
    years: '3年',
    majors: '应用数据科学、理学（生物/化学/心理等方向）、食品科学与技术、医学生物科学'
  },
  {
    school: '药剂学院',
    years: '3至4年',
    majors: '药学（荣誉，QS学科世界第2）、制药科学'
  },
  {
    school: '医学和健康科学学院',
    years: '3至5年',
    majors: '心理学、人类营养、医学学士和医学博士（5年本博）'
  },
  {
    school: '艺术与社会科学学院',
    years: '3年',
    majors: '文学与社会科学（5个方向）、数字媒体与传播'
  }
]

export const INTAKE_TIMELINE = [
  {
    intake: '2月入学',
    tag: '专业最全',
    note: '全部本科专业均开放。药学（荣誉）、制药科学、生物医学工程全年仅2月一季招生，错过需等次年2月'
  },
  {
    intake: '7月入学',
    tag: '主入学季',
    note: '除上述仅2月招生的3个专业外，其余本科专业基本都开放。医学、数字商务、精算分析、人类营养不设10月批次，需申请2月或7月'
  },
  {
    intake: '10月入学',
    tag: '高考当年衔接',
    note: '商科、计算机、文科与多数工程/理学专业开放（不含药学、制药科学、医学、生物医学工程、数字商务、精算分析与人类营养）。高三生6月出分后可衔接当年10月或次年2月'
  }
]

export const BUDGET_OVERVIEW = [
  {
    label: '商科 / 文科 / 计算机（3年制）',
    annualTotal: '约14至17万元/年',
    fullTotal: '3年总计约42至51万元',
    detail: '含6%服务税学费约9.4至10.1万元/年，加上双威地区食宿生活费约4.5至7万元/年'
  },
  {
    label: '工程学士（4年荣誉学位）',
    annualTotal: '约16.5至19万元/年',
    fullTotal: '4年总计约66至76万元',
    detail: '含6%服务税学费约11.9万元/年，加上双威地区食宿生活费约4.5至7万元/年'
  },
  {
    label: '首次学生签证与医保（EMGS）',
    annualTotal: '约4,150元（首年）',
    fullTotal: 'RM2,515（含12个月医保）',
    detail: '签证与保险不收6%服务税，第二年起只需办理续签，费用低于首年'
  }
]

/**
 * Entry scores for every undergraduate degree at the Malaysia campus, typed in
 * from the owner's own summary table. Fees are the 2027 international rate:
 * read live from /v1/fees by `match` (an English title or a degree a fee row
 * covers), with `fee` as the fallback when the API is down.
 */
export type EntryKey =
  | 'mufy' | 'cimp' | 'aLevel' | 'atar' | 'ib' | 'sat' | 'act' | 'ap' | 'dse' | 'unsw' | 'mc'

export const ENTRY_COLUMNS: { key: EntryKey; label: string; sub?: string }[] = [
  { key: 'mufy', label: 'MUFY' },
  { key: 'cimp', label: 'CIMP/OSSD' },
  { key: 'aLevel', label: 'A-Level' },
  { key: 'atar', label: 'ATAR' },
  { key: 'ib', label: 'IB' },
  { key: 'sat', label: 'SAT' },
  { key: 'act', label: 'ACT' },
  { key: 'ap', label: 'AP' },
  { key: 'dse', label: 'DSE' },
  { key: 'unsw', label: 'UNSW', sub: 'Foundation Studies' },
  { key: 'mc', label: 'Monash College', sub: 'Diploma Part 2' }
]

export interface EntryCourse {
  name: string
  years: number
  intakes: string
  /** English fee-table title or covered degree. */
  match: string
  /** 2027 international fee, used when /v1/fees cannot be read. */
  fee: number | string
  /** Percentage of the gaokao total, or null when gaokao is not accepted. */
  gaokao: number | null
  gaokaoSubjects: string
  scores: Record<EntryKey, string>
}

export interface EntrySchool {
  school: string
  courses: EntryCourse[]
}

/** The 11 scores in ENTRY_COLUMNS order. */
type Scores = [string, string, string, string, string, string, string, string, string, string, string]
type Row = [string, number, string, string, number | string, number | null, string, ...Scores]

const row = ([name, years, intakes, match, fee, gaokao, gaokaoSubjects, ...s]: Row): EntryCourse => {
  const [mufy, cimp, aLevel, atar, ib, sat, act, ap, dse, unsw, mc] = s
  return {
    name, years, intakes, match, fee, gaokao, gaokaoSubjects,
    scores: { mufy, cimp, aLevel, atar, ib, sat, act, ap, dse, unsw, mc }
  }
}

const ENG: Scores = ['76.25%', '84.80%', '10', '85', '30', '1240', '26', '7', '19', '8', '60%']
const ENG_GAOKAO = '高考数学 60%，高考物理或化学 60%'
const engineering = (name: string, match: string, intakes = '2、7、10'): Row =>
  [name, 4, intakes, match, 68160, 75, ENG_GAOKAO, ...ENG]

export const ENTRY_SCHOOLS: EntrySchool[] = [
  {
    school: '艺术与社会科学学院',
    courses: ([
      ['文学与社会科学学士（含 5 个方向）', 3, '2、7、10', 'Bachelor of Arts and Social Sciences', 53280, 60, '无高考单科要求',
        '60%', '75.40%', '7', '70', '25', '1120', '22', '6', '13', '6.5', '50%'],
      ['数字媒体与传播学士', 3, '2、7、10', 'Bachelor of Digital Media and Communication', 53280, 60, '无高考单科要求',
        '60%', '75.40%', '7', '70', '25', '1120', '22', '6', '13', '6.5', '50%']
    ] as Row[]).map(row)
  },
  {
    school: '商学院',
    courses: ([
      ['商务与商业学士（含 10 个方向）', 3, '2、7、10', 'Bachelor of Business and Commerce', 54240, 60, '高考数学 60%，或高二数学及格',
        '60%', '75.40%', '7', '70', '25', '1120', '22', '6', '13', '6.5', '50%'],
      ['数字商务学士', 3, '2、7', 'Bachelor of Digital Business', 54240, 65, '高考数学 60%',
        '70%', '78.50%', '8', '75', '26', '1160', '24', '6', '15', '7', '/'],
      ['精算分析学士', 3, '2、7', 'Bachelor in Actuarial Analytics', 57600, 70, '高考数学 60%',
        '72.5%', '81.60%', '9', '80', '28', '1190', '24', '7', '17', '7.5', '/'],
      ['商务与商业学士和计算机科学学士', 4, '2、7、10', 'Bachelor of Business and Commerce and Bachelor of Computer Science', 57600, 70, '高考数学 60%',
        '70%', '81.60%', '9', '80', '28', '1190', '24', '7', '17', '7.5', '60%'],
      ['商务与商业学士和数字媒体与传播学士', 4, '2、7、10', 'Bachelor of Business and Commerce and Bachelor of Digital Media and Communication', 54240, 60, '高考数学 60%，或高二数学及格',
        '60%', '75.40%', '7', '70', '25', '1120', '22', '6', '13', '6.5', '55%']
    ] as Row[]).map(row)
  },
  {
    school: '信息技术学院',
    courses: ([
      ['计算机科学学士（含 3 个方向）', 3, '2、7、10', 'Bachelor of Computer Science', 57600, 70, '高考数学 60%',
        '70%', '81.60%', '9', '80', '28', '1190', '24', '7', '17', '7.5', '60%']
    ] as Row[]).map(row)
  },
  {
    school: '工程学院',
    courses: ([
      engineering('土木工程学士（荣誉）', 'Bachelor of Civil Engineering (Honours)'),
      engineering('生物医学工程学士（荣誉）', 'Bachelor of Biomedical Engineering (Honours)', '2'),
      engineering('化学工程学士（荣誉）', 'Bachelor of Chemical Engineering (Honours)'),
      engineering('材料工程学士（荣誉）', 'Bachelor of Materials Engineering (Honours)'),
      engineering('电气与计算机工程学士（荣誉）', 'Bachelor of Electrical and Computer Systems Engineering (Honours)'),
      engineering('机械工程学士（荣誉）', 'Bachelor of Mechanical Engineering (Honours)'),
      engineering('机器人与机电工程学士（荣誉）', 'Bachelor of Robotics and Mechatronics Engineering (Honours)'),
      engineering('软件工程学士（荣誉）', 'Bachelor of Software Engineering (Honours)')
    ]).map(row)
  },
  {
    school: '医学和健康科学学院',
    courses: ([
      ['心理学学士', 3, '2、7、10', 'Bachelor of Psychology', 53280, 65, '高考数学 60%，高二物理、化学或生物及格',
        '67.50%', '78.50%', '8', '75', '26', '1160', '24', '6', '15', '7', '/'],
      ['医学学士和医学博士', 5, '2、7', 'Bachelor of Medical Science and Doctor of Medicine', 148320, null, '/',
        '91.00%', '85.00%', '14', '95', '36', '1360', '30', '9', '23', '9', '/'],
      ['人类营养学士', 3, '2、7', 'Bachelor of Human Nutrition', 63360, 65, '高考数学 60%，高二物理、化学或生物及格',
        '67.50%', '78.50%', '8', '75', '26', '1160', '24', '6', '15', '/', '/']
    ] as Row[]).map(row)
  },
  {
    school: '药剂学院',
    courses: ([
      ['药学学士（荣誉）', 4, '2', 'Bachelor of Pharmacy (Honours)', 74400, 70, '高考数学 60% 或高考化学 60%',
        '75%', '87.90%', '12', '90', '33', '1290', '27', '8', '21', '8.5', '/'],
      ['制药科学学士', 3, '2', 'Bachelor of Pharmaceutical Science', 63360, 65, '高考数学 60% 或高考化学 60%',
        '72.50%', '83.20%', '9.5', '82.5', '29', '1220', '25', '7', '18', '7.75', '/']
    ] as Row[]).map(row)
  },
  {
    school: '科学学院',
    courses: ([
      ['理学学士', 3, '2、7、10', 'Bachelor of Science', 63360, 65, '高考数学、物理、化学或生物 60%',
        '72.50%', '81.60%', '9', '80', '28', '1190', '24', '7', '17', '7.5', '55%'],
      ['应用数据科学学士', 3, '2、7、10', 'Bachelor of Applied Data Science', 63360, 65, '高考数学 60%',
        '72.50%', '81.60%', '9', '80', '28', '1190', '24', '7', '17', '7.5', '60%'],
      ['食品科学与技术学士', 3, '2、7、10', 'Bachelor of Food Science and Technology', 63360, 65, '高考数学、生物或化学 60%',
        '63.75%', '78.50%', '8', '75', '26', '1160', '24', '6', '15', '7', '50%'],
      ['医学生物科学学士', 3, '2、7、10', 'Bachelor of Medical Bioscience', 64800, 65, '高考数学、生物或化学 60%',
        '67.50%', '78.50%', '8', '75', '26', '1160', '24', '6', '15', '7', '50%']
    ] as Row[]).map(row)
  },
  {
    school: '高等教育文凭（国际大一）',
    courses: ([
      ['文学、商学、理学、信息技术', 1, '2、7、10', '', '49,440 / 55,680', 60, '',
        '60%', '72%', '6', '65', '24', '1090', '21', '6', '12', '6', '/']
    ] as Row[]).map(row)
  }
]

export const MUFY = {
  url: 'https://www.monash.edu.my/study/diploma-and-pathway/mufy',
  checked: '2026-10-30'
}

export const DIPLOMA = {
  url: 'https://www.monash.edu.my/study/diploma-and-pathway/diploma-higher-education-studies',
  checked: '2026-10-30',
  gaokao: 60,
  fees: { year: 2027, nonScience: 49440, science: 55680 }
}

export const SCHOLARSHIP = {
  url: 'https://www.monash.edu.my/student-services/financial-assistance/undergraduate-scholarships-and-bursaries/merit-scholarships',
  checked: '2026-10-30'
}

export const TRANSFER = {
  url: 'https://www.monash.edu.my/study/apply/internal-course-transfer',
  rulesUrl: 'https://www.monash.edu/admissions/study-options/internal-transfer',
  reasonsUrl: 'https://www.monash.edu.my/about/top-university-in-malaysia/10-reasons-to-choose-monash-university-malaysia',
  checked: '2026-10-30'
}

/** The campus's own page for parents: privacy, transfer fees, support. */
export const PARENTS_INFO = {
  url: 'https://www.monash.edu.my/student-services/new-to-monash/information-for-parents',
  checked: '2026-10-30'
}

export const EXCHANGE = {
  checked: '2026-10-29',
  programs: [
    {
      name: 'Semester Exchange Program',
      text: '到 Monash 的海外合作大学交换一到两个学期，所修学分计入 Monash 学位',
      url: 'https://www.monash.edu/study-abroad/overseas/monash-partner-programs/exchange'
    },
    {
      name: 'Semester in Australia',
      text: '到澳大利亚的校区读一个学期，学籍仍在马来西亚校区，学费按马来西亚校区标准以马币缴纳，每人限一次',
      url: 'https://www.monash.edu.my/study-abroad/outbound/Semester-in-Australia'
    },
    {
      name: 'Global Summer Program / Global Winter Program',
      text: '寒暑假期间到合作大学上 2 到 4 周的短期课程，可以计入学分，冬季项目在 6 至 7 月，夏季项目在 11 月至次年 2 月',
      url: 'https://www.monash.edu.my/study-abroad/outbound/short-term-programs'
    },
    {
      name: 'Prato 中心（意大利）',
      text: 'Monash 在意大利 Prato 设有自己的教学中心，2026 年 6 至 7 月，马来西亚校区的学生在这里参加了为期三周的短期课程',
      url: 'https://www.monash.edu.my/pages/latest/articles/2026/monash-malaysia-students-expand-global-perspectives-through-mgci-in-italy'
    }
  ]
}

/** 目前以 1 马币兑 1.65 人民币换算，具体以当天汇率为准。 */
export const MYR_TO_CNY = 1.65

/** Malaysian service tax on tuition for international students since 1 July 2025. */
export const SST = {
  rate: 0.06,
  url: 'https://www.monash.edu.my/finance/sst-info',
  checked: '2026-10-30'
}

export const VISA = {
  amount: 2515,
  months: 12,
  url: 'https://www.monash.edu.my/student-services/media/student-services2/homepage/current-students/publications/student-pass/new-international-students',
  checked: '2026-10-28'
}

export const LIVING = {
  url: 'https://www.monash.edu.my/lets-begin/about-uni-life/money-matters',
  sunwayHouseUrl: 'https://www.sunwayhouse.com.my/',
  checked: '2026-12-07',
  note: '说明：学校官网money-matters页面列出的房租RM500起、餐饮RM7至15为较早期最低参考（如无空调多人间与校园简餐）。上表已按2026年双威城学生公寓（Sunway House公开价目）与周边实际行情更新，丰俭由人。',
  items: [
    { item: '学生公寓（空调双人间）', amount: '每月RM850至RM1,200' },
    { item: '独立单人间（公寓/校外）', amount: '每月RM1,200至RM1,850（独卫可达RM2,200+）' },
    { item: '租房押金（通常2至2.5个月）', amount: '约RM2,000至RM4,500' },
    { item: '日常餐饮（校园/食阁/外卖）', amount: '每餐RM12至RM25（月均RM900至RM1,500）' },
    { item: '水电、手机卡与日杂交通', amount: '每月RM250至RM500' },
    { item: '现实月生活费合计（含房租）', amount: '约RM2,300至RM3,800/月（约3,800至6,300元/月）' }
  ]
}

/**
 * The fee rows shown as examples, matched against the title or the degrees a
 * row covers on /ugfees. Engineering is one row for all its honours degrees.
 */
export const FEE_EXAMPLES = [
  { label: '商务与商业学士', match: 'Bachelor of Business and Commerce' },
  { label: '数字媒体与传播学士', match: 'Bachelor of Digital Media and Communication' },
  { label: '计算机科学学士', match: 'Bachelor of Computer Science' },
  { label: '工程学士（荣誉）', match: 'Bachelor of Civil Engineering (Honours)' }
]

/** School names for the full fee list, worded as in the entry table. */
export const FEE_SCHOOLS: Record<string, string> = {
  arts: '艺术与社会科学学院',
  business: '商学院',
  engineering: '工程学院',
  it: '信息技术学院',
  medicine: '医学和健康科学学院',
  pharmacy: '药剂学院',
  science: '科学学院',
  other: '文凭和英语课程'
}

/** The labels /ugfees puts on a row with more than one amount. */
export const FEE_LABELS: Record<string, string> = {
  'non-science stream': '非理科方向',
  'science stream': '理科方向'
}

export const CAMPUS = {
  welcomeUrl: 'https://www.monash.edu.my/about/welcome',
  housingUrl: 'https://www.monash.edu.my/student-life/accommodation',
  healthUrl: 'https://www.monash.edu.my/student-services/support-services/health-and-wellness-services',
  insuranceUrl: 'https://www.monash.edu.my/student-services/support-services/insurance',
  securityUrl: 'https://www.monash.edu.my/security/about-us',
  checked: '2026-10-30',
  residences: ['Waterfront Residence', 'Sun-U Residence', 'Sun-U Apartment'],
  securityHotline: '+603 5514 6333'
}
