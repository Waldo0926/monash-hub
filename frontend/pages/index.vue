<script setup lang="ts">
/**
 * Home: search, the next date at the student's campus, their own plan and WAM,
 * then the tools. Most people come here to look something up, so everything
 * they might want is one tap away before the reading starts.
 *
 * For a signed-in reader it also carries the notification list, because the
 * point of being told your question was answered is that you see it without
 * going looking for it.
 *
 * The campus switch (Malaysia / Australia) drives the key dates, the season
 * guides, the systems and the example units. The Handbook has different units
 * at each campus, Business at Malaysia is ACW/MKW and at Clayton ACC/MKC, so
 * one list could not be right for both.
 */
import { STUDY_TOOLS, docsUrl } from '~/data/studyTools'
import { MAMO_POSTS } from '~/data/mamo'
import { MONASH_SYSTEMS } from '~/data/systems'
import type { KeyDates } from '~/utils/keyDates'
import { cleanPopularTerms } from '~/utils/popularTerms'
import { SEASON_GUIDES, SEASON_LIMIT, pickSeason } from '~/utils/season'

const config = useRuntimeConfig()
const { $t } = useNuxtApp()
const { cnReadonly, showConsulting, siteOperator } = useSiteMode()
const { locale } = useLocale()
const { withYear } = useHandbookYear()
const { campus } = useCampusPreference()
const query = ref('')
const zh = computed(() => locale.value === 'zh')

// One unit per faculty when nobody has searched for one there yet.
const EXAMPLES: Record<string, { code: string; area: Record<'en' | 'zh', string> }[]> = {
  malaysia: [
    { code: 'FIT1045', area: { en: 'Information Technology', zh: '信息技术' } },
    { code: 'MKW1120', area: { en: 'Business', zh: '商学' } },
    { code: 'ENG1011', area: { en: 'Engineering', zh: '工程' } },
    { code: 'AMU1010', area: { en: 'Arts and Media', zh: '文学与传媒' } },
    { code: 'SCI1020', area: { en: 'Science', zh: '理学' } },
    { code: 'PSY1011', area: { en: 'Psychology', zh: '心理学' } },
    { code: 'BPS1011', area: { en: 'Pharmacy', zh: '药学' } },
    { code: 'NUT1021', area: { en: 'Health Sciences', zh: '健康科学' } }
  ],
  australia: [
    { code: 'FIT1045', area: { en: 'Information Technology', zh: '信息技术' } },
    { code: 'MKC1200', area: { en: 'Business', zh: '商学' } },
    { code: 'ENG1011', area: { en: 'Engineering', zh: '工程' } },
    { code: 'ATS1125', area: { en: 'Arts and Media', zh: '文学与传媒' } },
    { code: 'SCI1020', area: { en: 'Science', zh: '理学' } },
    { code: 'PSY1011', area: { en: 'Psychology', zh: '心理学' } },
    { code: 'LAW1111', area: { en: 'Law', zh: '法学' } },
    { code: 'MED1100', area: { en: 'Medicine', zh: '医学' } }
  ]
}
const examples = computed(() => EXAMPLES[campus.value]!)

const AUSTRALIA = new Set(['Clayton', 'Caulfield', 'Peninsula', 'Parkville'])
const atCampus = (campusRaw: string | null | undefined) =>
  campus.value === 'malaysia' ? campusRaw === 'Malaysia' : AUSTRALIA.has(campusRaw ?? '')

// Enough rows that a run of holidays cannot leave the card without an academic date.
const DATES_FETCH_LIMIT = 9
const datesFetch = useLocalisedApiFetch<KeyDates>(
  () => `/v1/key-dates?campus=${campus.value}&limit=${DATES_FETCH_LIMIT}`,
  { watch: [campus] }
)
const popularFetch = useApiFetch<any>('/v1/search/popular?limit=20')
const [{ data: dates }, { data: searched }] = await Promise.all([datesFetch, popularFetch])

