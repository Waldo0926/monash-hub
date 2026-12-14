<script setup lang="ts">
/**
 * Home: a search box and eight entries, with the next dates at the student's
 * campus and the systems people log into beside them. Under that, the guides
 * for this part of the semester, the 马莫百科 block, and one unit per faculty.
 *
 * For a signed-in reader it also carries the notification list, because the
 * point of being told your question was answered is that you see it without
 * going looking for it.
 *
 * The campus switch (Malaysia / Australia) drives the key dates, the season
 * guides, the systems and the example units. The Handbook has different units
 * at each campus - Business at Malaysia is ACW/MKW, at Clayton ACC/MKC - so one
 * list could not be right for both.
 */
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

// The dates use the same path as KeyDatesCard, so both read one fetch.
const DATES_LISTED = 5
const DATES_FETCH_LIMIT = Math.max(8, DATES_LISTED + 4)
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
    return [{ unit, area: locale.value === 'zh' ? area.zh : area.en }]
  })
})

const PERIOD_ORDER = ['S1', 'S2', 'SA', 'SB', 'W', 'OCT', 'FY']
function periodsHere(unit: any): string[] {
  const shorts = unit.offerings
    .filter((o: any) => atCampus(o.campus_raw))
    .map((o: any) => o.short)
    .filter((s: string | null) => s && /^[A-Z]{1,3}\d{0,2}$/.test(s))
  const rank = (s: string) => (PERIOD_ORDER.includes(s) ? PERIOD_ORDER.indexOf(s) : PERIOD_ORDER.length)
  return [...new Set<string>(shorts)].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b))
}

const COPY = {
  en: {
    hero: 'Find units, check policies, plan your degree',
    description: 'Monash units, degrees, official guides and planning tools, read from the Handbook and monash.edu.',
    placeholder: 'FIT2004, special consideration, census date…',
    popular: 'Try',
    unitsTitle: 'Units across the faculties',
    electives: 'Find an elective →',
    exam: 'exam',
    noExam: 'no exam',
    cp: 'cp',
    assessments: 'assessments'
  },
  zh: {
    hero: '查课程、查政策、排选课',
    description: 'Monash的课程、学位、官方指南和选课工具，数据来自Handbook和Monash官网',
    placeholder: 'FIT2004、特殊考虑、census date…',
    popular: '试试搜',
    unitsTitle: '各学院的课程',
    electives: '找选修课 →',
    exam: '有考试',
    noExam: '无考试',
    cp: '学分',
    assessments: '项考核'
  }
}
const c = computed(() => (locale.value === 'zh' ? COPY.zh : COPY.en))

const entries = computed(() => [
  { to: '/units', key: 'units', icon: 'book' },
  { to: '/courses', key: 'courses', icon: 'degree' },
  { to: '/plan', key: 'plan', icon: 'columns' },
  { to: '/tree', key: 'tree', icon: 'tree' },
  { to: '/electives', key: 'electives', icon: 'search' },
  { to: '/marks', key: 'marks', icon: 'percent' },
  { to: '/guides', key: 'guides', icon: 'page' },
  { to: '/fees', key: 'fees', icon: 'calendar' },
  cnReadonly.value
    ? { to: '/mamo', key: 'mamo', icon: 'pin' }
    : { to: '/community', key: 'community', icon: 'chat' }
])

// One phrase per line under each entry title.
/** A shorter name for the four-across phone grid, where "WAM/GPA计算" wraps mid-word. */
const entryLabel = (key: string) => $t(`nav.${key}`)
const shortLabel = (key: string) => {
  if (key === 'electives') return locale.value === 'zh' ? '选修课' : 'Electives'
  const text = $t(`nav.short.${key}`)
  return text === `nav.short.${key}` ? null : text
}
const hintSummary = (key: string) => {
  if (cnReadonly.value && key === 'marks') {
    return locale.value === 'zh' ? '输成绩、粘贴WES算分' : 'Type marks or paste WES'
  }
  const lines = $t(`home.toolHint.${key}`).split(/[、，]|, /).map(l => l.trim()).filter(Boolean)
  return lines.slice(0, 2).join(locale.value === 'zh' ? ' · ' : ' · ')
}

const systems = computed(() =>
  campus.value === 'malaysia' ? MONASH_SYSTEMS : MONASH_SYSTEMS.filter(s => s.appliesTo === 'all')
)

