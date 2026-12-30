<script setup lang="ts">
/**
 * Unit detail - the first page that shows what the product is for. Everything
 * on it is a parsed Handbook field, with the source and the check date in
 * view, plus the zero-AI ask box and any related community threads.
 *
 * The page is long, so it opens with the four facts most students came for
 * (credit points, when it runs at their campus, whether there is an exam,
 * level), every card has an icon to find it by, and the contents on the
 * right follow the scroll.
 */
import { assessmentSets, type AssessmentSet } from '~/utils/assessmentSets'
import { joinList, joinSentences } from '~/utils/prose'

const route = useRoute()
const config = useRuntimeConfig()
const { $t, $term, $assessmentName } = useNuxtApp() as any
const { cnReadonly } = useSiteMode()
const { locale } = useLocale()
const campusName = useCampusName()
const code = computed(() => String(route.params.code).toUpperCase())

const { year, withYear, setYear } = useHandbookYear()
const { data: unit, error } = await useLocalisedApiFetch<any>(
  () => withYear(`/v1/units/${code.value}`),
  { watch: [year] }
)
useErrorStatus(error)

/** The newest year that lists the unit is the default, so choosing it clears `?year=`. */
function pickYear(y: number) {
  setYear(y === unit.value?.available_years?.[0] ? null : y)
}
const { data: discussions } = await useApiFetch<any>(
  () => `/v1/community/posts?unit_code=${code.value}&limit=5`,
  { immediate: !cnReadonly.value, watch: cnReadonly.value ? false : undefined }
)
// Student ratings, averages only. The ratings section fetches its own list
// and says when it changed, so the header and the questions below follow.
const { data: ratings, refresh: refreshRatings } = await useApiFetch<any>(
  () => `/v1/reviews/units/${code.value}?limit=0`,
  { immediate: !cnReadonly.value, watch: cnReadonly.value ? false : undefined }
)
const rating = computed(() => (!cnReadonly.value && ratings.value?.summary?.count ? ratings.value.summary : null))

// The campus the reader planned for, falling back to the site campus preference.
const { plan, hasUnit, quickAdd } = usePlan()
const { campus: prefCampus } = useCampusPreference()
const campus = computed(() => plan.value.campus || (prefCampus.value === 'australia' ? 'Clayton' : 'Malaysia'))
const inPlan = computed(() => (unit.value?.unit_code ? hasUnit(unit.value.unit_code) : false))
function addToMyPlan() {
  if (!unit.value?.unit_code) return
  const periods = ((unit.value.offerings || []) as { campus_raw?: string; teaching_period?: string }[])
    .filter(o => o.campus_raw === campus.value)
    .map(o => o.teaching_period || '')
    .filter(Boolean)
  quickAdd(unit.value.unit_code, periods)
}

// Shared with the After list below: the same path is the same cache entry,
// so this is one request, not two.
const { data: unlocks } = await useLocalisedApiFetch<any>(
  () => `/v1/units/${code.value}/unlocks?year=${unit.value?.academic_year ?? ''}&campus=${campus.value}`,
  { watch: [() => unit.value?.academic_year, campus] }
)

// --- ask ---------------------------------------------------------------------

const question = ref('')
const answer = ref<any>(null)
const asking = ref(false)
const askError = ref('')

async function ask(text?: string) {
  const q = (text ?? question.value).trim()
  if (!q) return
  question.value = q
  asking.value = true
  askError.value = ''
  try {
    // The page's unit and year go with the question. Without them "How good is
    // this unit?" reached the router with no code in it, and a question asked
    // on the 2025 page was answered from the current Handbook.
    answer.value = await apiFetch<any>(`/v1/ask?locale=${locale.value}`, {
      method: 'POST',
      body: { query: q, unit_code: code.value, year: unit.value?.academic_year }
    })
  } catch (caught) {
    askError.value = apiErrorMessage(caught, $t)
  } finally {
    asking.value = false
  }
}

const suggestions = computed(() => [
  $t('unit.suggestExam', { code: code.value }),
  $t('unit.suggestPrereq', { code: code.value }),
  $t('unit.suggestMalaysia', { code: code.value })
])

// --- facts -------------------------------------------------------------------

const PERIOD_ORDER = ['S1', 'S2', 'SA', 'SB', 'W', 'FY', 'OCT']

/** "Semester 1" for S1, through the planner's own labels. */
function periodLabel(short: string, fallback: string): string {
  const full: Record<string, string> = {
    S1: 'First semester', S2: 'Second semester', SA: 'Summer semester A',
    SB: 'Summer semester B', W: 'Winter semester', FY: 'Full year',
    OCT: 'October intake teaching period, Malaysia campus'
  }
  const key = full[short] ? `plan.period.${full[short]}` : ''
  const label = key ? $t(key) : ''
  return label && label !== key ? label : fallback
}

/** The periods the unit runs in at one campus, or everywhere when none is given. */
function periodsAt(where: string | null): string[] {
  const seen = new Map<string, string>()
  for (const o of unit.value?.offerings || []) {
    if (where && o.campus_raw !== where) continue
    const short = o.short || o.teaching_period_raw
    if (!seen.has(short)) seen.set(short, periodLabel(short, o.teaching_period))
  }
  return [...seen.entries()]
    .sort((a, b) => (PERIOD_ORDER.indexOf(a[0]) + 99) % 99 - (PERIOD_ORDER.indexOf(b[0]) + 99) % 99)
    .map(([, label]) => label)
}

const periodsHere = computed(() => periodsAt(campus.value))

/** The workload statement's total, when it states one ("144 hours per semester"). */
const totalHours = computed(() => {
  const match = /(\d{2,3})\s*hours?/i.exec(unit.value?.workload_requirements || '')
  return match ? Number(match[1]) : null
})

// --- assessment --------------------------------------------------------------

const SHADES = ['var(--chart-4)', 'var(--chart-3)', 'var(--chart-2)', 'var(--chart-1)']

/** One set, or one per semester or campus when the Handbook assesses them apart. */
const sets = computed(() =>
  assessmentSets<any>(unit.value?.assessments || [], unit.value?.offerings || [], campus.value))
const pickedSet = ref('')
const activeSet = computed(() => sets.value.find(s => s.key === pickedSet.value) ?? sets.value[0]!)
const assessmentCount = computed(() => activeSet.value.items.length)
watch([() => unit.value?.unit_code, () => unit.value?.academic_year], () => { pickedSet.value = '' })

/** "第一学期 马来西亚校区、Clayton", the reader's campus first. */
function setLabel(set: AssessmentSet<any>): string {
  const periods = new Map<string, string[]>()
  const mine = [...set.offerings].sort((a, b) => Number(b.campus_raw === campus.value) - Number(a.campus_raw === campus.value))
  for (const o of mine) {
    const period = periodLabel(o.short || o.teaching_period_raw, o.teaching_period_raw)
    periods.set(period, [...(periods.get(period) || []), campusName(o.campus_raw)])
  }
  return [...periods].map(([period, campuses]) => `${period} ${joinList(campuses, locale.value)}`)
    .join(locale.value === 'zh' ? '，' : ', ')
}

