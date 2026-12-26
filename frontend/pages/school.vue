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
import type { MarkEntry } from '~/utils/marks'
import { SCHOOL_SYSTEMS, type SchoolSystem, dayOf, weekOf, wesToMarks } from '~/utils/mySchool'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const campus = useCookie<'malaysia' | 'australia'>('mh_home_campus', { default: () => 'malaysia' })
const zone = computed(() => (campus.value === 'australia' ? 'Australia/Melbourne' : 'Asia/Kuala_Lumpur'))
const { installed, reads, allocate, courses, wes, classes, tasks, files, addFile, forget, read } = useSchool(zone)

const NAMES: Record<SchoolSystem, string> = { allocate: 'Allocate+', moodle: 'Moodle', wes: 'WES' }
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

function status(system: SchoolSystem): string {
  const got = reads.value[system]
  if (got?.failed) return $t('school.failed')
  return got?.at ? $t('school.readAt', { time: dateTime(got.at) }) : $t('school.notRead')
}
function signIn(system: SchoolSystem) {
  note.value = $t('school.opening', { system: NAMES[system] })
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

// --- assignments --------------------------------------------------------------
const showPast = ref(false)
const showTasks = computed(() => tasks.value.length > 0 || !!reads.value.moodle?.at)
// Something late and not handed in stays in sight for two weeks
const isPast = (t: { at: number; state: string }) => t.at < now.value && !(t.state === 'open' && t.at > now.value - 14 * DAY && reads.value.moodle?.at)
const coming = computed(() => tasks.value.filter(t => !isPast(t)))
const past = computed(() => tasks.value.filter(isPast).reverse())
const shownTasks = computed(() => (showPast.value ? [...coming.value, ...past.value] : coming.value))
function taskPill(t: (typeof tasks.value)[number]): { text: string; kind: string } | null {
  if (t.state === 'sent') return { text: $t('school.sent'), kind: 'ok' }
  if (t.state === 'graded') return { text: $t('school.graded'), kind: 'ok' }
  // Only Moodle itself knows whether work was handed in, a calendar file does not
  if (t.kind === 'due' && reads.value.moodle?.at) return { text: $t(t.at < now.value ? 'school.late' : 'school.todo'), kind: 'warn' }
  return t.exam ? { text: $t('school.test'), kind: 'warn' } : null
}
const missed = computed(() => courses.value.filter(c => c.missed).map(c => c.code || c.name).join(', '))
const marked = computed(() => courses.value.map(c => ({ ...c, marks: c.marks.filter(m => m.grade && m.grade !== '-') })).filter(c => c.marks.length))

// --- results ------------------------------------------------------------------
const cgpa = useWesCgpa(wes)
const results = computed(() => [...wes.value.units].reverse())
function resultText(u: (typeof results.value)[number]): string {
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

const anything = computed(() => installed.value || files.value.classes.length > 0 || files.value.tasks.length > 0)

useSeoMeta({ title: () => $t('school.title'), description: () => $t('school.metaDescription') })
</script>

<template>
  <div class="page">
    <h1 class="page-h1">{{ $t('school.title') }}</h1>
    <p class="lead">{{ $t('school.lede') }}</p>

    <div v-if="ready && installed" class="g sources">
      <section v-for="(system, i) in SCHOOL_SYSTEMS" :key="system" class="blk source rise" :class="`blk--${TINTS[system]}`" :style="{ '--i': i }">
        <div>
          <h2>{{ NAMES[system] }}</h2>
          <p class="blk-note">{{ $t(`school.gives.${system}`) }}</p>
        </div>
        <div class="source-foot">
          <span class="blk-note">{{ status(system) }}</span>
          <button type="button" class="btn btn--small" :class="{ again: reads[system]?.at }" @click="signIn(system)">
            {{ reads[system]?.at ? $t('school.again') : $t('school.signIn') }}
          </button>
        </div>
      </section>
    </div>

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

    <div v-if="ready && anything" class="split">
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

      <div class="side">
        <section v-if="showTasks" class="blk blk--plain">
          <h2>{{ $t('school.due') }}</h2>
          <p v-if="missed" class="empty">{{ $t('school.missed', { codes: missed }) }}</p>
          <p v-if="!shownTasks.length" class="empty">{{ $t('school.noDue') }}</p>
          <ul v-else class="rows">
            <li v-for="t in shownTasks" :key="t.id">
              <div class="row">
                <span class="grow"><b>{{ t.code }} {{ t.name }}</b><small>{{ dateTime(t.at) }}</small></span>
                <span v-if="taskPill(t)" class="pill" :class="`pill--${taskPill(t)!.kind}`">{{ taskPill(t)!.text }}</span>
              </div>
            </li>
          </ul>
          <button v-if="past.length" type="button" class="link-btn" :aria-expanded="showPast" @click="showPast = !showPast">{{ showPast ? $t('school.hidePast') : $t('school.showPast') }}</button>
        </section>

        <section v-if="results.length" class="blk blk--butter">
          <h2>{{ $t('school.results') }}</h2>
          <div v-for="(a, i) in wes.averages" :key="a.course" class="average">
            <p v-if="wes.averages.length > 1" class="blk-note">{{ a.course }}</p>
            <div class="figs">
              <p v-if="a.wam"><span class="fig fig--md">{{ a.wam }}</span><small>WAM</small></p>
              <p v-if="a.gpa"><span class="fig fig--md">{{ a.gpa }}</span><small>GPA</small></p>
              <p v-if="i === 0 && campus === 'malaysia' && cgpa"><span class="fig fig--md">{{ cgpa }}</span><small>CGPA</small></p>
            </div>
          </div>
          <ul class="results">
            <li v-for="(u, i) in results" :key="i"><b>{{ u.code }}</b><span>{{ u.title }}</span><b>{{ resultText(u) }}</b></li>
          </ul>
          <button type="button" class="btn btn--small btn--ink" @click="toMarks">{{ $t('school.toMarks') }}</button>
        </section>

        <section v-if="marked.length" class="blk blk--plain">
          <h2>{{ $t('school.moodleMarks') }}</h2>
          <details v-for="c in marked" :key="c.id">
            <summary>{{ c.code || c.name }}</summary>
            <ul class="results results--plain">
              <li v-for="(m, i) in c.marks" :key="i"><span>{{ m.name }}</span><b>{{ m.grade }}</b></li>
            </ul>
          </details>
        </section>
      </div>
    </div>

    <section class="manual">
      <h2>{{ $t('school.manual') }}</h2>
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
    </section>

    <p class="small muted">{{ $t('school.privacy') }}</p>
    <button v-if="ready && anything" type="button" class="btn btn--ghost btn--small" @click="clearAll">{{ $t('school.forget') }}</button>
  </div>
</template>

<style scoped>
.page { max-width: 1280px; margin: 0 auto; padding: var(--s6) var(--s5) var(--s8); }
.sources { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.source { display: flex; flex-direction: column; justify-content: space-between; gap: var(--s4); min-height: 150px; }
.source-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s2); }
.source-foot .btn { min-height: 44px; }
.source-foot .again { background: var(--veil); color: var(--text); }
.steps { display: grid; gap: 10px; margin: var(--s4) 0; padding: 0; list-style: none; counter-reset: step; }
.steps li { display: grid; grid-template-columns: 28px minmax(0, 1fr); gap: 10px; align-items: center; counter-increment: step; }
.steps li::before { display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--veil); font-weight: 700; content: counter(step); }
.soon { margin: 0; font-weight: 600; }
.note { min-height: 1.6em; margin: var(--s3) 0; color: var(--on-block); font-size: var(--text-sm); }

