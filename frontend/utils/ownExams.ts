/**
 * Exams the reader types in: unit, date, time, room and seat. The school's own
 * exam timetable cannot be read, and only tests on Moodle show up by themselves.
 *
 * Kept in this browser. The 马莫百科 app has the same file, change both together.
 */
import { type TaskItem, wallToUtc } from './icalFeed'

export interface OwnExam {
  id: string
  code: string
  kind: 'final' | 'mid' | 'other'
  at: number
  online: boolean
  place: string
  seat: string
  note: string
}
export interface ExamForm {
  id?: string
  code: string
  kind: OwnExam['kind']
  /** yyyy-mm-dd */
  date: string
  time: string
  online: boolean
  place: string
  seat: string
  note: string
}
export const EXAM_KINDS: OwnExam['kind'][] = ['final', 'mid', 'other']

const two = (n: number) => String(n).padStart(2, '0')

/** "9:00", "0900" and "9：00" all mean 09:00. */
export function readClock(text: string): string | null {
  const m = /^(\d{1,2})\s*[:：.]?\s*(\d{2})$/.exec(text.trim())
  return m && Number(m[1]) < 24 && Number(m[2]) < 60 ? `${two(Number(m[1]))}:${m[2]}` : null
}

/** Null when the date or the time cannot be read. The clock is the one of `zone`. */
export function readExam(form: ExamForm, zone: string, id: string): OwnExam | null {
  const day = /^(\d{4})-(\d{2})-(\d{2})$/.exec(form.date)
  const clock = readClock(form.time)
  const code = form.code.trim().toUpperCase()
  if (!day || !clock || !code) return null
  const wall = Date.UTC(Number(day[1]), Number(day[2]) - 1, Number(day[3]), Number(clock.slice(0, 2)), Number(clock.slice(3)))
  if (new Date(wall).toISOString().slice(0, 10) !== form.date) return null
  const cut = (s: string, most: number) => s.trim().slice(0, most)
  return {
    id: form.id ?? id, code: cut(code, 20), kind: form.kind, at: wallToUtc(wall, zone), online: form.online,
    place: form.online ? '' : cut(form.place, 80), seat: form.online ? '' : cut(form.seat, 20), note: cut(form.note, 200)
  }
}

export function toForm(exam: OwnExam, zone: string): ExamForm {
  const parts = Object.fromEntries(new Intl.DateTimeFormat('en-GB', {
    timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
  }).formatToParts(new Date(exam.at)).map(p => [p.type, p.value]))
  return { ...exam, date: `${parts.year}-${parts.month}-${parts.day}`, time: `${parts.hour}:${parts.minute}` }
}

export const isExamList = (x: unknown): x is OwnExam[] =>
  Array.isArray(x) && x.every(e => typeof e?.id === 'string' && typeof e.code === 'string' && Number.isFinite(e.at) && EXAM_KINDS.includes(e.kind))

const NEAR = 3 * 3600_000

/**
 * Puts typed-in exams next to the ones read from Moodle. When both have an exam
 * of one unit within three hours it is the same one, and the typed one stays,
 * because it knows the room.
 */
export function withOwnExams<T extends TaskItem>(tasks: T[], own: OwnExam[], nameOf: (exam: OwnExam) => string): (T | TaskItem)[] {
  const twice = (t: T) => t.exam && !!t.code && own.some(e => e.code === t.code && Math.abs(e.at - t.at) <= NEAR)
  return [
    ...tasks.filter(t => !twice(t)),
    ...own.map((e): TaskItem => ({ id: `own:${e.id}`, code: e.code, name: nameOf(e), at: e.at, kind: 'event', exam: true, own: e }))
  ].sort((a, b) => a.at - b.at)
}
