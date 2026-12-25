<script setup lang="ts">
/**
 * Finding a free elective by what students ask about it: is there an exam,
 * does it need a prerequisite, is it taught at my campus.
 *
 * The four exam colours are the unit cards' own (utils/examStatus.ts), worked
 * out from the Handbook's assessment table. Below them, two switches for "no
 * prerequisite listed" and first-year units, then a dozen units of the chosen study level (undergraduate or postgraduate)
 * that fit, taking turns between faculties, and a link to all of them.
 *
 * Everything here is a Handbook filter, never a recommendation, and whether a
 * unit counts towards a degree is that degree's rule, so the page says both.
 * The campus is the home page's cookie; the rest is in the address.
 */
const config = useRuntimeConfig()
const route = useRoute()
const router = useRouter()
const { locale } = useLocale()
const { $t } = useNuxtApp()

const campus = useCookie<'malaysia' | 'australia'>('mh_home_campus', {
  default: () => 'malaysia',
  maxAge: 60 * 60 * 24 * 365,
  sameSite: 'lax',
  path: '/'
})
if (campus.value !== 'malaysia' && campus.value !== 'australia') campus.value = 'malaysia'

const COPY = {
  en: {
    title: 'Find an elective',
    lead: 'Filter units at your campus by exam and prerequisite.',
    switcher: 'Campus',
    campus: { malaysia: 'Malaysia', australia: 'Australia' },
    statusGroup: 'Exam',
    noPrereq: 'No prerequisite listed',
    level1: 'First year only',
    stage: { ug: 'Undergraduate', pg: 'Postgraduate' },
    stageGroup: 'Study level',
    found: '{n} units',
    scope: {
      ug: { malaysia: 'Undergraduate units at the Malaysia campus', australia: 'Undergraduate units at the Australian campuses' },
      pg: { malaysia: 'Postgraduate units at the Malaysia campus', australia: 'Postgraduate units at the Australian campuses' }
    },
    seeAll: 'See all {n}',
    openList: 'Open the unit list',
    empty: 'No unit at this campus fits all of this.',
    failed: 'These units could not be loaded. The full list may still work.',
    notesTitle: 'Before you enrol',
    notes: [
      'The colours come from the assessment items in the Handbook. "Not listed" means the Handbook does not list one, and the unit page has the details.',
      'Whether a unit counts as a free elective depends on your course. Check your course page or progression map, and ask your faculty when unsure.',
      'Open a unit to see when it runs at your campus and what students rated it.'
    ],
    course: 'Find your course',
    all: 'All units'
  },
  zh: {
    title: '找选修课',
    lead: '按有没有考试、要不要先修课，筛出你校区开的课',
    switcher: '校区',
    campus: { malaysia: '马来西亚', australia: '澳大利亚' },
    statusGroup: '考试',
    noPrereq: '无需先修课',
    level1: '只看一年级',
    stage: { ug: '本科', pg: '研究生' },
    stageGroup: '课程层级',
    found: '{n} 门',
    scope: {
      ug: { malaysia: '马来西亚校区的本科课', australia: '澳大利亚校区的本科课' },
      pg: { malaysia: '马来西亚校区的研究生课', australia: '澳大利亚校区的研究生课' }
    },
    seeAll: '查看全部 {n} 门',
    openList: '进课程列表',
    empty: '这个校区没有同时符合这些条件的课',
    failed: '课程暂时加载不出来，可以直接进课程列表看',
    notesTitle: '选课之前',
    notes: [
      '颜色是按Handbook的考核项目分的，“没列”只表示Handbook没写，具体以课程页面为准',
      '一门课能不能算自由选修学分，要看你自己的学位要求，先查学位页面或course progression map，拿不准就问学院',
      '点进课程可以看它在你的校区哪个学期开、同学打了多少分'
    ],
    course: '查我的学位',
    all: '全部课程'
  }
}
const c = computed(() => (locale.value === 'zh' ? COPY.zh : COPY.en))

const AUSTRALIA = ['Clayton', 'Caulfield', 'Peninsula', 'Parkville']
// Handbook levels: 1 to 4 are bachelor's units (4 is honours and the fourth year of engineering),
// 5 and 6 are coursework postgraduate. Level 0 (enabling) and 9 (research) are nobody's elective.
const LEVELS = { ug: ['Level 1', 'Level 2', 'Level 3', 'Level 4'], pg: ['Level 5', 'Level 6'] }
const SAMPLE = 12

