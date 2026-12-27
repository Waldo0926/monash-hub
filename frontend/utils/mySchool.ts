/**
 * Turns what the browser extension read on the school's pages, or what a
 * calendar file holds, into the lists the /school page shows.
 *
 * Everything here runs in the reader's browser. None of it is sent to the
 * server, and what arrives is treated as text from outside: fields are checked
 * one by one and cut to a sane length.
 */
import { type ClassItem, type TaskItem, wallToUtc } from './icalFeed'
import { MALAYSIA, applyGpa, type MarkEntry, type MarksReference } from './marks'

export type SchoolSystem = 'allocate' | 'moodle' | 'wes'
export const SCHOOL_SYSTEMS: SchoolSystem[] = ['allocate', 'moodle', 'wes']
/** Not everyone uses these, so the page offers them and never counts them as missing. */
export type ExtraSystem = 'attend' | 'ontrack'

/** One system as the extension keeps it: when it was read, and the raw fields. */
export interface RawRead {
  at: number
  data?: unknown
  failed?: boolean
  /** Allocate+ is one site per year. These years could not be read. */
  missed?: string[]
}
export type RawReads = Partial<Record<SchoolSystem | ExtraSystem, RawRead>>

export interface AllocateData {
  units: { code: string; name: string }[]
  classes: ClassItem[]
  /** Groups without a class yet. `closed` means the school has not opened them. */
  waiting: { code: string; type: string; closed: boolean }[]
}
export interface MoodleCourse {
  id: string
  code: string
  name: string
  /** Parts that could not be read. Version 1.2.0 of the extension and older only say `missed`. */
  lost: ('work' | 'marks')[]
  work: { id: string; name: string; due: number | null; submitted: boolean; grade: string | null }[]
  marks: { name: string; grade: string; range: string; weight: string }[]
}
export interface WesUnit {
  year: string
  code: string
  title: string
  period: string
  credit: number | null
  mark: number | null
  grade: string
  state: 'done' | 'now' | 'exempt'
}
export interface WesData {
  units: WesUnit[]
  averages: { course: string; gpa: string; wam: string }[]
}
export interface TaskRow extends TaskItem {
  state: 'sent' | 'graded' | 'open'
}

const str = (x: unknown, most = 300) => (typeof x === 'string' ? x.trim().slice(0, most) : '')
const arr = (x: unknown): any[] => (Array.isArray(x) ? x : [])
const goodZone = (zone: string, other: string) => {
  try {
    new Intl.DateTimeFormat('en-US', { timeZone: zone })
    return zone || other
  } catch {
    return other
  }
}

/** Rooms and teachers are listed per date, so a one-off change is matched to its day. */
const onDate = (list: unknown, day: string) => [
  ...new Set(
    arr(list)
      .filter(x => !arr(x?.dates).length || x.dates.includes(day))
      .map(x => str(x?.name))
      .filter(Boolean)
  )
].join(', ')

export function readAllocate(raw: any, zone: string, now = Date.now()): AllocateData {
  const classes = arr(raw?.classes).flatMap(p => {
    const time = /^(\d{1,2}):(\d\d)/.exec(str(p?.start))
    if (!time) return []
    return arr(p.dates).flatMap((day): ClassItem[] => {
      const m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(str(day))
      if (!m) return []
      const start = wallToUtc(Date.UTC(+m[3]!, +m[2]! - 1, +m[1]!, +time[1]!, +time[2]!), goodZone(str(p.zone), zone))
      const minutes = Number(p.minutes) > 0 ? Number(p.minutes) : 60
      return [{
        id: `${str(p.id)}@${start}`,
        code: str(p.code),
        type: str(p.type),
        name: str(p.name),
        start,
        end: start + minutes * 60_000,
        place: onDate(p.places, day).replace(/_/g, ' '),
        staff: onDate(p.staff, day)
      }]
    })
  })
  const running = (code: string) => !classes.some(c => c.code === code) || classes.some(c => c.code === code && c.end > now)
  // Two years are read around New Year, and the same class can be on both sites
  const once = new Map(classes.map(c => [`${c.code}@${c.type}@${c.start}@${c.end}`, c]))
  const units = new Map(arr(raw?.units).map(u => [str(u?.code), { code: str(u?.code), name: str(u?.name) }]))
  return {
    units: [...units.values()].filter(u => u.code),
    classes: [...once.values()].sort((a, b) => a.start - b.start),
    // A unit whose classes are all over is not waiting for anything
    waiting: arr(raw?.waiting)
      .map(w => ({ code: str(w?.code), type: str(w?.type), closed: w?.closed === true }))
      .filter(w => running(w.code))
  }
}

const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
const NOT_DONE = new Set(['no submission', 'not submitted', 'draft (not submitted)', 'no attempt', 'new', '-', ''])

/** "Sunday, 6 September 2026, 11:55 PM" */
export function readPageTime(text: string, zone: string): number | null {
  const m = /(\d{1,2}) ([A-Za-z]+) (\d{4}),? (\d{1,2}):(\d\d) ?([AP]M)/i.exec(text)
  const month = m ? MONTHS.indexOf(m[2]!.toLowerCase()) : -1
  if (!m || month < 0) return null
  const hour = (Number(m[4]) % 12) + (m[6]!.toUpperCase() === 'PM' ? 12 : 0)
  return wallToUtc(Date.UTC(Number(m[3]), month, Number(m[1]), hour, Number(m[5])), zone)
}