const season = computed(() => (dates.value ? pickSeason(dates.value.items, dates.value.today) : 'term'))
const seasonSlugs = computed(() => SEASON_GUIDES[campus.value][season.value].join(','))

const CODE = /^(?:[A-Z]{3}\d{4}|[A-Z]\d{4})$/
const UNIT_CODE = /^[A-Z]{3}\d{4}$/
const rawSearchedTerms = computed(() => ((searched.value?.terms ?? []) as { label: string }[]).map(t => t.label))
const searchedTerms = computed(() => cleanPopularTerms(rawSearchedTerms.value, 6))
const hotCodes = computed(() => rawSearchedTerms.value.filter(t => UNIT_CODE.test(t)))
// The API takes at most 20 codes; the examples go first so they always load.
const unitCodes = computed(() =>
  [...new Set([...examples.value.map(e => e.code), ...hotCodes.value])].slice(0, 20).join(',')
)

const unitsFetch = useLocalisedApiFetch<any>(() => `/v1/units?codes=${unitCodes.value}`, { watch: [campus, unitCodes] })
const guidesFetch = useLocalisedApiFetch<any>(() => `/v1/guides?slugs=${seasonSlugs.value}`, { watch: [seasonSlugs] })
const [{ data: units }, { data: guides }] = await Promise.all([unitsFetch, guidesFetch])

const seasonGuides = computed(() => (guides.value?.results ?? []).slice(0, SEASON_LIMIT))

// Each faculty row shows the most searched unit from that faculty taught at
// this campus, or the fixed example when there is none. A searched unit that is
// already another row's example is left where it is.
const unitRows = computed(() => {
  const byCode = new Map<string, any>((units.value?.results ?? []).map((u: any) => [u.unit_code, u]))
  const exampleCodes = new Set(examples.value.map(e => e.code))
  const hot = hotCodes.value
    .filter(code => !exampleCodes.has(code))
    .map(code => byCode.get(code))
    .filter((u: any) => u && u.offerings.some((o: any) => atCampus(o.campus_raw)))
  const taken = new Set<string>()
  return examples.value.flatMap(({ code, area }) => {
    const example = byCode.get(code)
    if (!example) return []
    const swap = hot.find((u: any) => u.faculty_raw === example.faculty_raw && !taken.has(u.unit_code))
    const unit = swap ?? example
    taken.add(unit.unit_code)
    return [{ unit, area: zh.value ? area.zh : area.en }]
  })
})

const unitFacts = (unit: any) => (zh.value
  ? `${unit.credit_points}学分，${unit.assessment_count}项考核`
  : `${unit.credit_points} credits, ${unit.assessment_count} assessments`)

const COPY = {
  en: {
    hero: 'Find units, check policies, plan your degree',
    lead: 'Malaysia and Australia campuses, with links to the official pages',
    description: 'Monash units, degrees, official guides and planning tools, read from the Handbook and monash.edu.',
    placeholder: 'FIT2102, special consideration, census date',
    popular: 'Try',
    unitsTitle: 'Units across the faculties',
    exam: 'Has an exam',
    noExam: 'No exam listed',
    mamo: 'Latest from MUM Guide',
    allPosts: 'All posts',
    parentsTitle: 'New to Monash as a parent?',
    parentsNote: 'Yearly costs, rankings and which degrees a score can get into, on one page',
    parentsButton: 'Parents page',
    systemsNote: 'Opens the official site'
  },
  zh: {
    hero: '查课程、查政策、排选课',
    lead: '马来西亚和澳大利亚校区都能查，资料附官网原页',
    description: 'Monash的课程、学位、官方指南和选课工具，数据来自Handbook和Monash官网',
    placeholder: 'FIT2102、特殊考虑、census date',
    popular: '试试搜',
    unitsTitle: '各学院的课程',
    exam: '有考试',
    noExam: '没列考试',
    mamo: '马莫百科最近的文章',
    allPosts: '全部文章',
    parentsTitle: '家长想先了解什么',
    parentsNote: '一年多少钱、排名第几、孩子的分数能申请哪些专业，三个问题一页看完',
    parentsButton: '进入家长入口',
    systemsNote: '打开官方网站'
  }
}
const c = computed(() => (zh.value ? COPY.zh : COPY.en))