const status = computed<ExamStatus>(() =>
  (EXAM_STATUSES as readonly string[]).includes(route.query.status as string) ? (route.query.status as ExamStatus) : 'none'
)
const noPrereq = computed(() => route.query.prereq === '1')
const stage = computed<'ug' | 'pg'>(() => (route.query.stage === 'pg' ? 'pg' : 'ug'))
const level1 = computed(() => stage.value === 'ug' && route.query.level1 === '1')

function set(key: 'status' | 'prereq' | 'level1' | 'stage', value: string | undefined) {
  router.replace({ query: { ...route.query, show: undefined, [key]: value } })
}
const pick = (value: ExamStatus) => set('status', value === 'none' ? undefined : value)
const toggle = (key: 'prereq' | 'level1', on: boolean) => set(key, on ? undefined : '1')

type Query = Record<string, string | string[]>
// Everything except the exam colour: the counts beside the colours use this.
const base = computed<Query>(() => ({
  campus: campus.value === 'malaysia' ? ['Malaysia'] : AUSTRALIA,
  level: level1.value ? ['Level 1'] : LEVELS[stage.value],
  ...(noPrereq.value ? { no_prereq: 'true' } : {})
}))
const chosen = computed<Query>(() => ({ ...base.value, exam_status: status.value }))

function path(endpoint: string, query: Query, extra: Record<string, string> = {}) {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(query)) {
    for (const item of Array.isArray(value) ? value : [value]) params.append(key, item)
  }
  for (const [key, value] of Object.entries(extra)) params.set(key, value)
  return `${endpoint}?${params.toString()}`
}

// One request for all four counts, on the client so the page is there first.
const { data: facets } = useApiFetch<any>(() => path('/v1/units/facets', base.value), {
  watch: [base], server: false, lazy: true
})
// A status nobody has is left out of the reply, which means none, not unknown.
const count = (value: ExamStatus) => (facets.value?.counts ? (facets.value.counts.exam_status?.[value] ?? 0) as number : undefined)

const { data: sample, pending, error } = useLocalisedApiFetch<any>(
  () => path('/v1/units', chosen.value, { sort: 'mixed', limit: String(SAMPLE) }),
  { watch: [chosen], server: false, lazy: true }
)
const units = computed(() => (sample.value?.results || []) as any[])
// From the data and not `pending`: the server never starts this request, so its
// flag and the browser's first one differ and the page would not hydrate cleanly.
const loading = computed(() => !sample.value && !error.value)
const STATUS_TONE: Record<string, string> = { none: 'blk--lime', quiz: 'blk--butter', exam: 'blk--peach', unknown: '' }
const total = computed(() => sample.value?.total as number | undefined)
const listLink = computed(() => ({ path: '/units', query: chosen.value }))

useSeoMeta({
  title: () => c.value.title,
  description: () => c.value.lead
})
useHead({ link: [{ rel: 'canonical', href: `${config.public.siteUrl}/electives` }] })
</script>

