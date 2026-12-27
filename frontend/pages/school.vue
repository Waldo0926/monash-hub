<script setup lang="ts">
/**
 * The reader's own week: classes, assignments and marks from the school.
 *
 * The site cannot read the school's pages, and signing in here with Google does
 * not change that. A browser extension reads them in the reader's own signed-in
 * tabs; a calendar file and pasted marks are the way in without it. Nothing on
 * this page reaches the server (composables/useSchool.ts).
 */
import { SCHOOL_EXTENSION_URL } from '~/data/schoolExtension'
import { ATTEND_PAGE, NEED, codeDue, isLow, mainTerm, toFill } from '~/utils/attendance'
import { type KeyDates, keyDateLabel, keyDateRange } from '~/utils/keyDates'
import type { MarkEntry } from '~/utils/marks'
import { type ExtraSystem, SCHOOL_SYSTEMS, type SchoolSystem, dayOf, weekOf, wesToMarks } from '~/utils/mySchool'
import { isOnTrack, nextSteps } from '~/utils/ontrack'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const campus = useCookie<'malaysia' | 'australia'>('mh_home_campus', { default: () => 'malaysia' })
const zone = computed(() => (campus.value === 'australia' ? 'Australia/Melbourne' : 'Asia/Kuala_Lumpur'))
const { installed, extras, attendance, ontrack, reads, allocate, courses, wes, classes, tasks, files, exams, saveExams, addFile, forget, read } = useSchool(zone)

const NAMES = computed<Record<SchoolSystem | ExtraSystem, string>>(() => ({
  allocate: 'Allocate+', moodle: 'Moodle', wes: 'WES', attend: $t('school.attend'), ontrack: 'OnTrack'
}))
const TINTS: Record<SchoolSystem, string> = { allocate: 'sky', moodle: 'peach', wes: 'butter' }
const TONES = ['lime', 'sky', 'pink', 'peach', 'butter']

const ready = ref(false)
const note = ref('')
const now = ref(0)
onMounted(() => {
  now.value = Date.now()
  ready.value = true
})

const lang = computed(() => (locale.value === 'zh' ? 'zh-CN' : 'en-GB'))
const format = (at: number, options: Intl.DateTimeFormatOptions) =>
  new Intl.DateTimeFormat(lang.value, { timeZone: zone.value, ...options }).format(at)