const { pick } = useSiteTools()
const tiles = computed(() => [
  ...pick('courses', 'units', 'electives', 'plan').map(tool => ({ ...tool, tint: 'butter' })),
  ...pick('dates', 'guides', 'marks', 'mamo').map(tool => ({ ...tool, tint: 'pink' }))
])
const moreTools = computed(() => [
  ...pick('tree', 'compare').map(tool => ({ ...tool, tint: 'butter' })),
  ...pick('graduation').map(tool => ({ ...tool, tint: 'pink' })),
  ...pick('fees', 'exchange').map(tool => ({ ...tool, tint: 'peach' })),
  ...pick(cnReadonly.value ? 'about' : 'community').map(tool => ({ ...tool, tint: 'sky' }))
])
const kitQuestions = computed(() => zh.value
  ? ['这周我有什么要交的？', '回归分析在讲义第几页？', '作业2怎么评分？']
  : ['What is due this week?', 'Which page covers regression?', 'How is Assignment 2 marked?'])
const openTools = () => window.dispatchEvent(new Event('monashhub:open-tools'))

const posts = MAMO_POSTS.slice(0, 3)

// --- the reader's own data, once /school has some ---------------------------
const zone = computed(() => (campus.value === 'australia' ? 'Australia/Melbourne' : 'Asia/Kuala_Lumpur'))
const { reads, wes, classes, tasks, attendance } = useSchool(zone)
const cgpa = useWesCgpa(wes)
const openedAt = ref(0)
onMounted(() => { openedAt.value = Date.now() })
const when = (at: number) => new Intl.DateTimeFormat(zh.value ? 'zh-CN' : 'en-GB', {
  timeZone: zone.value, month: 'short', day: 'numeric', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
}).format(at)
const nextClass = computed(() => classes.value.find(item => item.end > openedAt.value))
const todo = computed(() => tasks.value.filter(item => item.kind === 'due' && item.state === 'open' && item.at > openedAt.value))
/** What a school system says about the reader, in place of its usual hint. */
function mine(name: string): string {
  if (name === 'WES') return wes.value.averages[0]?.wam ? `WAM ${wes.value.averages[0].wam}` : ''
  if (name === 'Allocate+') return nextClass.value ? $t('school.nClass', { what: `${nextClass.value.code} ${when(nextClass.value.start)}` }) : ''
  if (name === 'Moodle' && reads.value.moodle?.at) {
    const count = todo.value.filter(item => !isOnTrack(item)).length
    return count ? $t('school.nTodo', { count }) : $t('school.allDone')
  }
  if (name === 'Attendance' && reads.value.attend?.at) {
    const open = toFill(attendance.value, openedAt.value).length
    const rate = mainTerm(attendance.value.terms)?.rate
    return open ? $t('school.nCodes', { count: open }) : rate ? $t('school.rate', { rate }) : ''
  }
  return ''
}

const systems = computed(() =>
  campus.value === 'malaysia' ? MONASH_SYSTEMS : MONASH_SYSTEMS.filter(s => s.appliesTo === 'all')
)