<template>
  <div class="container electives-page">
    <header class="head">
      <div>
        <h1 class="page-h1">{{ c.title }}</h1>
        <p class="lead">{{ c.lead }}</p>
      </div>
      <div class="segmented-bar" role="group" :aria-label="c.switcher">
        <button
          v-for="option in (['malaysia', 'australia'] as const)"
          :key="option"
          type="button"
          :aria-pressed="campus === option"
          @click="campus = option"
        >
          {{ c.campus[option] }}
        </button>
      </div>
    </header>

    <div class="statuses" role="group" :aria-label="c.statusGroup">
      <button
        v-for="(value, i) in EXAM_STATUSES"
        :key="value"
        type="button"
        class="blk status rise"
        :class="STATUS_TONE[value]"
        :style="{ '--i': i }"
        :aria-pressed="status === value"
        :title="$t(`units.statusHint.${value}`)"
        @click="pick(value)"
      >
        <span class="blk-title">{{ $t(`units.status.${value}`) }}</span>
        <span class="fig n"><RollNumber v-if="count(value) !== undefined" :value="count(value)!" /><template v-else>&nbsp;</template></span>
        <PlanIcon v-if="status === value" name="check" :size="19" class="tick" />
      </button>
    </div>
    <p class="hint small">{{ $t(`units.statusHint.${status}`) }}</p>
    <div class="switches chips">
      <button type="button" class="chip-link" :aria-pressed="noPrereq" @click="toggle('prereq', noPrereq)">{{ c.noPrereq }}</button>
      <button v-if="stage === 'ug'" type="button" class="chip-link" :aria-pressed="level1" @click="toggle('level1', level1)">{{ c.level1 }}</button>
      <div class="segmented-bar stage" role="group" :aria-label="c.stageGroup">
        <button
          v-for="option in (['ug', 'pg'] as const)"
          :key="option"
          type="button"
          :aria-pressed="stage === option"
          @click="router.replace({ query: { ...route.query, stage: option === 'ug' ? undefined : option, level1: undefined } })"
        >
          {{ c.stage[option] }}
        </button>
      </div>
    </div>

    <div class="g g--side body">
      <section aria-labelledby="sample-title">
        <div class="sec-line first">
          <h2 id="sample-title">
            {{ $t(`units.status.${status}`) }}<template v-if="total !== undefined">{{ locale === 'zh' ? '，' : ', ' }}{{ c.found.replace('{n}', String(total)) }}</template>
          </h2>
          <span>{{ c.scope[stage][campus] }}</span>
        </div>

        <div v-if="loading" class="grid" aria-busy="true">
          <div v-for="n in 6" :key="n" class="blk placeholder"><Skeleton :lines="3" /></div>
        </div>
        <p v-else-if="error" class="blk state small" role="status">{{ c.failed }}</p>
        <p v-else-if="!units.length" class="blk state small" role="status">{{ c.empty }}</p>
        <div v-else class="grid" :class="{ busy: pending }">
          <UnitCard v-for="(unit, i) in units" :key="unit.unit_code" class="rise" :style="{ '--i': Math.min(i, 8) }" :unit="unit" />
        </div>

        <!-- Also when nothing fits: the unit list has more filters to loosen. -->
        <div v-if="!error && !loading" class="more">
          <NuxtLink class="btn" :class="units.length ? 'btn--ink' : 'btn--ghost'" :to="listLink">
            {{ total ? c.seeAll.replace('{n}', String(total)) : c.openList }}
            <PlanIcon name="chevron" :size="17" />
          </NuxtLink>
        </div>
      </section>

      <section class="blk blk--pink notes" aria-labelledby="notes-title">
        <h2 id="notes-title">{{ c.notesTitle }}</h2>
        <ul>
          <li v-for="note in c.notes" :key="note">{{ note }}</li>
        </ul>
        <div class="links">
          <NuxtLink class="btn btn--ink" to="/courses">{{ c.course }}</NuxtLink>
          <NuxtLink class="btn veil" to="/units">{{ c.all }}</NuxtLink>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.head { display: flex; align-items: flex-end; justify-content: space-between; gap: var(--s4); margin-bottom: 20px; }
.head .lead { margin: 0; }
.head .segmented-bar { flex: none; }

.statuses { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.status { display: grid; gap: 8px; min-height: 118px; border: 0; color: var(--text); font: inherit; text-align: left; cursor: pointer; }
.status .n { min-height: 1.1em; }
.status[aria-pressed='true'] { box-shadow: inset 0 0 0 3px var(--ink); }
.tick { position: absolute; top: 20px; right: 18px; }
.hint { margin: var(--s3) 4px; color: var(--on-block); }
.switches { align-items: center; }
.stage { margin-left: auto; }

.body { margin-top: 28px; }
.first { margin-top: 0; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(255px, 1fr)); gap: 14px; }
.busy { opacity: 0.55; }
.placeholder { min-height: 176px; }
.state { margin: 0; padding: 36px 20px; text-align: center; }
.more { display: flex; justify-content: center; margin-top: var(--s5); }
.more .btn { gap: 5px; }

.notes h2 { font-size: var(--text-block); }
.notes ul { display: grid; gap: var(--s3); margin: var(--s3) 0 18px; padding-left: 1.15em; font-size: var(--text-sm); }
.links { display: flex; flex-wrap: wrap; gap: var(--s2); }
.veil { background: var(--veil); color: var(--text); }

@media (max-width: 700px) {
  .head { flex-direction: column; align-items: stretch; gap: var(--s3); }
  .head .segmented-bar button { flex: 1; }
  .statuses { grid-template-columns: 1fr 1fr; gap: 10px; }
  .status { min-height: 104px; }
  .stage { width: 100%; margin: 0; }
  .stage button { flex: 1; }
  .grid { grid-template-columns: minmax(0, 1fr); gap: 10px; }
  .grid > :nth-child(n + 7) { display: none; }
  .more .btn { width: 100%; }
}
</style>