const freeTools = computed(() => {
  const isZh = locale.value === 'zh'
  const base = isZh ? 'https://docs.secureview.tech/zh-cn/' : 'https://docs.secureview.tech/'
  return {
    heading: isZh ? '免费学习工具 · 开源' : 'Free open-source tools',
    allLabel: 'docs.secureview.tech',
    allUrl: base,
    items: [
      {
        name: 'Study Kit',
        tag: isZh ? 'AI学习助手' : 'AI Study Kit',
        hint: isZh ? 'AI读Moodle、Ed与截止日期' : 'Read Moodle, Ed & deadlines',
        url: `${base}study-kit/`
      },
      {
        name: isZh ? '签到助手' : 'Attendance Helper',
        tag: isZh ? 'Chrome扩展' : 'Chrome Ext',
        hint: isZh ? '识别签到码，确认后再提交' : 'Detect codes, confirm to submit',
        url: `${base}attendance/`
      },
      {
        name: 'Ed Web',
        tag: isZh ? '论坛阅读器' : 'Ed Reader',
        hint: isZh ? '清爽浏览和搜索Ed答疑帖' : 'Cleaner Ed forum reader',
        url: `${base}ed-web/`
      },
      {
        name: isZh ? '公众号问答机器人' : 'WeChat Q&A Bot',
        tag: isZh ? '微信内直达' : 'In WeChat',
        hint: isZh ? '马莫百科发消息查政策签证' : 'Ask policy & visa in WeChat',
        url: `${base}wechat-bot/`
      }
    ]
  }
})