// The mainland site says who runs it and what the paid services are.
const operatorCards = computed(() => [
  ...(showConsulting.value ? [{
    to: '/exchange',
    icon: 'repeat',
    title: zh.value ? '国际交换与留学咨询服务' : 'Exchange and consulting services',
    note: zh.value
      ? '交换咨询（¥500）、GIP澳洲交换（¥3,990）、国际学期交换（¥3,990/¥4,990）、学分减免评估与申诉、校内转专业与转澳规划'
      : 'Exchange packages, credit exemption assessments and appeals, internal and Australia campus transfers'
  }] : []),
  {
    to: '/parents',
    icon: 'heart',
    title: zh.value ? '家长参考与入学咨询' : 'Parents and admissions',
    note: zh.value
      ? '学校概况、世界排名、中留服学位认证、高考/A-Level/IB录取线、语言要求、预算奖学金与安全说明'
      : 'Rankings, degree recognition, entry scores, English tests, budgets and campus safety'
  },
  {
    to: '/about',
    icon: 'building',
    title: zh.value ? '公司介绍与经营范围' : 'About the operator',
    note: zh.value
      ? '工商经营范围、安全隔离措施、非官方声明与联系方式'
      : 'Business scope, read-only controls, disclaimer and contact details'
  }
])

const exampleTerms = computed(() => [
  { query: 'C2001', text: 'C2001', code: true },
  { query: 'FIT2102', text: 'FIT2102', code: true },
  { query: 'Special consideration', text: zh.value ? '特殊考虑' : 'Special consideration' },
  { query: 'WAM', text: 'WAM/GPA' },
  { query: 'Student visa', text: zh.value ? '学生签证' : 'Student visa' },
  { query: 'Exchange', text: zh.value ? '交换' : 'Exchange' }
])
// Three real terms read as a list; one or two read as an oddity.
const liveTerms = computed(() => searchedTerms.value.length >= 3)
const popularTerms = computed(() =>
  liveTerms.value
    ? searchedTerms.value.slice(0, 6).map(label => ({ query: label, text: label, code: CODE.test(label) }))
    : exampleTerms.value
)
const popularLabel = computed(() => (liveTerms.value ? $t('home.searchedLately') : c.value.popular))

function search(value: string) {
  if (value) navigateTo({ path: '/search', query: { q: value } })
}

useSeoMeta({
  title: () => (
    cnReadonly.value
      ? (zh.value
        ? 'Monash Hub | Handbook、官方指南与实用工具'
        : 'Monash Hub | Handbook, official guides and planning tools')
      : $t('home.title')
  ),
  description: () => c.value.description,
  ogTitle: 'Monash Hub',
  ogDescription: () => c.value.description,
  ogUrl: config.public.siteUrl
})
useHead({ link: [{ rel: 'canonical', href: config.public.siteUrl }] })
</script>

