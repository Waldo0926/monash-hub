<script setup lang="ts">
/**
 * WAM and GPA: what they are, what yours is, and what you need next semester.
 *
 * Three things a generic calculator on the internet cannot do, and they are the
 * reason this page exists rather than a link to one:
 *
 * 1. **It knows the units.** Type FIT1008 and the credit points and level that
 *    decide the weighting come out of the Handbook, not out of the student's
 *    memory. Getting the level wrong is the single commonest way a homemade
 *    calculation goes wrong, because Level 1 units count half.
 * 2. **It knows which campus you are at.** Malaysia scores on CGPA, where a
 *    Credit is 2.85 rather than 2.0. One table for both campuses is simply
 *    wrong for half the people reading.
 * 3. **It answers the question actually being asked**, which is not "what was
 *    my average" but "what do I need this semester".
 *
 * The marks never leave the browser. The server supplies the scoring tables and
 * the unit weights; the arithmetic runs here, and the entries are kept in
 * localStorage on this device only.
 *
 * The layout follows the course map: the units on the left, grouped by level
 * because the level is what sets the weight, and the totals in a panel on the
 * right that stays on screen while the marks are typed. On a phone the panel
 * drops below the list, so a slim bar at the bottom carries the two numbers
 * instead.
 */
import {
  AUSTRALIA,
  MALAYSIA,
  applyGpa,
  applyWam,
  countable,
  gradeForMark,
  markNeeded,
  parsePastedResults,
  resolveGrade,
  type MarkEntry,
  type MarksReference
} from '~/utils/marks'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const { cnReadonly } = useSiteMode()

const { data: reference } = await useApiFetch<MarksReference>('/v1/marks/reference')

const STORAGE_KEY = 'mh_marks'
const scale = ref<string>(MALAYSIA)
const entries = ref<MarkEntry[]>([])
const pasted = ref('')
const showImport = ref(false)
const lookupNote = ref('')
let nextId = 1

/** A row nobody has typed anything into. The old page saved four of these. */
function isBlank(entry: MarkEntry): boolean {
  return !entry.unitCode?.trim() && entry.mark === null && !entry.grade && entry.creditPoints === null
}

onMounted(() => {
  // /school links straight to the paste box
  if (useRoute().query.paste) showImport.value = true
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null')
    if (saved?.entries?.length) {
      entries.value = (saved.entries as MarkEntry[])
        .filter(e => !isBlank(e))
        // The grade used to be a free text box, so "hd" and "" are both in
        // people's saved data. The picker needs the code or null.
        .map(e => ({ ...e, grade: e.grade?.trim() ? e.grade.trim().toUpperCase() : null }))
      nextId = Math.max(0, ...saved.entries.map((e: MarkEntry) => e.id)) + 1
    }
    if (saved?.scale) scale.value = saved.scale
  } catch {
    // A corrupt or unreadable store is not worth an error on screen; the page
    // simply starts empty.
  }
})

watch([entries, scale], () => {
  if (!import.meta.client) return
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ entries: entries.value, scale: scale.value }))
  } catch { /* private mode, or the quota is full */ }
}, { deep: true })

// --- the Handbook lookup ----------------------------------------------------

interface LookupResult {
  academic_year: number
  results: { unit_code: string; title: string; credit_points: number | null; level: number | null }[]
  missing: string[]
}

async function fetchUnits(codes: string[]): Promise<LookupResult | null> {
  const params = new URLSearchParams({ codes: codes.join(',') })
  try {
    return await apiFetch<LookupResult>(`/v1/marks/units?${params.toString()}`)
  } catch {
    lookupNote.value = $t('marks.lookupFailed')
    return null
  }
}

function noteMissing(result: LookupResult) {
  if (result.missing.length) {
    lookupNote.value = $t('marks.notFound', {
      year: result.academic_year,
      codes: result.missing.join(', ')
    })
  }
}

/** Fill in credit points and level from the Handbook for whatever is typed. */
async function lookup(codes: string[]) {
  const wanted = [...new Set(codes.map(c => c.trim().toUpperCase()).filter(Boolean))]
  if (!wanted.length) return
  lookupNote.value = ''
  const result = await fetchUnits(wanted)
  if (!result) return
  const byCode = new Map(result.results.map(u => [u.unit_code, u]))
  for (const entry of entries.value) {
    const found = byCode.get(entry.unitCode.trim().toUpperCase())
    if (!found) continue
    entry.title = found.title
    if (found.credit_points !== null) entry.creditPoints = found.credit_points
    if (found.level !== null) entry.level = found.level
  }
  noteMissing(result)
}

function onCodeEntered(entry: MarkEntry) {
  if (entry.unitCode.trim()) lookup([entry.unitCode])
}

// --- adding a unit ----------------------------------------------------------
//
// One line at the foot of the list instead of four empty rows. The Handbook is
// asked before the row is added, so the unit lands straight in its level group
// rather than appearing under "Level not set" and jumping a moment later.
const draftCode = ref('')
const draftMark = ref<number | null>(null)
const adding = ref(false)
const draftInput = ref<HTMLInputElement | null>(null)

async function addDraft() {
  const code = draftCode.value.trim().toUpperCase()
  if (!code || adding.value) return
  adding.value = true
  lookupNote.value = ''
  const result = await fetchUnits([code])
  const found = result?.results.find(u => u.unit_code === code)
  entries.value.push({
    id: nextId++,
    unitCode: code,
    title: found?.title ?? null,
    creditPoints: found?.credit_points ?? null,
    level: found?.level ?? null,
    mark: typeof draftMark.value === 'number' && !Number.isNaN(draftMark.value) ? draftMark.value : null,
    grade: null
  })
  if (result) noteMissing(result)
  draftCode.value = ''
  draftMark.value = null
  adding.value = false
  await nextTick()
  draftInput.value?.focus()
}