/** The heaviest item gets the darkest blue, so the eye lands on it first. */
const assessmentRows = computed(() => {
  const rows = activeSet.value.items.map((item: any) => {
    const weight = Number(String(item.weight ?? '').replace('%', ''))
    return { ...item, weightNumber: Number.isFinite(weight) && weight > 0 ? weight : null }
  })
  const steps = [...new Set(rows.map((r: any) => r.weightNumber || 0))].sort((a: any, b: any) => b - a)
  return rows.map((r: any) => ({ ...r, shade: SHADES[Math.min(steps.indexOf(r.weightNumber || 0), SHADES.length - 1)] }))
})
const weighted = computed(() => assessmentRows.value.filter((r: any) => r.weightNumber))
/** Past six bars the names no longer fit under them, so one stacked bar is drawn instead. */
const asBars = computed(() => weighted.value.length > 0 && weighted.value.length <= 6)
const heaviest = computed(() => Math.max(0, ...weighted.value.map((r: any) => r.weightNumber)))
const assessmentTitle = computed(() => {
  const top = weighted.value.filter((r: any) => r.weightNumber === heaviest.value)
  if (weighted.value.length < 2 || top.length !== 1) return $t('unit.assessment')
  const name = $assessmentName(top[0].name)
  return locale.value === 'zh'
    ? `${name}占 ${heaviest.value}%，是最重的一项`
    : `${name} counts for ${heaviest.value}%, the most of any item`
})
/** Pointing at a bar or a row lights up its partner. */
const lit = ref<string | number | null>(null)
const weightTotal = computed(() =>
  assessmentRows.value.reduce((sum: number, row: any) => sum + (row.weightNumber || 0), 0)
)

// --- offerings ---------------------------------------------------------------

/** Offerings grouped by teaching period, the reader's campus first in each group. */
const offeringGroups = computed(() => {
  const groups = new Map<string, any[]>()
  for (const o of unit.value?.offerings || []) {
    const key = o.teaching_period || ''
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key)!.push(o)
  }
  return [...groups.entries()].map(([period, rows]) => ({
    period,
    rows: [...rows].sort((a, b) => Number(b.campus_raw === campus.value) - Number(a.campus_raw === campus.value))
  }))
})

// --- contacts ----------------------------------------------------------------

const CONTACT_ROLE_RANK: Record<string, number> = {
  chief_examiner: 0,
  unit_coordinator: 1
}

function contactMatchesCampus(contact: any): boolean {
  const target = campus.value.toLowerCase()
  if (!target) return false
  const haystack = [
    contact.role_detail,
    ...(contact.offerings || []),
    ...(contact.offering_labels || [])
  ]
    .filter(Boolean)
    .join(' ')
    .toLowerCase()
  return haystack.includes(target)
}

const contactGroups = computed(() => {
  const raw = [...(unit.value?.contacts || [])]
  raw.sort((a, b) => {
    const rankA = CONTACT_ROLE_RANK[a.role_key || ''] ?? 99
    const rankB = CONTACT_ROLE_RANK[b.role_key || ''] ?? 99
    return rankA - rankB
  })
  return raw.map(group => ({
    ...group,
    contacts: [...(group.contacts || [])].sort(
      (a, b) => Number(contactMatchesCampus(b)) - Number(contactMatchesCampus(a))
    )
  }))
})

function cleanScopeText(text: string | null | undefined): string {
  const trimmed = (text || '').trim()
  if (!trimmed || /^(•\s*)?applies to all offerings$/i.test(trimmed)) return ''
  return trimmed
}

function isDistinctDescription(row: any): boolean {
  const desc = (row.description || '').trim()
  if (!desc) return false
  return desc.toLowerCase() !== String(row.name || '').trim().toLowerCase()
}

const hasWorkloadContent = computed(() => {
  const u = unit.value
  if (!u) return false
  return Boolean(
    u.workload_requirements ||
    u.teaching_approach ||
    u.activities?.length ||
    u.attendance_requirements ||
    u.fieldwork
  )
})

const areaLines = computed(() =>
  (unit.value?.areas_of_study || '')
    .split(/\n+/)
    .map((line: string) => line.trim())
    .filter(Boolean)
)

// --- requisites ---------------------------------------------------------------

const requisitesByType = computed(() => {
  const groups: Record<string, any[]> = {}
  for (const group of unit.value?.requisites || []) {
    ;(groups[group.requisite_type] ||= []).push(group)
  }
  return groups
})

/** Every unit code a set of rules names, nested groups included. */
function codesIn(groups: any[]): string[] {
  const out: string[] = []
  const walk = (rule: any) => {
    for (const item of rule.items || []) if (item.code && !out.includes(item.code)) out.push(item.code)
    for (const child of rule.groups || []) walk(child)
  }
  groups.forEach(walk)
  return out
}

/** The first prerequisite named, for the block that opens the tree. */
const prereqCodes = computed(() => codesIn(Object.entries(requisitesByType.value)
  .filter(([type]) => /prereq/i.test(type)).flatMap(([, groups]) => groups)))
const unlockList = computed<any[]>(() => unlocks.value?.units || [])

// --- resources ---------------------------------------------------------------

// Stops at full-width punctuation too, which a translated line puts right after a link.
const URL_RE = /(https?:\/\/[^\s)（）"'，。、；]+)/g

/** "Recommended resources" in the reader's language, or as published. */
function resourceLabel(type: string): string {
  const key = `unit.res.${type}`
  const label = $t(key)
  return label === key ? type : label
}

/** A reading-list line split into text and links, so the links can be links. */
function linkify(text: string): { text: string; href?: string }[] {
  return text.split(URL_RE).filter(Boolean).map((part) =>
    /^https?:\/\//.test(part) ? { text: part, href: part } : { text: part }
  )
}

// --- common questions ------------------------------------------------------------

/**
 * The questions students search for about a unit, answered from the fields on
 * this page. Nothing here is a judgement of ours: "is it hard" is answered by
 * saying we do not rate units, and pointing at the workload and at students.
 */
const faq = computed(() => {
  const u = unit.value
  if (!u) return []
  const c = u.unit_code
  const y = u.academic_year
  const items: { q: string; a: string }[] = []

  const prereqs = codesIn(Object.entries(requisitesByType.value)
    .filter(([type]) => /prereq/i.test(type)).flatMap(([, groups]) => groups))
  items.push({
    q: $t('faq.prereqQ', { code: c }),
    a: prereqs.length
      ? $t('faq.prereqSome', { code: c, year: y, units: joinList(prereqs, locale.value) })
      : $t('faq.prereqNone', { code: c, year: y })
  })

  const next = unlocks.value?.units || []
  if (unlocks.value) {
    items.push({
      q: $t('faq.afterQ', { code: c }),
      a: next.length
        ? joinSentences([
          $t('faq.afterSome', {
            code: c,
            count: next.length,
            units: joinList(next.slice(0, 6).map((n: any) => n.unit_code), locale.value)
          }),
          unlocks.value.total_downstream > next.length && $t('unlocks.leadsOn', { total: unlocks.value.total_downstream })
        ], locale.value)
        : $t('unlocks.none', { code: c, year: y })
    })
  }

  const everywhere = periodsAt(null)
  const campuses = [...new Set<string>((u.offerings || []).map((o: any) => o.campus))]
  items.push({
    q: $t('faq.whenQ', { code: c }),
    a: everywhere.length
      ? $t('faq.whenSome', { code: c, year: y, periods: joinList(everywhere, locale.value), campuses: joinList(campuses, locale.value) })
      : $t('unit.noOfferingsPublished')
  })

  items.push({
    q: $t('faq.examQ', { code: c }),
    a: u.has_exam === true
      ? $t('faq.examYes', { code: c, year: y, count: assessmentCount.value })
      : u.has_exam === false
        ? $t('faq.examNo', { code: c, year: y, count: assessmentCount.value })
        : $t('faq.examUnknown', { code: c, year: y })
  })

  const said = cnReadonly.value ? 0 : (discussions.value?.total ?? discussions.value?.results?.length ?? 0)
  const difficulty = rating.value?.dimensions?.difficulty
  items.push({
    q: $t('faq.hardQ', { code: c }),
    a: joinSentences([
      $t('faq.hardIntro'),
      difficulty?.count
        ? $t(difficulty.count === 1 ? 'faq.hardRatedOne' : 'faq.hardRated', {
          score: Number(difficulty.average).toFixed(1), count: difficulty.count
        })
        : '',
      totalHours.value ? $t('faq.hardHours', { hours: totalHours.value }) : '',
      cnReadonly.value ? '' : (said ? $t('faq.hardCommunity', { count: said }) : $t('faq.hardNoCommunity'))
    ], locale.value)
  })

  if (u.areas?.length) {
    items.push({
      q: $t('faq.areasQ', { code: c }),
      a: $t('faq.areasSome', { code: c, areas: joinList([...new Set<string>(u.areas.map((a: any) => a.title))], locale.value) })
    })
  }
  return items
})

// --- contents ------------------------------------------------------------------

const sections = computed(() => {
  const u = unit.value
  if (!u) return []
  return [
    { id: 'assessment', label: $t('unit.assessment') },
    { id: 'requisites', label: $t('unit.requisites') },
    { id: 'offerings', label: $t('unit.offerings') },
    u.special_notes && { id: 'notes', label: $t('unit.notes') },
    u.overview && { id: 'overview', label: $t('unit.overview') },
    { id: 'workload', label: $t('unit.workload') },
    { id: 'contacts', label: $t('unit.contacts') },
    u.learning_outcomes?.length && { id: 'outcomes', label: $t('unit.outcomes') },
    u.learning_resources?.length && { id: 'resources', label: $t('unit.resources') },
    u.other_unit_costs && { id: 'costs', label: $t('unit.otherCosts') },
    (u.areas?.length || areaLines.value.length) && { id: 'fits', label: $t('unit.whereItFits') },
    !cnReadonly.value && { id: 'reviews', label: $t('reviews.title') },
    { id: 'faq', label: $t('unit.commonQuestions') },
    { id: 'details', label: $t('unit.moreDetails') },
    !cnReadonly.value && { id: 'ask', label: $t('unit.askAbout', { code: u.unit_code }) },
    !cnReadonly.value && { id: 'community', label: $t('nav.community') }
  ].filter(Boolean) as { id: string; label: string }[]
})

/** The section being read, for the contents on the right to mark. */
const current = ref('')
let observer: IntersectionObserver | null = null
function watchSections() {
  observer?.disconnect()
  if (typeof IntersectionObserver === 'undefined') return
  observer = new IntersectionObserver((entries) => {
    const visible = entries.filter((e) => e.isIntersecting)
      .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)
    if (visible[0]) current.value = visible[0].target.id
  }, { rootMargin: '-80px 0px -60% 0px' })
  for (const s of sections.value) {
    const el = document.getElementById(s.id)
    if (el) observer.observe(el)
  }
}
onMounted(() => nextTick(watchSections))
watch(() => sections.value.map((s) => s.id).join(), () => nextTick(watchSections))
onBeforeUnmount(() => observer?.disconnect())

