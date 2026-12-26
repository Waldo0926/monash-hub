<script setup lang="ts">
/**
 * A page for parents in China weighing Monash University Malaysia. Chinese
 * only, in a formal register, with no student vocabulary. Every official fact
 * links to the English page it came from.
 *
 * Tuition comes from the same /v1/fees table as /fees; the rest is in
 * data/parents.ts.
 */
import { EXCHANGE_EMAIL } from '~/data/exchangeService'
import { MAMO_ACCOUNT, MAMO_POSTS } from '~/data/mamo'
import {
  ABOUT, BUDGET_OVERVIEW, CAMPUS, CSCSE_URL, DEGREE_FAQ_URL, DEGREE_SOURCE, DIPLOMA, ENGLISH_SOURCE, ENGLISH_TESTS,
  ENTRY_COLUMNS, ENTRY_SCHOOLS, ENTRY_SOURCE, EXCHANGE, FEE_EXAMPLES, FEE_LABELS, FEE_SCHOOLS, INTAKE_TIMELINE,
  LIVING, MUFY, MYR_TO_CNY, PARENTS_INFO, RANKINGS, RANKINGS_SOURCE, SCHOLARSHIP, SCHOOL_PROGRAMS, SCORE_METHOD_URL,
  SETARA_SOURCE, SST, SUBJECT_RANKINGS, TRANSFER, VISA
} from '~/data/parents'
import type { FeeRow } from '~/utils/tuition'

const config = useRuntimeConfig()
const { showConsulting } = useSiteMode()
const site = config.public.siteUrl.replace(/\/$/, '')

type Table = { year: number | null; sections: { source: string; schools: { school: string; rows: FeeRow[] }[] }[] }
const { data: fees } = await useApiFetch<Table>('/v1/fees')

const norm = (s: string) => s.trim().toLowerCase()
const ugSchools = computed(() => (fees.value?.sections ?? [])
  .filter(s => s.source === 'malaysia-ugfees')
  .flatMap(s => s.schools))
const ugRows = computed(() => ugSchools.value.flatMap(g => g.rows))
const findFeeRow = (match: string) => match
  ? ugRows.value.find(r => norm(r.title) === norm(match) || r.covers.some(c => norm(c) === norm(match)))
  : undefined

// One line of the fee table. `years` is how many yearly fees a whole degree
// takes; a fee charged once for the whole course ("20 weeks") has none and
// is its own total.
type FeeLine = { label: string; amount: number; years: number | null; length: string | null; once: boolean }
const feeLines = (row: FeeRow, label?: string): FeeLine[] => {
  const once = row.basis === 'full_course'
  const years = once ? null : parseInt(row.duration ?? '', 10)
  const name = label ?? row.title_zh ?? row.title
  const length = once && row.duration ? row.duration.replace(/(\d+)\s*weeks?/i, '$1周') : null
  const priced = row.international.filter(a => a.value != null)
  return priced.map(a => ({
    label: priced.length > 1 && a.label ? `${name}（${FEE_LABELS[a.label] ?? a.label}）` : name,
    amount: a.value as number,
    years: years && years > 0 ? years : null,
    length,
    once
  }))
}
const feeRows = computed(() => FEE_EXAMPLES.flatMap(({ label, match }) => {
  const row = findFeeRow(match)
  return row ? feeLines(row, label).slice(0, 1) : []
}))
// Every undergraduate fee on /fees, grouped by school, for parents who want
// more than the four common degrees.
const feeGroups = computed(() => ugSchools.value
  .map(g => ({ school: FEE_SCHOOLS[g.school] ?? g.school, lines: g.rows.flatMap(r => feeLines(r)) }))
  .filter(g => g.lines.length))
const feeCount = computed(() => feeGroups.value.reduce((n, g) => n + g.lines.length, 0))
const feeOpen = ref(false)
// Folding the long list back up leaves the reader below it, so bring the
// table back into view.
const toggleFees = () => {
  feeOpen.value = !feeOpen.value
  if (!feeOpen.value) document.getElementById('cost')?.scrollIntoView()
}
const feeTotal = (f: FeeLine) => f.once ? withTax(f.amount) : f.years ? withTax(f.amount) * f.years : null

const group = (n: number) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
const rm = (n: number) => `RM${group(n)}`
const cny = (n: number) => `约 ${(n * MYR_TO_CNY / 10000).toFixed(1)} 万元`
const cnyPlain = (n: number) => `约 ${group(Math.round(n * MYR_TO_CNY / 10) * 10)} 元`

const score = (percent: number) => Math.round((750 * percent) / 100)
const feeYear = computed(() => fees.value?.year ?? 2027)

// The table scrolls both ways inside its own box. Parents did not see that
// there was more to the right (A-Level, IB and the rest) or further down, so
// each edge with more behind it gets a fade and a button, and the hint above
// names only the directions that actually scroll.
const entryWrap = ref<HTMLElement | null>(null)
const entryMore = reactive({ right: false, down: false })
const entryWide = ref(false)
const entryTall = ref(false)
let entryObserver: ResizeObserver | null = null
const checkEntryScroll = () => {
  const el = entryWrap.value
  if (!el) return
  entryWide.value = el.scrollWidth > el.clientWidth + 1
  entryTall.value = el.scrollHeight > el.clientHeight + 1
  entryMore.right = el.scrollLeft + el.clientWidth < el.scrollWidth - 1
  entryMore.down = el.scrollTop + el.clientHeight < el.scrollHeight - 1
}
const entryHint = computed(() => {
  if (entryWide.value && entryTall.value) return '表格可以上下、左右滑动：往右看A-Level、IB等其他学历的要求，往下看更多专业'
  if (entryWide.value) return '表格可以左右滑动：往右看A-Level、IB等其他学历的要求'
  if (entryTall.value) return '表格可以上下滑动，往下看更多专业'
  return ''
})
const scrollEntry = (dx: number, dy: number) => {
  const el = entryWrap.value
  el?.scrollBy({ left: dx * el.clientWidth * 0.7, top: dy * el.clientHeight * 0.7, behavior: 'smooth' })
}

const selectedSchool = ref('all')
const filteredEntrySchools = computed(() => (
  selectedSchool.value === 'all'
    ? ENTRY_SCHOOLS
    : ENTRY_SCHOOLS.filter(g => g.school === selectedSchool.value)
))
const englishMode = ref<'both' | 'ielts' | 'pte' | 'toefl'>('both')

// Jump straight to the column for the child's qualification, scrolled to
// sit just right of the frozen course names.
const activeCol = ref('gaokao')
const jumpToCol = (key: string) => {
  const el = entryWrap.value
  const th = el?.querySelector<HTMLElement>(`thead th[data-col="${key}"]`)
  const frozen = el?.querySelector<HTMLElement>('thead th.sticky')
  if (!el || !th || !frozen) return
  activeCol.value = key
  const offset = th.getBoundingClientRect().left - el.getBoundingClientRect().left
  el.scrollTo({ left: el.scrollLeft + offset - frozen.offsetWidth, behavior: 'smooth' })
}