<template>
  <div class="container">
    <p v-if="$route.query.closed" class="closed-note small" role="status">
      {{ $t('profile.close.done') }}
    </p>

    <section class="hero">
      <div class="hero-main">
        <h1>{{ c.hero }}</h1>
        <p class="lead">{{ c.lead }}</p>
        <SearchInput v-model="query" big :placeholder="c.placeholder" @submit="search" />
        <p class="often">
          <span>{{ popularLabel }}</span>
          <button v-for="term in popularTerms" :key="term.query" type="button" class="chip-link" @click="search(term.query)">
            {{ term.text }}
          </button>
        </p>
        <HomeMine class="mine" :results="wes.averages[0]" :cgpa="campus === 'malaysia' ? cgpa : ''" :malaysia="campus === 'malaysia'" />
      </div>
      <KeyDatesCard v-model:campus="campus" :data="dates" class="hero-dates" />
    </section>

    <HomeSchool class="school" :next="nextClass" :due="todo[0]" :when="when" />

    <nav class="g g--4 tiles" :aria-label="$t('nav.tools')">
      <NuxtLink v-for="(tool, i) in tiles" :key="tool.to" :to="tool.to" class="row-card rise" :style="{ '--i': i }">
        <span class="ico" :class="`ico--${tool.tint}`"><PlanIcon :name="tool.icon" :size="22" /></span>
        <span class="grow"><b>{{ tool.label }}</b><small>{{ $t(`tools.hint.${tool.key}`) }}</small></span>
      </NuxtLink>
    </nav>

    <section aria-labelledby="free-tools-title">
      <div class="sec-line">
        <h2 id="free-tools-title">{{ $t('tools.group.free') }}</h2>
        <span class="free-links">
          <NuxtLink to="/tools">{{ $t('tools.intro') }}</NuxtLink>
          <a :href="docsUrl('', zh)" target="_blank" rel="noopener external">docs.sxwen.com</a>
        </span>
      </div>
      <div class="g free">
        <NuxtLink
          v-for="(tool, i) in STUDY_TOOLS"
          :key="tool.slug"
          :to="`/tools/${tool.slug}`"
          class="blk free-tool rise"
          :class="[`blk--${tool.tint}`, { 'free-tool--big': !i }]"
          :style="{ '--i': i }"
        >
          <span class="free-text">
            <span class="ico free-ico"><PlanIcon :name="tool.icon" :size="22" /></span>
            <b>{{ zh ? tool.name.zh : tool.name.en }}</b>
            <span class="blk-note">{{ zh ? tool.hint.zh : tool.hint.en }}</span>
          </span>
          <span v-if="!i" class="bubbles" aria-hidden="true">
            <span v-for="(line, n) in kitQuestions" :key="line" class="pop" :style="{ animationDelay: `${0.3 + n * 0.14}s` }">{{ line }}</span>
          </span>
        </NuxtLink>
      </div>
    </section>

    <section aria-labelledby="more-title">
      <div class="sec-line">
        <h2 id="more-title">{{ $t('tools.more') }}</h2>
        <button type="button" class="link-btn" @click="openTools">{{ $t('tools.all') }}</button>
      </div>
      <div class="g g--3 g--pair">
        <NuxtLink v-for="tool in moreTools" :key="tool.to" :to="tool.to" class="row-card">
          <span class="ico" :class="`ico--${tool.tint}`"><PlanIcon :name="tool.icon" :size="22" /></span>
          <span class="grow"><b>{{ tool.label }}</b><small>{{ $t(`tools.hint.${tool.key}`) }}</small></span>
        </NuxtLink>
      </div>
    </section>

    <NotificationPanel v-if="!cnReadonly" class="notifications" />

    <section class="blk blk--butter blk--hero parents" aria-labelledby="parents-title">
      <div>
        <h2 id="parents-title">{{ c.parentsTitle }}</h2>
        <p class="blk-note">{{ c.parentsNote }}</p>
        <NuxtLink to="/parents" class="btn btn--ink">{{ c.parentsButton }}</NuxtLink>
      </div>
      <ArtHouse class="house" />
    </section>

    <section aria-labelledby="mamo-title">
      <div class="sec-line">
        <h2 id="mamo-title">{{ c.mamo }}</h2>
        <NuxtLink to="/mamo">{{ c.allPosts }}</NuxtLink>
      </div>
      <div class="g g--3 posts">
        <MamoPostCard v-for="post in posts" :key="post.title" :post="post" />
      </div>
      <MamoFollow class="follow" />
    </section>

    <div class="g g--2 g--stack pair" :class="{ 'pair--one': !seasonGuides.length }">
      <section v-if="seasonGuides.length" aria-labelledby="season-title">
        <div class="sec-line">
          <h2 id="season-title">{{ $t(`home.season.${season}`) }}</h2>
          <NuxtLink to="/guides">{{ $t('home.allGuides') }}</NuxtLink>
        </div>
        <ul class="rows">
          <li v-for="page in seasonGuides" :key="page.slug">
            <NuxtLink :to="`/guides/${page.slug}`"><span class="grow">{{ page.title }}</span><PlanIcon name="chevron" :size="18" /></NuxtLink>
          </li>
        </ul>
      </section>

      <section aria-labelledby="systems-title">
        <div class="sec-line">
          <h2 id="systems-title">{{ $t('home.systems') }}</h2>
          <span>{{ c.systemsNote }}</span>
          <NuxtLink v-if="!cnReadonly" to="/school">{{ $t('school.toSync') }}</NuxtLink>
        </div>
        <div class="g systems">
          <a v-for="s in systems" :key="s.url" :href="s.url" class="row-card" target="_blank" rel="noopener external">
            <span class="grow"><b>{{ s.label ? (zh ? s.label.zh : s.label.en) : s.name }}</b><small v-if="s.hint">{{ mine(s.name) || (zh ? s.hint.zh : s.hint.en) }}</small></span>
            <PlanIcon name="external" :size="17" />
          </a>
        </div>
      </section>
    </div>

    <section v-if="cnReadonly" aria-labelledby="operator-title">
      <div class="sec-line">
        <h2 id="operator-title">{{ zh ? '服务与运营主体' : 'Services and operator' }}</h2>
      </div>
      <div class="g g--3">
        <NuxtLink v-for="card in operatorCards" :key="card.to" :to="card.to" class="blk tool">
          <b class="blk-title">{{ card.title }}</b>
          <span class="blk-note">{{ card.note }}</span>
        </NuxtLink>
      </div>
      <p class="operator-note">
        {{
          zh
            ? `本国内站由${siteOperator}运营，非莫纳什大学官方网站。只供查看：不能注册登录、不能发帖、不收款，也不收集个人进度。咨询与签约在站外单独办理。`
            : `Run by ${siteOperator}, independent of Monash University. Read only: no accounts, posts or payments, and no personal progress is collected.`
        }}
      </p>
    </section>

    <section aria-labelledby="units-title">
      <div class="sec-line">
        <h2 id="units-title">{{ c.unitsTitle }}</h2>
        <NuxtLink to="/units">{{ $t('home.allUnits') }}</NuxtLink>
      </div>
      <ul v-if="unitRows.length" class="rows units">
        <li v-for="{ unit, area } in unitRows" :key="unit.unit_code">
          <div class="row">
            <NuxtLink :to="withYear(`/units/${unit.unit_code}`)" class="unit">
              <span class="code">{{ unit.unit_code }}</span>
              <span class="grow">{{ unit.title }}</span>
              <small>{{ unitFacts(unit) }}</small>
            </NuxtLink>
            <NuxtLink
              :to="{ path: '/units', query: { faculty: unit.faculty_raw } }"
              class="area"
              :title="$t('home.facultyUnits', { faculty: unit.faculty || area })"
            >{{ area }}</NuxtLink>
            <UnitDots :offerings="unit.offerings" />
            <span class="exam">
              <span v-if="unit.has_exam === true" class="pill pill--warn">{{ c.exam }}</span>
              <span v-else-if="unit.has_exam === false" class="pill pill--ok">{{ c.noExam }}</span>
            </span>
          </div>
        </li>
      </ul>
      <EmptyState v-else :title="$t('home.noUnits')" :hint="$t('home.noUnitsHint')" />
    </section>
  </div>
