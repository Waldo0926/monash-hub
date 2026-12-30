<script setup lang="ts">
/**
 * Exam dates, rooms and seats the reader types in, on /school.
 *
 * Kept in this browser only. A calendar file is the way to get a reminder,
 * because a website cannot ring once its tab is closed.
 */
import { buildExamIcs } from '~/utils/calendarIcs'
import { EXAM_KINDS, type ExamForm, type OwnExam, readExam, toForm } from '~/utils/ownExams'

const props = defineProps<{ exams: OwnExam[]; zone: string; now: number; save: (list: OwnExam[]) => boolean }>()

const { $t } = useNuxtApp()
const { locale } = useLocale()

const blank = (): ExamForm => ({ code: '', kind: 'final', date: '', time: '', online: false, place: '', seat: '', note: '' })
const form = ref<ExamForm | null>(null)
const problem = ref('')
const first = ref<HTMLInputElement | null>(null)

async function open(exam?: OwnExam) {
  form.value = exam ? toForm(exam, props.zone) : blank()
  problem.value = ''
  await nextTick()
  first.value?.focus()
}
function submit() {
  const got = form.value && readExam(form.value, props.zone, crypto.randomUUID?.() ?? String(Date.now()))
  if (!got) {
    problem.value = $t('exams.bad')
    return
  }
  if (props.save([...props.exams.filter(e => e.id !== got.id), got])) form.value = null
  else problem.value = $t('exams.failed')
}
function remove() {
  props.save(props.exams.filter(e => e.id !== form.value?.id))
  form.value = null
}

