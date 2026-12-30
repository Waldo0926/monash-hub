/**
 * What a student still needs in one unit, from the marks they already have.
 *
 * Runs in the browser and nothing here is sent anywhere. The grade bands, WAM
 * and GPA all come from utils/marks.ts, so this file has no scoring rules of
 * its own. The 马莫百科 app keeps the same file, change both together.
 */
import { applyGpa, applyWam, resolveGrade, roundMark, type MarkEntry, type MarksReference } from './marks'

export interface TargetItem {
  id: number
  name: string
  /** Share of the unit in percent. Null when the Handbook does not say. */
  weight: number | null
  /** As typed: "17/20", "85" or "85%". Empty while there is no mark. */
  score: string
  exam: boolean
  /** Has to be passed on its own */
  hurdle: boolean
  /** The lowest passing mark in percent, only when the Handbook names one */
  least: number | null
}
export interface TargetSet {
  label: string
  items: TargetItem[]
}
export interface TargetUnit {
  id: number
  code: string
  title: string
  credit: number
  level: number | null
  /** Final mark aimed for */
  goal: number
  items: TargetItem[]
  /** One per semester when the assessment differs */
  sets: TargetSet[]
  set: number
  /** Handbook year the items came from, null when typed in by hand */
  year: number | null
  /** Pass or fail only, so there is no mark to work out */
  ungraded: boolean
}

export const UNIT_CODE = /^[A-Z]{3}\d{4}$/
export const MOST_UNITS = 8

export const blankUnit = (id: number): TargetUnit => ({
  id, code: '', title: '', credit: 6, level: null, goal: 70, items: [], sets: [], set: 0, year: null, ungraded: false
})

/** A slot nobody has filled in counts for nothing. */
export const isUsed = (unit: TargetUnit) => !!unit.code || unit.level !== null

/** Percent out of what was typed, or null when it cannot be read. */
export function readScore(text: string): number | null {
  const m = /^(\d+(?:\.\d+)?)\s*(?:[/／]\s*(\d+(?:\.\d+)?)|[%％])?$/.exec(text.trim())
  if (!m) return null
  const value = m[2] === undefined ? Number(m[1]) : Number(m[2]) > 0 ? (Number(m[1]) / Number(m[2])) * 100 : NaN
  return value >= 0 && value <= 100 ? value : null
}

interface HandbookItem {
  name: string | null
  type: string | null
  weight: string | null
  hurdle: string | null
  hurdle_detail?: string | null
}
const EARLY = /mid[- ]?(sem|term)|in[- ]?class|期中|课堂|随堂/i

export function fromHandbook(list: HandbookItem[], typeName: (type: string | null) => string): TargetItem[] {
  const items = list.map((a, i): TargetItem => {
    const shares = [...new Set([...(a.hurdle_detail ?? '').matchAll(/(\d+(?:\.\d+)?)\s*[%％]/g)].map(m => Number(m[1])))]
    return {
      id: i + 1,
      // Some faculties only number them: "3 - Examination"
      name: ((a.name ?? '').trim().replace(/^\d+\s*-\s*/, '') || typeName(a.type)).trim(),
      weight: a.weight !== null && a.weight.trim() !== '' && Number.isFinite(Number(a.weight)) ? Number(a.weight) : null,
      score: '',
      exam: a.type === 'Examination' && !EARLY.test(a.name ?? ''),
      hurdle: !!a.hurdle,
      // Two different numbers in one text cannot be told apart, so neither is used
      least: a.hurdle === 'Threshold' && shares.length === 1 && shares[0]! > 0 && shares[0]! <= 100 ? shares[0]! : null
    }
  })
  // Only one can be the final, and it comes last
  const final = items.findLast(x => x.exam)
  return items.map(x => ({ ...x, exam: x === final }))
}

/** Pass or fail units have grades like PGO and no mark. */
export const isUngraded = (summary: string | null | undefined) => /competency grading|\bPGO\b/i.test(summary ?? '')

/** Marks Moodle has released, written the way a student would type them. */
export function moodleScores(marks: { name: string; grade: string; range: string }[]): { name: string; score: string }[] {
  return marks.flatMap(m => {
    const grade = m.grade.trim()
    const top = /[–-]\s*(\d+(?:\.\d+)?)\s*$/.exec(m.range.trim())?.[1]
    const score = /^\d+(\.\d+)?$/.test(grade) && top ? `${Number(grade)}/${Number(top)}` : /%$/.test(grade) ? grade.replace(/\s/g, '') : ''
    return score && readScore(score) !== null ? [{ name: m.name, score }] : []
  })
}