// --- removing, with a way back ------------------------------------------------
//
// Clearing used to wipe the list with no way back. Rather than ask first, it
// now happens at once and offers to undo, which is quicker for the student who
// meant it and still safe for the one who did not.
const undoState = ref<{ snapshot: MarkEntry[]; message: string } | null>(null)

function removeRow(entry: MarkEntry) {
  undoState.value = {
    snapshot: entries.value.map(e => ({ ...e })),
    message: $t('marks.removed', { code: entry.unitCode || '?' })
  }
  entries.value = entries.value.filter(e => e.id !== entry.id)
}

function clearAll() {
  if (!entries.value.length) return
  undoState.value = {
    snapshot: entries.value.map(e => ({ ...e })),
    message: $t('marks.cleared', { n: entries.value.length })
  }
  entries.value = []
  pasted.value = ''
  lookupNote.value = ''
}

function undo() {
  if (!undoState.value) return
  entries.value = undoState.value.snapshot
  undoState.value = null
}

// --- reading a screenshot -------------------------------------------------
//
// The least accurate of the three ways in, and the one students reach for
// first. It runs entirely in the browser, so the screenshot of somebody's
// transcript is not uploaded anywhere, and whatever it reads lands in the
// editable table rather than straight into a total.
const ocr = useOcr()

async function onScreenshot(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const text = await ocr.recognise(file)
  // Clear the input so choosing the same file twice still fires a change.
  input.value = ''
  if (!text.trim()) {
    if (!ocr.error.value) lookupNote.value = $t('marks.ocrNothing')
    return
  }
  pasted.value = text
  applyPaste()
  lookupNote.value = $t('marks.ocrCheck')
}

function applyPaste() {
  const rows = parsePastedResults(pasted.value)
  if (!rows.length) {
    lookupNote.value = $t('marks.pasteNothing')
    return
  }
  for (const row of rows) {
    entries.value.push({
      id: nextId++,
      unitCode: row.unitCode,
      title: null,
      creditPoints: row.creditPoints,
      level: null,
      mark: row.mark,
      grade: row.grade
    })
  }
  showImport.value = false
  pasted.value = ''
  lookup(rows.map(r => r.unitCode))
}

// --- the totals ---------------------------------------------------------------

const counted = computed(() =>
  reference.value ? countable(entries.value, reference.value) : []
)
const countedIds = computed(() => new Set(counted.value.map(e => e.id)))
const countedPoints = computed(() =>
  counted.value.reduce((sum, e) => sum + (e.creditPoints ?? 0), 0)
)
const uncounted = computed(() => entries.value.length - counted.value.length)
const wamValue = computed(() =>
  reference.value ? applyWam(entries.value, reference.value) : null
)
const gpaValue = computed(() =>
  reference.value ? applyGpa(entries.value, reference.value, scale.value) : null
)
const gpaLabel = computed(() => (scale.value === MALAYSIA ? 'CGPA' : 'GPA'))
const wamGrade = computed(() =>
  wamValue.value !== null && reference.value ? gradeForMark(wamValue.value, reference.value) : null
)

/** How many of each grade, in the order the scale runs, for the bar under the ring. */
const gradeMix = computed(() => {
  if (!reference.value) return []
  const counts = new Map<string, number>()
  for (const entry of counted.value) {
    const grade = resolveGrade(entry, reference.value)!
    counts.set(grade, (counts.get(grade) ?? 0) + 1)
  }
  return Object.keys(reference.value.grade_names)
    .filter(code => counts.has(code))
    .map(code => ({ code, n: counts.get(code)!, share: counts.get(code)! / counted.value.length }))
})

/** One bar per counted unit that has a mark. A bar and its row light up together. */
const lit = ref<number | null>(null)
const bars = computed(() =>
  counted.value
    .filter(e => typeof e.mark === 'number')
    .map(e => ({ id: e.id, mark: e.mark as number, code: e.unitCode?.trim().toUpperCase() || '' }))
)

function gradeOf(entry: MarkEntry): string | null {
  return reference.value ? resolveGrade(entry, reference.value) : null
}

/** What the grade chip says: the grade picked by hand, or the one the mark gives. */
function chipOf(entry: MarkEntry): string | null {
  return entry.grade?.trim() ? entry.grade.trim().toUpperCase() : gradeOf(entry)
}

/**
 * One colour family per grade. Pass and up go from blue to green, the fails are
 * red, and a grade that counts for neither average is grey. The code is always
 * printed too, so the colour never carries the grade on its own.
 */
function toneOf(code: string | null): string {
  if (!code) return 'none'
  if (['HD', 'D', 'C', 'P'].includes(code)) return code.toLowerCase()
  if (code === 'NP') return 'np'
  if (['N', 'NH', 'WN'].includes(code)) return 'fail'
  return 'muted'
}

// --- grouped by level ---------------------------------------------------------

interface Group {
  key: string
  level: number | null
  weight: number
  entries: MarkEntry[]
  wam: number | null
}