</template>

<style scoped>
.closed-note {
  margin: 0 0 var(--s4); padding: var(--s3) var(--s4);
  border-radius: var(--radius-sm); background: var(--success-bg); color: var(--success);
}

.hero { display: grid; grid-template-columns: minmax(0, 1.12fr) minmax(0, 0.88fr); gap: 28px; }
.hero-main { display: flex; flex-direction: column; }
.hero h1 { margin: 0 0 8px; }
.often { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); margin: 14px 0 22px; }
.often > span { margin-right: 2px; color: var(--muted); font-size: var(--text-sm); }
.mine { margin-top: auto; }
.tiles, .school { margin-top: 20px; }
.notifications { margin-top: var(--s6); }

.free-links { display: flex; gap: var(--s4); }
.free-links a { display: inline-flex; align-items: center; min-height: 32px; }
.free { grid-template-columns: minmax(0, 2.1fr) repeat(3, minmax(0, 1fr)); }
.free-tool { display: flex; min-height: 184px; }
.free-text { display: flex; flex: 1; flex-direction: column; min-width: 0; }
.free-text b { margin-top: auto; padding-top: 14px; font-size: var(--text-block); line-height: 1.4; }
.free-ico { background: var(--veil); color: var(--text); }
.free-tool--big { gap: var(--s4); }
.free-tool--big b { font-size: clamp(1.5rem, 1.2rem + 1vw, 1.875rem); }
.bubbles { display: flex; flex: none; flex-direction: column; align-items: flex-end; justify-content: center; gap: 9px; }
.bubbles > span { padding: 9px 15px; border-radius: 18px 18px 5px 18px; background: var(--ink); color: var(--text-inverse); font-size: var(--text-sm); font-weight: 600; white-space: nowrap; }
.bubbles > span:nth-child(2) { margin-right: 22px; background: var(--surface); color: var(--text); }