const format = (at: number, options: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat(locale.value === 'zh' ? 'zh-CN' : 'en-GB', { timeZone: props.zone, ...options }).format(at)
const day = (at: number) => format(at, { month: 'short', day: 'numeric', weekday: 'short' })
const clock = (at: number) => format(at, { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
const where = (e: OwnExam) => [e.online ? $t('exams.online') : e.place, e.seat && $t('exams.seatNo', { seat: e.seat })].filter(Boolean).join(' · ')
// Finished ones go last, the latest first
const rows = computed(() => [...props.exams.filter(e => e.at > props.now), ...props.exams.filter(e => e.at <= props.now).reverse()])

function toCalendar(exam: OwnExam) {
  const text = buildExamIcs({ ...exam, place: where(exam) }, `${exam.code} ${$t(`exams.${exam.kind}`)}`)
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([text], { type: 'text/calendar;charset=utf-8' }))
  link.download = `${exam.code.replace(/[^\w-]/g, '') || 'exam'}.ics`
  link.click()
  URL.revokeObjectURL(link.href)
}
</script>

<template>
  <section id="exams" class="blk blk--plain exams">
    <div class="head">
      <div>
        <h2>{{ $t('exams.title') }}</h2>
        <p class="blk-note">{{ exams.length ? $t('exams.calendarHelp') : $t('exams.help') }}</p>
      </div>
      <button v-if="!form" type="button" class="btn btn--ink btn--small" @click="open()"><PlanIcon name="plus" :size="14" />{{ $t('exams.add') }}</button>
    </div>

    <form v-if="form" class="form" @submit.prevent="submit">
      <label>{{ $t('exams.code') }}<input ref="first" v-model="form.code" maxlength="20" autocapitalize="characters" autocomplete="off" spellcheck="false" placeholder="FIT1008"></label>
      <label>{{ $t('exams.kind') }}<select v-model="form.kind"><option v-for="k in EXAM_KINDS" :key="k" :value="k">{{ $t(`exams.${k}`) }}</option></select></label>
      <label>{{ $t('exams.date') }}<input v-model="form.date" type="date"></label>
      <label>{{ $t('exams.time') }}<input v-model="form.time" type="time"></label>
      <label>{{ $t('exams.where') }}<select v-model="form.online"><option :value="false">{{ $t('exams.onCampus') }}</option><option :value="true">{{ $t('exams.online') }}</option></select></label>
      <label v-if="!form.online">{{ $t('exams.place') }}<input v-model="form.place" maxlength="80" autocomplete="off"></label>
      <label v-if="!form.online">{{ $t('exams.seat') }}<input v-model="form.seat" maxlength="20" autocomplete="off"></label>
      <label class="note">{{ $t('exams.note') }}<input v-model="form.note" maxlength="200" autocomplete="off"></label>
      <p v-if="problem" class="bad" role="alert">{{ problem }}</p>
      <div class="actions">
        <button type="submit" class="btn btn--small">{{ $t('exams.save') }}</button>
        <button type="button" class="btn btn--ghost btn--small" @click="form = null">{{ $t('exams.cancel') }}</button>
        <button v-if="form.id" type="button" class="link-btn remove" @click="remove">{{ $t('exams.remove') }}</button>
      </div>
    </form>

    <ul v-if="rows.length" class="list">
      <li v-for="e in rows" :key="e.id" class="exam" :class="e.at > now ? 'blk--butter' : 'over'">
        <p class="when"><b>{{ day(e.at) }}</b><span>{{ clock(e.at) }}</span></p>
        <div class="what">
          <p><b>{{ e.code }} {{ $t(`exams.${e.kind}`) }}</b></p>
          <p v-if="where(e)" class="blk-note">{{ where(e) }}</p>
          <p v-if="e.note" class="blk-note">{{ e.note }}</p>
        </div>
        <div class="do">
          <span v-if="e.at <= now" class="pill">{{ $t('exams.past') }}</span>
          <button v-else type="button" class="link-btn" @click="toCalendar(e)">{{ $t('exams.calendar') }}</button>
          <button type="button" class="link-btn" @click="open(e)">{{ $t('exams.edit') }}</button>
        </div>
      </li>
    </ul>
    <p class="blk-note foot">{{ $t(zone === 'Asia/Kuala_Lumpur' ? 'exams.zoneMy' : 'exams.zoneAu') }}{{ locale === 'zh' ? '。' : '. ' }}{{ $t('exams.local') }}</p>
  </section>
</template>

<style scoped>
.exams { margin-bottom: 22px; scroll-margin-top: 130px; }
.head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s2) var(--s4); }
.head .btn, .actions .btn { min-height: 44px; }
.form { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--s3); margin-top: var(--s4); padding: 18px; border-radius: 20px; background: var(--surface-2); }
.form label { display: grid; gap: 5px; font-size: var(--text-sm); font-weight: 600; }
.form input, .form select { width: 100%; min-width: 0; height: 44px; padding: 0 12px; border: 0; border-radius: 13px; background: var(--surface); color: var(--text); font: inherit; font-size: 1rem; font-weight: 400; }
.note { grid-column: span 2; }
.form .bad, .actions { grid-column: 1 / -1; margin: 0; }
.bad { color: var(--danger); font-weight: 600; }
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); }
.remove { min-height: 44px; margin-left: auto; color: var(--danger); }
.list { display: grid; gap: 8px; margin: var(--s4) 0 0; padding: 0; list-style: none; }
.exam { display: grid; grid-template-columns: 130px minmax(0, 1fr) auto; gap: var(--s2) var(--s4); align-items: center; padding: 12px 18px; border-radius: 18px; }
.over { background: var(--surface-2); }
.exam p { margin: 0; overflow-wrap: anywhere; }
.when b, .when span { display: block; white-space: nowrap; }
.when span { font-size: 1.375rem; font-weight: 700; line-height: 1.3; font-variant-numeric: tabular-nums; }
.do { display: flex; align-items: center; gap: var(--s4); }
.do .link-btn { min-height: 44px; color: var(--text); font-weight: 600; white-space: nowrap; }
.foot { margin-top: var(--s3); }
@media (max-width: 1000px) {
  .form { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 600px) {
  .exam { grid-template-columns: minmax(0, 1fr); gap: 4px; }
  .when { display: flex; align-items: baseline; gap: 10px; }
  .form { padding: 14px; }
}
</style>