const clock = (at: number) => format(at, { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
const dateTime = (at: number) => format(at, { month: 'short', day: 'numeric', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })

function status(system: SchoolSystem | ExtraSystem): string {
  const got = reads.value[system]
  if (got?.failed) return $t('school.failed')
  if (!got?.at) return $t('school.notRead')
  const time = format(got.at, { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
  if (age(system) > DAYS[system]) return $t('school.old', { count: age(system) })
  return $t('school.readAt', { time }) + (got.missed?.length ? $t('school.missedYear', { year: got.missed.join(', ') }) : '')
}
// An old copy still shows, but may be out of date. Results change once a semester.
const DAYS: Record<SchoolSystem | ExtraSystem, number> = { allocate: 7, moodle: 7, wes: 30, attend: 1, ontrack: 7 }
const age = (system: SchoolSystem | ExtraSystem) => Math.floor((now.value - (reads.value[system]?.at ?? 0)) / 86_400_000)
const needs = computed(() => SCHOOL_SYSTEMS.filter(system => {
  const got = reads.value[system]
  return !got?.at || got.failed || got.missed?.length || (system === 'moodle' && missed.value) || age(system) > DAYS[system]
}))
const connected = computed(() => SCHOOL_SYSTEMS.filter(system => !needs.value.includes(system)))
// Only Malaysia has the attendance site
const usable = computed(() => extras.value.filter(system => system === 'ontrack' || campus.value === 'malaysia'))
const usedExtras = computed(() => usable.value.filter(system => reads.value[system]?.at))
const otherExtras = computed(() => usable.value.filter(system => !reads.value[system]?.at))
function signIn(system: SchoolSystem | ExtraSystem) {
  note.value = $t('school.opening', { system: NAMES.value[system] })
  read(system)
}
watch(reads, () => { note.value = '' })

async function pickFile(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  const count = addFile(await file.text())
  note.value = count ? $t('school.fileOk', { count }) : $t('school.fileBad')
}
function clearAll() {
  forget()
  note.value = $t('school.forgotten')
}

// --- the week -----------------------------------------------------------------
const step = ref(0)
const DAY = 86_400_000
const hasClasses = computed(() => classes.value.length > 0)
const showWeek = computed(() => hasClasses.value || !!reads.value.allocate?.at)
const days = computed(() => weekOf(now.value + step.value * 7 * DAY, zone.value))
const tone = computed(() => {
  const codes = [...new Set(classes.value.map(c => c.code))].sort()
  return new Map(codes.map((code, i) => [code, TONES[i % TONES.length]!]))
})
const week = computed(() => days.value.map(day => ({
  day,
  at: Date.parse(`${day}T04:00:00Z`),
  classes: classes.value.filter(c => dayOf(c.start, zone.value) === day)
})).filter((d, i) => i < 5 || d.classes.length))
const weekEmpty = computed(() => week.value.every(d => !d.classes.length))
const nextClass = computed(() => classes.value.find(c => c.end > now.value))
function goNext() {
  if (!nextClass.value) return
  const monday = (at: number) => Date.parse(`${weekOf(at, zone.value)[0]}T12:00:00Z`)
  step.value = Math.round((monday(nextClass.value.start) - monday(now.value)) / (7 * DAY))
}
// Between semesters and on weekends the page opens on the week that has classes
watch([classes, ready], () => {
  if (ready.value && step.value === 0 && weekEmpty.value) goNext()
}, { flush: 'post' })

// --- assignments --------------------------------------------------------------
const showPast = ref(false)
const showTasks = computed(() => tasks.value.some(t => !t.own) || !!reads.value.moodle?.at || !!reads.value.ontrack?.at)
// Something late and not handed in stays in sight for two weeks
const known = (t: { id: string }) => isOnTrack(t) || !!reads.value.moodle?.at
const isPast = (t: { id: string; at: number; state: string }) => t.at < now.value && !(t.state === 'open' && t.at > now.value - 14 * DAY && known(t))
const coming = computed(() => tasks.value.filter(t => !isPast(t)))
const past = computed(() => tasks.value.filter(isPast).reverse())
// Exams typed in by hand have their own list right above
const shownTasks = computed(() => (showPast.value ? [...coming.value, ...past.value] : coming.value).filter(t => !t.own))
function taskPill(t: (typeof tasks.value)[number]): { text: string; kind: string } | null {
  if (t.state === 'sent') return { text: $t('school.sent'), kind: 'ok' }
  if (t.state === 'graded') return { text: $t('school.graded'), kind: 'ok' }
  // Only Moodle and OnTrack know whether work was handed in, a calendar file does not
  if (t.kind === 'due' && known(t)) return { text: $t(t.at < now.value ? 'school.late' : 'school.todo'), kind: 'warn' }
  return t.exam ? { text: $t('school.test'), kind: 'warn' } : null
}
const missed = computed(() => courses.value.filter(c => c.lost.length)
  .map(c => $t('school.lost', { code: c.code || c.name, what: c.lost.map(x => $t(`school.lost_${x}`)).join($t('school.and')) })).join(', '))
const marked = computed(() => courses.value.map(c => ({ ...c, marks: c.marks.filter(m => m.grade && m.grade !== '-') })).filter(c => c.marks.length))

const steps = computed(() => nextSteps(ontrack.value))

// --- attendance ---------------------------------------------------------------
const showAttend = computed(() => campus.value === 'malaysia' && !!reads.value.attend?.at)
const term = computed(() => mainTerm(attendance.value.terms))
const older = computed(() => attendance.value.terms.filter(t => t !== term.value && t.rate))
const open = computed(() => toFill(attendance.value, now.value))
const lost = computed(() => attendance.value.sessions.filter(x => !x.done && codeDue(x.start) <= now.value))

// --- results ------------------------------------------------------------------
const cgpa = useWesCgpa(wes)
// By year like in the app, the latest first. Exempted units have no year of their own.
const years = computed(() => {
  const taken = [...wes.value.units].reverse().filter(u => u.state !== 'exempt')
  return [...new Set(taken.map(u => u.year))].sort().reverse().map(year => ({ year, units: taken.filter(u => u.year === year) }))
})
const exempt = computed(() => wes.value.units.filter(u => u.state === 'exempt'))
function resultText(u: (typeof exempt.value)[number]): string {
  if (u.state === 'exempt') return $t('school.exempt')
  if (u.state === 'now') return $t('school.now')
  return [u.mark, u.grade].filter(x => x !== null && x !== '').join(' ')
}
function toMarks() {
  try {
    const saved = JSON.parse(localStorage.getItem('mh_marks') || 'null')
    const old: MarkEntry[] = Array.isArray(saved?.entries) ? saved.entries : []
    localStorage.setItem('mh_marks', JSON.stringify({ scale: campus.value, ...saved, entries: wesToMarks(wes.value.units, old) }))
  } catch { /* the calculator then opens as it was */ }
  void navigateTo('/marks')
}

// --- the first look -------------------------------------------------------------
const anyRead = computed(() => SCHOOL_SYSTEMS.some(system => reads.value[system]?.at))
const { data: dates } = useLocalisedApiFetch<KeyDates>(() => `/v1/key-dates?campus=${campus.value}&limit=80`, { watch: [campus], server: false, lazy: true })
const official = (kind: string) => {
  const list = (dates.value?.items ?? []).filter(x => x.kind === kind)
  // The October intake has its own dates, most readers are not in it
  return list.find(x => !x.period?.startsWith('OCT')) ?? list[0]
}
const dateText = (x: ReturnType<typeof official>) => (x ? keyDateRange(x, locale.value === 'zh' ? 'zh' : 'en', dates.value?.today) : '')
const nextTask = computed(() => tasks.value.find(t => t.kind === 'due' && t.state === 'open' && t.at > now.value))
const nextTest = computed(() => tasks.value.find(t => t.exam && t.state === 'open' && t.at > now.value))
const examWeek = computed(() => official('exams'))
const examPeriod = computed(() => (examWeek.value ? keyDateLabel(examWeek.value, locale.value === 'zh' ? 'zh' : 'en').sub : ''))
function left(at: number): string {
  const hours = Math.floor((at - now.value) / 3_600_000)
  return hours < 48 ? $t('school.inHours', { count: Math.max(1, hours) }) : $t('school.inDays', { count: Math.floor(hours / 24) })
}

const anything = computed(() => installed.value || files.value.classes.length > 0 || files.value.tasks.length > 0 || exams.value.length > 0)

useSeoMeta({ title: () => $t('school.title'), description: () => $t('school.metaDescription') })
</script>

<template>
  <div class="page">
    <h1 class="page-h1">{{ $t('school.title') }}</h1>
    <p class="lead">{{ $t('school.lede') }}</p>

    <template v-if="ready && installed">
      <div v-if="needs.length" class="progress">
        <h2>{{ $t(connected.length ? 'school.progress' : 'school.allThree', { done: connected.length, left: needs.length }) }}</h2>
        <p>{{ connected.length ? $t('school.nextUp', { system: NAMES[needs[0]!] }) : $t('school.separate') }}</p>
      </div>
      <ul v-if="connected.length || usedExtras.length" class="states">
        <li v-for="system in connected" :key="system" class="state">
          <span v-if="needs.length" class="tick" aria-hidden="true">✓</span>
          <b>{{ NAMES[system] }}</b>
          <span>{{ status(system) }}</span>
          <button type="button" class="link-btn" @click="signIn(system)">{{ $t('school.again') }}</button>
        </li>
        <li v-for="system in usedExtras" :key="system" class="state">
          <span v-if="needs.length" class="tick" aria-hidden="true">✓</span>
          <b>{{ NAMES[system] }}</b>
          <span>{{ status(system) }}</span>
          <button type="button" class="link-btn" @click="signIn(system)">{{ $t('school.again') }}</button>
        </li>
      </ul>
      <div v-if="needs.length" class="sources" :class="`sources--${needs.length}`">
        <section v-for="(system, i) in needs" :key="system" class="blk source rise" :class="`blk--${TINTS[system]}`" :style="{ '--i': i }">
          <div>
            <h2>{{ NAMES[system] }}</h2>
            <p class="blk-note">{{ $t(`school.gives.${system}`) }}</p>
          </div>
          <div class="source-foot">
            <span class="blk-note">{{ status(system) }}</span>
            <button type="button" class="btn btn--ink" @click="signIn(system)">{{ $t(reads[system]?.at ? 'school.signInAgain' : 'school.signInTo', { system: NAMES[system] }) }}</button>
          </div>
        </section>
      </div>
    </template>

    <section v-else class="blk blk--sky how">
      <div>
        <h2>{{ $t('school.how') }}</h2>
        <ol class="steps">
          <li v-for="n in 3" :key="n">{{ $t(`school.step${n}`) }}</li>
        </ol>
        <a v-if="SCHOOL_EXTENSION_URL" class="btn" :href="SCHOOL_EXTENSION_URL" target="_blank" rel="noopener">{{ $t('school.install') }}</a>
        <p v-else class="soon">{{ $t('school.soon') }}</p>
      </div>
    </section>

    <p class="note" role="status">{{ note }}</p>

    <div v-if="ready && anything && (anyRead || classes.length || tasks.length)" class="top">
      <section class="blk blk--sky">
        <h2 class="blk-title">{{ $t('school.nextClass') }}</h2>
        <template v-if="nextClass">
          <p class="big">{{ clock(nextClass.start) }}</p>
          <p><b>{{ nextClass.code || nextClass.name }} {{ nextClass.type }}</b></p>
          <p class="blk-note">{{ format(nextClass.start, { month: 'short', day: 'numeric', weekday: 'short' }) }}</p>
          <p v-if="nextClass.place" class="blk-note">{{ nextClass.place }}</p>
        </template>
        <template v-else>
          <p class="big">{{ $t(reads.allocate?.at || classes.length ? 'school.noneNow' : 'school.afterSignIn') }}</p>
          <button v-if="installed && !reads.allocate?.at && !classes.length" type="button" class="btn btn--ink btn--small" @click="signIn('allocate')">{{ $t('school.signInTo', { system: NAMES.allocate }) }}</button>
          <p v-else-if="official('teaching_start')" class="blk-note">{{ $t('school.starts', { date: dateText(official('teaching_start')) }) }}</p>
        </template>
      </section>
      <section class="blk blk--peach">
        <h2 class="blk-title">{{ $t('school.nextDue') }}</h2>
        <template v-if="nextTask">
          <p class="big">{{ left(nextTask.at) }}</p>
          <p class="two-lines"><b>{{ nextTask.code }} {{ nextTask.name }}</b></p>
          <p class="blk-note">{{ dateTime(nextTask.at) }}</p>
        </template>
        <template v-else>
          <p class="big">{{ $t(reads.moodle?.at || tasks.length ? 'school.noneNow' : 'school.afterSignIn') }}</p>
          <button v-if="installed && !reads.moodle?.at && !tasks.length" type="button" class="btn btn--ink btn--small" @click="signIn('moodle')">{{ $t('school.signInTo', { system: NAMES.moodle }) }}</button>
        </template>
      </section>
      <section class="blk blk--butter">
        <h2 class="blk-title">{{ $t('school.exam') }}</h2>
        <template v-if="nextTest">
          <p class="big">{{ left(nextTest.at) }}</p>
          <p class="two-lines"><b>{{ nextTest.code }} {{ nextTest.name }}</b></p>
          <p class="blk-note">{{ dateTime(nextTest.at) }}</p>
          <p v-if="nextTest.own" class="blk-note">{{ [nextTest.own.online ? $t('exams.online') : nextTest.own.place, nextTest.own.seat && $t('exams.seatNo', { seat: nextTest.own.seat })].filter(Boolean).join(' · ') }}</p>
        </template>
        <template v-else-if="examWeek">
          <p class="big">{{ left(Date.parse(`${examWeek.date}T00:00:00Z`)) }}</p>
          <p><b>{{ $t('school.examWeek', { period: examPeriod ?? '' }) }}</b></p>
          <p class="blk-note">{{ dateText(examWeek) }}</p>
          <p v-if="!reads.moodle?.at && !tasks.length" class="blk-note">{{ $t('school.testsLater') }}</p>
        </template>
        <template v-else>
          <p class="big">{{ $t('school.noneNow') }}</p>
          <p v-if="installed && !reads.moodle?.at && !tasks.length" class="blk-note">{{ $t('school.testsLater') }}</p>
        </template>
      </section>
      <section v-for="(a, i) in wes.averages" :key="a.course" class="blk blk--lime average">
        <h2 class="blk-title">{{ wes.averages.length > 1 ? a.course : $t('school.results') }}</h2>
        <div class="figs">
          <p v-if="a.wam"><span class="big">{{ a.wam }}</span><small>WAM</small></p>
          <p v-if="a.gpa"><span class="big">{{ a.gpa }}</span><small>GPA</small></p>
          <p v-if="i === 0 && campus === 'malaysia' && cgpa"><span class="big">{{ cgpa }}</span><small>CGPA</small></p>
        </div>
        <button v-if="i === 0" type="button" class="link-btn" @click="toMarks">{{ $t('school.toMarks') }}</button>
      </section>
      <section v-if="!wes.averages.length" class="blk blk--lime average">
        <h2 class="blk-title">{{ $t('school.results') }}</h2>
        <p class="big">{{ $t(reads.wes?.at ? 'school.noneNow' : 'school.afterSignIn') }}</p>
        <button v-if="installed && !reads.wes?.at" type="button" class="btn btn--ink btn--small" @click="signIn('wes')">{{ $t('school.signInTo', { system: NAMES.wes }) }}</button>
      </section>
    </div>

    <MyExams v-if="ready" :exams="exams" :zone="zone" :now="now" :save="saveExams" />

    <section v-if="ready && showAttend" class="blk blk--plain wide attend">
      <div class="rate">
        <h2>{{ $t('school.attend') }}</h2>
        <p class="big" :class="{ low: term && isLow(term.rate) }">{{ term?.rate || $t('school.noneNow') }}</p>
        <p v-if="term" class="blk-note">{{ term.name }}</p>
        <p class="blk-note">{{ $t(term && isLow(term.rate) ? 'school.rateLow' : 'school.rateNeed', { need: NEED }) }}</p>
      </div>
      <div>
        <h3>{{ $t(open.length ? 'school.codes' : 'school.noCodes') }}</h3>
        <ul v-if="open.length" class="rows">
          <li v-for="x in open" :key="x.id">
            <div class="row">
              <span class="grow"><b>{{ x.code }} {{ x.type }}</b><small>{{ dateTime(x.start) }}</small></span>
              <span class="pill pill--warn">{{ left(codeDue(x.start)) }}</span>
            </div>
          </li>
        </ul>
        <p v-if="lost.length" class="blk-note">{{ $t('school.codesLost', { list: lost.map(x => `${x.code} ${x.type}`).join($t('school.comma')) }) }}</p>
        <a class="btn btn--ink" :href="ATTEND_PAGE" target="_blank" rel="noopener">{{ $t('school.attendPage') }}</a>
      </div>
      <div v-if="term?.units.length">
        <h3>{{ $t('school.byUnit') }}</h3>
        <ul class="results results--plain results--one">
          <li v-for="u in term.units" :key="u.code + u.name"><span><b>{{ u.code }}</b> {{ u.name }}</span><b>{{ u.rate || '-' }}</b></li>
        </ul>
      </div>
      <details v-if="older.length" class="older">
        <summary>{{ $t('school.olderTerms') }}</summary>
        <ul class="results results--plain">
          <li v-for="t in older" :key="t.name"><span>{{ t.name }}</span><b>{{ t.rate }}</b></li>
        </ul>
      </details>
    </section>

    <div v-if="ready && anything && (showWeek || showTasks)" class="split" :class="{ single: !showWeek || !showTasks, few: !hasClasses }">
      <section v-if="showWeek" class="blk blk--plain main">
        <div class="head">
          <h2>{{ step ? $t('school.weekFrom', { date: format(week[0]!.at, { month: 'short', day: 'numeric' }) }) : $t('school.week') }}</h2>
          <div v-if="hasClasses" class="turn">
            <button type="button" class="chip-link" @click="step -= 1">{{ $t('school.prev') }}</button>
            <button type="button" class="chip-link" @click="step += 1">{{ $t('school.next') }}</button>
          </div>
        </div>
        <p v-if="!hasClasses" class="empty">{{ $t('school.noClasses') }}</p>
        <p v-else-if="weekEmpty" class="empty">
          {{ $t('school.emptyWeek') }}
          <button v-if="nextClass" type="button" class="link-btn" @click="goNext">{{ $t('school.goNext') }}</button>
        </p>
        <ul v-else class="days">
          <li v-for="d in week" :key="d.day" class="day">
            <p class="day-name"><b>{{ format(d.at, { weekday: 'short' }) }}</b> <span>{{ format(d.at, { month: 'numeric', day: 'numeric' }) }}</span></p>
            <div class="day-list">
              <p v-if="!d.classes.length" class="blk-note">{{ $t('school.noClass') }}</p>
              <div v-for="c in d.classes" :key="c.id" class="class" :class="`blk--${tone.get(c.code)}`">
                <span class="class-time mono">{{ clock(c.start) }} – {{ clock(c.end) }}</span>
                <div>
                  <p class="class-name">{{ c.code || c.name }} {{ c.type }}</p>
                  <p v-if="c.place || c.staff" class="blk-note">{{ [c.place, c.staff].filter(Boolean).join(' · ') }}</p>
                </div>
              </div>
            </div>
          </li>
        </ul>
        <div v-if="allocate.waiting.length" class="waiting">
          <h3>{{ $t('school.waiting') }}</h3>
          <div class="chips">
            <span v-for="w in allocate.waiting" :key="w.code + w.type" class="pill">{{ w.code }} {{ w.type }}<template v-if="w.closed"> · {{ $t('school.closed') }}</template></span>
          </div>
        </div>
      </section>

      <section v-if="showTasks" class="blk blk--plain side">
        <h2>{{ $t('school.due') }}</h2>
        <p v-if="missed" class="empty">{{ $t('school.missed', { codes: missed }) }}</p>
        <p v-if="!shownTasks.length" class="empty">{{ $t('school.noDue') }}</p>
        <ul v-else class="rows">
          <li v-for="t in shownTasks" :key="t.id">
            <div class="row">
              <span class="grow"><b>{{ t.code }} {{ t.name }}</b><small>{{ isOnTrack(t) ? `OnTrack · ${format(t.at, { month: 'short', day: 'numeric', weekday: 'short' })}` : dateTime(t.at) }}</small></span>
              <span v-if="taskPill(t)" class="pill" :class="`pill--${taskPill(t)!.kind}`">{{ taskPill(t)!.text }}</span>
            </div>
          </li>
        </ul>
        <button v-if="past.length" type="button" class="link-btn" :aria-expanded="showPast" @click="showPast = !showPast">{{ showPast ? $t('school.hidePast') : $t('school.showPast') }}</button>
        <div v-if="steps.length" class="waiting">
          <h3>{{ $t('school.steps') }}</h3>
          <ul class="results results--plain results--one">
            <li v-for="x in steps" :key="x.id"><span>{{ x.title }}</span><b>{{ $t(`school.step.${x.status}`) }}</b></li>
          </ul>
        </div>
      </section>
    </div>

    <section v-if="years.length || exempt.length" class="blk blk--plain wide">
      <h2>{{ $t('school.results') }}</h2>
      <details v-for="(y, i) in years" :key="y.year" :open="i < 2">
        <summary>{{ $t('school.year', { year: y.year }) }} <span>{{ $t('school.nUnits', { count: y.units.length }) }}</span></summary>
        <ul class="results">
          <li v-for="(u, n) in y.units" :key="n"><b>{{ u.code }}</b><span>{{ u.title }}</span><b>{{ resultText(u) }}</b></li>
        </ul>
      </details>
      <details v-if="exempt.length">
        <summary>{{ $t('school.exempt') }} <span>{{ $t('school.nUnits', { count: exempt.length }) }}</span></summary>
        <ul class="results">
          <li v-for="(u, n) in exempt" :key="n"><b>{{ u.code }}</b><span>{{ u.title }}</span></li>
        </ul>
      </details>
    </section>

    <section v-if="marked.length" class="blk blk--plain wide">
      <h2>{{ $t('school.moodleMarks') }}</h2>
      <details v-for="c in marked" :key="c.id">
        <summary>{{ c.code || c.name }} <span>{{ $t('school.nMarks', { count: c.marks.length }) }}</span></summary>
        <ul class="results results--plain">
          <li v-for="(m, i) in c.marks" :key="i"><span>{{ m.name }}</span><b>{{ m.grade }}</b></li>
        </ul>
      </details>
    </section>

    <section v-if="ready && installed && otherExtras.length" class="extras">
      <h2>{{ $t('school.extras') }}</h2>
      <div class="sources" :class="`sources--${otherExtras.length}`">
        <div v-for="system in otherExtras" :key="system" class="blk blk--plain source">
          <div>
            <h3>{{ NAMES[system] }}</h3>
            <p class="blk-note">{{ $t(`school.gives.${system}`) }}</p>
          </div>
          <div class="source-foot">
            <span class="blk-note">{{ status(system) }}</span>
            <button type="button" class="btn" @click="signIn(system)">{{ $t('school.signInTo', { system: NAMES[system] }) }}</button>
          </div>
        </div>
      </div>
    </section>

    <component :is="anyRead ? 'details' : 'section'" class="manual">
      <summary v-if="anyRead">{{ $t('school.manual') }}</summary>
      <h2 v-else>{{ $t('school.manual') }}</h2>
      <div class="g g--2 g--stack">
        <div class="blk manual-card">
          <p>{{ $t('school.fileHelp') }}</p>
          <label class="btn btn--ink file">
            {{ $t('school.pickFile') }}
            <input type="file" accept=".ics,text/calendar" @change="pickFile">
          </label>
          <details>
            <summary>{{ $t('school.fileWhere') }}</summary>
            <p class="blk-note">{{ $t('school.fileAllocate') }}</p>
            <p class="blk-note">{{ $t('school.fileMoodle') }}</p>
          </details>
        </div>
        <div class="blk manual-card">
          <p>{{ $t('school.marksHelp') }}</p>
          <NuxtLink to="/marks?paste=1" class="btn btn--ink">{{ $t('school.pasteMarks') }}</NuxtLink>
        </div>
      </div>
    </component>

    <p class="small muted">{{ $t('school.privacy') }}</p>
    <button v-if="ready && anything" type="button" class="btn btn--ghost btn--small" @click="clearAll">{{ $t('school.forget') }}</button>
  </div>
</template>

<style scoped>
.page { max-width: 1280px; margin: 0 auto; padding: var(--s6) var(--s5) var(--s8); }
.progress { margin: var(--s4) 0 var(--s2); }
.progress h2, .progress p { margin: 0; }
.progress p { color: var(--on-block); }
.sources { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: var(--s3); }
.sources--2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.sources--1 { grid-template-columns: minmax(0, 1fr); }
.sources--1 .source { min-height: 0; }
.tick { display: grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; background: var(--lime); font-weight: 700; }
.state .tick { color: var(--ink); }
.top .btn { min-height: 44px; margin-top: 8px; }
.source { display: flex; flex-direction: column; justify-content: space-between; gap: var(--s4); min-height: 150px; }
.source-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s2); }
.source-foot .btn { min-height: 44px; }

.states { display: flex; flex-wrap: wrap; gap: 0 var(--s5); margin: 0; padding: 0; list-style: none; }
.state { display: flex; align-items: center; gap: 0 10px; }
.state span { color: var(--muted); font-size: var(--text-sm); }

.top { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)) minmax(0, 1.5fr); gap: 14px; margin-bottom: 22px; }
.top .blk { min-height: 168px; }
.top p { margin: 0; }
.big { display: block; margin: 6px 0 4px; font-size: 1.75rem; font-weight: 700; line-height: 1.3; font-variant-numeric: tabular-nums; }
.two-lines { display: -webkit-box; overflow: hidden; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow-wrap: anywhere; }
.steps { display: grid; gap: 10px; margin: var(--s4) 0; padding: 0; list-style: none; counter-reset: step; }
.steps li { display: grid; grid-template-columns: 28px minmax(0, 1fr); gap: 10px; align-items: center; counter-increment: step; }
.steps li::before { display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--veil); font-weight: 700; content: counter(step); }
.soon { margin: 0; font-weight: 600; }
.note { min-height: 1.6em; margin: var(--s3) 0; color: var(--on-block); font-size: var(--text-sm); }