.parents { display: flex; align-items: center; justify-content: space-between; gap: var(--s5); margin-top: var(--s5); }
.parents .btn { margin-top: var(--s4); }
.parents h2 { margin-bottom: 6px; }
.house { flex: none; width: 170px; margin-right: 12px; }

.follow { margin-top: 18px; }

.pair { gap: 28px; align-items: start; }
.pair--one { grid-template-columns: minmax(0, 1fr); }
.systems { grid-template-columns: 1fr 1fr; }
.pair--one .systems { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.tool { padding: 18px; }
.operator-note { margin: 14px 0 0; color: var(--muted); font-size: var(--text-sm); }

.unit { display: flex; flex: 1; align-items: center; gap: var(--s4); min-width: 0; min-height: 44px; color: var(--text); }
.unit:hover { color: var(--brand); text-decoration: none; }
.units .row { padding-block: 5px; }
.code { flex: none; width: 88px; color: var(--brand); font-weight: 700; }
.unit small, .area { flex: none; color: var(--muted); font-size: var(--text-sm); }
.exam { flex: none; width: 92px; text-align: right; }
html[lang='en'] .exam { width: 124px; }

@media (max-width: 960px) {
  .free { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .free-tool { min-height: 156px; }
  .free-tool--big { grid-column: 1 / -1; }
  .unit small { display: none; }
  .posts { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .pair { grid-template-columns: minmax(0, 1fr); gap: 0; }
  .pair--one .systems { grid-template-columns: 1fr 1fr; }
}
/* On a phone the date comes before the reader's own cards. */
@media (max-width: 700px) {
  .hero { grid-template-columns: minmax(0, 1fr); gap: 0; }
  .hero-main { display: contents; }
  .hero-dates { order: 1; margin-bottom: 10px; }
  .mine { order: 2; margin-top: 0; }
  .often { flex-wrap: nowrap; margin: 12px -16px 14px; padding: 0 16px; overflow-x: auto; scrollbar-width: none; }
  .often > * { flex: none; }
  .tiles, .school { margin-top: 10px; }
  .free { grid-template-columns: minmax(0, 1fr); }
  .free-tool { min-height: 0; }
  .free-tool:not(.free-tool--big) .free-text { display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; column-gap: 14px; }
  .free-tool:not(.free-tool--big) .ico { grid-row: 1 / 3; }
  .free-tool:not(.free-tool--big) b { margin: 0; padding: 0; }
  .free-tool--big { flex-direction: column; }
  .bubbles { align-items: flex-start; }
  .bubbles > span:nth-child(2) { margin: 0 0 0 22px; }
  .house { display: none; }
  .posts { grid-template-columns: minmax(0, 1fr); gap: 20px; }
  .code { width: 84px; }
  .area, .exam { display: none; }
  .unit { gap: 10px; }
}
</style>