export function readMoodle(raw: any, zone: string): MoodleCourse[] {
  return arr(raw?.courses).map(c => ({
    id: str(c?.id),
    code: /[A-Z]{3}\d{4}/.exec(`${str(c?.name)} ${str(c?.short)}`)?.[0] ?? '',
    name: str(c?.name),
    lost: (['work', 'marks'] as const).filter(x => c?.missed === true || arr(c?.lost).includes(x)),
    work: arr(c?.work).map(w => {
      const grade = str(w?.grade)
      return {
        id: str(w?.id),
        name: str(w?.name),
        due: readPageTime(str(w?.due), zone),
        submitted: !NOT_DONE.has(str(w?.status).toLowerCase()),
        grade: grade && grade !== '-' ? grade : null
      }
    }),
    marks: arr(c?.marks).map(m => ({ name: str(m?.name), grade: str(m?.grade), range: str(m?.range), weight: str(m?.weight) }))
  }))
}

const same = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '')

/** One list out of the calendar file and Moodle. The same assignment in both is one row. */
export function mergeTasks(feed: TaskItem[], courses: MoodleCourse[]): TaskRow[] {
  const rows = new Map<string, TaskRow>(feed.filter(t => t.kind !== 'open').map(t => [t.id, { ...t, state: 'open' }]))
  for (const c of courses) {
    for (const w of c.work) {
      // Work done on paper has no submission, but a grade means it was done
      const state = w.submitted ? 'sent' : w.grade ? 'graded' : 'open'
      const hit = feed.find(x => x.kind === 'due' && x.code === c.code && same(x.name) === same(w.name))
      if (hit) rows.set(hit.id, { ...hit, state })
      else if (w.due !== null) {
        const id = `moodle:${w.id || `${c.id}:${w.name}`}`
        rows.set(id, { id, code: c.code, name: w.name, at: w.due, kind: 'due', exam: /\b(exam|test|quiz)\b/i.test(w.name), state })
      }
    }
  }
  return [...rows.values()].sort((a, b) => a.at - b.at)
}

/**
 * A row is: year, code, title, period, credit points, mark, grade. Units still
 * running and exempted units have the last two joined into one word.
 */
export function readWes(raw: any): WesData {
  const units = arr(raw?.rows).flatMap((r): WesUnit[] => {
    const [year = '', code = '', title = '', period = '', credit = '', ...end] = arr(r).map(x => str(x))
    if (!/^[A-Z]{3}\d{4}$/.test(code)) return []
    const word = end.length === 1 ? end[0]!.toUpperCase() : ''
    const mark = word || !end[0] ? NaN : Number(end[0])
    return [{
      year,
      code,
      title,
      period: period.replace(/^S(\d)-01$/, '$1'),
      credit: credit && Number.isFinite(Number(credit)) ? Number(credit) : null,
      mark: Number.isFinite(mark) ? mark : null,
      grade: word ? '' : (end[1] ?? '').toUpperCase(),
      state: word === 'EXEMPTED' ? 'exempt' : word || !(end[0] || end[1]) ? 'now' : 'done'
    }]
  })
  const averages = arr(raw?.averages)
    .map(a => ({ course: str(a?.[0]), gpa: str(a?.[1]), wam: str(a?.[2]) }))
    .filter(a => a.course && (/\d/.test(a.gpa) || /\d/.test(a.wam)))
  return { units, averages }
}

/**
 * WES results as rows for the WAM/GPA calculator. A repeated unit keeps its last
 * attempt. MPU units are left out: the school lists them apart from the degree.
 */
export function wesToMarks(units: WesUnit[], old: MarkEntry[]): MarkEntry[] {
  const last = new Map(units.filter(u => u.state === 'done' && !u.code.startsWith('MPU')).map(u => [u.code, u]))
  const kept = old.filter(m => !last.has(m.unitCode.trim().toUpperCase()))
  const first = Math.max(0, ...old.map(m => m.id)) + 1
  return [
    ...kept,
    ...[...last.values()].map((u, i) => ({
      id: first + i,
      unitCode: u.code,
      title: u.title,
      creditPoints: u.credit,
      level: Number(/\d/.exec(u.code)?.[0]) || null,
      mark: u.mark,
      grade: u.grade || null
    }))
  ]
}

/**
 * The Malaysian CGPA, worked out from the unit results with the calculator's
 * own table. WES shows only the GPA, which is on the Australian scale. `sure` is
 * false when the same units do not add up to the GPA on WES, so some are missing
 * or the school left some out.
 */
export function wesCgpa(wes: WesData, reference: MarksReference): { value: number; sure: boolean } | null {
  const entries = wesToMarks(wes.units, [])
  const value = applyGpa(entries, reference, MALAYSIA)
  const gpa = applyGpa(entries, reference, 'australia')
  if (value === null || gpa === null) return null
  return { value, sure: wes.averages.some(a => /\d/.test(a.gpa) && Math.abs(Number(a.gpa) - gpa) < 0.0015) }
}

/** `yyyy-mm-dd` of that moment in a time zone, for grouping by day. */
export const dayOf = (at: number, zone: string) => new Intl.DateTimeFormat('en-CA', { timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit' }).format(at)

/** The seven days, Monday first, of the week a moment falls in. */
export function weekOf(at: number, zone: string): string[] {
  const noon = Date.parse(`${dayOf(at, zone)}T12:00:00Z`)
  const monday = noon - ((new Date(noon).getUTCDay() + 6) % 7) * 86_400_000
  return Array.from({ length: 7 }, (_, i) => new Date(monday + i * 86_400_000).toISOString().slice(0, 10))
}