const groups = computed<Group[]>(() => {
  const byLevel = new Map<number | null, MarkEntry[]>()
  for (const entry of entries.value) {
    const level = typeof entry.level === 'number' && !Number.isNaN(entry.level) ? entry.level : null
    if (!byLevel.has(level)) byLevel.set(level, [])
    byLevel.get(level)!.push(entry)
  }
  const ref = reference.value
  return [...byLevel.entries()]
    // Levels in order, and "not set" last, where the unfinished rows belong.
    .sort(([a], [b]) => (a === null ? 1 : b === null ? -1 : a - b))
    .map(([level, list]) => ({
      key: String(level),
      level,
      weight: ref ? (level === 1 ? ref.level_weights.first_year : ref.level_weights.other) : 1,
      entries: list,
      wam: ref ? applyWam(list, ref) : null
    }))
})

// --- the projection -------------------------------------------------------
const target = ref(70)
// Level 1 units count at a lower weight than the rest, so a semester that mixes
// them (FIT1045 next to FIT2004 and FIT3155) is entered as two counts. Levels 2
// and up share one weight, so they need no further split.
const plannedFirstYear = ref(0)
const plannedLater = ref(4)
const plannedCredit = ref(6)

const plannedWeight = computed(() => {
  if (!reference.value) return 0
  const { first_year, other } = reference.value.level_weights
  const count = (n: number) => (Number.isFinite(n) && n > 0 ? n : 0)
  const credit = count(plannedCredit.value)
  return credit * (count(plannedFirstYear.value) * first_year + count(plannedLater.value) * other)
})

const needed = computed(() =>
  reference.value
    ? markNeeded(entries.value, plannedWeight.value, target.value, reference.value)
    : null
)
const neededGrade = computed(() => {
  if (needed.value === null || !reference.value) return null
  if (needed.value < 0 || needed.value > 100) return null
  return gradeForMark(needed.value, reference.value)
})

const gradeRows = computed(() => {
  if (!reference.value) return []
  return Object.keys(reference.value.grade_names).map(code => ({
    code,
    name: reference.value!.grade_names[code],
    au: reference.value!.grade_points[AUSTRALIA]?.[code],
    my: reference.value!.grade_points[MALAYSIA]?.[code],
    floor: reference.value!.grade_bands.find(b => b.grade === code)?.floor
  }))
})

