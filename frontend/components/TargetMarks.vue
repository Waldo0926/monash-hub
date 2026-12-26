<script setup lang="ts">
/**
 * What the final exam has to bring, unit by unit, on the WAM and GPA page.
 *
 * A unit code brings the level, the credit points and the assessment weights
 * from the Handbook. All of them can be changed, because Moodle has the last
 * word on weights. Only the code is sent, the marks stay in this browser.
 */
import { MALAYSIA, inferLevelFromCode, type MarkEntry, type MarksReference } from '~/utils/marks'
import { assessmentSets, type ScopedItem } from '~/utils/assessmentSets'
import {
  MOST_UNITS, UNIT_CODE, blankUnit, fillScores, fromHandbook, isUngraded, isUsed, moodleScores, needed, project, readScore, shortName, standing, upTo1,
  type TargetItem, type TargetUnit
} from '~/utils/examTarget'

const props = defineProps<{ entries: MarkEntry[]; reference: MarksReference; scale: string }>()

const { $t, $term } = useNuxtApp()
const { locale } = useLocale()
const { campus } = useCampusPreference()
const { courses } = useSchool(computed(() => (campus.value === 'australia' ? 'Australia/Melbourne' : 'Asia/Kuala_Lumpur')))

const KEY = 'mh_targets'
const TINTS = ['sky', 'butter', 'pink', 'lime']
const units = ref<TargetUnit[]>([1, 2, 3, 4].map(blankUnit))
const busy = ref<number[]>([])
const problems = ref<Record<number, string>>({})
let loaded = false

onMounted(() => {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || 'null')
    if (Array.isArray(saved) && saved.length && saved.every(u => typeof u?.id === 'number' && Array.isArray(u.items) && Array.isArray(u.sets))) units.value = saved
  } catch { /* unreadable, start with four empty ones */ }
  loaded = true
})
watch(units, list => {
  if (!loaded) return
  try {
    localStorage.setItem(KEY, JSON.stringify(list))
  } catch { /* private mode, or the quota is full */ }
}, { deep: true })

const nextId = (list: { id: number }[]) => Math.max(0, ...list.map(x => x.id)) + 1
const addUnit = () => units.value.push(blankUnit(nextId(units.value)))
const dropUnit = (unit: TargetUnit) => { units.value = units.value.filter(u => u.id !== unit.id) }
const addItem = (unit: TargetUnit, name = '', exam = false) =>
  unit.items.push({ id: nextId(unit.items), name, weight: null, score: '', exam, hurdle: false, least: null })
const dropItem = (unit: TargetUnit, item: TargetItem) => { unit.items = unit.items.filter(x => x.id !== item.id) }

/** Two rows to fill in, for a unit the Handbook cannot help with. */
function byHand(unit: TargetUnit) {
  if (unit.items.length) return
  addItem(unit, $t('target.coursework'))
  addItem(unit, $t('target.exam'), true)
}

const scoresOf = (code: string) => courses.value.filter(c => code && c.code === code).flatMap(c => moodleScores(c.marks))
watch(courses, () => {
  for (const unit of units.value) unit.items = fillScores(unit.items, scoresOf(unit.code))
})

interface Detail {
  title: string
  academic_year: number
  credit_points: string | null
  level: string | null
  assessment_summary: string | null
  assessments: ({ name: string | null; type: string | null; weight: string | null; hurdle: string | null; hurdle_detail: string | null } & ScopedItem)[]
  offerings: { campus: string; campus_raw: string; teaching_period: string; teaching_period_raw: string; short: string | null }[]
}

async function load(unit: TargetUnit) {
  const code = unit.code
  Object.assign(unit, { ...blankUnit(unit.id), code, goal: unit.goal, level: inferLevelFromCode(code) })
  problems.value[unit.id] = ''
  busy.value.push(unit.id)
  const got = await apiFetch<Detail>(`/v1/units/${code}?locale=${locale.value}`).catch((error: { status?: number; statusCode?: number }) => error)
  busy.value = busy.value.filter(id => id !== unit.id)
  // Another code may have been typed, or the card removed, while this one was loading
  const now = units.value.find(u => u.id === unit.id)
  if (!now || now.code !== code) return
  if (!('assessments' in got)) {
    problems.value[unit.id] = $t((got.status ?? got.statusCode) === 404 ? 'target.notFound' : 'target.offline', { code })
    return byHand(now)
  }
  const here = campus.value === 'australia' ? 'Clayton' : 'Malaysia'
  now.title = got.title
  now.credit = Number(got.credit_points) || 6
  now.level = Number(/\d+/.exec(got.level ?? '')?.[0]) || now.level
  now.year = got.academic_year
  now.ungraded = isUngraded(got.assessment_summary)
  now.sets = assessmentSets(got.assessments, got.offerings, here).map(set => ({
    label: [...new Set(set.offerings.map(o => {
      const period = got.offerings.find(x => x.teaching_period_raw === o.teaching_period_raw)?.teaching_period ?? o.teaching_period_raw
      return o.campus_raw === here ? period : `${o.campus_raw} ${period}`
    }))].join(locale.value === 'zh' ? '、' : ', '),
    items: fromHandbook(set.items, type => (type && $term('assessmentType', type)) || '')
  }))
  pickSet(now, 0)
}