const exampleTerms = computed(() => [
  { query: 'C2001', text: 'C2001', code: true },
  { query: 'FIT2102', text: 'FIT2102', code: true },
  { query: 'Special consideration', text: locale.value === 'zh' ? '特殊考虑' : 'Special consideration' },
  { query: 'WAM', text: 'WAM/GPA' },
  { query: 'Student visa', text: locale.value === 'zh' ? '学生签证' : 'Student visa' },
  { query: 'Exchange', text: locale.value === 'zh' ? '交换' : 'Exchange' }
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
      ? (locale.value === 'zh'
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
        <SearchInput v-model="query" big autofocus :placeholder="c.placeholder" @submit="search" />
        <p class="often tiny">
          <span class="muted">{{ popularLabel }}</span>
          <button
            v-for="term in popularTerms"
            :key="term.query"
            class="term"
            :class="{ mono: term.code }"
            @click="search(term.query)"
          >
            {{ term.text }}
          </button>
        </p>
        <nav class="tools" :aria-label="$t('nav.tools')">
          <NuxtLink v-for="item in entries" :key="item.to" :to="item.to" class="tool">
            <span class="tool-icon"><PlanIcon :name="item.icon" :size="20" /></span>
            <span class="tool-text">
              <b v-if="shortLabel(item.key)">
                <span class="label-full">{{ entryLabel(item.key) }}</span>
                <span class="label-short">{{ shortLabel(item.key) }}</span>
              </b>
              <b v-else>{{ entryLabel(item.key) }}</b>
              <span class="tool-hint">{{ hintSummary(item.key) }}</span>
            </span>
          </NuxtLink>
        </nav>
      </div>
      <div class="hero-side">
        <KeyDatesCard v-model:campus="campus" :show-sources="false" :listed="DATES_LISTED" />
      </div>
    </section>

    <section class="systems-box" aria-labelledby="systems-title">
      <h2 id="systems-title">{{ $t('home.systems') }}</h2>
      <ul class="systems">
        <li v-for="s in systems" :key="s.url">
          <a :href="s.url" target="_blank" rel="noopener external">
            <span class="sys-head">{{ s.name }}<PlanIcon name="external" :size="13" /></span>
            <span v-if="s.hint" class="sys-hint tiny muted">{{ locale === 'zh' ? s.hint.zh : s.hint.en }}</span>
          </a>
        </li>
      </ul>
    </section>

    <section class="systems-box free-tools-box" aria-labelledby="free-tools-title">
      <div class="box-head">
        <h2 id="free-tools-title">{{ freeTools.heading }}</h2>
        <a :href="freeTools.allUrl" target="_blank" rel="noopener external" class="more small free-tools-all">
          {{ freeTools.allLabel }}<PlanIcon name="external" :size="13" />
        </a>
      </div>
      <ul class="systems free-tools">
        <li v-for="t in freeTools.items" :key="t.url">
          <a :href="t.url" target="_blank" rel="noopener external">
            <span class="sys-head">
              <span class="free-tool-title">{{ t.name }}</span>
              <span class="free-tool-tag">{{ t.tag }}</span>
            </span>
            <span class="sys-hint tiny muted">{{ t.hint }}</span>
          </a>
        </li>
      </ul>
    </section>

    <NotificationPanel v-if="!cnReadonly" class="notifications" />

    <section v-if="seasonGuides.length" class="sec sec--season" aria-labelledby="season-title">
      <div class="sec-head">
        <h2 id="season-title">{{ $t(`home.season.${season}`) }}</h2>
        <NuxtLink to="/guides" class="more small">{{ $t('home.allGuides') }}</NuxtLink>
      </div>
      <ul class="guides">
        <li v-for="page in seasonGuides" :key="page.slug">
          <NuxtLink :to="`/guides/${page.slug}`">
            <span class="gt">{{ page.title }}</span>
            <span class="gm tiny muted">{{ $t(`category.${page.category}`) }}</span>
          </NuxtLink>
        </li>
      </ul>
    </section>

    <MamoIntro class="mamo-block" />

    <section v-if="cnReadonly" class="systems-box enterprise-box" aria-labelledby="enterprise-title">
      <div class="box-head">
        <h2 id="enterprise-title">
          {{ locale === 'zh' ? `${siteOperator} · 服务与合规展示` : `${siteOperator} · Services & Portal` }}
        </h2>
        <NuxtLink to="/about" class="more small">
          {{ locale === 'zh' ? '公司介绍与经营范围 →' : 'About operator →' }}
        </NuxtLink>
      </div>
      <p class="tiny muted enterprise-note">
        {{
          locale === 'zh'
            ? '本国内站由星创途（厦门）教育咨询有限公司运营（非莫纳什大学官方网站），保持纯只读展示：无注册登录、无社区发帖、无在线支付或个人进度收集，实际咨询与签约通过独立业务渠道办理。'
            : 'Operated by Xingchuang (Xiamen) Education Consulting Co., Ltd. (independent of Monash University) in strict read-only mode with no accounts, uploads, online payments or tracking.'
        }}
      </p>
      <div class="enterprise-grid">
        <NuxtLink v-if="showConsulting" to="/exchange" class="enterprise-card">
          <strong>{{ locale === 'zh' ? '国际交换与留学咨询服务' : 'Exchange & Consulting Services' }}</strong>
          <span class="tiny muted">
            {{
              locale === 'zh'
                ? '交换咨询（¥500）、GIP澳洲交换（¥3,990）、国际学期交换（¥3,990/¥4,990）、学分减免评估与申诉、校内转专业与转澳规划'
                : 'Exchange packages, credit exemption assessments & appeals, internal and Australia campus transfers'
            }}
          </span>
        </NuxtLink>
        <NuxtLink to="/parents" class="enterprise-card">
          <strong>{{ locale === 'zh' ? '家长参考与入学咨询' : 'Parents Reference & Admissions' }}</strong>
          <span class="tiny muted">
            {{
              locale === 'zh'
                ? '学校概况、世界排名、中留服学位认证、高考/A-Level/IB录取线、语言要求、预算奖学金与安全说明'
                : 'Rankings, degree recognition, entry thresholds, English tests, budgets and campus safety'
            }}
          </span>
        </NuxtLink>
        <NuxtLink to="/about" class="enterprise-card">
          <strong>{{ locale === 'zh' ? '企业门户与合规声明' : 'Company Profile & Compliance' }}</strong>
          <span class="tiny muted">
            {{
              locale === 'zh'
                ? '星创途（厦门）教育咨询有限公司工商经营范围、安全隔离措施、非官方声明与联系方式'
                : 'Business scope, read-only isolation controls, platform disclaimer and contact channels'
            }}
          </span>
        </NuxtLink>
      </div>
    </section>

    <section class="sec" aria-labelledby="units-title">
      <div class="sec-head">
        <h2 id="units-title">{{ c.unitsTitle }}</h2>
        <span class="more-links">
          <NuxtLink to="/electives" class="more small">{{ c.electives }}</NuxtLink>
          <NuxtLink to="/units" class="more small">{{ $t('home.allUnits') }}</NuxtLink>
        </span>
      </div>
      <ul v-if="unitRows.length" class="units">
        <li v-for="{ unit, area } in unitRows" :key="unit.unit_code" class="unit">
          <NuxtLink
            :to="{ path: '/units', query: { faculty: unit.faculty_raw } }"
            class="area small"
            :title="$t('home.facultyUnits', { faculty: unit.faculty || area })"
          >
            {{ area }}
          </NuxtLink>
          <NuxtLink :to="withYear(`/units/${unit.unit_code}`)" class="unit-link">
            <span class="code mono">{{ unit.unit_code }}</span>
            <span class="title">{{ unit.title }}</span>
            <span class="periods">
              <span v-for="p in periodsHere(unit)" :key="p" class="tag mono">{{ p }}</span>
            </span>
            <span class="meta tiny muted">
              {{ unit.credit_points }} {{ c.cp }} · {{ unit.assessment_count }} {{ c.assessments }}
              <template v-if="unit.has_exam === true"> · <b>{{ c.exam }}</b></template>
              <template v-else-if="unit.has_exam === false"> · {{ c.noExam }}</template>
            </span>
          </NuxtLink>
        </li>
      </ul>
      <EmptyState v-else :title="$t('home.noUnits')" :hint="$t('home.noUnitsHint')" />
    </section>
  </div>
</template>

<style scoped>
.closed-note {
  margin: var(--s4) 0 0; padding: var(--s3) var(--s4);
  border-radius: var(--radius-sm); background: var(--success-bg); color: var(--success);
}

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr);
  gap: clamp(24px, 3.5vw, 52px);
  align-items: stretch;
  padding-block: var(--s4) var(--s5);
}
.hero-main { display: flex; flex-direction: column; }
.hero h1 {
  margin: 0 0 var(--s4);
  font-size: clamp(1.85rem, 1.25rem + 2vw, 2.65rem);
  line-height: 1.15;
  letter-spacing: -0.025em;
}
.often { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s1) var(--s4); margin: var(--s3) 0 0; font-size: var(--text-xs); }
.term {
  padding: 0;
  border: 0;
  border-bottom: 1px solid var(--border-strong);
  background: none;
  color: var(--muted);
  font: inherit;
  font-size: var(--text-sm);
  cursor: pointer;
  transition: color 0.15s var(--ease-out), border-color 0.15s var(--ease-out);
}
.term:hover { color: var(--brand); border-color: var(--brand); }