// --- head ---------------------------------------------------------------------

useSeoMeta({
  title: () => (unit.value ? `${unit.value.unit_code} ${unit.value.title}` : 'Unit'),
  description: () =>
    unit.value
      ? `${unit.value.unit_code} ${unit.value.title}: assessment, requisites, offerings and workload from the ${unit.value.academic_year} Monash Handbook.`
      : undefined,
  ogTitle: () => (unit.value ? `${unit.value.unit_code} · ${unit.value.title}` : undefined)
})
useHead(() => ({
  // No canonical for a page that is not there: it would tell the crawler this
  // is the real address of nothing.
  link: unit.value ? [{ rel: 'canonical', href: `${config.public.siteUrl}/units/${code.value}` }] : [],
  // The common questions as structured data, so a search result can show
  // them. Every answer is the same sentence the page shows.
  script: faq.value.length
    ? [{
        type: 'application/ld+json',
        innerHTML: JSON.stringify({
          '@context': 'https://schema.org',
          '@type': 'FAQPage',
          mainEntity: faq.value.map((item) => ({
            '@type': 'Question',
            name: item.q,
            acceptedAnswer: { '@type': 'Answer', text: item.a }
          }))
        })
      }]
    : []
}))
</script>

<template>
  <div class="container">
    <ErrorState v-if="error" :error="error" />

    <article v-else-if="unit" class="unit">
      <NuxtLink to="/units" class="crumb"><PlanIcon name="chevron" :size="15" class="back" />{{ $t('nav.units') }}</NuxtLink>
      <header class="blk blk--hero hero rise" :class="`blk--${unitTone(unit.unit_code)}`">
        <h1><span class="code">{{ unit.unit_code }}</span><span class="visually-hidden"> · </span>{{ unit.title }}</h1>
        <p class="chips facts">
          <span class="pill pill--veil">{{ unit.credit_points ? $t('plan.cp', { n: unit.credit_points }) : `${$t('unit.factCredit')} ${$t('unit.notStated')}` }}</span>
          <span v-if="periodsHere.length" class="pill pill--veil">{{ campusName(campus) }} {{ joinList(periodsHere, locale) }}</span>
          <span v-else class="pill pill--warn">{{ $t('unit.factOffered', { campus: campusName(campus) }) }} {{ $t('unit.factNotHere') }}</span>
          <span v-if="unit.has_exam === true" class="pill pill--warn">{{ $t('unit.factExam', { count: assessmentCount }) }}</span>
          <span v-else-if="unit.has_exam === false" class="pill pill--ok">{{ $t('unit.factNoExam', { count: assessmentCount }) }}</span>
          <span v-else class="pill pill--veil">{{ $t('unit.factAssessment') }} {{ $t('unit.factUnknown') }}</span>
          <span v-if="unit.level" class="pill pill--veil">{{ $term('level', unit.level) }}</span>
          <span v-if="unit.faculty" class="pill pill--veil">{{ $term('faculty', unit.faculty) }}</span>
          <span class="pill pill--veil">{{ $t('unit.handbookYear', { year: unit.academic_year }) }}</span>
          <a v-if="rating" href="#reviews" class="pill pill--veil chip--rating">
            <StarRating :value="rating.average" size="sm" />
            <strong>{{ Number(rating.average).toFixed(1) }}</strong>
            <span>{{ rating.count === 1 ? $t('reviews.countOne') : $t('reviews.count', { count: rating.count }) }}</span>
            <span>{{ $t('badge.community') }}</span>
          </a>
        </p>
        <ArtBooks class="art" />
      </header>

      <div class="under">
        <SourceBadge kind="handbook" />
        <LastChecked :value="unit.last_checked" />
        <YearPicker
          v-if="(unit.available_years || []).length > 1"
          inline
          :model-value="unit.academic_year"
          :years="unit.available_years"
          @update:model-value="pickYear"
        />
      </div>

      <YearNotice v-if="unit.not_in_year" :code="unit.unit_code" :year="unit.academic_year" :missing="unit.not_in_year" />
      <TeachOutNotice v-if="unit.teach_out" :entries="unit.teach_out.entries" :sources="unit.teach_out.sources" :pages="unit.teach_out.pages" :campus="campus" />
      <ReplacesNotice v-if="unit.replaces" :code="unit.unit_code" :entries="unit.replaces.entries" :sources="unit.replaces.sources" :campus="campus" />
      <p v-if="unit.is_active === false" class="withdrawn small" role="status">
        {{ $t('handbook.withdrawn', { code: unit.unit_code, year: unit.academic_year }) }}
      </p>

      <div class="body">
        <div class="content">
          <section id="assessment" class="blk blk--plain section rise">
            <div class="card-head">
              <h2>{{ assessmentTitle }}</h2>
              <span v-if="assessmentRows.length" class="small muted">
                {{ locale === 'zh' ? `考核一共 ${assessmentRows.length} 项` : `${assessmentRows.length} ${assessmentRows.length === 1 ? 'item' : 'items'} in all` }}
              </span>
            </div>
            <div v-if="sets.length > 1" class="sets">
              <p class="small muted">{{ $t('unit.assessmentSets') }}</p>
              <div class="chips" role="group" :aria-label="$t('unit.assessment')">
                <button
                  v-for="set in sets"
                  :key="set.key"
                  type="button"
                  class="set"
                  :aria-pressed="set.key === activeSet.key"
                  @click="pickedSet = set.key; lit = null"
                >{{ setLabel(set) }}</button>
              </div>
            </div>
            <template v-if="assessmentRows.length">
              <div v-if="asBars" class="bars" role="img" :aria-label="$t('unit.weightBar')">
                <div
                  v-for="(row, i) in weighted"
                  :key="row.number"
                  class="bar"
                  :class="{ dim: lit !== null && lit !== row.number }"
                  @pointerenter="lit = row.number"
                  @pointerleave="lit = null"
                >
                  <b>{{ row.weightNumber }}%</b>
                  <i class="grow-y" :style="{ '--i': i, height: `${Math.max(6, (row.weightNumber / heaviest) * 144)}px`, background: row.shade }" />
                  <span>{{ $assessmentName(row.name) }}</span>
                </div>
              </div>
              <div v-else-if="weightTotal" class="weight-bar grow-x" role="img" :aria-label="$t('unit.weightBar')">
                <span
                  v-for="row in weighted"
                  :key="row.number"
                  class="segment"
                  :class="{ dim: lit !== null && lit !== row.number }"
                  :style="{ flexGrow: row.weightNumber, background: row.shade }"
                />
                <span v-if="weightTotal < 100" class="segment segment--rest" :style="{ flexGrow: 100 - weightTotal }" />
              </div>
              <ol class="assess-list">
                <li
                  v-for="row in assessmentRows"
                  :key="row.number"
                  class="assess"
                  :class="{ dim: lit !== null && lit !== row.number }"
                  @pointerenter="lit = row.weightNumber ? row.number : null"
                  @pointerleave="lit = null"
                >
                  <span class="dot" :style="{ background: row.weightNumber ? row.shade : 'transparent' }" />
                  <div class="assess-main">
                    <p class="assess-name">{{ $assessmentName(row.name) }}</p>
                    <p class="assess-meta">
                      <span v-if="row.type">{{ $term('assessmentType', row.type) }}</span>
                      <span v-if="row.hurdle" class="hurdle">{{ $term('hurdle', row.hurdle) }}</span>
                      <span v-if="row.learning_outcomes">{{ $t('unit.learningOutcomesShort') }}: {{ row.learning_outcomes }}</span>
                      <span v-if="sets.length < 2 && cleanScopeText(row.offering_scope)" class="pre">{{ cleanScopeText(row.offering_scope) }}</span>
                    </p>
                    <p v-if="isDistinctDescription(row)" class="assess-desc small pre link-prose">
                      <template v-for="(part, pi) in linkify(row.description)" :key="pi">
                        <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                        <template v-else>{{ part.text }}</template>
                      </template>
                    </p>
                    <p v-if="row.hurdle_detail" class="assess-hurdle-detail tiny pre link-prose">
                      <strong>{{ $t('unit.hurdleDetail') }}: </strong>
                      <template v-for="(part, pi) in linkify(row.hurdle_detail)" :key="pi">
                        <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                        <template v-else>{{ part.text }}</template>
                      </template>
                    </p>
                  </div>
                  <span class="assess-weight">{{ row.weightNumber ? `${row.weightNumber}%` : /^0+%?$/.test(String(row.weight ?? '')) ? '0%' : '' }}</span>
                </li>
              </ol>
            </template>
            <p class="verdict small">
              <template v-if="unit.has_exam === true">{{ $t('unit.examYes') }}</template>
              <template v-else-if="unit.has_exam === false">{{ $t('unit.examNo') }}</template>
              <template v-else>{{ $t('unit.examUnknown') }}</template>
            </p>
            <p v-if="unit.assessment_summary" class="small pre muted">{{ unit.assessment_summary }}</p>
            <p v-if="unit.assessment_static_text" class="tiny muted pre">{{ unit.assessment_static_text }}</p>
            <div v-if="unit.handbook_statement" class="statement">
              <h3 class="side-label">{{ $t('unit.handbookStatement') }}</h3>
              <p class="small pre measure link-prose">
                <template v-for="(part, pi) in linkify(unit.handbook_statement)" :key="pi">
                  <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                  <template v-else>{{ part.text }}</template>
                </template>
              </p>
            </div>
          </section>

          <div class="g g--2">
            <NuxtLink :to="{ path: '/tree', query: { unit: unit.unit_code, campus } }" class="blk blk--lime link-block">
              <span class="blk-title">{{ locale === 'zh' ? '先修课' : 'Take first' }}</span>
              <span class="fig fig--md">{{ prereqCodes[0] || (locale === 'zh' ? '没有列出' : 'None listed') }}</span>
              <span class="blk-note">{{
                prereqCodes.length > 1
                  ? (locale === 'zh' ? `等 ${prereqCodes.length} 门，看先修图` : `and ${prereqCodes.length - 1} more, see the map`)
                  : (locale === 'zh' ? '看先修图' : 'See the prerequisite map')
              }}</span>
            </NuxtLink>
            <NuxtLink :to="{ path: '/tree', query: { unit: unit.unit_code, direction: 'downstream', campus } }" class="blk blk--pink link-block">
              <span class="blk-title">{{ locale === 'zh' ? '修完解锁' : 'Opens up' }}</span>
              <span class="fig fig--md">{{ unlocks ? unlockList.length : '…' }}<small class="fig-unit"> {{ locale === 'zh' ? '门' : (unlockList.length === 1 ? 'unit' : 'units') }}</small></span>
              <span class="blk-note">{{
                unlockList.length
                  ? `${joinList(unlockList.slice(0, 2).map((n: any) => n.unit_code), locale)}${unlockList.length > 2 ? (locale === 'zh' ? '\u00a0等' : ' and more') : ''}`
                  : (locale === 'zh' ? '没有课把它列为先修' : 'No unit lists it as a prerequisite')
              }}</span>
            </NuxtLink>
          </div>

          <section id="requisites" class="blk blk--plain section">
            <h2 class="sec-title">{{ $t('unit.requisites') }}</h2>
            <div class="before-after">
              <div>
                <h3 class="side-label">{{ $t('unlocks.before', { code: unit.unit_code }) }}</h3>
                <template v-if="unit.requisites.length">
                  <div v-for="(groups, type) in requisitesByType" :key="type" class="req">
                    <h4 class="req-type">{{ $term('requisiteType', String(type)) }}</h4>
                    <p v-if="String(type).startsWith('prohibit')" class="tiny muted req-hint">
                      {{ $t('unit.prohibitionHint', { code: unit.unit_code }) }}
                    </p>
                    <RequisiteRule
                      v-for="(group, gi) in groups"
                      :key="gi"
                      :rule="group"
                      class="req-group"
                    />
                  </div>
                </template>
                <p v-else class="muted small">{{ $t('unit.noRequisites') }}</p>
              </div>
              <div>
                <h3 class="side-label">{{ $t('unlocks.after', { code: unit.unit_code }) }}</h3>
                <UnitUnlocks :code="unit.unit_code" :year="unit.academic_year" :campus="campus" />
              </div>
            </div>
            <div v-if="unit.enrolment_rules?.length" class="enrol-rules">
              <h3 class="side-label">{{ $t('unit.enrolmentRules') }}</h3>
              <div v-for="(ruleGroup, rgi) in unit.enrolment_rules" :key="rgi" class="enrol-rule-group">
                <p v-if="ruleGroup.group && unit.enrolment_rules.length > 1" class="tiny muted enrol-rule-title">{{ ruleGroup.group }}</p>
                <ul class="res-list measure">
                  <li v-for="(item, ri) in ruleGroup.items" :key="ri" class="pre link-prose">
                    <template v-for="(part, pi) in linkify(item)" :key="pi">
                      <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                      <template v-else>{{ part.text }}</template>
                    </template>
                  </li>
                </ul>
              </div>
            </div>
          </section>

          <section id="offerings" class="blk blk--plain section">
            <h2 class="sec-title">{{ $t('unit.offeringsIn', { year: unit.academic_year }) }}</h2>
            <div v-if="offeringGroups.length" class="scroll-x">
              <table class="offer-table">
                <thead>
                  <tr>
                    <th>{{ $t('unit.colPeriod') }}</th>
                    <th>{{ $t('unit.colCampus') }}</th>
                    <th>{{ $t('unit.colMode') }}</th>
                  </tr>
                </thead>
                <tbody v-for="group in offeringGroups" :key="group.period">
                  <tr v-for="(o, i) in group.rows" :key="i" :class="{ here: o.campus_raw === campus }">
                    <th v-if="i === 0" scope="rowgroup" :rowspan="group.rows.length" class="period">
                      {{ $term('period', group.period) || group.period }}
                    </th>
                    <td>{{ $term('campus', o.campus) || o.campus }}</td>
                    <td class="muted">{{ $term('mode', o.attendance_mode) || o.attendance_mode }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
            <p v-else class="muted small">{{ $t('unit.noOfferingsPublished') }}</p>
          </section>

          <FoldCard v-if="unit.special_notes" id="notes" :title="$t('unit.notes')" open>
            <p class="small pre measure link-prose">
              <template v-for="(part, pi) in linkify(unit.special_notes)" :key="pi">
                <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                <template v-else>{{ part.text }}</template>
              </template>
            </p>
          </FoldCard>

          <FoldCard v-if="unit.overview" id="overview" :title="$t('unit.overview')" open>
            <TranslationNotice
              v-if="unit.translation"
              :translation="unit.translation"
              :source-url="unit.source_url"
              class="mb"
            />
            <p class="pre measure">{{ unit.overview }}</p>
          </FoldCard>

          <FoldCard id="workload" :title="$t('unit.workloadTeaching')" :note="totalHours ? $t('unit.hours', { hours: totalHours }) : undefined">
            <div v-if="unit.activities.length || totalHours" class="tiles">
              <div v-if="totalHours" class="tile tile--strong">
                <span class="tile-label">{{ $t('unit.totalHours') }}</span>
                <span class="tile-value">{{ $t('unit.hours', { hours: totalHours }) }}</span>
              </div>
              <div v-for="(activity, i) in unit.activities" :key="i" class="tile">
                <span class="tile-label">{{ $term('activityType', activity.activity_type) }}</span>
                <span class="tile-value">{{ $term('duration', activity.name) || $t('unit.notStated') }}</span>
                <span v-if="cleanScopeText(activity.description)" class="tile-note pre">{{ cleanScopeText(activity.description) }}</span>
              </div>
            </div>
            <p v-if="unit.teaching_approach" class="pre small measure">{{ unit.teaching_approach }}</p>
            <p v-if="unit.workload_requirements" class="pre muted small measure">{{ unit.workload_requirements }}</p>
            <div v-if="unit.attendance_requirements" class="extra-note">
              <h3 class="side-label">{{ $t('unit.attendanceRequirements') }}</h3>
              <p class="small pre measure link-prose">
                <template v-for="(part, pi) in linkify(unit.attendance_requirements)" :key="pi">
                  <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                  <template v-else>{{ part.text }}</template>
                </template>
              </p>
            </div>
            <div v-if="unit.fieldwork" class="extra-note">
              <h3 class="side-label">{{ $t('unit.fieldwork') }}</h3>
              <p class="small pre measure link-prose">
                <template v-for="(part, pi) in linkify(unit.fieldwork)" :key="pi">
                  <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                  <template v-else>{{ part.text }}</template>
                </template>
              </p>
            </div>
            <p v-if="!hasWorkloadContent" class="muted small">
              {{ $t('unit.noWorkload') }}
            </p>
          </FoldCard>

          <FoldCard id="contacts" :title="$t('unit.contacts')">
            <div v-if="contactGroups.length" class="contact-groups">
              <div v-for="group in contactGroups" :key="group.role" class="contact-group">
                <h3 class="side-label">{{ $term('contactRole', group.role) || group.role }}</h3>
                <ul class="contact-list">
                  <li
                    v-for="(c, ci) in group.contacts"
                    :key="`${group.role}-${ci}`"
                    class="contact-card"
                    :class="{ here: contactMatchesCampus(c) }"
                  >
                    <div class="contact-top">
                      <span class="contact-name">{{ c.name || c.email || c.phone }}</span>
                      <span v-if="c.role_detail" class="contact-detail muted">{{ c.role_detail }}</span>
                    </div>
                    <p v-if="c.department || c.organisation" class="tiny muted contact-org">
                      {{ [c.department, c.organisation].filter(Boolean).join(' · ') }}
                    </p>
                    <div class="contact-links">
                      <a v-if="c.email" :href="`mailto:${c.email}`" class="contact-link">{{ c.email }}</a>
                      <a v-if="c.phone" :href="`tel:${c.phone}`" class="contact-link">{{ c.phone }}</a>
                      <a
                        v-if="c.url"
                        :href="c.url"
                        rel="noopener nofollow external"
                        target="_blank"
                        class="contact-link"
                      >{{ c.url }} ↗</a>
                    </div>
                    <p v-if="c.applies_to_all_offerings" class="tiny muted contact-scope">
                      {{ $t('unit.allOfferings') }}
                    </p>
                    <ul v-else-if="c.offering_labels?.length" class="contact-scopes tiny muted">
                      <li v-for="(label, li) in (c.offering_labels_text || c.offering_labels)" :key="li">{{ label }}</li>
                    </ul>
                    <p v-else-if="c.offerings?.length" class="tiny muted contact-scope mono">
                      {{ c.offerings.join(', ') }}
                    </p>
                  </li>
                </ul>
              </div>
            </div>
            <p v-else-if="!unit.contact_information" class="muted small">{{ $t('unit.noContactsPublished') }}</p>
            <div v-if="unit.contact_information" class="extra-note">
              <h3 v-if="contactGroups.length" class="side-label">{{ $t('unit.contactNotes') }}</h3>
              <p class="small pre measure link-prose">
                <template v-for="(part, pi) in linkify(unit.contact_information)" :key="pi">
                  <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                  <template v-else>{{ part.text }}</template>
                </template>
              </p>
            </div>
          </FoldCard>

          <FoldCard v-if="unit.learning_outcomes.length" id="outcomes" :title="$t('unit.outcomes')">
            <ol class="outcomes measure">
              <li v-for="outcome in unit.learning_outcomes" :key="outcome.code">
                {{ outcome.description }}
              </li>
            </ol>
          </FoldCard>

          <FoldCard v-if="unit.learning_resources?.length" id="resources" :title="$t('unit.resources')">
            <div v-for="group in unit.learning_resources" :key="group.type" class="res-group">
              <h3 class="side-label">{{ resourceLabel(group.type) }}</h3>
              <ul class="res-list measure">
                <li v-for="(item, i) in group.items" :key="i">
                  <template v-for="(part, pi) in linkify(item)" :key="pi">
                    <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                    <template v-else>{{ part.text }}</template>
                  </template>
                </li>
              </ul>
            </div>
            <p class="tiny muted">{{ $t('unit.resourcesNote') }}</p>
          </FoldCard>

          <FoldCard v-if="unit.other_unit_costs" id="costs" :title="$t('unit.otherCosts')">
            <p class="small pre measure link-prose">
              <template v-for="(part, pi) in linkify(unit.other_unit_costs)" :key="pi">
                <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                <template v-else>{{ part.text }}</template>
              </template>
            </p>
          </FoldCard>

          <FoldCard v-if="unit.areas?.length || areaLines.length" id="fits" :title="$t('unit.whereItFits')">
            <template v-if="unit.areas?.length">
              <p class="small">{{ $t(unit.areas.length === 1 ? 'unit.fitsIntroOne' : 'unit.fitsIntro', { code: unit.unit_code, count: unit.areas.length, year: unit.academic_year }) }}</p>
              <div class="fits">
                <NuxtLink
                  v-for="area in unit.areas"
                  :key="area.aos_code"
                  class="fit"
                  :to="`/courses/aos/${area.aos_code}?year=${unit.academic_year}`"
                >
                  <span class="fit-top">
                    <span class="mono fit-code">{{ area.aos_code }}</span>
                    <span v-if="area.aos_type" class="fit-type">{{ area.aos_type }}</span>
                  </span>
                  <span class="fit-title">{{ area.title }}</span>
                  <span v-if="area.parts.length" class="fit-parts">{{ joinList(area.parts, locale) }}</span>
                </NuxtLink>
              </div>
            </template>
            <template v-else>
              <p class="tiny muted">{{ $t('unit.areasListed') }}</p>
              <ul class="res-list measure">
                <li v-for="(line, li) in areaLines" :key="li">{{ line }}</li>
              </ul>
            </template>
          </FoldCard>

          <UnitReviews v-if="!cnReadonly" :code="unit.unit_code" :campus="campus" @changed="refreshRatings" />

          <FoldCard id="faq" :title="$t('unit.commonQuestions')" open>
            <div class="faq">
              <div v-for="item in faq" :key="item.q" class="qa">
                <h3>{{ item.q }}</h3>
                <p>{{ item.a }}</p>
              </div>
            </div>
          </FoldCard>

          <FoldCard id="details" :title="$t('unit.moreDetails')">
            <dl class="details">
              <div v-if="unit.credit_points"><dt>{{ $t('unit.factCredit') }}</dt><dd>{{ unit.credit_points }}</dd></div>
              <div v-if="unit.level"><dt>{{ $t('unit.factLevel') }}</dt><dd>{{ $term('level', unit.level) }}</dd></div>
              <div v-if="unit.study_level"><dt>{{ $t('unit.studyLevel') }}</dt><dd>{{ unit.study_level }}</dd></div>
              <div v-if="unit.eftsl"><dt>{{ $t('unit.eftsl') }}</dt><dd>{{ unit.eftsl }}</dd></div>
              <div v-if="unit.faculty"><dt>{{ $t('unit.faculty') }}</dt><dd>{{ $term('faculty', unit.faculty) }}</dd></div>
              <div v-if="unit.school"><dt>{{ $t('unit.school') }}</dt><dd>{{ unit.school }}</dd></div>
              <div v-if="unit.sca_band"><dt>{{ $t('unit.scaBand') }}</dt><dd>{{ $t('unit.band', { band: unit.sca_band }) }}</dd></div>
              <div>
                <dt>{{ $t('unit.studyAbroad') }}</dt>
                <dd>
                  {{ unit.study_abroad === true ? $t('unit.available') : unit.study_abroad === false ? $t('unit.notAvailable') : $t('unit.notStated') }}
                </dd>
              </div>
              <div v-if="unit.quota_info" class="details-full">
                <dt>{{ $t('unit.quotaInfo') }}</dt>
                <dd class="pre link-prose">
                  <template v-for="(part, pi) in linkify(unit.quota_info)" :key="pi">
                    <a v-if="part.href" :href="part.href" rel="noopener nofollow external" target="_blank">{{ part.text }}</a>
                    <template v-else>{{ part.text }}</template>
                  </template>
                </dd>
              </div>
              <div v-if="unit.handbook_version"><dt>{{ $t('unit.version') }}</dt><dd>{{ unit.handbook_version }}</dd></div>
              <div v-if="(unit.available_years || []).length > 1" class="years-row">
                <dt>{{ $t('unit.handbookYears') }}</dt>
                <dd class="years">
                  <template v-for="y in [...unit.available_years].sort()" :key="y">
                    <strong v-if="y === unit.academic_year">{{ y }}</strong>
                    <a v-else href="#" @click.prevent="pickYear(y)">{{ y }}</a>
                  </template>
                </dd>
              </div>
            </dl>
          </FoldCard>

          <section v-if="!cnReadonly" id="ask" class="blk blk--plain section ask">
            <h2 class="sec-title">{{ $t('unit.askAbout', { code: unit.unit_code }) }}</h2>
            <p class="tiny muted">{{ $t('unit.askHint') }}</p>
            <SearchInput
              v-model="question"
              :placeholder="$t('unit.askPlaceholder', { code: unit.unit_code })"
              @submit="ask"
            />
            <p class="suggestions tiny">
              <button v-for="s in suggestions" :key="s" class="chip-btn" @click="ask(s)">{{ s }}</button>
            </p>
            <Skeleton v-if="asking" :lines="3" />
            <p v-else-if="askError" class="tiny bad-text" role="alert">{{ askError }}</p>
            <AnswerBlocks
              v-else-if="answer"
              :answer="answer"
              :suggest="!answer.answer_type?.startsWith('handbook')"
              class="answer"
              @ask="ask"
            />
          </section>

          <section v-if="!cnReadonly" id="community" class="blk blk--plain section">
            <div class="card-head">
              <h2>{{ $t('unit.discussionsAbout', { code: unit.unit_code }) }}</h2>
              <SourceBadge kind="community" />
            </div>
            <p class="tiny muted">{{ $t('unit.discussionsNote') }}</p>
            <div v-if="discussions?.results?.length" class="grid">
              <PostCard v-for="post in discussions.results" :key="post.id" :post="post" />
            </div>
            <EmptyState
              v-else
              :title="$t('unit.noDiscussions')"
              :hint="$t('unit.noDiscussionsHint')"
            >
              <NuxtLink :to="`/community?unit=${unit.unit_code}`" class="btn">
                {{ $t('unit.startDiscussion') }}
              </NuxtLink>
            </EmptyState>
          </section>
        </div>

        <aside class="side">
          <div class="actions">
            <div class="blk blk--plain">
              <ClientOnly>
                <button v-if="!inPlan" type="button" class="btn btn--ink wide press" @click="addToMyPlan">
                  <PlanIcon name="plus" :size="18" />
                  {{ locale === 'zh' ? '加入选课规划' : 'Add to plan' }}
                </button>
                <NuxtLink v-else to="/plan" class="btn wide in-plan press">
                  <PlanIcon name="check" :size="18" />
                  {{ locale === 'zh' ? '已在规划中，去看看' : 'In my plan, open it' }}
                </NuxtLink>
                <template #fallback><span class="btn btn--ink wide" aria-hidden="true">{{ locale === 'zh' ? '加入选课规划' : 'Add to plan' }}</span></template>
              </ClientOnly>
              <p class="blk-note">{{ locale === 'zh' ? '加进去后会自动检查先修和开课学期' : 'Checks prerequisites and semesters' }}</p>
            </div>
            <NuxtLink
              class="row-card"
              :to="{
                path: '/units/compare',
                query: (unit.available_years || []).length > 1
                  ? { code: unit.unit_code, from: unit.available_years[1], to: unit.available_years[0] }
                  : { code: unit.unit_code }
              }"
            >
              <span class="ico"><PlanIcon name="repeat" :size="22" /></span>
              <span class="grow">
                <b>{{ locale === 'zh' ? '比较年份变化' : 'Compare years' }}</b>
                <small>{{
                  (unit.available_years || []).length > 1
                    ? (locale === 'zh' ? `${unit.available_years[1]} 和 ${unit.available_years[0]}` : `${unit.available_years[1]} and ${unit.available_years[0]}`)
                    : (locale === 'zh' ? '目前只收录一个年份' : 'One recorded year so far')
                }}</small>
              </span>
              <PlanIcon name="chevron" :size="18" />
            </NuxtLink>
            <NuxtLink class="row-card" :to="{ path: '/tree', query: { unit: unit.unit_code, campus } }">
              <span class="ico ico--lime"><PlanIcon name="tree" :size="22" /></span>
              <span class="grow">
                <b>{{ locale === 'zh' ? '查看先修图' : 'Prerequisite tree' }}</b>
                <small>{{ locale === 'zh' ? '前后要修哪些课' : 'What comes before and after' }}</small>
              </span>
              <PlanIcon name="chevron" :size="18" />
            </NuxtLink>
            <NuxtLink class="row-card" to="/plan">
              <span class="ico ico--butter"><PlanIcon name="columns" :size="22" /></span>
              <span class="grow">
                <b>{{ $t('nav.plan') }}</b>
                <small>{{ locale === 'zh' ? '按学期排课' : 'Lay out your semesters' }}</small>
              </span>
              <PlanIcon name="chevron" :size="18" />
            </NuxtLink>
          </div>
          <div class="blk source">
            <h2 class="blk-title">{{ $t('unit.officialSource') }}</h2>
            <p class="small">
              <a :href="unit.source_url" rel="noopener external" target="_blank">
                Monash Handbook {{ unit.academic_year }} ↗
              </a>
            </p>
            <LastChecked :value="unit.last_checked" />
            <p class="tiny">
              {{ $t('unit.handbookVersion', { version: unit.handbook_version || $t('unit.notStated') }) }}
              {{ $t('unit.moodleNote') }}
            </p>
          </div>
          <nav class="toc" :aria-label="$t('unit.onThisPage')">
            <h2 class="toc-title">{{ $t('unit.onThisPage') }}</h2>
            <a
              v-for="s in sections"
              :key="s.id"
              :href="`#${s.id}`"
              :class="{ on: current === s.id }"
              :aria-current="current === s.id ? 'location' : undefined"
            >{{ s.label }}</a>
          </nav>
        </aside>
      </div>
    </article>
  </div>