const plain = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '')

/** Fills in marks whose name is the same on Moodle. Anything typed stays. */
export function fillScores(items: TargetItem[], scores: { name: string; score: string }[]): TargetItem[] {
  return items.map(item => {
    if (item.score.trim()) return item
    const hits = scores.filter(s => plain(s.name) === plain(item.name))
    return hits.length === 1 ? { ...item, score: hits[0]!.score } : item
  })
}

export interface Standing {
  /** All weights together, has to be 100 */
  total: number
  /** Marks of the final 100 already in hand */
  earned: number
  /** Items that count and have no mark yet */
  left: TargetItem[]
  leftWeight: number
  /** Typed scores that make no sense */
  unread: TargetItem[]
  /** Marked items below their own minimum */
  failed: TargetItem[]
  ready: boolean
}

export function standing(unit: Pick<TargetUnit, 'items'>): Standing {
  const share = (x: TargetItem) => Math.max(0, Number(x.weight) || 0)
  const total = unit.items.reduce((sum, x) => sum + share(x), 0)
  const unread = unit.items.filter(x => x.score.trim() && readScore(x.score) === null)
  const left = unit.items.filter(x => share(x) > 0 && !x.score.trim())
  return {
    total,
    earned: unit.items.reduce((sum, x) => sum + (share(x) * (readScore(x.score) ?? 0)) / 100, 0),
    left,
    leftWeight: left.reduce((sum, x) => sum + share(x), 0),
    unread,
    failed: unit.items.filter(x => x.least !== null && x.score.trim() && (readScore(x.score) ?? x.least) < x.least),
    ready: Math.abs(total - 100) < 0.01 && !unread.length
  }
}

/** The same percent in everything left that ends on `goal`. Not cut to 0 to 100, both ends mean something. */
export function needed(at: Standing, goal: number): number | null {
  // Full marks must not turn into 100.00000000000001, which reads as out of reach
  return at.ready && at.leftWeight > 0 ? Number((((goal - at.earned) / at.leftWeight) * 100).toFixed(6)) : null
}

/** Rounded up, because one decimal down would fall just short. */
export const upTo1 = (x: number) => (Math.ceil(x * 10 - 1e-6) / 10).toFixed(1).replace(/\.0$/, '')

/** The final mark this unit is counted with: the goal, kept inside what is still possible. */
export function plannedMark(unit: TargetUnit): number {
  const at = standing(unit)
  if (!at.ready) return unit.goal
  return roundMark(Math.min(Math.max(unit.goal, at.earned), at.earned + at.leftWeight))
}

export interface Averages {
  wam: number | null
  gpa: number | null
  cgpa: number | null
}

/**
 * The averages now and after this semester. A unit already in the list with a
 * pass is replaced, a failed attempt stays because both attempts count.
 */
export function project(done: MarkEntry[], units: TargetUnit[], ref: MarksReference): { now: Averages; then: Averages } {
  const taking = units.filter(u => isUsed(u) && !u.ungraded)
  const codes = new Set(taking.map(u => u.code).filter(Boolean))
  const failed = (e: MarkEntry) => ['N', 'NP', 'NH', 'WN'].includes(resolveGrade(e, ref) ?? '')
  const kept = done.filter(e => !codes.has(e.unitCode.trim().toUpperCase()) || failed(e))
  const next = taking.map((u): MarkEntry => ({
    id: -u.id, unitCode: u.code, creditPoints: u.credit, level: u.level, mark: plannedMark(u), grade: null
  }))
  const averages = (list: MarkEntry[]): Averages => ({ wam: applyWam(list, ref), gpa: applyGpa(list, ref, 'australia'), cgpa: applyGpa(list, ref, 'malaysia') })
  return { now: averages(done), then: averages([...kept, ...next]) }
}

/** "Final exam (2 hours 10 minutes)" without the part in brackets, to fit into a sentence. */
export const shortName = (name: string) => name.replace(/\s*[（(][^（）()]*[）)]\s*$/, '') || name