.notifications { margin-bottom: var(--s6); }

.sec { padding-block: var(--s6) var(--s7); border-top: 1px solid var(--border); }
.sec:last-child { padding-bottom: 0; }
.sec--season { padding-top: var(--s4); border-top: 0; }
.sec h2 { margin: 0 0 var(--s4); }
.sec-head { display: flex; align-items: baseline; justify-content: space-between; gap: var(--s4); flex-wrap: wrap; margin-bottom: var(--s4); }
.sec-head h2 { margin: 0; }
.more { color: var(--brand); white-space: nowrap; }
.more-links { display: inline-flex; flex-wrap: wrap; gap: var(--s4); }

/* 3x3 entry tiles stretch cleanly to align flush with the KeyDatesCard beside them. */
.tools {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  grid-auto-rows: 1fr;
  flex: 1;
  gap: var(--s3);
  margin-top: var(--s5);
}
.tool {
  display: flex;
  align-items: center;
  gap: var(--s3);
  padding: var(--s4);
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid transparent;
  color: inherit;
  transition: background-color 0.16s var(--ease-out), border-color 0.16s var(--ease-out);
}
.tool:hover { background: var(--blue-50); border-color: var(--border); text-decoration: none; }
.tool:hover b { color: var(--brand-700); }
.tool-icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: var(--surface);
  color: var(--brand);
  box-shadow: var(--shadow-sm), 0 0 0 1px var(--border);
}
.tool-text { display: grid; gap: 3px; min-width: 0; }
.tool b { font-size: var(--text-sm); font-weight: 600; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.label-short { display: none; }
.tool-hint {
  color: var(--muted);
  font-size: var(--text-xs);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.guides { margin: 0; padding: 0; list-style: none; border-top: 1px solid var(--ink); }
.guides li { border-bottom: 1px solid var(--border); }
.guides a { display: flex; align-items: baseline; justify-content: space-between; gap: var(--s4); padding: var(--s3) 0; color: inherit; }
.guides a:hover { text-decoration: none; }
.guides a:hover .gt { color: var(--brand); }
.gt { font-weight: 500; }
.gm { white-space: nowrap; }

.hero-side { display: flex; flex-direction: column; }
.hero-side :deep(.dates) { flex: 1; display: flex; flex-direction: column; }
.hero-side :deep(.dates .all) { margin-top: auto; padding-top: var(--s2); }
.systems-box {
  margin: 0 0 var(--s5);
  padding: var(--s4) var(--s5);
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--surface);
}
.systems-box h2 { margin: 0 0 var(--s3); font-family: var(--font); font-size: var(--text-body); font-weight: 600; }
.box-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--s3);
  flex-wrap: wrap;
  margin-bottom: var(--s3);
}
.box-head h2 { margin: 0; }
.free-tools-all {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.free-tool-title {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.free-tool-tag {
  flex: none;
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--blue-50);
  color: var(--brand-700);
  font-size: 11px;
  font-weight: 500;
  line-height: 1.45;
  white-space: nowrap;
}
.systems {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--s3);
  margin: 0;
  padding: 0;
  list-style: none;
}
.systems a {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 2px;
  min-height: 0;
  padding: 10px 14px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface-2);
  color: var(--text);
  font-size: var(--text-sm);
  transition: background-color 0.16s var(--ease-out), border-color 0.16s var(--ease-out), color 0.16s var(--ease-out);
}
.systems a:hover {
  background: var(--blue-50);
  border-color: var(--brand);
  color: var(--brand);
  text-decoration: none;
}
.sys-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  font-weight: 600;
}
.sys-hint {
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.systems a .icon { color: var(--muted-2); flex: none; }

.mamo-block { margin-bottom: var(--s7); }

.enterprise-box {
  margin-bottom: var(--s6);
  border-color: var(--blue-100);
  background: linear-gradient(135deg, var(--blue-50), var(--surface) 72%);
}
.enterprise-note { margin: var(--s2) 0 var(--s4); line-height: 1.65; }
.enterprise-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--s3);
}
.enterprise-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: var(--s4);
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  box-shadow: var(--shadow-sm);
  color: inherit;
  transition: border-color 0.16s var(--ease-out), box-shadow 0.16s var(--ease-out), transform 0.16s var(--ease-out);
}
.enterprise-card:hover {
  border-color: var(--brand);
  box-shadow: var(--shadow);
  transform: translateY(-2px);
  text-decoration: none;
}
.enterprise-card strong { font-size: var(--text-sm); color: var(--brand-700); }
@media (max-width: 860px) {
  .enterprise-grid { grid-template-columns: 1fr; }
}

