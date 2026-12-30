/**
 * Class attendance in Malaysia, as the browser extension read it on
 * attendance.monash.edu.my. The rates are the school's own and are never worked
 * out here. A code can be typed in for seven days from the start of the class.
 */
import { wallToUtc } from './icalFeed'

const DAY = 86_400_000
/** International students have to keep this overall rate. */
export const NEED = 80
export const ATTEND_PAGE = 'https://attendance.monash.edu.my/student/Units.aspx'

export interface Session {
  id: string
  code: string
  type: string
  start: number
  done: boolean
}
export interface Term {
  name: string
  /** The school's figure such as "92%", empty when there is none yet */
  rate: string
  now: boolean
  units: { code: string; name: string; rate: string }[]
}
export interface Attendance {
  sessions: Session[]
  terms: Term[]
}

const str = (x: unknown, most = 120) => (typeof x === 'string' ? x.trim().slice(0, most) : '')
const arr = (x: unknown): any[] => (Array.isArray(x) ? x : [])
const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

/** The page writes a day as 27_Dec_26 and a time as 2:00PM, always Malaysian time. */
export function classTime(day: string, time: string): number | null {
  const d = /^(\d{1,2})_([A-Za-z]{3})_(\d\d)$/.exec(day)
  const t = /^(\d{1,2}):(\d\d)\s*([ap])m$/i.exec(time)
  const month = d ? MONTHS.indexOf(d[2]!.toLowerCase()) : -1
  if (!d || !t || month < 0) return null
  const hour = (Number(t[1]) % 12) + (t[3]!.toLowerCase() === 'p' ? 12 : 0)
  return wallToUtc(Date.UTC(2000 + Number(d[3]), month, Number(d[1]), hour, Number(t[2])), 'Asia/Kuala_Lumpur')
}

export function readAttendance(raw: any): Attendance {
  const sessions = new Map<string, Session>()
  for (const d of arr(raw?.days)) {
    for (const x of arr(d?.classes)) {
      const start = classTime(str(d?.day), str(x?.times?.[0]))
      if (start === null) continue
      const one = { code: str(x?.code, 10), type: str(x?.type, 30).replace(/^applied class/i, 'Applied'), start }
      const id = [one.code, one.type, start].join('|')
      sessions.set(id, { id, ...one, done: x?.done === true || !!sessions.get(id)?.done })
    }
  }
  const rate = (x: unknown) => (/^\d+(\.\d+)?\s*%$/.test(str(x)) ? str(x).replace(/\s/g, '') : '')
  return {
    sessions: [...sessions.values()].sort((a, b) => a.start - b.start),
    terms: arr(raw?.terms).map(t => ({
      name: str(t?.name),
      rate: rate(t?.rate),
      now: t?.now === true,
      units: arr(t?.units).map(u => {
        const code = /[A-Z]{3}\d{4}/.exec(str(u?.name))?.[0] ?? ''
        return { code, name: str(u?.name).replace(code, '').trim(), rate: rate(u?.rate) }
      })
    }))
  }
}

export const codeDue = (start: number) => start + 7 * DAY
/** Classes that started, have no code yet and can still get one. */
export const toFill = (data: Attendance, now: number) => data.sessions.filter(x => !x.done && x.start <= now && codeDue(x.start) > now)

/** The semester the school picked. In the holidays it has no figure yet, so the last one that has. */
export function mainTerm(terms: Term[]): Term | undefined {
  const now = terms.find(t => t.now)
  if (now?.rate) return now
  const order = (t: Term) => Number(/\d{4}/.exec(t.name)?.[0] ?? 0) * 10 + Number(/semester\s*(\d)/i.exec(t.name)?.[1] ?? 0)
  return terms.filter(t => t.rate).sort((a, b) => order(b) - order(a))[0]
}
export const isLow = (rate: string) => !!rate && parseFloat(rate) < NEED