/** "GPA (Australia)" as two lines, so the column stays narrow. */
const headParts = (label: string) => label.split(/\s*(?=[(（])/)

function fmt(value: number | null, digits = 2): string {
  return value === null || Number.isNaN(value) ? '—' : value.toFixed(digits)
}

// --- the bar at the bottom of a phone -------------------------------------------
//
// Shown only while the summary panel is off screen, so the numbers are never
// on the page twice.
const summaryEl = ref<HTMLElement | null>(null)
const summaryVisible = ref(true)
let observer: IntersectionObserver | undefined
onMounted(() => {
  if (!summaryEl.value || typeof IntersectionObserver === 'undefined') return
  observer = new IntersectionObserver(([entry]) => { summaryVisible.value = !!entry?.isIntersecting })
  observer.observe(summaryEl.value)
})
onBeforeUnmount(() => observer?.disconnect())

useSeoMeta({
  title: () => $t('marks.metaTitle'),
  description: () => $t('marks.metaDescription')
})
</script>

<template>
  <div class="page">
    <header class="intro">
      <div class="intro-text">
        <h1 class="page-h1 rise">{{ $t('marks.title') }}</h1>
        <p class="lead lede rise" style="--i: 1">{{ $t('marks.lede') }}</p>
      </div>
      <div class="tools">
        <a class="chip-link" href="#final"><PlanIcon name="percent" />{{ $t('target.title') }}</a>
        <button
          class="btn btn--ink btn--small"
          type="button"
          :aria-expanded="showImport"
          @click="showImport = !showImport"
        ><PlanIcon name="upload" />{{ $t('marks.import') }}</button>
        <button class="chip-link tool--danger" type="button" :disabled="!entries.length" @click="clearAll">
          <PlanIcon name="trash" />{{ $t('marks.clear') }}
        </button>
      </div>
    </header>

    <div class="split">
      <div class="main">
        <section ref="summaryEl" class="blk blk--peach blk--hero sum rise" style="--i: 2">
          <div class="sum-top">
            <h2 class="blk-title">{{ $t('marks.mine') }}</h2>
            <div class="segmented" role="radiogroup" :aria-label="$t('marks.scale')">
              <button
                v-for="option in [MALAYSIA, AUSTRALIA]"
                :key="option"
                type="button"
                role="radio"
                class="seg"
                :class="{ 'seg--on': scale === option }"
                :aria-checked="scale === option"
                @click="scale = option"
              >{{ option === MALAYSIA ? $t('marks.scaleMalaysia') : $t('marks.scaleAustralia') }}</button>
            </div>
          </div>
          <div class="sum-figs">
            <p class="sum-wam">
              <RollNumber v-if="wamValue !== null" class="fig fig--xl" :value="fmt(wamValue, 3)" />
              <span v-else class="fig fig--xl">—</span>
              <span v-if="wamGrade" class="pill pill--veil">{{ wamGrade }} {{ reference?.grade_names[wamGrade] }}</span>
            </p>
            <p class="sum-gpa">
              <span class="blk-note">{{ gpaLabel }}</span>
              <RollNumber v-if="gpaValue !== null" class="fig fig--md" :value="fmt(gpaValue, 3)" />
              <span v-else class="fig fig--md">—</span>
            </p>
          </div>

          <ul v-if="bars.length" class="bars" :class="{ 'bars--many': bars.length > 8 }" :aria-label="$t('marks.barsLabel')">
            <li v-for="(bar, i) in bars" :key="bar.id" :class="{ on: lit === bar.id, off: lit !== null && lit !== bar.id }" @mouseenter="lit = bar.id" @mouseleave="lit = null">
              <b>{{ bar.mark }}</b>
              <span class="bar"><i class="grow-y" :style="{ '--i': i, height: `${Math.max(3, bar.mark)}%` }" /></span>
              <small>{{ bar.code }}</small>
            </li>
          </ul>
          <p v-else class="blk-note">{{ $t('marks.wamHow') }}</p>

          <div v-if="gradeMix.length" class="mix">
            <div class="mix-bar" aria-hidden="true">
              <span v-for="g in gradeMix" :key="g.code" class="grow-x" :class="`seg-${toneOf(g.code)}`" :style="{ flexGrow: g.n }" />
            </div>
            <ul class="mix-legend" :aria-label="$t('marks.gradeMix')">
              <li v-for="g in gradeMix" :key="g.code"><span class="dot" :class="`seg-${toneOf(g.code)}`" />{{ g.code }} <b>{{ g.n }}</b></li>
            </ul>
          </div>
          <p v-if="uncounted" class="sum-warn"><PlanIcon name="alert" :size="15" />{{ $t('marks.notCountedNote', { n: uncounted }) }}</p>
        </section>

      <section class="blk blk--plain board" :aria-label="$t('marks.yourUnits')">
        <div class="board-head">
          <div>
            <h2 class="blk-title">{{ $t('marks.yourUnits') }}</h2>
            <p class="blk-note">{{ $t('marks.unitsMeta', { n: entries.length, cp: countedPoints }) }}</p>
          </div>
        </div>

        <div v-if="showImport" class="import">
          <div class="import-head">
            <h3>{{ $t('marks.importTitle') }}</h3>
            <button class="mini" type="button" :aria-label="$t('marks.cancel')" @click="showImport = false">
              <PlanIcon name="close" />
            </button>
          </div>
          <p class="import-help">{{ $t('marks.pasteHelp') }}</p>
          <textarea
            v-model="pasted"
            class="paste-box"
            rows="5"
            :placeholder="$t('marks.pastePlaceholder')"
          />
          <div class="import-actions">
            <button class="btn btn--small" type="button" :disabled="!pasted.trim()" @click="applyPaste">
              {{ $t('marks.pasteApply') }}
            </button>
            <label v-if="!cnReadonly" class="btn btn--ghost btn--small file">
              {{ $t('marks.screenshot') }}
              <input type="file" accept="image/*" @change="onScreenshot">
            </label>
          </div>
          <p
            v-if="ocr.stage.value === 'loading' || ocr.stage.value === 'recognising'"
            class="banner banner--info"
            role="status"
          >
            <PlanIcon name="spinner" :size="14" />
            {{ ocr.stage.value === 'loading' ? $t('marks.ocrLoading') : $t('marks.ocrReading') }}
            <span v-if="ocr.progress.value !== null">{{ Math.round(ocr.progress.value * 100) }}%</span>
          </p>
          <p v-if="ocr.error.value" class="banner banner--bad" role="alert">{{ $t('marks.ocrFailed') }}</p>
        </div>

        <div v-if="lookupNote || undoState" class="notes" aria-live="polite">
          <p v-if="undoState" class="banner banner--quiet">
            <span>{{ undoState.message }}</span>
            <button class="link-btn" type="button" @click="undo">
              <PlanIcon name="undo" :size="14" />{{ $t('marks.undo') }}
            </button>
          </p>
          <p v-if="lookupNote" class="banner banner--warn">
            <PlanIcon name="alert" :size="14" />{{ lookupNote }}
          </p>
        </div>

        <div v-if="entries.length" class="cols" aria-hidden="true">
          <span>{{ $t('marks.colGrade') }}</span>
          <span>{{ $t('marks.colUnit') }}</span>
          <span>{{ $t('marks.colMark') }}</span>
          <span>{{ $t('marks.colCredit') }}</span>
          <span>{{ $t('marks.colLevel') }}</span>
          <span />
        </div>

        <section v-for="group in groups" :key="group.key" class="group">
          <div class="group-bar">
            <h3 class="group-name">
              {{ group.level === null ? $t('marks.levelUnset') : $t('marks.level', { n: group.level }) }}
            </h3>
            <span class="group-weight">{{ $t('marks.levelWeight', { w: group.weight }) }}</span>
            <span v-if="group.wam !== null" class="group-avg">{{ $t('marks.groupAverage', { wam: fmt(group.wam, 1) }) }}</span>
          </div>
          <ul class="rows">
            <li
              v-for="entry in group.entries"
              :key="entry.id"
              class="row"
              :class="{ 'row--off': !countedIds.has(entry.id), 'row--lit': lit === entry.id }"
              @mouseenter="lit = entry.id"
              @mouseleave="lit = null"
            >
              <label class="grade" :title="entry.grade ? '' : $t('marks.gradeAuto')">
                <span class="chip" :class="[`chip--${toneOf(chipOf(entry))}`, { 'chip--manual': !!entry.grade }]">
                  {{ chipOf(entry) || '—' }}
                </span>
                <select v-model="entry.grade" :aria-label="`${entry.unitCode} ${$t('marks.colGrade')}`">
                  <option :value="null">{{ $t('marks.gradeAuto') }}{{ gradeOf({ ...entry, grade: null }) ? ` (${gradeOf({ ...entry, grade: null })})` : '' }}</option>
                  <option v-for="code in Object.keys(reference?.grade_names || {})" :key="code" :value="code">
                    {{ code }} · {{ reference?.grade_names[code] }}
                  </option>
                  <optgroup :label="$t('marks.notCounted')">
                    <option v-for="code in reference?.excluded_grades || []" :key="code" :value="code">{{ code }}</option>
                  </optgroup>
                </select>
              </label>

              <div class="unit">
                <input
                  v-model="entry.unitCode"
                  class="code-input"
                  :aria-label="$t('marks.colUnit')"
                  :placeholder="$t('marks.unitPlaceholder')"
                  @change="onCodeEntered(entry)"
                >
                <p class="unit-title">
                  <span v-if="entry.title">{{ entry.title }}</span>
                  <span v-if="!countedIds.has(entry.id)" class="tag">{{ $t('marks.notCounted') }}</span>
                </p>
              </div>

              <label class="num num--mark">
                <span class="num-label">{{ $t('marks.colMark') }}</span>
                <input v-model.number="entry.mark" type="number" min="0" max="100" step="0.01" inputmode="decimal" placeholder="—">
              </label>
              <label class="num">
                <span class="num-label">{{ $t('marks.colCredit') }}</span>
                <input v-model.number="entry.creditPoints" type="number" min="0" step="1" inputmode="numeric" placeholder="—">
              </label>
              <label class="num">
                <span class="num-label">{{ $t('marks.colLevel') }}</span>
                <input v-model.number="entry.level" type="number" min="0" max="9" inputmode="numeric" placeholder="—">
              </label>

              <button class="mini mini--remove" type="button" :aria-label="$t('marks.colRemove')" @click="removeRow(entry)">
                <PlanIcon name="close" :size="15" />
              </button>
            </li>
          </ul>
        </section>

        <div v-if="!entries.length" class="empty">
          <p>{{ $t('marks.empty') }}</p>
          <button v-if="!showImport" class="btn btn--ghost btn--small" type="button" @click="showImport = true">
            <PlanIcon name="upload" :size="14" />{{ $t('marks.paste') }}
          </button>
        </div>

        <form class="composer" @submit.prevent="addDraft">
          <PlanIcon name="plus" class="composer-icon" />
          <input
            ref="draftInput"
            v-model="draftCode"
            class="composer-code"
            :aria-label="$t('marks.colUnit')"
            :placeholder="$t('marks.addPlaceholder')"
            autocapitalize="characters"
            autocomplete="off"
            spellcheck="false"
          >
          <input
            v-model.number="draftMark"
            class="composer-mark"
            type="number"
            min="0"
            max="100"
            step="0.01"
            inputmode="decimal"
            :aria-label="$t('marks.colMark')"
            :placeholder="$t('marks.colMark')"
          >
          <button class="btn btn--small" type="submit" :disabled="!draftCode.trim() || adding">
            <PlanIcon v-if="adding" name="spinner" :size="14" />{{ $t('marks.add') }}
          </button>
        </form>
      </section>
      </div>

      <aside class="side">
        <section class="blk blk--lime rise" style="--i: 3">
          <h2 class="blk-title">{{ $t('marks.projection') }}</h2>
          <p class="blk-note">{{ $t('marks.projectionHelp') }}</p>
          <div class="projection">
            <label class="ctl ctl--wide">
              <span class="ctl-label">{{ $t('marks.targetWam') }}</span>
              <input v-model.number="target" class="ctl-input" type="number" min="0" max="100" inputmode="decimal">
              <input v-model.number="target" class="slider" type="range" min="50" max="90" step="1" :aria-label="$t('marks.targetWam')">
            </label>
            <label class="ctl">
              <span class="ctl-label">{{ $t('marks.plannedFirstYear') }}</span>
              <input v-model.number="plannedFirstYear" class="ctl-input" type="number" min="0" max="12" inputmode="numeric">
            </label>
            <label class="ctl">
              <span class="ctl-label">{{ $t('marks.plannedLater') }}</span>
              <input v-model.number="plannedLater" class="ctl-input" type="number" min="0" max="12" inputmode="numeric">
            </label>
            <label class="ctl">
              <span class="ctl-label">{{ $t('marks.plannedCredit') }}</span>
              <input v-model.number="plannedCredit" class="ctl-input" type="number" min="1" max="48" inputmode="numeric">
            </label>
          </div>

          <div v-if="needed !== null && needed > 0 && needed <= 100" class="verdict">
            <p class="verdict-num">
              <RollNumber class="fig fig--md" :value="fmt(needed, 1)" />
              <span v-if="neededGrade" class="pill pill--veil">{{ neededGrade }}</span>
            </p>
            <p class="verdict-text">{{ $t('marks.needEach', { need: fmt(needed, 1), target }) }}</p>
          </div>
          <p v-else-if="needed === null" class="verdict-line">{{ $t('marks.needNothing') }}</p>
          <p v-else-if="needed > 100" class="verdict-line verdict-line--warn">
            {{ $t('marks.needImpossible', { target, need: fmt(needed, 1) }) }}
          </p>
          <p v-else class="verdict-line verdict-line--good">{{ $t('marks.needSecured', { target }) }}</p>
          <a class="to-final" href="#final">{{ $t('target.jump') }}</a>
        </section>

        <section class="blk panel--quiet">
          <PlanIcon name="lock" :size="15" />
          <p>{{ $t('marks.privacy') }}</p>
        </section>
      </aside>
    </div>

    <TargetMarks v-if="reference" :entries="entries" :reference="reference" :scale="scale" />

    <section class="rules">
      <div class="sec-line"><h2>{{ $t('marks.rules') }}</h2></div>
      <div class="rules-grid">
        <div class="blk blk--plain">
          <h3 class="blk-title">{{ $t('marks.rulesGrades') }}</h3>
          <table class="grades">
            <thead>
              <tr>
                <th scope="col">{{ $t('marks.colGrade') }}</th>
                <th scope="col" class="numcol">{{ $t('marks.colMark') }}</th>
                <th scope="col" class="numcol"><span v-for="part in headParts($t('marks.colGpaAu'))" :key="part">{{ part }}</span></th>
                <th scope="col" class="numcol"><span v-for="part in headParts($t('marks.colGpaMy'))" :key="part">{{ part }}</span></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in gradeRows" :key="row.code">
                <td>
                  <span class="grade-name">
                    <span class="chip" :class="`chip--${toneOf(row.code)}`">{{ row.code }}</span>
                    <span>{{ row.name }}</span>
                  </span>
                </td>
                <td class="numcol">{{ row.floor === undefined ? '' : `${row.floor}+` }}</td>
                <td class="numcol" :class="{ 'on-scale': scale === AUSTRALIA }">{{ row.au?.toFixed(2) }}</td>
                <td class="numcol" :class="{ 'on-scale': scale === MALAYSIA }">{{ row.my?.toFixed(2) }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="blk blk--plain">
          <h3 class="blk-title">{{ $t('marks.rulesWeights') }}</h3>
          <p class="small">{{ $t('marks.rulesWeightsBody') }}</p>

          <h3 class="blk-title gap">{{ $t('marks.rulesGotchas') }}</h3>
          <ul class="gotchas small">
            <li>{{ $t('marks.gotchaFail') }}</li>
            <li>{{ $t('marks.gotchaWithdrawn') }}</li>
            <li>{{ $t('marks.gotchaLevel') }}</li>
            <li>{{ $t('marks.gotchaRounding') }}</li>
            <li v-if="reference">
              {{ $t('marks.gotchaExcluded', { codes: reference.excluded_grades.join(locale === 'zh' ? '、' : ', ') }) }}
            </li>
          </ul>

          <p v-if="reference" class="links small">
            <a :href="reference.sources.wam" rel="noopener external" target="_blank">{{ $t('marks.sourceWam') }}</a>
            <a :href="reference.sources.gpa" rel="noopener external" target="_blank">{{ $t('marks.sourceGpa') }}</a>
            <NuxtLink :to="reference.guides.wam">{{ $t('marks.guideWam') }}</NuxtLink>
            <NuxtLink :to="reference.guides.gpa">{{ $t('marks.guideGpa') }}</NuxtLink>
          </p>
        </div>
      </div>
    </section>

    <div v-if="!summaryVisible && counted.length" class="dock" aria-hidden="true">
      <span><small>WAM</small>{{ fmt(wamValue, 3) }}</span>
      <span><small>{{ gpaLabel }}</small>{{ fmt(gpaValue, 3) }}</span>
      <span><small>{{ $t('courses.creditPoints') }}</small>{{ countedPoints }}</span>
    </div>
  </div>
</template>

<style scoped>
.page { max-width: 1280px; margin: 0 auto; padding: var(--s6) var(--s5) var(--s8); }
.intro { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: var(--s3) var(--s5); margin-bottom: 22px; }
.intro-text { min-width: 0; }
.intro .lede { margin: 0; }
.tools { display: flex; flex-wrap: wrap; gap: var(--s2); }
.tools .btn { min-height: 44px; }
.chip-link:disabled { color: var(--muted-2); cursor: default; }
.chip-link:disabled:hover { background: var(--surface-2); }
.tool--danger:hover:not(:disabled) { color: var(--danger); background: var(--danger-bg); }

.split { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 22px; align-items: start; }
.main, .side { display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; }

/* --- totals --------------------------------------------------------------------- */

.sum-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s2); }
/* Two campuses, so two buttons side by side rather than a drop-down that hides
   the other choice. */