function pickSet(unit: TargetUnit, at: number) {
  unit.set = at
  unit.items = fillScores((unit.sets[at]?.items ?? []).map(x => ({ ...x })), scoresOf(unit.code))
  if (!unit.ungraded) byHand(unit)
}

function typeCode(unit: TargetUnit, event: Event) {
  const input = event.target as HTMLInputElement
  const code = input.value.trim().toUpperCase()
  if (code === unit.code) return
  unit.code = code
  if (UNIT_CODE.test(code)) void load(unit)
}
function pickLevel(unit: TargetUnit, event: Event) {
  unit.level = Number((event.target as HTMLSelectElement).value) || null
  if (unit.level) byHand(unit)
}

// --- the answer ---------------------------------------------------------------

const goals = computed(() => props.reference.grade_bands.filter(b => b.floor >= 50).sort((a, b) => a.floor - b.floor))
const levels = (unit: TargetUnit) => [...new Set([1, 2, 3, 4, 5, ...(unit.level ? [unit.level] : [])])].sort((a, b) => a - b)

/** What to score, with the minimum of the one item left taken into account. */
function aim(unit: TargetUnit, goal: number): number | null {
  const at = standing(unit)
  const need = needed(at, goal)
  return need === null ? null : at.left.length === 1 ? Math.max(need, at.left[0]!.least ?? 0) : need
}
function chip(unit: TargetUnit, goal: number): string {
  const need = aim(unit, goal)
  if (need === null) return ''
  return need > 100 ? $t('target.no') : need <= 0 ? $t('target.yes') : upTo1(need)
}

const cards = computed(() => units.value.map(unit => {
  const at = standing(unit)
  const need = aim(unit, unit.goal)
  const plain = needed(at, unit.goal)
  const names = (list: TargetItem[]) => list.map(x => shortName(x.name)).join(locale.value === 'zh' ? '、' : ', ')
  const notes: string[] = []
  let line = ''
  let big = ''
  if (unit.ungraded) line = $t('target.ungraded')
  else if (at.unread.length) line = $t('target.unread', { name: names(at.unread) })
  else if (!at.total) line = $t('target.noWeights')
  else if (!at.ready) line = $t('target.total', { total: Number(at.total.toFixed(2)) })
  else if (!at.left.length) line = $t('target.done', { mark: Number(at.earned.toFixed(1)) })
  else if (need! > 100) line = $t('target.over', { most: Number((at.earned + at.leftWeight).toFixed(1)) })
  else if (need! <= 0) line = $t('target.sure', { goal: unit.goal })
  else {
    big = upTo1(need!)
    line = at.left.length === 1 ? $t('target.one', { name: shortName(at.left[0]!.name), goal: unit.goal }) : $t('target.many', { count: at.left.length, goal: unit.goal })
  }
  if (at.ready && !unit.ungraded) {
    for (const x of at.failed) notes.push($t('target.failed', { name: shortName(x.name), least: x.least! }))
    for (const x of at.left) if (x.least !== null && plain !== null && plain < x.least) notes.push($t('target.least', { name: shortName(x.name), least: x.least }))
  }
  const strict = unit.items.filter(x => x.hurdle && x.least === null)
  if (strict.length && !unit.ungraded) notes.push($t('target.hurdle', { name: names(strict) }))
  if (unit.year && !unit.ungraded && at.left.some(x => x.exam && !x.hurdle)) notes.push($t('target.noLeast'))
  return { unit, at, big, line, notes, scores: scoresOf(unit.code), warn: at.ready && need !== null && need > 100 }
}))

const used = computed(() => units.value.filter(u => isUsed(u) && !u.ungraded))
const after = computed(() => project(props.entries, units.value, props.reference))
const figures = computed(() => ([
  ['WAM', after.value.now.wam, after.value.then.wam],
  ['GPA', after.value.now.gpa, after.value.then.gpa],
  ...(props.scale === MALAYSIA ? [['CGPA', after.value.now.cgpa, after.value.then.cgpa]] : [])
] as [string, number | null, number | null][]).map(([name, now, then]) => ({ name, now: now?.toFixed(2) ?? '', then: then?.toFixed(2) ?? '—' })))
</script>