const TOC_ITEMS = [
  { id: 'about', label: '学校概况' },
  { id: 'rankings', label: '学校排名' },
  { id: 'degree', label: '毕业证书' },
  { id: 'programs', label: '开设专业' },
  { id: 'entry', label: '录取要求' },
  { id: 'english', label: '英语要求' },
  { id: 'timeline', label: '入学时间' },
  { id: 'scholarship', label: '奖学金' },
  { id: 'transfer', label: '转澳大利亚校区' },
  { id: 'exchange', label: '海外交换' },
  { id: 'cost', label: '费用' },
  { id: 'campus', label: '校园生活' },
  { id: 'parents-note', label: '家长须知' },
  { id: 'contact', label: '咨询' }
]
const activeSection = ref('about')
let sectionObserver: IntersectionObserver | null = null

onMounted(() => {
  checkEntryScroll()
  if (entryWrap.value && 'ResizeObserver' in window) {
    entryObserver = new ResizeObserver(checkEntryScroll)
    entryObserver.observe(entryWrap.value)
  }
  if ('IntersectionObserver' in window) {
    sectionObserver = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) activeSection.value = entry.target.id
        }
      },
      { rootMargin: '-120px 0px -65% 0px', threshold: 0 }
    )
    for (const item of TOC_ITEMS) {
      const el = document.getElementById(item.id)
      if (el) sectionObserver.observe(el)
    }
  }
})
onBeforeUnmount(() => {
  entryObserver?.disconnect()
  sectionObserver?.disconnect()
})
// The live /fees table first, so the page moves with it; the typed 2027
// figure only when the API cannot be read.
const courseFee = (match: string, fallback: number | string) => {
  const live = findFeeRow(match)?.international[0]?.value
  const n = live ?? fallback
  return typeof n === 'number' ? group(n) : n
}
// Degrees only: the last group is the one-year diploma, not a degree.
const DEGREES = ENTRY_SCHOOLS.flatMap(g => g.courses).filter(c => c.years > 1)
// The lowest yearly fee of any undergraduate degree, for the first block.
const lowestFee = computed(() => Math.min(...DEGREES
  .map(c => findFeeRow(c.match)?.international[0]?.value ?? c.fee)
  .filter((n): n is number => typeof n === 'number')))

// "What can my child apply for": gaokao share of the total against every
// degree's minimum. Subject requirements are shown, not checked.
const GAOKAO = DEGREES
  .filter((c): c is typeof c & { gaokao: number } => c.gaokao != null)
  .sort((a, b) => a.gaokao - b.gaokao)
const lowestGaokao = GAOKAO[0]?.gaokao ?? 0
const myGaokao = ref(70)
const reachable = computed(() => GAOKAO.filter(c => c.gaokao <= myGaokao.value))

const withTax = (n: number) => n * (1 + SST.rate)
const taxPercent = Math.round(SST.rate * 100)

// The account's own posts on exchange, as further reading under the official programmes.
const exchangePosts = MAMO_POSTS.filter(p => p.topic === 'exchange' && p.url)
  .map(p => ({ ...p, title: p.title.replace(/^马莫百科[｜|]\s*/, '') }))

const MORE = [
  { to: '/courses', icon: 'degree', tone: 'ico--butter', title: '专业与学位', text: '每个专业的课程结构、必修课和专业方向' },
  { to: '/units', icon: 'book', tone: 'ico--butter', title: '课程', text: '每门课的内容、开课学期和考核方式，可以按课程代码或关键词搜索' },
  { to: '/guides', icon: 'page', tone: 'ico--pink', title: '官方指南', text: '学校官网上选课、考试、签证等规定的中文整理' },
  { to: '/mamo', icon: 'bookmark', tone: 'ico--pink', title: '马莫百科', text: '在读学生写的入境报到、签证续签、海外交换等文章' }
]

const copied = ref(false)
async function copyId() {
  try {
    await navigator.clipboard.writeText(MAMO_ACCOUNT.wechatId)
    copied.value = true
    setTimeout(() => (copied.value = false), 2000)
  } catch {
    copied.value = false
  }
}

const title = 'Monash马来西亚校区：给家长的介绍'
const description = '莫纳什大学（蒙纳士大学，Monash University）马来西亚校区的学校概况、世界排名、学位证书、高考和国际课程录取要求、奖学金、转澳大利亚校区、海外交换、每年费用和校园生活，内容来自学校官网'
useSeoMeta({
  title,
  description,
  ogTitle: title,
  ogDescription: description,
  ogImage: `${site}/og-parents.png`,
  ogImageSecureUrl: `${site}/og-parents.png`,
  ogImageAlt: '莫纳什大学马来西亚校区，给家长的介绍',
  ogLocale: 'zh_CN',
  twitterTitle: title,
  twitterDescription: description,
  twitterImage: `${site}/og-parents.png`
})
useHead({
  htmlAttrs: { lang: 'zh-Hans' },
  link: [{ rel: 'canonical', href: `${site}/parents` }]
})
</script>