.segmented { display: inline-flex; padding: 4px; border-radius: var(--radius-pill); background: var(--veil); }
.seg {
  min-height: 40px; padding: 0 16px; border: 0; border-radius: var(--radius-pill); background: none;
  color: var(--on-block); font: inherit; font-size: var(--text-sm); font-weight: 600; white-space: nowrap; cursor: pointer;
}
.seg:hover { color: var(--text); }
.seg--on { background: var(--ink); color: var(--text-inverse); }
.seg--on:hover { color: var(--text-inverse); }

.sum-figs { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: var(--s3); margin: var(--s3) 0 var(--s4); }
.sum-figs p { margin: 0; }
.sum-wam { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 6px 14px; }
.sum-wam .pill { margin-bottom: 6px; }
.sum-gpa { display: grid; justify-items: end; gap: 2px; }

.bars { display: flex; gap: 12px; height: 170px; margin: 0; padding: 0; list-style: none; }
.bars li { display: flex; flex: 1; flex-direction: column; align-items: center; min-width: 0; max-width: 150px; transition: opacity 0.16s var(--ease-out); }
.bars li.off { opacity: 0.45; }
.bars b { font-size: var(--text-sm); line-height: 1.6; }
.bars small { color: var(--on-block); font-size: var(--text-xs); line-height: 1.8; }
.bar { display: flex; flex: 1; align-items: flex-end; width: 100%; min-height: 0; }
.bar i { display: block; width: 100%; border-radius: 11px; background: var(--peach-ink); }
.bars--many { gap: 5px; }
.bars--many small { display: none; }
.bars--many .bar i { border-radius: 7px; }