<template>
  <section id="final" class="target">
    <div class="sec-line"><h2>{{ $t('target.title') }}</h2></div>
    <p class="lead-in">{{ $t('target.help') }}</p>

    <div class="cards">
      <article v-for="({ unit, at, big, line, notes, scores, warn }, i) in cards" :key="unit.id" class="blk card" :class="`blk--${TINTS[i % TINTS.length]}`">
        <div class="top">
          <input
            class="field code"
            :value="unit.code"
            maxlength="7"
            autocapitalize="characters"
            autocomplete="off"
            spellcheck="false"
            :placeholder="$t('target.code')"
            :aria-label="$t('marks.colUnit')"
            @input="typeCode(unit, $event)"
          >
          <select class="field level" :value="unit.level ?? ''" :aria-label="$t('marks.colLevel')" @change="pickLevel(unit, $event)">
            <option value="">{{ $t('target.level') }}</option>
            <option v-for="n in levels(unit)" :key="n" :value="n">Level {{ n }}</option>
          </select>
          <button v-if="units.length > 1" type="button" class="mini" :aria-label="$t('marks.colRemove')" @click="dropUnit(unit)"><PlanIcon name="close" :size="15" /></button>
        </div>

        <p v-if="busy.includes(unit.id)" class="blk-note" role="status">{{ $t('target.loading') }}</p>
        <p v-else-if="problems[unit.id]" class="blk-note" role="status">{{ problems[unit.id] }}</p>
        <p v-else-if="unit.title" class="blk-note">{{ unit.title }}</p>
        <p v-else-if="!isUsed(unit)" class="blk-note">{{ $t('target.start') }}</p>

        <label v-if="unit.sets.length > 1" class="sets">
          <span>{{ $t('target.sets') }}</span>
          <select class="field" :value="unit.set" @change="pickSet(unit, Number(($event.target as HTMLSelectElement).value))">
            <option v-for="(set, n) in unit.sets" :key="n" :value="n">{{ set.label }}</option>
          </select>
        </label>

        <template v-if="unit.items.length && !unit.ungraded">
          <div class="cols" aria-hidden="true"><span>{{ $t('target.item') }}</span><span>{{ $t('target.weight') }}</span><span>{{ $t('target.score') }}</span><span /></div>
          <ul class="items">
            <li v-for="item in unit.items" :key="item.id">
              <input v-model="item.name" class="field name" :title="item.name" :aria-label="$t('target.item')" :placeholder="$t('target.item')">
              <input v-model.number="item.weight" class="field num" type="number" min="0" max="100" inputmode="decimal" placeholder="—" :aria-label="`${item.name} ${$t('target.weight')}`">
              <input v-model="item.score" class="field num" :class="{ bad: item.score.trim() && readScore(item.score) === null }" autocomplete="off" :list="scores.length ? `moodle-${unit.id}` : undefined" :placeholder="$t('target.notYet')" :aria-label="`${item.name} ${$t('target.score')}`">
              <button type="button" class="mini" :aria-label="$t('target.dropItem', { name: item.name })" @click="dropItem(unit, item)"><PlanIcon name="close" :size="13" /></button>
            </li>
          </ul>
          <datalist v-if="scores.length" :id="`moodle-${unit.id}`"><option v-for="(s, n) in scores" :key="n" :value="s.score">{{ s.name }}</option></datalist>
          <button type="button" class="link-btn" @click="addItem(unit)"><PlanIcon name="plus" :size="14" />{{ $t('target.addItem') }}</button>
        </template>

        <div v-if="isUsed(unit) && !busy.includes(unit.id)" class="answer">
          <template v-if="!unit.ungraded">
            <div class="goals" role="group" :aria-label="$t('target.goal')">
              <button v-for="band in goals" :key="band.grade" type="button" class="goal" :class="{ on: unit.goal === band.floor }" :aria-pressed="unit.goal === band.floor" @click="unit.goal = band.floor">
                <b>{{ band.grade }}</b><small>{{ chip(unit, band.floor) || band.floor }}</small>
              </button>
              <label class="own"><small>{{ $t('target.goal') }}</small><input v-model.number="unit.goal" class="field num" type="number" min="0" max="100" inputmode="numeric"></label>
            </div>
          </template>
          <p v-if="big" class="big"><RollNumber class="fig fig--md" :value="big" /><span class="pill pill--veil">{{ $t('target.outOf') }}</span></p>
          <p class="line" :class="{ warn }" aria-live="polite">{{ line }}</p>
          <p v-for="note in notes" :key="note" class="blk-note">{{ note }}</p>
          <p v-if="unit.year" class="blk-note">{{ $t('target.source', { year: unit.year }) }} <NuxtLink :to="`/units/${unit.code}`">{{ $t('target.open') }}</NuxtLink></p>
          <p v-if="at.ready && at.earned > 0 && at.left.length" class="blk-note">{{ $t('target.earned', { mark: Number(at.earned.toFixed(1)) }) }}</p>
        </div>
      </article>
    </div>

    <button v-if="units.length < MOST_UNITS" type="button" class="btn btn--ghost btn--small add" @click="addUnit"><PlanIcon name="plus" :size="14" />{{ $t('target.addUnit') }}</button>

    <div v-if="used.length" class="blk blk--peach after">
      <div>
        <h3 class="blk-title">{{ $t('target.after', { count: used.length }) }}</h3>
        <p class="blk-note">{{ $t('target.afterHelp') }}</p>
      </div>
      <dl>
        <div v-for="f in figures" :key="f.name">
          <dt>{{ f.name }}</dt>
          <dd><RollNumber class="fig fig--md" :value="f.then" /></dd>
          <dd class="blk-note">{{ f.now ? $t('target.now', { value: f.now }) : $t('target.noNow') }}</dd>
        </div>
      </dl>
    </div>
  </section>