</template>

<style scoped>
.withdrawn {
  margin: 0 0 var(--s3); padding: var(--s3) var(--s4); border-radius: var(--radius-sm);
  background: var(--butter); color: var(--text);
}
.mb { margin-bottom: var(--s5); }
.measure { max-width: none; }

/* Header ---------------------------------------------------------------------- */
.back { transform: rotate(180deg); }
.crumb { display: inline-flex; align-items: center; gap: 4px; min-height: 44px; margin-top: calc(-1 * var(--s3)); color: var(--on-block); font-size: var(--text-sm); }
.hero { min-height: 210px; padding-right: 214px; }
.hero h1 { font-size: var(--text-heading); line-height: 1.35; letter-spacing: -0.01em; }
.hero .code { display: block; margin-bottom: 4px; font-size: clamp(2.75rem, 1.9rem + 3.4vw, 4.75rem); line-height: 1.05; letter-spacing: -0.03em; }
.facts { margin: 18px 0 0; }
.facts .pill { padding: 5px 13px; font-size: var(--text-sm); }
.chip--rating { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0 6px; }
.chip--rating:hover { text-decoration: none; color: var(--brand); }
.hero .art { position: absolute; right: 30px; bottom: 26px; width: 158px; }
.under { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2) var(--s4); margin: 12px 4px 16px; }