.mix { margin-top: var(--s4); }
.mix-bar { display: flex; gap: 3px; height: 12px; overflow: hidden; border-radius: var(--radius-pill); }
.mix-bar span { flex: 1 1 0; background: var(--tone); }
.mix-legend { display: flex; flex-wrap: wrap; gap: 4px var(--s4); margin: 10px 0 0; padding: 0; list-style: none; color: var(--on-block); font-size: var(--text-sm); }
.mix-legend b { color: var(--text); }
.dot { display: inline-block; width: 10px; height: 10px; margin-right: 6px; border-radius: 50%; background: var(--tone); }
.sum-warn { display: flex; align-items: center; gap: 6px; margin: var(--s3) 0 0; font-size: var(--text-sm); font-weight: 600; }
.sum-warn :deep(svg) { flex: none; }

/* --- the units ------------------------------------------------------------------- */

.board { overflow: visible; }
.board-head { margin-bottom: var(--s3); }
.import { display: grid; gap: var(--s3); margin-bottom: var(--s4); padding: 18px; border-radius: 20px; background: var(--surface-2); }
.import-head { display: flex; align-items: center; justify-content: space-between; }
.import h3 { font-size: var(--text-body); }
.import-help { margin: 0; color: var(--on-block); font-size: var(--text-sm); }
.paste-box {
  width: 100%; padding: var(--s3); border: 1px solid var(--border-strong); border-radius: 14px;
  background: var(--surface); color: var(--text); font: 1rem/1.5 var(--font-mono); resize: vertical;
}
.import-actions { display: flex; flex-wrap: wrap; gap: var(--s2); }
.import-actions .btn { min-height: 44px; }
.import-actions .btn:disabled { opacity: 0.45; cursor: default; }
/* The file input is the button; the real control is unusable and every browser
   styles it differently. */