.split { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-bottom: 14px; }
.split.single { grid-template-columns: minmax(0, 1fr); }
.split.few:not(.single) { grid-template-columns: minmax(0, 1fr) minmax(0, 1.6fr); }
.wide { margin-bottom: 14px; }
.head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s2); margin-bottom: var(--s2); }
.turn { display: flex; gap: var(--s2); }
.empty { margin: var(--s3) 0 0; color: var(--on-block); }

.days { margin: 0; padding: 0; list-style: none; }
.day { display: grid; grid-template-columns: 64px minmax(0, 1fr); gap: var(--s3); padding: var(--s3) 0; border-bottom: 1px solid var(--border); }
.day:last-child { border-bottom: 0; }
.day-name { margin: 0; padding-top: 10px; line-height: 1.4; }
.day-name b, .day-name span { display: block; }
.day-name span { color: var(--muted); font-size: var(--text-sm); }
.day-list { display: grid; gap: 6px; }
.day-list > .blk-note { padding-top: 10px; }
.class { display: grid; grid-template-columns: 116px minmax(0, 1fr); gap: 2px var(--s3); padding: 10px 14px; border-radius: 16px; }
.class-time { font-size: var(--text-sm); font-weight: 600; line-height: 1.7; }
.class-name { margin: 0; font-weight: 700; }
.waiting { margin-top: var(--s4); }
.waiting h3 { margin-bottom: var(--s2); }