/* Layout ------------------------------------------------------------------------ */
.body { display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: 22px; align-items: start; }
/* A grid item defaults to min-width:auto, so a wide table inside .scroll-x
   would stretch the page instead of scrolling. */
.body > *, .content > * { min-width: 0; }
.content { display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; }
.section { overflow: visible; }
.section[id] { scroll-margin-top: calc(var(--header-h) + var(--s4)); }
.card-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px var(--s3); margin-bottom: 18px; }
.sec-title { margin-bottom: var(--s4) !important; }
.link-block { display: grid; gap: 6px; align-content: start; min-height: 132px; }
.link-block .fig-unit { margin-left: 3px; font-size: var(--text-body); letter-spacing: 0; }
.pre { white-space: pre-line; }
.side-label {
  font-family: var(--font); font-size: var(--text-xs); font-weight: 600;
  color: var(--muted); margin-bottom: var(--s3);
}

/* Offerings ---------------------------------------------------------------------- */
.offer-table { width: 100%; border-collapse: collapse; font-size: 0.93rem; }
.offer-table thead th {
  text-align: left; font-size: 0.8rem; font-weight: 600; color: var(--muted);
  padding: var(--s2) var(--s3); background: var(--surface-2);
}
.offer-table td, .offer-table .period { padding: var(--s2) var(--s3); border-top: 1px solid var(--border); text-align: left; vertical-align: top; }
/* The period is a row header, not a column header: no caps, no shading. */
.offer-table tbody th.period {
  font-weight: 600; font-size: inherit; color: var(--text); background: none;
  text-transform: none; letter-spacing: normal; border-bottom: 0;
}
.offer-table { border-bottom: 1px solid var(--border); }
.offer-table tr.here td { background: var(--blue-50); }