.file { position: relative; overflow: hidden; cursor: pointer; }
.file input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }

.notes { display: grid; gap: var(--s2); margin-bottom: var(--s3); }
.banner { display: flex; align-items: center; gap: var(--s2); margin: 0; padding: 10px 14px; border-radius: 14px; font-size: var(--text-sm); }
.banner :deep(svg) { flex: none; }
.banner--warn { background: var(--warning-bg); color: var(--warning); }
.banner--bad { background: var(--danger-bg); color: var(--danger); }
.banner--info { background: var(--sky); color: var(--sky-ink); }
.banner--quiet { justify-content: space-between; background: var(--surface-2); color: var(--on-block); }
.link-btn { gap: 5px; font-weight: 600; }

/* One grid for the header and every row, so the columns line up without a
   <table> and the row can still turn into a card on a phone. */
.cols, .row { display: grid; align-items: center; gap: var(--s3); grid-template-columns: 54px minmax(0, 1fr) 96px 76px 68px 44px; }
.cols { padding: 0 0 6px; color: var(--muted); font-size: var(--text-xs); font-weight: 600; }
.group-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 2px var(--s3); padding: 9px 14px; border-radius: 14px; background: var(--surface-2); font-size: var(--text-sm); }
.group-name { font-size: var(--text-sm); }
.group-weight { color: var(--on-block); }
.group-avg { margin-left: auto; font-weight: 700; }
.rows > .row { padding: 10px 0; border-radius: 0; transition: background-color 0.16s var(--ease-out); }
.row--lit { background: var(--surface-2); }

.grade { position: relative; display: inline-flex; align-items: center; min-height: 44px; cursor: pointer; }
.grade select { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; font-size: 16px; cursor: pointer; }
.chip {
  position: relative; display: inline-grid; place-items: center; min-width: 46px; height: 32px; padding: 0 9px; border-radius: var(--radius-pill);
  background: var(--tone-bg, var(--surface-2)); color: var(--tone, var(--muted)); font-size: var(--text-sm); font-weight: 700;
}
.grade:hover .chip, .grade:focus-within .chip { box-shadow: 0 0 0 2px var(--border-strong); }
/* A grade picked by hand rather than worked out from the mark gets a corner
   dot, so a WN typed in last year is not mistaken for a calculated one. */
.chip--manual::after { position: absolute; top: -3px; right: -1px; width: 11px; height: 11px; border: 2px solid var(--surface); border-radius: 50%; background: var(--tone, var(--muted)); content: ''; }
.chip--none { background: none; box-shadow: inset 0 0 0 1.5px var(--border-strong); }

.chip--hd, .seg-hd { --tone: var(--part-3); --tone-bg: var(--part-3-bg); }
.chip--d, .seg-d { --tone: var(--part-1); --tone-bg: var(--part-1-bg); }
.chip--c, .seg-c { --tone: var(--part-2); --tone-bg: var(--part-2-bg); }
.chip--p, .seg-p { --tone: var(--success); --tone-bg: var(--success-bg); }
.chip--np, .seg-np { --tone: var(--warning); --tone-bg: var(--warning-bg); }
.chip--fail, .seg-fail { --tone: var(--danger); --tone-bg: var(--danger-bg); }
.chip--muted, .seg-muted { --tone: var(--part-6); --tone-bg: var(--part-6-bg); }

.unit { min-width: 0; }
/* Looks like text until it is touched, the way the plan name does. */
.code-input { width: 100%; max-width: 170px; margin-left: -9px; padding: 4px 9px; border: 0; border-radius: 10px; background: none; color: var(--text); font: 700 1rem var(--font); }
.code-input:hover, .code-input:focus { background: var(--surface-3); }
.unit-title { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: 0; color: var(--muted); font-size: var(--text-sm); line-height: 1.4; }
.unit-title:empty { display: none; }
.tag { padding: 1px 8px; border-radius: var(--radius-pill); background: var(--pill-warn-bg); color: var(--pill-warn); font-size: var(--text-xs); font-weight: 600; }