.rows .row { justify-content: space-between; }
.rows b, .rows small { display: block; overflow-wrap: anywhere; }
.rows b { font-weight: 600; line-height: 1.4; }
.rows small { color: var(--muted); font-size: var(--text-sm); }
.link-btn { min-height: 44px; }

.figs { display: flex; flex-wrap: wrap; gap: 0 24px; }
.figs p { margin: 0; }
.figs small { display: block; color: var(--on-block); font-size: var(--text-sm); }
.results { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 40px; margin: 0 0 var(--s3); padding: 0; list-style: none; }
.results li { display: grid; grid-template-columns: 78px minmax(0, 1fr) auto; gap: var(--s2) var(--s3); padding: 8px 0; border-bottom: 1px solid var(--border); }
.results span { color: var(--on-block); font-size: var(--text-sm); line-height: 1.8; overflow-wrap: anywhere; }
.results--plain li { grid-template-columns: minmax(0, 1fr) auto; }
summary { min-height: 44px; color: var(--brand); font-weight: 600; line-height: 44px; cursor: pointer; }
.wide summary { color: var(--text); font-weight: 700; }
summary span { margin-left: 6px; color: var(--muted); font-size: var(--text-sm); font-weight: 400; }

.attend { display: grid; grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.3fr) minmax(0, 1.3fr); gap: var(--s4) 40px; }
.attend h3 { margin: 0 0 var(--s2); }
.attend .big { font-size: 3rem; }
.attend .low { color: var(--danger); }
.attend .btn { min-height: 44px; margin-top: var(--s3); }
.attend .older { grid-column: 1 / -1; }
.results--one { grid-template-columns: minmax(0, 1fr); }
.extras { margin: 0 0 22px; }
.extras .source { min-height: 0; }