/* Contacts ------------------------------------------------------------------------ */
.contact-groups { display: grid; gap: var(--s4); }
.contact-list { list-style: none; margin: 0; padding: 0; display: grid; gap: var(--s3); }
.contact-card {
  padding: var(--s3) var(--s4); border: 1px solid var(--border); border-radius: var(--radius-sm);
  display: grid; gap: var(--s1);
}
.contact-card.here { background: var(--blue-50); border-color: transparent; }
.contact-top { display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--s2); }
.contact-name { font-weight: 600; }
.contact-detail { font-size: 0.88rem; }
.contact-org, .contact-scope { margin: 0; }
.contact-links { display: flex; flex-wrap: wrap; gap: var(--s3); font-size: 0.9rem; }
.contact-link { overflow-wrap: anywhere; text-decoration: underline; text-underline-offset: 2px; }
.contact-scopes { margin: var(--s1) 0 0; padding-left: var(--s4); }
.extra-note { margin-top: var(--s4); padding-top: var(--s3); border-top: 1px solid var(--border); }
.link-prose a { overflow-wrap: anywhere; text-decoration: underline; text-underline-offset: 2px; }

/* Assessment ---------------------------------------------------------------------- */
.verdict { margin-bottom: var(--s3); padding: 12px 16px; border-radius: var(--radius-sm); background: var(--surface-2); }
.sets { margin: 0 0 18px; }
.sets p { margin: 0 0 var(--s2); }
.set {
  min-height: 40px; padding: 6px 16px; border: 0; border-radius: 20px; background: var(--surface-2);
  color: var(--text); font: inherit; font-size: var(--text-sm); font-weight: 600; text-align: left; cursor: pointer;
}
.set[aria-pressed='true'] { background: var(--text); color: var(--surface); }
.bars { display: flex; align-items: flex-end; gap: 14px; margin: 0 0 var(--s4); }
.bar { flex: 1; min-width: 0; text-align: center; transition: opacity 0.18s var(--ease-out); }
.bar b { display: block; font-size: var(--text-block); font-variant-numeric: tabular-nums; }
.bar i { display: block; margin: 5px 0 8px; border-radius: 14px; }
/* Two lines for every name, so the bars share one floor. */
.bar span { display: -webkit-box; height: 2.9em; overflow: hidden; -webkit-box-orient: vertical; -webkit-line-clamp: 2; color: var(--on-block); font-size: var(--text-sm); line-height: 1.45; }
.dim { opacity: 0.38; }
.weight-bar { display: flex; gap: 3px; height: 26px; margin: 0 0 var(--s4); border-radius: 10px; overflow: hidden; }
.segment { flex-basis: 0; min-width: 4px; transition: opacity 0.18s var(--ease-out); }
.segment--rest { background: var(--surface-2); }
.assess-list { list-style: none; margin: 0 0 var(--s4); padding: 0; }
.assess {
  display: grid; grid-template-columns: 12px minmax(0, 1fr) auto; gap: var(--s3); align-items: start;
  padding: var(--s3) 0; border-top: 1px solid var(--border); transition: opacity 0.18s var(--ease-out);
}
.dot { width: 12px; height: 12px; border-radius: 4px; margin-top: 6px; border: 1.5px solid var(--border-strong); }
.assess-name { margin: 0; font-weight: 500; }
.assess-meta { margin: 2px 0 0; display: flex; flex-wrap: wrap; gap: var(--s2); align-items: center; font-size: 0.82rem; color: var(--muted); }
.assess-desc { margin: var(--s2) 0 0; color: var(--muted); }
.assess-hurdle-detail {
  margin: var(--s2) 0 0; padding: var(--s2) var(--s3); border-radius: var(--radius-sm);
  background: var(--warning-bg); color: var(--warning);
}
.hurdle { padding: 0 8px; border-radius: 4px; background: var(--warning-bg); color: var(--warning); font-weight: 600; }
.assess-weight { font-weight: 700; font-variant-numeric: tabular-nums; }
.statement {
  margin-top: var(--s4); padding: var(--s3) var(--s4); border-radius: var(--radius-sm);
  background: var(--surface-2);
}