.units { margin: 0; padding: 0; list-style: none; border-top: 1px solid var(--ink); }
.unit {
  display: grid;
  grid-template-columns: 9em minmax(0, 1fr);
  gap: var(--s4);
  align-items: baseline;
  border-bottom: 1px solid var(--border);
}
.area { padding: 14px 0; color: var(--muted); }
.area:hover { color: var(--brand); }
.unit-link {
  display: grid;
  grid-template-columns: 6.5em minmax(0, 1fr) minmax(0, 9em) 14em;
  gap: var(--s4);
  align-items: baseline;
  padding: 14px 0;
  color: inherit;
}
.unit-link:hover { text-decoration: none; background: linear-gradient(90deg, var(--blue-50), transparent 70%); }
.unit-link:hover .title { color: var(--brand-700); }
.code { color: var(--brand-700); font-weight: 600; }
.title { font-weight: 500; }
.periods { display: flex; flex-wrap: wrap; gap: var(--s2); color: var(--brand-700); font-size: var(--text-xs); font-weight: 600; }
.tag { white-space: nowrap; }
.meta { text-align: right; font-variant-numeric: tabular-nums; }
.meta b { color: var(--soon); font-weight: 600; }

@media (max-width: 1040px) {
  .tools { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .unit-link { grid-template-columns: 6.5em minmax(0, 1fr) auto; }
  .meta { display: none; }
}
@media (max-width: 860px) {
  .hero { grid-template-columns: 1fr; }
  .tools { flex: none; grid-auto-rows: auto; gap: var(--s2); }
  .tool { padding: var(--s3) var(--s4); }
  .systems { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s2); }
}
@media (max-width: 560px) {
  .tools { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--s3) var(--s2); margin-top: var(--s4); }
  .tool {
    display: grid;
    justify-items: center;
    align-content: start;
    row-gap: 6px;
    padding: 0;
    border: 0;
    background: none;
    text-align: center;
  }
  .tool:hover { background: none; border: 0; }
  .tool-icon { width: 46px; height: 46px; border-radius: 14px; background: var(--surface-2); box-shadow: none; }
  .tool:hover .tool-icon { background: var(--blue-50); }
  .tool b { font-size: var(--text-xs); font-weight: 500; }
  .label-full { display: none; }
  .label-short { display: inline; }
  .tool-hint { display: none; }
  .unit { grid-template-columns: 1fr; gap: 0; }
  .area { padding: var(--s3) 0 0; }
  .unit-link { grid-template-columns: auto minmax(0, 1fr); gap: 2px var(--s3); padding-top: 2px; }
  .title { grid-column: 1 / -1; grid-row: 2; }
  .periods { grid-column: 2; grid-row: 1; justify-content: flex-end; }
  .guides a { flex-direction: column; gap: 2px; }
  .systems-box { padding: var(--s4); }
}
@media (prefers-reduced-motion: reduce) {
  .tool { transition: none; }
}
</style>