.manual { margin: 0 0 22px; }
.manual-card { display: grid; gap: var(--s3); align-content: start; justify-items: start; }
.manual-card p { margin: 0; }
.manual-card details p + p { margin-top: var(--s2); }
.file { position: relative; overflow: hidden; }
.file input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }
.file:focus-within { outline: 3px solid var(--blue); outline-offset: 2px; }

@media (max-width: 1100px) {
  .top { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .top .average { grid-column: 1 / -1; min-height: 0; }
  .attend { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .attend .rate { grid-column: 1 / -1; }
}
@media (max-width: 700px) {
  .top { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .top > :first-child { grid-column: 1 / -1; min-height: 0; }
  .split, .split.few:not(.single), .results, .attend { grid-template-columns: minmax(0, 1fr); }
  .states { display: grid; }
  .state .link-btn { margin-left: auto; }
  .page { padding: var(--s5) 16px var(--s7); }
  .sources, .sources--2 { grid-template-columns: minmax(0, 1fr); }
  .source { min-height: 0; }
}
@media (max-width: 480px) {
  .day { grid-template-columns: minmax(0, 1fr); gap: 6px; }
  .day-name { padding: 0; }
  .day-name b, .day-name span { display: inline; }
  .day-list > .blk-note { padding: 0; }
  .class { grid-template-columns: minmax(0, 1fr); }
}
</style>