/* Requisites ---------------------------------------------------------------------- */
.before-after { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s6); }
.enrol-rules { margin-top: var(--s5); padding-top: var(--s4); border-top: 1px solid var(--border); }
.enrol-rule-group + .enrol-rule-group { margin-top: var(--s3); }
.enrol-rule-title { margin: 0 0 var(--s2); font-weight: 600; }
.req + .req { margin-top: var(--s5); }
.req-type { text-transform: capitalize; }
.req-hint { margin: 0 0 var(--s2); }
.req-group ul { margin: var(--s2) 0; padding-left: var(--s5); }
.outcomes { padding-left: var(--s5); }
.outcomes li + li { margin-top: var(--s2); }

/* Workload ---------------------------------------------------------------------- */
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: var(--s3); margin-bottom: var(--s4); }
.tile {
  display: grid; gap: 2px; padding: var(--s3) var(--s4); align-content: start;
  border: 1px solid var(--border); border-radius: var(--radius-sm);
}
.tile--strong { background: var(--blue-50); border-color: transparent; }
.tile-label { font-size: 0.78rem; color: var(--muted); }
.tile-value { font-weight: 600; }
.tile-note { font-size: 0.78rem; color: var(--muted); }

/* Resources, fits, FAQ, details ---------------------------------------------------- */
.res-group + .res-group { margin-top: var(--s4); }
.res-list { margin: 0 0 var(--s3); padding-left: var(--s5); }
.res-list li + li { margin-top: var(--s2); }
.res-list a { overflow-wrap: anywhere; text-decoration: underline; text-underline-offset: 2px; }
.fits { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: var(--s3); }
.fit {
  display: grid; gap: var(--s1); padding: var(--s3) var(--s4); color: var(--text);
  border: 1px solid var(--border); border-radius: var(--radius-sm);
}
.fit:hover { border-color: var(--brand); text-decoration: none; }
.fit-top { display: flex; justify-content: space-between; gap: var(--s2); font-size: 0.75rem; color: var(--muted); }
.fit-code { font-weight: 600; color: var(--navy); }
.fit-title { font-weight: 600; }
.fit-parts { font-size: 0.8rem; color: var(--muted); }
.faq { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s5) var(--s6); }
.qa h3 { font-family: var(--font); font-size: 0.98rem; margin-bottom: var(--s1); }
.qa p { margin: 0; color: var(--muted); font-size: 0.93rem; }
.details { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: var(--s6); margin: 0; }
.details > div {
  display: flex; justify-content: space-between; gap: var(--s3);
  padding: var(--s2) 0; border-bottom: 1px solid var(--border); font-size: 0.93rem;
}
.details dt { color: var(--muted); }
.details dd { margin: 0; text-align: right; font-weight: 500; }
.details .details-full { grid-column: 1 / -1; flex-direction: column; gap: var(--s1); }
.details .details-full dd { text-align: left; font-weight: 400; }
.years { display: flex; flex-wrap: wrap; gap: var(--s2); justify-content: flex-end; }

