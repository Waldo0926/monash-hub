/**
 * OnTrack tasks, as the browser extension read them. Dates follow the same
 * order as OnTrack's own page, and tasks above the student's target grade are
 * left out there too.
 */
import { wallToUtc } from './icalFeed'
import type { TaskRow } from './mySchool'

export interface OnTrackTask {
  id: string
  abbr: string
  name: string
  due: number | null
  status: string
}
export interface OnTrackUnit {
  id: string
  code: string
  tasks: OnTrackTask[]
}

/** Not handed in yet. Every other status comes after handing in. */
const TO_DO = new Set(['not_started', 'working_on_it', 'need_help', 'redo', 'fix_and_resubmit'])
/** The teacher has looked, and the student has to do something. */
const NEXT = new Set(['fix_and_resubmit', 'redo', 'discuss', 'rediscuss', 'demonstrate', 'attention_required'])

const str = (x: unknown, most = 200) => (typeof x === 'string' ? x.slice(0, most) : typeof x === 'number' ? String(x) : '')
const arr = (x: unknown): any[] => (Array.isArray(x) ? x : [])

/** OnTrack gives a date without a time and counts it as the end of that day. */
function dayEnd(text: unknown, zone: string): number | null {
  const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(str(text))
  return m ? wallToUtc(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]), 23, 59), zone) : null
}

export function readOnTrack(raw: any, zone: string): OnTrackUnit[] {
  return arr(raw?.units).map(u => {
    const target = Number(u?.target ?? 0)
    const mine = new Map<unknown, any>(arr(u?.tasks).map(t => [t?.of, t]))
    const tasks = arr(u?.all).filter(d => d && Number(d.grade ?? 0) <= target).map(d => {
      const t = mine.get(d.id)
      const byGrade = arr(d.byGrade).find(x => x?.target_grade === target)?.target_due_date ?? [null, d.c, d.d, d.hd][target]
      const own = u.flexible ? (t?.plan ?? byGrade) : null
      return {
        id: str(d.id),
        abbr: str(d.abbr, 20),
        name: str(d.name),
        due: dayEnd(own, zone) ?? dayEnd(t?.due, zone) ?? dayEnd(d.due, zone),
        status: str(t?.status) || 'not_started'
      }
    })
    return { id: str(u?.id), code: /[A-Z]{3}\d{4}/.exec(str(u?.code))?.[0] ?? str(u?.code, 20), tasks }
  })
}

const FILLER = new Set(['ontrack', 'submission', 'submit', 'on', 'via', 'in', 'to'])
const plain = (name: string, skip: string[]) =>
  (name.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? []).filter(w => !FILLER.has(w) && !skip.includes(w)).join(' ')

/** Some teachers list a task on Moodle too. It is the same one only if the rest of the name matches. */
function isSame(row: TaskRow, unit: OnTrackUnit, task: OnTrackTask): boolean {
  if (row.code !== unit.code) return false
  const skip = [unit.code.toLowerCase(), task.abbr.toLowerCase()]
  const name = plain(task.name, skip)
  return !!name && plain(row.name, skip) === name
}

/** Adds OnTrack to the list. A task that is on Moodle keeps that row, because it has the time of day. */
export function addOnTrack(rows: TaskRow[], units: OnTrackUnit[]): TaskRow[] {
  const out = rows.map(row => ({ ...row }))
  for (const unit of units) {
    for (const task of unit.tasks) {
      const sent = !TO_DO.has(task.status)
      const hit = out.find(row => row.kind === 'due' && !isOnTrack(row) && isSame(row, unit, task))
      if (hit) hit.state = sent && hit.state === 'open' ? 'sent' : hit.state
      else if (task.due !== null) {
        const name = [task.abbr, task.name].filter(Boolean).join(' ')
        out.push({ id: `ontrack:${unit.id}:${task.id}`, code: unit.code, name, at: task.due, kind: 'due', exam: false, state: sent ? 'sent' : 'open' })
      }
    }
  }
  return out.sort((a, b) => a.at - b.at)
}
export const isOnTrack = (row: { id: string }) => row.id.startsWith('ontrack:')

export const nextSteps = (units: OnTrackUnit[]) =>
  units.flatMap(u => u.tasks.filter(t => NEXT.has(t.status)).map(t => ({ id: `${u.id}:${t.id}`, title: [u.code, t.abbr, t.name].filter(Boolean).join(' '), status: t.status })))
