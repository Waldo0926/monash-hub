/**
 * Reads the calendar files Allocate+ and Moodle give out.
 *
 * Text in, plain objects out, no network, so it can be tested with small made-up
 * files. The 马莫百科 app reads its calendar links with the same code.
 */

import type { OwnExam } from './ownExams'

export interface ClassItem {
  id: string
  code: string
  type: string
  name: string
  start: number
  end: number
  place: string
  staff: string
}

export interface TaskItem {
  id: string
  code: string
  name: string
  at: number
  /** due: hand in by then, open: opens then, event: anything else in the calendar */
  kind: 'due' | 'open' | 'event'
  exam: boolean
  /** Set when the reader typed this exam in */
  own?: OwnExam
}

const CODE = /(?:^|[^A-Z0-9])([A-Z]{3}\d{4})(?![0-9])/
const DAY = 86_400_000

export const schoolZone = (campus: string) => (campus === 'australia' ? 'Australia/Melbourne' : 'Asia/Kuala_Lumpur')
const WEEKDAYS = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA']

type Prop = { params: string; value: string }
type RawEvent = Record<string, Prop[]>

export function readEvents(text: string): RawEvent[] {
  const events: RawEvent[] = []
  let now: RawEvent | null = null
  let inside = ''
  for (const line of text.replace(/\r?\n[ \t]/g, '').split(/\r?\n/)) {
    if (line === 'BEGIN:VEVENT') now = {}
    else if (line === 'END:VEVENT') {
      if (now) events.push(now)
      now = null
    } else if (!now) continue
    // An event can hold an alarm, whose fields are not the class's own
    else if (line.startsWith('BEGIN:')) inside = line.slice(6)
    else if (inside) {
      if (line === `END:${inside}`) inside = ''
    } else {
      const m = /^([A-Za-z-]+)((?:;[^:;="]+=(?:"[^"]*"|[^:;"]*))*):(.*)$/.exec(line)
      if (m) (now[m[1]!.toUpperCase()] ??= []).push({ params: m[2]!, value: m[3]! })
    }
  }
  return events
}

const unescape = (s: string) => s.replace(/\\([\\,;nN])/g, (_, x: string) => (x === 'n' || x === 'N' ? '\n' : x)).trim()
const words = (e: RawEvent, key: string) => unescape(e[key]?.[0]?.value ?? '')

/** How far ahead of UTC a time zone is at that moment, in milliseconds. */
function offsetAt(at: number, zone: string): number {
  if (zone === 'Asia/Kuala_Lumpur') return 8 * 3600_000
  const parts = new Intl.DateTimeFormat('en-US', { timeZone: zone, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' }).formatToParts(new Date(at))
  const get = (type: string) => Number(parts.find(p => p.type === type)?.value)
  return Date.UTC(get('year'), get('month') - 1, get('day'), get('hour') % 24, get('minute'), get('second')) - at
}

/** `wall` is local clock time written as if it were UTC. Returns the real moment. */
export function wallToUtc(wall: number, zone: string): number {
  if (zone === 'UTC') return wall
  const guess = wall - offsetAt(wall, zone)
  return wall - offsetAt(guess, zone)
}

const goodZone = (zone: string) => {
  try {
    new Intl.DateTimeFormat('en-US', { timeZone: zone })
    return true
  } catch {
    return false
  }
}

function readTime(p: Prop | undefined, fallback: string): { wall: number; zone: string } | null {
  const m = /^(\d{4})(\d\d)(\d\d)(?:T(\d\d)(\d\d)(\d\d)?(Z)?)?$/.exec(p?.value.trim() ?? '')
  if (!m) return null
  const named = /TZID="?([^";:]+)/i.exec(p!.params)?.[1]
  const zone = m[7] ? 'UTC' : named && goodZone(named) ? named : fallback
  return { wall: Date.UTC(+m[1]!, +m[2]! - 1, +m[3]!, +(m[4] ?? 0), +(m[5] ?? 0), +(m[6] ?? 0)), zone }
}

/** A weekly class, one start per week. Seven local days are added, so daylight saving does not move the class. */
function starts(e: RawEvent, first: { wall: number; zone: string }, zone: string): number[] {
  const rule = Object.fromEntries((e.RRULE?.[0]?.value ?? '').toUpperCase().split(';').map(x => x.split('=')))
  if (rule.FREQ !== 'WEEKLY') return [wallToUtc(first.wall, first.zone)]
  const skip = new Set((e.EXDATE ?? []).flatMap(p => p.value.split(',').map(value => readTime({ params: p.params, value }, zone))).map(t => t && wallToUtc(t.wall, t.zone)))
  const until = readTime(rule.UNTIL ? { params: '', value: rule.UNTIL } : undefined, first.zone)
  // A date without a time still includes that day
  const last = until ? wallToUtc(until.wall, until.zone) + (rule.UNTIL.includes('T') ? 0 : DAY - 1) : Infinity
  const every = Math.max(1, Number(rule.INTERVAL) || 1)
  const count = Math.min(Number(rule.COUNT) || 400, 400)
  const today = new Date(first.wall).getUTCDay()
  const days = (rule.BYDAY ?? '').split(',').map((d: string) => WEEKDAYS.indexOf(d)).filter((d: number) => d >= 0)
  // Weeks start on Monday
  const steps = (days.length ? days : [today]).map((d: number) => ((d + 6) % 7) - ((today + 6) % 7)).sort((a: number, b: number) => a - b)
  const out: number[] = []
  let made = 0
  for (let week = 0; week < 60 && made < count; week += 1) {
    for (const step of steps) {
      const wall = first.wall + (week * every * 7 + step) * DAY
      if (wall < first.wall) continue
      const at = wallToUtc(wall, first.zone)
      if (at > last || made >= count) return out
      made += 1
      if (!skip.has(at)) out.push(at)
    }
  }
  return out
}

/** A moved class comes as its own event, so the original one has to go. */
function movedClasses(events: RawEvent[], zone: string): Set<string> {
  return new Set(
    events.flatMap(e => {
      const t = readTime(e['RECURRENCE-ID']?.[0], zone)
      return t ? [`${e.UID?.[0]?.value}@${wallToUtc(t.wall, t.zone)}`] : []
    })
  )
}

export function readClasses(text: string, zone = 'Asia/Kuala_Lumpur'): ClassItem[] {
  const events = readEvents(text)
  const moved = movedClasses(events, zone)
  const seen = new Map<string, ClassItem>()
  for (const e of events) {
    const first = readTime(e.DTSTART?.[0], zone)
    if (!first || !e.DTSTART![0]!.value.includes('T') || /^CANCELLED$/i.test(words(e, 'STATUS'))) continue
    const stop = readTime(e.DTEND?.[0], zone)
    const length = stop ? wallToUtc(stop.wall, stop.zone) - wallToUtc(first.wall, first.zone) : 0
    const title = words(e, 'SUMMARY')
    const note = words(e, 'DESCRIPTION')
    const code = CODE.exec(note)?.[1] ?? CODE.exec(title)?.[1] ?? ''
    // Titles look like: FUND ALGOR, Workshop-JTU
    const cut = title.lastIndexOf(', ')
    const type = cut > 0 ? title.slice(cut + 2).replace(/-JTU$/, '') : ''
    const name = cut > 0 ? title.slice(0, cut) : title
    const uid = e.UID?.[0]?.value ?? `${code}${title}`
    for (const start of starts(e, first, zone)) {
      if (!e['RECURRENCE-ID'] && moved.has(`${uid}@${start}`)) continue
      const item = { id: `${uid}@${start}`, code, type, name, start, end: start + (length > 0 ? length : 3600_000), place: words(e, 'LOCATION'), staff: '' }
      seen.set(item.id, item)
    }
  }
  return [...seen.values()].sort((a, b) => a.start - b.start)
}

const KIND = /\s*(?:\((Due date|Cut-off date|Opens|Closes)\)|\b(opens|closes|is due))\s*$/i

export function readTasks(text: string, zone = 'Asia/Kuala_Lumpur'): TaskItem[] {
  const seen = new Map<string, TaskItem>()
  for (const e of readEvents(text)) {
    const t = readTime(e.DTSTART?.[0], zone)
    if (!t) continue
    const title = words(e, 'SUMMARY').replace(/\s+/g, ' ')
    const hit = KIND.exec(title)
    const word = (hit?.[1] ?? hit?.[2] ?? '').toLowerCase()
    const name = title.replace(KIND, '').replace(/\s+-\s+(Allocate\+|CALLISTA:).*$/i, '').trim() || title
    const at = wallToUtc(t.wall, t.zone)
    const item: TaskItem = {
      id: e.UID?.[0]?.value ?? `${name}@${at}`,
      code: CODE.exec(words(e, 'CATEGORIES'))?.[1] ?? CODE.exec(title)?.[1] ?? '',
      name,
      at,
      kind: word === 'opens' ? 'open' : word ? 'due' : 'event',
      exam: /\b(exam|examination|test|quiz)\b/i.test(name)
    }
    seen.set(item.id, item)
  }
  return [...seen.values()].sort((a, b) => a.at - b.at)
}