.num { display: block; }
.num-label { display: none; }
.num input, .composer input, .ctl-input {
  width: 100%; height: 44px; padding: 0 12px; border: 0; border-radius: 13px; background: var(--surface-2); color: var(--text);
  font: inherit; font-size: 1rem; font-variant-numeric: tabular-nums;
}
.num input { text-align: center; -moz-appearance: textfield; appearance: textfield; }
.num input::-webkit-outer-spin-button, .num input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.num input:hover, .row--lit .num input { background: var(--surface-3); }
.num--mark input { font-weight: 700; }

.mini { display: inline-grid; place-items: center; width: 44px; height: 44px; border: 0; border-radius: 50%; background: none; color: var(--muted); cursor: pointer; }
.mini:hover { background: var(--surface-3); color: var(--text); }
.mini--remove:hover { background: var(--danger-bg); color: var(--danger); }

.empty { display: grid; justify-items: center; gap: var(--s3); padding: var(--s6) var(--s4); color: var(--muted); text-align: center; }
.empty p { margin: 0; }
.composer { display: grid; grid-template-columns: minmax(0, 1fr) 110px auto; gap: var(--s2); margin-top: var(--s3); }
.composer-icon { display: none; }
.composer .btn { min-height: 44px; }
.composer .btn:disabled { opacity: 0.45; cursor: default; }

/* --- the projection ------------------------------------------------------------------ */

.projection { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--s3) var(--s2); margin-top: var(--s4); }
.ctl { display: grid; align-content: end; gap: 5px; min-width: 0; }
.ctl--wide { grid-column: 1 / -1; grid-template-columns: minmax(0, 1fr) 84px; align-items: center; }
.ctl--wide .slider { grid-column: 1 / -1; }
.ctl-label { color: var(--on-block); font-size: var(--text-sm); font-weight: 600; }
.ctl-input { background: var(--veil); font-weight: 700; text-align: center; }
.slider { width: 100%; height: 32px; margin: 0; accent-color: var(--lime-ink); cursor: pointer; }
.verdict { margin-top: var(--s4); }
.verdict-num { display: flex; align-items: center; gap: 10px; margin: 0 0 6px; }
.verdict-text, .verdict-line { margin: 0; font-size: var(--text-sm); font-weight: 600; }
.verdict-line { margin-top: var(--s4); padding: 12px 14px; border-radius: 14px; background: var(--veil); }
.to-final { display: inline-flex; align-items: center; min-height: 44px; margin-top: 6px; color: var(--text); font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }
.panel--quiet { display: flex; gap: var(--s2); align-items: flex-start; padding: 16px 18px; color: var(--on-block); }
.panel--quiet p { margin: 0; font-size: var(--text-xs); line-height: 1.55; }
.panel--quiet :deep(svg) { flex: none; margin-top: 3px; }

/* --- how it is worked out -------------------------------------------------------------- */

.rules-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; align-items: start; }
.grades { width: 100%; margin-top: 8px; border-collapse: collapse; font-size: var(--text-sm); }
.grades th, .grades td { padding: 9px 4px; vertical-align: middle; border-bottom: 1px solid var(--border); text-align: left; }
.grades tr:last-child td { border-bottom: 0; }
.grades th { color: var(--muted); font-size: var(--text-xs); font-weight: 600; }
.grades .numcol { text-align: right; font-variant-numeric: tabular-nums; }
.grades th span { display: block; white-space: nowrap; }
.grade-name { display: flex; align-items: center; gap: 8px; }
.grades .chip { flex: none; min-width: 42px; height: 26px; font-size: var(--text-xs); }
.on-scale { font-weight: 700; }
.gap { margin-top: var(--s4); }
.gotchas { display: grid; gap: 6px; margin: 8px 0 0; padding-left: 18px; }
.rules .small { font-size: var(--text-sm); }
.links { display: flex; flex-wrap: wrap; gap: 0 var(--s4); margin: 10px 0 0; }
.links a { display: inline-flex; align-items: center; min-height: 40px; }

/* The numbers stay in view while a long list is being filled in. */
.dock {
  position: fixed; right: 12px; bottom: calc(var(--tabbar-h) + 12px); left: 12px; z-index: 30;
  display: flex; justify-content: space-around; max-width: 460px; margin: 0 auto; padding: 10px 14px; border-radius: 20px;
  background: var(--peach); box-shadow: var(--shadow); font-weight: 700; font-variant-numeric: tabular-nums;
}
.dock small { margin-right: 6px; color: var(--on-block); font-size: var(--text-xs); font-weight: 600; }

@media (max-width: 1020px) {
  .split { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 760px) {
  .page { padding: var(--s5) var(--s4) var(--s7); }
  .rules-grid { grid-template-columns: minmax(0, 1fr); }
  .sum-gpa { justify-items: start; }
  .grades th, .grades td { padding-inline: 3px; }
  .bars { gap: 8px; height: 150px; }
  .bars--many { gap: 3px; }
  .bars--many b { font-size: 0.6875rem; }
  .cols { display: none; }
  .rows > .row { grid-template-columns: 54px repeat(3, minmax(0, 1fr)); gap: 6px 10px; padding: 14px 0; }
  .unit { grid-column: 1 / 4; grid-row: 1; }
  .mini--remove { grid-column: 4; grid-row: 1; justify-self: end; }
  .grade { grid-column: 1; grid-row: 2; align-self: end; }
  .num-label { display: block; margin-bottom: 3px; color: var(--muted); font-size: var(--text-xs); }
  .composer { grid-template-columns: minmax(0, 1fr) 84px; }
  .composer .btn { grid-column: 1 / -1; }
}
</style>