/* Ask, community ------------------------------------------------------------------- */
.suggestions { display: flex; flex-wrap: wrap; gap: var(--s2); margin: var(--s3) 0; }
.chip-btn {
  min-height: 40px; padding: 0 15px; border: 0; border-radius: var(--radius-pill); background: var(--surface-2);
  color: var(--on-block); font: inherit; font-size: var(--text-sm); font-weight: 600; cursor: pointer;
}
.chip-btn:hover { background: var(--surface-3); color: var(--text); }
.answer { margin-top: var(--s4); }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: var(--s3); }

/* Side ----------------------------------------------------------------------------- */
.side { display: grid; gap: 14px; align-self: stretch; align-content: start; }
.actions { display: grid; gap: 10px; }
.actions .blk { padding: 18px; }
.wide { width: 100%; min-height: 50px; gap: 7px; justify-content: center; }
.in-plan { background: var(--lime-deep); color: var(--on-lime-deep); }
.actions .blk-note { margin-top: 10px; }
.source p { margin: 6px 0; }
.source .tiny { margin-bottom: 0; color: var(--on-block); }
.toc {
  position: sticky; top: calc(var(--header-h) + var(--s4)); display: grid; padding: 8px 0;
  max-height: calc(100vh - var(--header-h) - var(--s6)); overflow-y: auto; overscroll-behavior: contain;
}
.toc-title { margin: 0 0 var(--s2) 14px; color: var(--muted); font-size: var(--text-sm); font-weight: 600; letter-spacing: 0; }
.toc a { padding: 7px 14px; border-radius: 11px; color: var(--on-block); font-size: 0.9rem; }
.toc a:hover { background: var(--surface-2); color: var(--text); text-decoration: none; }
.toc a.on { background: var(--surface-2); color: var(--text); font-weight: 700; }

@media (max-width: 960px) {
  .body { grid-template-columns: minmax(0, 1fr); }
  /* The plan button and the tools come before the long read. */
  .side { display: contents; }
  .actions { order: -1; grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .actions .blk { grid-column: 1 / -1; display: flex; align-items: center; gap: var(--s4); padding: 14px 16px; }
  .actions .wide { width: auto; flex: none; }
  .actions .blk-note { margin: 0; }
  .toc { display: none; }
}
@media (max-width: 700px) {
  .before-after, .faq, .details { grid-template-columns: minmax(0, 1fr); gap: var(--s5); }
  .details { gap: 0; }
  .hero { min-height: 0; padding-right: 17px; }
  .hero .code { padding-right: 96px; }
  .hero .art { top: 16px; right: 14px; bottom: auto; width: 74px; }
  .content { gap: 10px; }
  .actions { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 8px; }
  .actions .blk { display: block; padding: 14px; }
  .actions .wide { width: 100%; }
  .actions .blk-note { margin-top: 8px; }
  .actions .row-card:last-child { grid-column: 1 / -1; min-height: 56px; }
  .actions .row-card { gap: 9px; padding: 10px; }
  .actions .row-card > .icon { display: none; }
  .bars { gap: 8px; }
  .bar span { font-size: var(--text-xs); }
}
</style>