.split { display: flex; flex-wrap: wrap; gap: 22px; align-items: flex-start; margin-bottom: 22px; }
.main { flex: 2 1 540px; min-width: 0; }
.side { display: grid; flex: 1 1 340px; grid-template-columns: minmax(0, 1fr); gap: 14px; min-width: 0; }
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

.figs { display: flex; flex-wrap: wrap; gap: 4px 28px; margin: var(--s2) 0 var(--s3); }
.figs p { margin: 0; }
.figs small { display: block; color: var(--on-block); font-size: var(--text-sm); }
.results { margin: 0 0 var(--s4); padding: 0; list-style: none; }
.results li { display: grid; grid-template-columns: 78px minmax(0, 1fr) auto; gap: var(--s2) var(--s3); padding: 8px 0; border-bottom: 1px solid var(--veil); }
.results span { overflow: hidden; color: var(--on-block); font-size: var(--text-sm); line-height: 1.8; text-overflow: ellipsis; white-space: nowrap; }
.results--plain li { grid-template-columns: minmax(0, 1fr) auto; border-color: var(--border); }
.results--plain span { white-space: normal; }
summary { display: flex; align-items: center; min-height: 44px; color: var(--brand); font-weight: 600; cursor: pointer; }

.manual { margin: 0 0 22px; }
.manual-card { display: grid; gap: var(--s3); align-content: start; justify-items: start; }
.manual-card p { margin: 0; }
.manual-card details p + p { margin-top: var(--s2); }
.file { position: relative; overflow: hidden; }
.file input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }
.file:focus-within { outline: 3px solid var(--blue); outline-offset: 2px; }

@media (max-width: 700px) {
  .page { padding: var(--s5) 16px var(--s7); }
  .sources { grid-template-columns: minmax(0, 1fr); }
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