</template>

<style scoped>
.target { margin-top: var(--s6); scroll-margin-top: 130px; }
.lead-in { margin: 0 0 var(--s4); color: var(--on-block); }
.cards { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; align-items: start; }
.card { overflow: visible; }
.card > .blk-note { margin-top: 8px; }
.field { width: 100%; height: 44px; padding: 0 12px; border: 0; border-radius: 13px; background: var(--veil); color: var(--text); font: inherit; font-size: 1rem; }
.top { display: grid; grid-template-columns: minmax(0, 1fr) 124px auto; gap: 8px; }
.code { font-weight: 700; }
.code::placeholder { font-weight: 400; }
.mini { display: inline-grid; place-items: center; width: 44px; height: 44px; border: 0; border-radius: 50%; background: none; color: var(--on-block); cursor: pointer; }
.mini:hover { background: var(--veil); color: var(--text); }
.sets { display: grid; gap: 4px; margin-top: 10px; font-size: var(--text-sm); font-weight: 600; }

.cols, .items li { display: grid; grid-template-columns: minmax(0, 1fr) 68px 84px 44px; gap: 6px; align-items: center; }
.cols { margin-top: 14px; white-space: nowrap; color: var(--on-block); font-size: var(--text-xs); font-weight: 600; }
.cols span:nth-child(2), .cols span:nth-child(3) { text-align: center; }
.cols span:first-child { padding-left: 12px; }
.items { display: grid; gap: 6px; margin: 4px 0 0; padding: 0; list-style: none; }
.name { overflow: hidden; font-size: var(--text-sm); text-overflow: ellipsis; }
.num { padding: 0 6px; text-align: center; font-variant-numeric: tabular-nums; -moz-appearance: textfield; appearance: textfield; }
.num::-webkit-outer-spin-button, .num::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.num::-webkit-calendar-picker-indicator { display: none !important; }
.bad { box-shadow: inset 0 0 0 2px var(--danger); }
.link-btn { gap: 5px; min-height: 44px; color: var(--text); font-weight: 600; }

.answer { margin-top: 12px; }
.answer p { margin: 0; }
.goals { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; margin-bottom: 14px; }
.goal, .own { display: grid; align-content: center; justify-items: center; min-height: 60px; padding: 6px 2px; border: 0; border-radius: 16px; background: var(--veil); color: var(--text); font: inherit; line-height: 1.35; }
.goal { cursor: pointer; }
.goal small, .own small { font-size: var(--text-xs); white-space: nowrap; }
.goal.on { background: var(--ink); color: var(--text-inverse); }
.own { gap: 2px; padding: 6px 6px; }
.own input { height: 26px; border-radius: 8px; background: none; font-weight: 700; }
.big { display: flex; align-items: center; gap: 10px; }
.answer .line { margin: 6px 0 4px; font-weight: 700; }
.answer .warn { color: var(--danger); }
.answer a { white-space: nowrap; }
.add { min-height: 44px; margin-top: 14px; }

.after { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s3) var(--s6); margin-top: 14px; }
.after > div { flex: 1 1 300px; }
.after dl { display: flex; flex: 1 1 320px; gap: var(--s3) var(--s5); margin: 0; }
.after dl > div { flex: 1; }
.after dt { font-size: var(--text-sm); font-weight: 600; }
.after dd { margin: 0; white-space: nowrap; }

@media (max-width: 760px) {
  .cards { grid-template-columns: minmax(0, 1fr); }
  .cols, .items li { grid-template-columns: minmax(0, 1fr) 58px 76px 34px; }
  .items .mini { width: 34px; }
  .after dl { gap: var(--s3); }
}
</style>