<template>
  <div class="page container parents" lang="zh-Hans">
    <header class="intro">
      <h1 class="page-h1">莫纳什大学马来西亚校区</h1>
      <p class="lead">
        莫纳什大学（Monash University，国内也译作蒙纳士大学）是澳大利亚八校联盟成员，总部在墨尔本，马来西亚校区位于吉隆坡附近的双威城。以下内容整理自学校官网，每一项都附有英文原文链接
      </p>
    </header>

    <div class="g g--3 top">
      <a href="#cost" class="blk blk--peach rise">
        <span class="blk-title">一年学费，{{ feeYear }} 年</span>
        <span class="big"><small>RM</small><RollNumber :value="group(lowestFee)" class="fig" /><small>起</small></span>
        <span class="blk-note">加{{ taxPercent }}% 服务税{{ cny(withTax(lowestFee)) }}</span>
      </a>
      <a href="#rankings" class="blk blk--sky rise" style="--i: 1">
        <span class="blk-title">{{ RANKINGS[0]!.name }}，{{ RANKINGS[0]!.year }}</span>
        <span class="big"><RollNumber :value="RANKINGS[0]!.place.replace(/\D/g, '')" class="fig" /><small>位</small></span>
        <span class="blk-note">整所大学的排名，各校区共用</span>
      </a>
      <a href="#entry" class="blk blk--lime rise" style="--i: 2">
        <span class="blk-title">高考成绩申请</span>
        <span class="big"><RollNumber :value="lowestGaokao" class="fig" /><small>% 起</small></span>
        <span class="blk-note">按总分的百分比，各专业要求不同</span>
      </a>
    </div>

    <nav class="toc" aria-label="本页目录">
      <a
        v-for="item in TOC_ITEMS"
        :key="item.id"
        :href="`#${item.id}`"
        :class="{ active: activeSection === item.id }"
        :aria-current="activeSection === item.id ? 'location' : undefined"
      >{{ item.label }}</a>
    </nav>

    <section class="blk blk--plain blk--hero match" aria-labelledby="match-title">
      <h2 id="match-title">孩子的分数能申请哪些专业</h2>
      <div class="match-top">
        <label>
          <span>高考总分约 <b>{{ score(myGaokao) }}</b> 分（满分750，{{ myGaokao }}%）</span>
          <input v-model.number="myGaokao" type="range" min="50" max="90" step="1">
        </label>
        <p class="match-count" aria-live="polite"><RollNumber :value="reachable.length" class="fig" /> <b>个专业达到总分要求</b></p>
      </div>
      <ul v-if="reachable.length" class="rows match-list" tabindex="0" aria-label="达到总分要求的专业">
        <li v-for="c in reachable" :key="c.name">
          <div class="row">
            <span class="grow"><b>{{ c.name }}</b><small>{{ c.gaokaoSubjects }}</small></span>
            <span class="match-year">{{ c.years }} 年，{{ c.intakes }}月入学</span>
            <span class="pill">{{ c.gaokao }}% 起</span>
          </div>
        </li>
      </ul>
      <p v-else class="match-none">这个分数没有直接对应的本科专业，可以看看<a href="#foundation">预科和文凭课程</a></p>
      <p class="note">这里只对照总分，还要满足单科和英语要求，最终以学校录取为准</p>
    </section>

    <FoldCard id="about" title="学校概况" note="1998 年建校" open class="part">
      <p>
        马来西亚校区建于1998年，是马来西亚第一个外国大学校区，也是莫纳什大学第三大的校区
      </p>
      <p>
        莫纳什大学在澳大利亚有四个校区，另外在马来西亚、印度尼西亚、中国和印度设有校区，在意大利Prato设有教学中心
      </p>
      <ul class="facts">
        <li v-for="f in ABOUT.facts" :key="f.label"><span>{{ f.label }}</span><b>{{ f.value }}</b></li>
      </ul>
      <p>
        马来西亚校区有自行审核课程的资格
      </p>
      <p>
        在马来西亚高等教育部的SETARA大学评级中，学校获评Competitive（Berdaya Saing），是这项评级的最高一级
      </p>
      <p class="src">
        <a :href="ABOUT.url" target="_blank" rel="noopener external">查看英文原文（校区介绍）</a>
        <a :href="SETARA_SOURCE.url" target="_blank" rel="noopener external">查看英文原文（SETARA评级）</a>
        <span>核对于 {{ ABOUT.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="rankings" title="学校排名" open class="part">
      <ul class="ranks">
        <li v-for="r in RANKINGS" :key="r.name">
          <span class="rank-name">{{ r.name }} {{ r.year }}</span>
          <b>{{ r.place }}</b>
        </li>
      </ul>
      <h3>学科排名</h3>
      <p>下面是排进世界前30、马来西亚校区也开设的学科：</p>
      <ul class="ranks">
        <li v-for="r in SUBJECT_RANKINGS" :key="r.name">
          <span class="rank-name">{{ r.name }} {{ r.year }}</span>
          <b>{{ r.place }}</b>
        </li>
      </ul>
      <p class="note">排名是莫纳什大学整体的排名，各校区共用</p>
      <p class="src">
        <a :href="RANKINGS_SOURCE.url" target="_blank" rel="noopener external">查看英文原文</a>
        <span>核对于 {{ RANKINGS_SOURCE.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="degree" title="毕业证书" note="与澳洲校区相同" class="part">
      <p>
        不论在哪个校区完成学业，毕业证书都由莫纳什大学颁发，与澳大利亚校区的毕业生相同
      </p>
      <p>
        所有校区执行同一套教学质量标准，由学校的学术委员会统一监督
      </p>
      <p>
        证书上写的是Monash University，不写Monash University Malaysia
      </p>
      <p>
        学位由澳大利亚高等教育质量与标准署（TEQSA）做质量保证，同时获得马来西亚学术资格鉴定机构（MQA）认可
      </p>
      <p>
        回国后办理国（境）外学历学位认证，所需材料和流程以<a :href="CSCSE_URL" target="_blank" rel="noopener external">中国留学服务中心</a>官网为准
      </p>
      <p class="src">
        <a :href="DEGREE_SOURCE.url" target="_blank" rel="noopener external">查看英文原文（校区介绍）</a>
        <a :href="DEGREE_FAQ_URL" target="_blank" rel="noopener external">查看英文原文（常见问题）</a>
        <span>核对于 {{ DEGREE_SOURCE.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="programs" title="开设学院与主要专业" note="7 个学院" class="part">
      <p>
        马来西亚校区共设七个学院，提供本科、荣誉学位和授课型硕士课程。可以先按孩子感兴趣的领域看学校开哪些专业，再对照下一节的具体录取分数线
      </p>
      <ul class="school-grid">
        <li v-for="item in SCHOOL_PROGRAMS" :key="item.school" class="school-card">
          <div class="school-card-head">
            <h3>{{ item.school }}</h3>
            <span class="school-years">{{ item.years }}</span>
          </div>
          <p>{{ item.majors }}</p>
        </li>
      </ul>
      <p class="entry-links">
        <NuxtLink to="/courses">查看全部专业与学位介绍（含硕士与课程结构） →</NuxtLink>
        <a href="#entry">对照孩子成绩看各专业录取线 ↓</a>
      </p>
    </FoldCard>

    <FoldCard id="entry" title="录取要求" note="全部本科专业" open class="part">
      <p>
        学校接受多种高中学历直接申请本科，包括中国高考、A-Level、IB、AP、香港DSE和美国高中等，每个专业有各自的分数线和单科要求
      </p>
      <p>
        下表列出马来西亚校区全部本科专业，可以先对照孩子的成绩，看看能选哪些专业
      </p>
      <div class="entry-frame">
        <div class="entry-jump chips chips--slide">
          <span class="entry-jump-label">按学院筛选</span>
          <button
            type="button"
            class="chip-link" :aria-pressed="selectedSchool === 'all'"
            @click="selectedSchool = 'all'"
          >
            全部学院
          </button>
          <button
            v-for="g in ENTRY_SCHOOLS"
            :key="g.school"
            type="button"
            class="chip-link" :aria-pressed="selectedSchool === g.school"
            @click="selectedSchool = g.school"
          >
            {{ g.school }}
          </button>
        </div>
        <div class="entry-jump chips chips--slide">
          <span class="entry-jump-label">按孩子的学历查看</span>
          <button
            v-for="col in [{ key: 'gaokao', label: '高考' }, ...ENTRY_COLUMNS]"
            :key="col.key"
            type="button"
            class="chip-link" :aria-pressed="activeCol === col.key"
            @click="jumpToCol(col.key)"
          >
            {{ col.label }}
          </button>
        </div>
        <p v-if="entryHint" class="swipe-hint">{{ entryHint }}</p>
        <div class="entry-box">
          <div
            ref="entryWrap"
            class="entry-wrap"
            role="region"
            aria-label="各专业录取要求"
            tabindex="0"
            @scroll.passive="checkEntryScroll"
          >
            <table class="entry">
              <thead>
                <tr>
                  <th scope="col" class="sticky">专业</th>
                  <th scope="col">年限</th>
                  <th scope="col">开课月份</th>
                  <th scope="col">年学费<span class="sub">{{ feeYear }} 年，马币</span></th>
                  <th scope="col" class="gaokao" data-col="gaokao" :class="{ on: activeCol === 'gaokao' }">
                    高考<span class="sub">括号内为单科要求</span>
                  </th>
                  <th v-for="col in ENTRY_COLUMNS" :key="col.key" scope="col" :data-col="col.key" :class="{ on: activeCol === col.key }">
                    {{ col.label }}<span v-if="col.sub" class="sub">{{ col.sub }}</span>
                  </th>
                </tr>
              </thead>
              <tbody v-for="g in filteredEntrySchools" :key="g.school">
                <tr class="school">
                  <th scope="rowgroup" class="sticky">{{ g.school }}</th>
                  <td :colspan="4 + ENTRY_COLUMNS.length" />
                </tr>
                <tr v-for="c in g.courses" :key="c.name">
                  <th scope="row" class="sticky">{{ c.name }}</th>
                  <td>{{ c.years }} 年</td>
                  <td>{{ c.intakes }}</td>
                  <td class="num">{{ courseFee(c.match, c.fee) }}</td>
                  <td class="gaokao">
                    <template v-if="c.gaokao != null">
                      <b>{{ c.gaokao }}%</b><span v-if="c.gaokaoSubjects">（{{ c.gaokaoSubjects }}）</span>
                      <span class="sub">750分制约 {{ score(c.gaokao) }} 分</span>
                    </template>
                    <template v-else>/</template>
                  </td>
                  <td v-for="col in ENTRY_COLUMNS" :key="col.key">{{ c.scores[col.key] }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <span class="edge edge-right" :class="{ show: entryMore.right }" aria-hidden="true" />
          <span class="edge edge-bottom" :class="{ show: entryMore.down }" aria-hidden="true" />
          <button
            v-show="entryMore.right"
            type="button"
            class="nudge nudge-right"
            aria-label="向右滑动表格，查看其他学历的要求"
            @click="scrollEntry(1, 0)"
          >
            →
          </button>
          <button
            v-show="entryMore.down"
            type="button"
            class="nudge-down"
            @click="scrollEntry(0, 1)"
          >
            往下还有更多专业 ↓
          </button>
        </div>
      </div>
      <ul class="note-list">
        <li>高考按总分的百分比计算，上海（满分660分）、海南（满分900分）等省份按本省满分乘以同样的百分比</li>
        <li>学费是国际学生每年的学费，另加6% 服务税</li>
        <li>表中是斜杠的项目可以直接咨询</li>
        <li>每年的要求可能调整，以学校最新公布为准</li>
      </ul>
      <p class="entry-links">
        <NuxtLink to="/courses">看各专业的课程介绍 →</NuxtLink>
        <a href="#cost">看各专业学费和人民币折算 ↓</a>
      </p>
      <p class="src">
        <a :href="ENTRY_SOURCE.url" target="_blank" rel="noopener external">查看英文原文（本科学术要求）</a>
        <a :href="SCORE_METHOD_URL" target="_blank" rel="noopener external">查看英文原文（计分说明）</a>
        <span>核对于 {{ ENTRY_SOURCE.checked }}</span>
      </p>

    </FoldCard>

    <FoldCard id="english" title="英语要求" note="雅思、PTE、托福" class="part">
      <p>
        除了上面的学术成绩，所有申请人还需达到英语要求。学校同时认可雅思（学术类）、PTE Academic、托福iBT和剑桥C1/C2，并非只能考雅思
      </p>
      <div class="entry-jump chips chips--slide">
        <span class="entry-jump-label">选择考试类型</span>
        <button type="button" class="chip-link" :aria-pressed="englishMode === 'both'" @click="englishMode = 'both'">雅思与PTE对照</button>
        <button type="button" class="chip-link" :aria-pressed="englishMode === 'ielts'" @click="englishMode = 'ielts'">雅思 IELTS</button>
        <button type="button" class="chip-link" :aria-pressed="englishMode === 'pte'" @click="englishMode = 'pte'">PTE Academic</button>
        <button type="button" class="chip-link" :aria-pressed="englishMode === 'toefl'" @click="englishMode = 'toefl'">托福 iBT</button>
      </div>
      <div class="table-wrap">
        <table v-if="englishMode === 'both'" class="table compare">
          <thead>
            <tr>
              <th scope="col">专业</th>
              <th scope="col">雅思（IELTS Academic）</th>
              <th scope="col">PTE Academic（考点机考）</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in ENGLISH_TESTS.rows" :key="row.who">
              <th scope="row">{{ row.who }}</th>
              <td>
                <b>总分 {{ row.ieltsOverall }}</b>
                <span class="sub-line">{{ row.ieltsEach }}</span>
              </td>
              <td>
                <b>总分 {{ row.pteOverall }}</b>
                <span class="sub-line">{{ row.pteEach }}</span>
              </td>
            </tr>
          </tbody>
        </table>
        <table v-else-if="englishMode === 'ielts'" class="table compare">
          <thead>
            <tr><th scope="col">专业</th><th scope="col">雅思总分</th><th scope="col">单项要求</th></tr>
          </thead>
          <tbody>
            <tr v-for="row in ENGLISH_TESTS.ielts" :key="row.who">
              <th scope="row">{{ row.who }}</th><td><b>{{ row.overall }}</b></td><td>{{ row.each }}</td>
            </tr>
          </tbody>
        </table>
        <table v-else-if="englishMode === 'pte'" class="table compare">
          <thead>
            <tr><th scope="col">专业</th><th scope="col">PTE总分</th><th scope="col">单项要求（Communicative Skills）</th></tr>
          </thead>
          <tbody>
            <tr v-for="row in ENGLISH_TESTS.pte" :key="row.who">
              <th scope="row">{{ row.who }}</th><td><b>{{ row.overall }}</b></td><td>{{ row.each }}</td>
            </tr>
          </tbody>
        </table>
        <table v-else class="table compare">
          <thead>
            <tr><th scope="col">专业</th><th scope="col">托福iBT总分</th><th scope="col">单项要求</th></tr>
          </thead>
          <tbody>
            <tr v-for="row in ENGLISH_TESTS.rows" :key="row.who">
              <th scope="row">{{ row.who }}</th><td><b>{{ row.toeflOverall }}</b></td><td>{{ row.toeflEach }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p class="warn">
        重要提醒：学校不接受PTE Academic Online和托福家庭版（TOEFL iBT Special Home Edition），考PTE或托福请报名线下考点机考；雅思认可Academic、单科重考（One Skill Retake）与IELTS Online。
      </p>
      <ul class="note-list">
        <li>学校层面成绩从考试日期算起至开课不超过3年；马来西亚政府对学生签另有2年有效期与最低英语要求，申请时由学校核对告知</li>
        <li>同样认可剑桥C1 Advanced / C2 Proficiency（大部分本科总分176、单项169），具体分数见下方英文原文</li>
        <li>12年级修过英语科目、在英语授课院校就读过，或读完学校Monash English语言课程，也可满足英语要求</li>
      </ul>
      <p class="src">
        <a :href="ENGLISH_TESTS.url" target="_blank" rel="noopener external">查看英文原文（英语考试分数）</a>
        <a :href="ENGLISH_SOURCE.url" target="_blank" rel="noopener external">查看英文原文（英语要求）</a>
        <span>核对于 {{ ENGLISH_TESTS.checked }}</span>
      </p>

    </FoldCard>

    <FoldCard id="timeline" title="入学时间与准备" note="2月、7月、10月" class="part">
      <p>
        马来西亚校区每年有2月、7月、10月三次主要入学，国内高三家庭不用局限于9月入学；但拿到无条件录取（Full Offer）后需办理马来西亚学生签证（EMGS/eVAL），建议至少提前2至3个月预留签证时间
      </p>
      <ul class="programs">
        <li v-for="item in INTAKE_TIMELINE" :key="item.intake">
          <h4>{{ item.intake }}（{{ item.tag }}）</h4>
          <p>{{ item.note }}</p>
        </li>
      </ul>
      <p class="note">
        高三家庭实用建议：高考前可以先准备雅思或PTE成绩与高中成绩单；6月高考出分后递交申请，语言达标即可衔接当年10月或次年2月入学。
      </p>

    </FoldCard>

    <FoldCard id="foundation" title="没有高考成绩或分数不够时" class="part">
      <ul class="programs">
        <li>
          <h4>Monash大学预科（MUFY）</h4>
          <p>
            由学校选定的院校开设，马来西亚境内在双威学院（Sunway College）吉隆坡和新山两个校区，中国境内在成都也有开设点
          </p>
          <p>
            课程相当于澳大利亚12年级，一般分两个学期，9到11个月读完，按预科成绩升读本科，各专业要求的预科成绩见上表
          </p>
          <a :href="MUFY.url" class="src-link" target="_blank" rel="noopener external">查看英文原文</a>
        </li>
        <li>
          <h4>高等教育文凭（Diploma of Higher Education Studies）</h4>
          <p>
            在马来西亚校区读一年，修读本科一年级的课程，成绩达到要求后进入对应本科专业的二年级，可选的方向在文科与社会科学、商科、信息技术和理科四个学院，工程不在其中
          </p>
          <p>
            高考要求为总分的 {{ DIPLOMA.gaokao }}%，{{ DIPLOMA.fees.year }} 年国际学生学费每年 {{ rm(DIPLOMA.fees.nonScience) }}，理科方向 {{ rm(DIPLOMA.fees.science) }}
          </p>
          <a :href="DIPLOMA.url" class="src-link" target="_blank" rel="noopener external">查看英文原文</a>
        </li>
      </ul>
      <p>也有学生在其他院校读加拿大国际大学预科（CIMP），取得安大略省高中文凭（OSSD）后申请，各专业要求的成绩同样见上表</p>
      <p class="src"><span>核对于 {{ MUFY.checked }}</span></p>
    </FoldCard>

    <FoldCard id="scholarship" title="奖学金" class="part">
      <p>
        国际新生可以申请的本科奖学金主要有下面几项，前两项不用单独申请，学校审核入学申请时会一起评估，符合条件的会在录取通知书里一并告知
      </p>
      <ul class="programs">
        <li>
          <h3>Monash High Achiever Award</h3>
          <p>面向高中成绩优秀的新生，每年减免学费RM10,000，分两个学期各减RM5,000，医学和药学专业不适用</p>
        </li>
        <li>
          <h3>Female in Engineering Scholarship</h3>
          <p>面向读工程学士的女生，第一年减免学费RM6,000，每个入学批次名额有限，2月和7月各7名，10月6名</p>
        </li>
        <li>
          <h3>Monash Pharmacy Excellence Scholarship</h3>
          <p>面向药学学士（荣誉）新生，四年学费减免50% 或25%，这一项要另外申请，每年1月31日截止</p>
        </li>
      </ul>
      <p>
        入学后成绩优秀的学生，还可以获得在读生版的Monash High Achiever Award，条件是连续读满两个学期、平均分80分以上，并且排在所在学院的前1%，每学期由学校自动提名
      </p>
      <p>
        拿到奖学金后，要保持录取通知书里写明的成绩要求，每学期修满24学分，按正常年限毕业，期间不能再领取其他资助，才能继续享受减免
      </p>
      <p>
        奖学金减免的部分照样按全额学费计算 {{ taxPercent }}% 服务税，详见下方费用部分
      </p>
      <p class="src">
        <a :href="SCHOLARSHIP.url" target="_blank" rel="noopener external">查看英文原文</a>
        <span>核对于 {{ SCHOLARSHIP.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="transfer" title="转到澳大利亚校区" class="part">
      <p>
        在读本科生在马来西亚校区读满至少一年后，可以申请转到澳大利亚的校区，继续读同类学位，各学院对已修学分和平均成绩有各自的要求，由澳大利亚校区的学院审批，毕业证书同样由莫纳什大学颁发
      </p>
      <p>
        转过去以后就成为澳大利亚校区的学生，学费和其他费用改按澳大利亚校区转入当年的标准，用澳元缴纳
      </p>
      <p>
        先去交换再申请转校区的，也从转入那年开始按澳大利亚的标准交费
      </p>
      <div class="table-wrap">
        <table class="table compare">
          <thead>
            <tr><th scope="col"><span class="visually-hidden">对比项</span></th><th scope="col">去澳大利亚交换</th><th scope="col">转到澳大利亚校区</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">学籍</th><td>仍是马来西亚校区学生</td><td>转为澳大利亚校区学生</td></tr>
            <tr><th scope="row">学费</th><td>按马币缴纳</td><td>按澳元缴纳</td></tr>
            <tr><th scope="row">毕业</th><td>一般回马来西亚校区读完最后一个学期</td><td>在澳大利亚读完</td></tr>
          </tbody>
        </table>
      </div>
      <p class="src">
        <a :href="TRANSFER.url" target="_blank" rel="noopener external">查看英文原文（Internal Course Transfer）</a>
        <a :href="TRANSFER.rulesUrl" target="_blank" rel="noopener external">查看英文原文（转校区条件）</a>
        <a :href="PARENTS_INFO.url" target="_blank" rel="noopener external">查看英文原文（家长常见问题）</a>
        <span>核对于 {{ TRANSFER.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="exchange" title="海外交换" class="part">
      <p>不转校区的学生，也可以通过以下项目到海外学习一段时间：</p>
      <ul class="programs">
        <li v-for="p in EXCHANGE.programs" :key="p.name">
          <h3>{{ p.name }}</h3>
          <p>{{ p.text }}</p>
          <a :href="p.url" class="src-link" target="_blank" rel="noopener external">查看英文原文</a>
        </li>
      </ul>
      <p class="src"><span>核对于 {{ EXCHANGE.checked }}</span></p>
      <div v-if="exchangePosts.length" class="reading">
        <p class="reading-title">微信公众号「马莫百科」写过的交换经历和申请指南：</p>
        <ul>
          <li v-for="p in exchangePosts" :key="p.url">
            <a :href="p.url" target="_blank" rel="noopener external">{{ p.title }}</a>
          </li>
        </ul>
      </div>
    </FoldCard>

    <FoldCard id="cost" title="费用" note="学费、签证、生活费" open class="part">
      <h3>一年总花费大概多少（人民币速览）</h3>
      <ul class="budget-grid">
        <li v-for="b in BUDGET_OVERVIEW" :key="b.label">
          <span class="budget-label">{{ b.label }}</span>
          <b class="budget-main">{{ b.annualTotal }}</b>
          <span class="budget-sub">{{ b.fullTotal }}</span>
          <p class="budget-detail">{{ b.detail }}</p>
        </li>
      </ul>
      <p class="entry-links">
        <NuxtLink to="/fees/planner">打开学费与生活费计算器，按专业与奖学金精确估算 →</NuxtLink>
        <NuxtLink to="/fees">查看完整学费表 →</NuxtLink>
      </p>

      <h3>各专业学费明细</h3>
      <div v-if="feeRows.length" class="table-wrap">
        <table class="table fee-table">
          <thead>
            <tr>
              <th>专业</th>
              <th>每年学费</th>
              <th class="wide-only">加 {{ taxPercent }}% 服务税</th>
              <th class="wide-only">每年折合人民币</th>
              <th>读完全程折合人民币</th>
            </tr>
          </thead>
          <tbody v-if="!feeOpen">
            <tr v-for="f in feeRows" :key="f.label">
              <td>{{ f.label }}<span v-if="f.years" class="years">{{ f.years }} 年制</span></td>
              <td class="num">{{ rm(f.amount) }}</td>
              <td class="num wide-only">{{ rm(withTax(f.amount)) }}</td>
              <td class="num wide-only">{{ cny(withTax(f.amount)) }}</td>
              <td class="num total">{{ feeTotal(f) ? cny(feeTotal(f)!) : '/' }}</td>
            </tr>
          </tbody>
          <template v-else>
            <tbody v-for="g in feeGroups" :key="g.school">
              <tr class="fee-school"><th colspan="5" scope="rowgroup">{{ g.school }}</th></tr>
              <tr v-for="f in g.lines" :key="f.label + f.amount">
                <td>
                  {{ f.label }}
                  <span v-if="f.once" class="years">{{ f.length ? `${f.length}，` : '' }}全程一次性收费</span>
                  <span v-else-if="f.years" class="years">{{ f.years }} 年制</span>
                </td>
                <td class="num">{{ rm(f.amount) }}<span v-if="f.once" class="years">全程</span></td>
                <td class="num wide-only">{{ rm(withTax(f.amount)) }}</td>
                <td class="num wide-only">{{ f.once ? '/' : cny(withTax(f.amount)) }}</td>
                <td class="num total">{{ feeTotal(f) ? cny(feeTotal(f)!) : '/' }}</td>
              </tr>
            </tbody>
          </template>
        </table>
      </div>
      <p v-else class="note">学费数据暂时无法读取，请查看各专业学费页</p>
      <button v-if="feeGroups.length" type="button" class="btn btn--ghost fee-toggle" :aria-expanded="feeOpen" @click="toggleFees">
        {{ feeOpen ? '收起，只看常见专业 ↑' : `展开全部 ${feeCount} 个专业和课程的学费 ↓` }}
      </button>
      <ul class="note-list">
        <li>以上为{{ fees?.year ? ` ${fees.year} 年` : '' }}国际学生学费</li>
        <li>2025年7月1日起，马来西亚政府对国际学生的学费、报名费、注册费等教育相关费用征收 {{ taxPercent }}% 服务税，由学校代收，学生签证和保险不收</li>
        <li>人民币按加税后的金额、以1马币兑 {{ MYR_TO_CNY }} 人民币换算，具体以当天汇率为准</li>
      </ul>
      <p class="src">
        <a :href="SST.url" target="_blank" rel="noopener external">查看英文原文（服务税）</a>
        <span>核对于 {{ SST.checked }}</span>
      </p>

      <h3>学生签证</h3>
      <p>
        新生办理马来西亚学生签证，费用约 {{ rm(VISA.amount) }}（{{ cnyPlain(VISA.amount) }}），有效期 {{ VISA.months }} 个月
      </p>
      <p class="src">
        <a :href="VISA.url" target="_blank" rel="noopener external">查看英文原文</a>
        <span>核对于 {{ VISA.checked }}</span>
      </p>

      <h3>生活费（双威城2026年实际行情参考）</h3>
      <p>按双威城学生公寓公开价目（Sunway House）及周边实际餐饮与水电开销整理：</p>
      <div class="table-wrap">
        <table class="table living-table">
          <thead>
            <tr>
              <th scope="col">开销项目</th>
              <th scope="col">参考金额（双威城2026年实际行情）</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(l, idx) in LIVING.items"
              :key="l.item"
              :class="{ 'living-total': idx === LIVING.items.length - 1 }"
            >
              <th scope="row"><span v-for="part in l.item.split(/(?=（)/)" :key="part" class="whole">{{ part }}</span></th>
              <td>{{ l.amount }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p class="note">{{ LIVING.note }}</p>
      <p class="src">
        <a :href="LIVING.sunwayHouseUrl" target="_blank" rel="noopener external">查看学生公寓公开价目（Sunway House）</a>
        <a :href="LIVING.url" target="_blank" rel="noopener external">查看学校官网原文（Money Matters）</a>
        <span>核对于 {{ LIVING.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="campus" title="校园与生活" class="part">
      <p>
        校园里有餐厅和食堂、健身房和室外游泳池，学生社团经常办市集、比赛、文化节和音乐节，学校所在的双威城有商场和休闲场所，走路就能到
      </p>
      <h3>住宿</h3>
      <p>
        学校附近有多处走路可到的学生公寓，其中由双威集团管理的有 {{ CAMPUS.residences.join('、') }}，可以选单人间或合住，在双威的住宿管理处（Sunway House）申请
      </p>
      <p>
        学校官网说明，列出的住宿仅供参考，学校不对房源作担保，房租等生活费见上方费用部分
      </p>
      <h3>健康与保险</h3>
      <p>
        校内健康中心有注册护士，周一至周五8:30到17:30开放，可以处理小病小伤，也能做急救
      </p>
      <p>
        学校还有专业的心理咨询师，咨询服务免费并且保密
      </p>
      <p>
        所有学生都在学校统一投保的团体意外险范围内，持学生签证的国际学生另有学校指定的医疗保险
      </p>
      <h3>校园安全</h3>
      <p>学校有自己的保安团队，紧急求助电话 <span class="mono">{{ CAMPUS.securityHotline }}</span></p>
      <p class="src">
        <a :href="CAMPUS.welcomeUrl" target="_blank" rel="noopener external">查看英文原文（校园）</a>
        <a :href="CAMPUS.housingUrl" target="_blank" rel="noopener external">查看英文原文（住宿）</a>
        <a :href="CAMPUS.healthUrl" target="_blank" rel="noopener external">查看英文原文（健康中心）</a>
        <a :href="CAMPUS.insuranceUrl" target="_blank" rel="noopener external">查看英文原文（保险）</a>
        <a :href="CAMPUS.securityUrl" target="_blank" rel="noopener external">查看英文原文（校园安全）</a>
        <span>核对于 {{ CAMPUS.checked }}</span>
      </p>
    </FoldCard>

    <FoldCard id="parents-note" title="家长须知" class="part">
      <p>
        根据马来西亚《2010年个人资料保护法》，未经学生本人同意，学校不能向任何第三方透露学生的信息，家长也包括在内
      </p>
      <p>
        家长如果想直接向学校了解孩子的学业进度，需要孩子提交一份个人信息披露授权（Authorisation to Release Personal Information），授权范围限于学业进度、代领成绩单和学校信件，以及学费明细
      </p>
      <p>
        这些信息也可以直接问孩子
      </p>
      <p>
        遇到紧急情况，学校会联系学生登记的紧急联系人
      </p>
      <p class="src">
        <a :href="PARENTS_INFO.url" target="_blank" rel="noopener external">查看英文原文</a>
        <span>核对于 {{ PARENTS_INFO.checked }}</span>
      </p>
    </FoldCard>

    <section id="more">
      <div class="sec-line"><h2>想进一步了解</h2></div>
      <ul class="more g g--2">
        <li v-for="m in MORE" :key="m.to">
          <NuxtLink :to="m.to" class="row-card">
            <span class="ico" :class="m.tone"><PlanIcon :name="m.icon" :size="22" /></span>
            <span class="grow"><b>{{ m.title }}</b><small>{{ m.text }}</small></span>
            <PlanIcon name="chevron" :size="18" />
          </NuxtLink>
        </li>
      </ul>
    </section>

    <MamoIntro parents class="mamo-block" />

    <section id="contact">
      <div class="sec-line"><h2>咨询</h2></div>
      <div class="contact-panel blk blk--lime blk--hero">
        <div class="contact-primary">
          <div class="wechat">
            <img src="/img/mamo/qr-wechat.png" alt="作者微信二维码" width="132" height="132" loading="lazy">
            <div>
              <p>作者是马来西亚校区在读学生，也是莫纳什大学马来西亚校区的授权招生代理，申请和入学的各类问题都可以添加微信咨询</p>
              <p class="id">
                微信号：<span class="mono">{{ MAMO_ACCOUNT.wechatId }}</span>
                <button type="button" class="copy press" @click="copyId">{{ copied ? '已复制' : '复制' }}</button>
              </p>
              <p class="id">
                咨询邮箱：<a :href="`mailto:${EXCHANGE_EMAIL}`" class="mono">{{ EXCHANGE_EMAIL }}</a>
              </p>
            </div>
          </div>
          <p class="agent">
            通过作者以学校授权代理渠道办理申请，从选专业、整理材料、递交申请、办理学生签证，到入学报到和在校指引，全程协助，不收取中介费、手续费和押金
          </p>
        </div>
        <div class="contact-side">
          <NuxtLink v-if="showConsulting" to="/exchange" class="contact-nav-card">
            <strong>国际交换、学分减免与规划咨询</strong>
            <span class="small muted">查看服务套餐、价格、办理流程与合规说明 →</span>
          </NuxtLink>
          <NuxtLink to="/about" class="contact-nav-card">
            <strong>运营主体与合规声明</strong>
            <span class="small muted">星创途（厦门）教育咨询有限公司主体介绍与只读隔离说明 →</span>
          </NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.parents { padding-bottom: var(--s8); }
.intro .lead { line-height: 1.75; }
.top { margin-bottom: 14px; }
.top .blk { display: flex; flex-direction: column; min-height: 164px; }
.big { display: flex; align-items: baseline; gap: 6px; margin: 12px 0 8px; }
.big small { font-size: var(--text-block); font-weight: 700; }
.top .blk-note { margin-top: auto; }

/* The page is long, so its contents follow the reader down. */
.toc {
  position: sticky; top: var(--header-h); z-index: 12;
  display: flex; gap: var(--s2); margin: 0 calc(-1 * var(--s2)) 14px; padding: 8px var(--s2);
  overflow-x: auto; scrollbar-width: none; background: var(--bg);
}
.toc::-webkit-scrollbar { display: none; }
.toc a {
  display: inline-flex; align-items: center; flex: none; min-height: 44px; padding: 0 14px;
  border-radius: var(--radius-pill); color: var(--on-block); font-size: var(--text-sm); font-weight: 600; white-space: nowrap;
  transition: background-color 0.16s var(--ease-out), color 0.16s var(--ease-out);
}
.toc a:hover { background: var(--surface-2); text-decoration: none; }
.toc a.active { background: var(--ink); color: var(--text-inverse); }

.match { margin-bottom: 14px; }
.match-top { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px 28px; align-items: end; margin: 14px 0 8px; }
.match-top label { display: grid; gap: 10px; }
.match-top input { width: 100%; height: 44px; accent-color: var(--blue); }
.match-count { margin: 0; }
.match-list { max-height: 340px; overflow-y: auto; overscroll-behavior: contain; }
.match-list small { display: block; color: var(--on-block); font-size: var(--text-sm); line-height: 1.5; }
.match-year { color: var(--on-block); font-size: var(--text-sm); white-space: nowrap; }
.match-none { margin: 16px 0; }
.match .note { margin: 12px 0 0; }

.parents .part { margin-bottom: 12px; scroll-margin-top: calc(var(--header-h) + 72px); }
.part p { margin: 0 0 var(--s3); line-height: 1.8; }
.part h3 { margin: var(--s5) 0 var(--s3); font-size: var(--text-block); }
.part :deep(.inside > :first-child) { margin-top: 0; }
#contact, #more { scroll-margin-top: calc(var(--header-h) + 60px); }

.ranks, .facts { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: 0 0 var(--s4); padding: 0; list-style: none; }
.ranks li, .facts li { display: flex; flex-direction: column; gap: 6px; padding: 16px; border-radius: var(--radius); background: var(--surface-2); }
.ranks b, .facts b { margin-top: auto; font-size: 1.375rem; line-height: 1.3; }
.ranks b { white-space: nowrap; }
.rank-name, .facts span { color: var(--on-block); font-size: var(--text-sm); line-height: 1.5; }
h3 + p + .ranks { grid-template-columns: repeat(3, minmax(0, 1fr)); }
h3 + p + .ranks li { background: var(--sky); }

.budget-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin: 0 0 var(--s3); padding: 0; list-style: none; }
.budget-grid li { display: flex; flex-direction: column; gap: 4px; padding: 18px; border-radius: var(--radius); background: var(--peach); }
.budget-label { font-size: var(--text-sm); font-weight: 600; }
.budget-main { margin: 4px 0; font-size: 1.375rem; line-height: 1.3; }
.budget-sub { font-size: var(--text-sm); font-weight: 600; }
.part .budget-detail { margin: 4px 0 0; color: var(--on-block); font-size: var(--text-sm); line-height: 1.6; }

.table-wrap { margin: 0 0 var(--s3); overflow-x: auto; }
.table { width: 100%; border-collapse: collapse; font-size: 0.9375rem; }
.table th, .table td { padding: 12px 16px 12px 0; border-bottom: 1px solid var(--border); text-align: left; vertical-align: baseline; }
.table th:last-child, .table td:last-child { padding-right: 0; }
.table thead th { color: var(--muted); font-size: var(--text-xs); font-weight: 500; }
.table tbody th[scope='row'] { font-weight: 600; }
.table .num { font-variant-numeric: tabular-nums; white-space: nowrap; }
.years, .sub-line { display: block; margin-top: 2px; color: var(--muted); font-size: var(--text-xs); font-weight: 400; }
.fee-table .total { font-weight: 700; }
.fee-table tr.fee-school th { padding-top: var(--s5); color: var(--brand); font-weight: 700; }
.fee-toggle { width: 100%; margin: 0 0 var(--s4); }
.living-table th[scope='row'] { width: 38%; }
.living-table .whole { display: inline-block; }
.living-table td { overflow-wrap: anywhere; line-height: 1.6; font-variant-numeric: tabular-nums; }
.living-table tr.living-total th, .living-table tr.living-total td { border-bottom: 0; background: var(--butter); font-weight: 700; }
.living-table tr.living-total th { padding-left: 14px; border-radius: 12px 0 0 12px; }
.living-table tr.living-total td { padding-right: 14px; border-radius: 0 12px 12px 0; }

.entry-frame { margin: var(--s4) 0; }
.entry-jump { align-items: center; margin-bottom: var(--s3); }
.entry-jump-label { margin-right: 4px; font-size: var(--text-sm); font-weight: 600; white-space: nowrap; }
.entry-jump .chip-link { padding: 0 14px; font-size: var(--text-sm); }
.part .swipe-hint { margin: 0 0 var(--s2); color: var(--on-block); font-size: var(--text-sm); }
.part .warn { padding: 14px 16px; border-radius: var(--radius); background: var(--butter); line-height: 1.7; }
.entry-box { position: relative; }
.entry-wrap { max-height: 72vh; overflow: auto; border-radius: var(--radius); background: var(--surface); box-shadow: inset 0 0 0 1px var(--border); }
.entry-wrap:focus-visible { outline: 2px solid var(--brand); outline-offset: 2px; }
/* Fades over the edges that have more behind them. */
.edge { position: absolute; z-index: 4; pointer-events: none; opacity: 0; transition: opacity 0.2s; }
.edge.show { opacity: 1; }
.edge-right { top: 1px; right: 1px; bottom: 1px; width: 56px; border-radius: 0 var(--radius) var(--radius) 0; background: linear-gradient(to right, transparent, var(--surface) 92%); }
.edge-bottom { right: 1px; bottom: 1px; left: 1px; height: 56px; border-radius: 0 0 var(--radius) var(--radius); background: linear-gradient(to bottom, transparent, var(--surface) 92%); }
.nudge, .nudge-down {
  position: absolute; z-index: 5; border: 0; border-radius: var(--radius-pill);
  background: var(--ink); color: var(--text-inverse); font: inherit; font-weight: 600; cursor: pointer;
}
.nudge { top: 50%; display: grid; place-items: center; width: 44px; height: 44px; transform: translateY(-50%); }
.nudge-right { right: 8px; animation: nudge 1.6s ease-in-out 3; }
.nudge-down { bottom: 10px; left: 50%; min-height: 44px; padding: 0 18px; font-size: var(--text-sm); white-space: nowrap; transform: translateX(-50%); }
@keyframes nudge { 50% { transform: translate(5px, -50%); } }
@media (prefers-reduced-motion: reduce) { .nudge-right { animation: none; } }
.entry { width: max-content; min-width: 100%; border-collapse: separate; border-spacing: 0; font-size: var(--text-sm); font-variant-numeric: tabular-nums; }
.entry th, .entry td { padding: 10px; border-bottom: 1px solid var(--border); text-align: center; white-space: nowrap; vertical-align: top; }
.entry th { font-size: inherit; letter-spacing: normal; text-transform: none; }
.entry thead th { position: sticky; top: 0; z-index: 2; background: var(--surface-2); font-weight: 600; line-height: 1.35; }
.entry .sticky { position: sticky; left: 0; z-index: 1; background: var(--surface); text-align: left; box-shadow: 1px 0 0 var(--border); }
.entry thead .sticky { z-index: 3; background: var(--surface-2); }
.entry tbody th.sticky { min-width: 13em; max-width: 16em; font-weight: 600; white-space: normal; }
.entry .sub { display: block; color: var(--muted); font-size: 0.75rem; font-weight: 400; }
.entry .gaokao { min-width: 14em; line-height: 1.5; text-align: left; white-space: normal; }
.entry .num { text-align: right; }
.entry thead th.on { background: var(--lime); }
.entry tr.school th, .entry tr.school td { padding-top: 14px; background: var(--surface); color: var(--brand); font-weight: 700; }
.entry-links { display: flex; flex-wrap: wrap; gap: 0 var(--s5); }
.entry-links a { display: inline-flex; align-items: center; min-height: 44px; color: var(--brand); font-weight: 600; }

.programs, .school-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 10px; margin: 0 0 var(--s4); padding: 0; list-style: none; }
/* Four cards go two by two rather than three and a lone one. */
.programs:has(> li:nth-child(4):last-child), .school-grid { grid-template-columns: repeat(auto-fit, minmax(min(400px, 100%), 1fr)); }
.programs li, .school-card { display: flex; flex-direction: column; padding: 18px; border-radius: var(--radius); background: var(--surface-2); }
.programs h3, .programs h4, .school-card h3 { margin: 0 0 var(--s2); font-size: 1rem; line-height: 1.5; }
.programs p, .school-card p { margin: 0 0 var(--s1); line-height: 1.7; }
.school-card-head { display: flex; align-items: baseline; justify-content: space-between; gap: var(--s2); }
.school-years { flex: none; color: var(--on-block); font-size: var(--text-sm); }
.src-link { display: inline-flex; align-items: center; min-height: 36px; margin-top: auto; color: var(--brand); font-size: var(--text-sm); }
.reading { margin-top: var(--s4); padding: 18px; border-radius: var(--radius); background: var(--pink); }
.part .reading-title { margin: 0 0 var(--s2); font-weight: 600; }
.reading ul { margin: 0; padding-left: 1.2em; }
.reading li { margin: 8px 0; line-height: 1.6; }
.reading a { color: var(--text); text-decoration: underline; text-underline-offset: 3px; }

.note, .note-list { color: var(--muted); font-size: var(--text-sm); }
.note-list { margin: 0 0 var(--s3); padding-left: 1.2em; line-height: 1.75; }
.part .src { display: flex; flex-wrap: wrap; align-items: center; gap: 0 var(--s4); margin: var(--s2) 0 0; color: var(--muted); font-size: var(--text-sm); }
.src a { display: inline-flex; align-items: center; min-height: 36px; color: var(--brand); }
.compare th[scope='row'] { white-space: nowrap; }
.compare td { line-height: 1.6; }

.more { margin: 0; padding: 0; list-style: none; }
.more .row-card { height: 100%; }
.mamo-block { margin-top: clamp(32px, 3.6vw, 44px); }

.contact-panel { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(260px, 0.6fr); gap: 22px; align-items: center; }
.contact-panel p { margin: 0 0 var(--s2); line-height: 1.7; }
.wechat { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 18px; align-items: center; margin-bottom: 14px; }
.wechat img { padding: 6px; border-radius: 16px; background: var(--qr-bg); }
.id { font-size: var(--text-sm); overflow-wrap: anywhere; }
.id a { color: var(--text); text-decoration: underline; text-underline-offset: 3px; }
.copy { min-height: 44px; margin-left: 6px; padding: 0 16px; border: 0; border-radius: var(--radius-pill); background: var(--veil); color: var(--text); font: inherit; font-weight: 600; cursor: pointer; }
.contact-panel .agent { margin: 0; }
.contact-side { display: grid; gap: 10px; }
.contact-nav-card { display: grid; gap: 4px; padding: 16px; border-radius: var(--radius); background: var(--veil); color: var(--text); }
.contact-nav-card:hover { text-decoration: none; }
.contact-nav-card .small { color: var(--on-block); }

@media (max-width: 960px) {
  .top.g--3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .contact-panel { grid-template-columns: minmax(0, 1fr); }
  .contact-side { grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr)); }
  .ranks, .facts { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 700px) {
  .top.g--3 { grid-template-columns: minmax(0, 1fr); }
  .top .blk { min-height: 0; }
  .toc { margin-inline: -16px; padding-inline: 16px; }
  .match-top { grid-template-columns: minmax(0, 1fr); }
  .match-list .row { flex-wrap: wrap; gap: 4px 12px; }
  .match-list .grow { flex-basis: 100%; }
  .match-list { max-height: 380px; }
  .fee-table .wide-only { display: none; }
  .compare th[scope='row'] { white-space: normal; }
  .living-table th { white-space: normal; }
  .living-table th[scope='row'] { width: 42%; padding-right: 6px; }
  .budget-grid, .more { grid-template-columns: minmax(0, 1fr); }
  h3 + p + .ranks { grid-template-columns: minmax(0, 1fr); }
  .ranks b, .facts b { font-size: 1.1875rem; }
  .entry-jump { margin-inline: -17px; padding-inline: 17px; }
  .entry tbody th.sticky { min-width: 9em; max-width: 10em; }
  .fee-table td:first-child { min-width: 8em; }
  .wechat { grid-template-columns: minmax(0, 1fr); }
}
</style>
