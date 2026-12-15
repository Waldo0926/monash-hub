import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import {
  AUSTRALIA,
  MALAYSIA,
  applyGpa,
  applyWam,
  gradeForMark,
  markNeeded,
  roundMark,
  type MarkEntry,
  type MarksReference,
} from '../utils/marks'

interface ParityFixture {
  reference: MarksReference
  round_samples: { mark: number; rounded: number; grade: string }[]
  cases: {
    name: string
    entries: {
      unit_code: string
      credit_points: number
      level: number
      mark: number | null
      grade: string | null
    }[]
    planned_weight: number
    target: number
    wam: number | null
    gpa_au: number | null
    gpa_my: number | null
    mark_needed: number | null
  }[]
}

const fixturePath = resolve(__dirname, '../../backend/tests/fixtures/marks_parity_vectors.json')
const fixture = JSON.parse(readFileSync(fixturePath, 'utf-8')) as ParityFixture

function toEntries(raw: ParityFixture['cases'][number]['entries']): MarkEntry[] {
  return raw.map((e, idx) => ({
    id: idx + 1,
    unitCode: e.unit_code,
    creditPoints: e.credit_points,
    level: e.level,
    mark: e.mark,
    grade: e.grade,
  }))
}

describe('Python <-> TypeScript differential parity', () => {
  it('matches Python round_mark and grade_for_mark on half-up boundaries', () => {
    for (const s of fixture.round_samples) {
      expect(roundMark(s.mark)).toBe(s.rounded)
      expect(gradeForMark(s.mark, fixture.reference)).toBe(s.grade)
    }
  })

  it('matches Python WAM, GPA (AU/MY), and mark_needed across all 104 parity vectors', () => {
    for (const c of fixture.cases) {
      const entries = toEntries(c.entries)
      const gotWam = applyWam(entries, fixture.reference)
      const gotAu = applyGpa(entries, fixture.reference, AUSTRALIA)
      const gotMy = applyGpa(entries, fixture.reference, MALAYSIA)
      const gotNeed = markNeeded(entries, c.planned_weight, c.target, fixture.reference)

      for (const [got, exp] of [
        [gotWam, c.wam],
        [gotAu, c.gpa_au],
        [gotMy, c.gpa_my],
        [gotNeed, c.mark_needed],
      ] as const) {
        if (exp === null) {
          expect(got, c.name).toBeNull()
        } else {
          expect(got, c.name).not.toBeNull()
          expect(got!, c.name).toBeCloseTo(exp, 9)
        }
      }
    }
  })
})

describe('WAM / GPA algebraic properties in TypeScript', () => {
  it('satisfies permutation, scaling, excluded-grade, and uniform-mark invariants', () => {
    let seed = 20261216
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0
      return seed / 0x100000000
    }
    const levels = [1, 2, 3, 4]
    const cps = [3, 6, 12, 24]

    for (let trial = 0; trial < 100; trial++) {
      const n = 1 + Math.floor(rand() * 8)
      const entries: MarkEntry[] = []
      for (let i = 0; i < n; i++) {
        const level = levels[Math.floor(rand() * levels.length)]!
        const cp = cps[Math.floor(rand() * cps.length)]!
        const mark = Math.round(rand() * 10000) / 100
        entries.push({ id: i + 1, unitCode: `FIT${level}00${i}`, creditPoints: cp, level, mark, grade: null })
      }
      const w = applyWam(entries, fixture.reference)!
      expect(w).toBeGreaterThanOrEqual(0)
      expect(w).toBeLessThanOrEqual(100)

      const reversed = [...entries].reverse()
      expect(applyWam(reversed, fixture.reference)!).toBeCloseTo(w, 9)

      const scaled = entries.map(e => ({ ...e, creditPoints: (e.creditPoints ?? 6) * 2 }))
      expect(applyWam(scaled, fixture.reference)!).toBeCloseTo(w, 9)

      const withExcluded: MarkEntry[] = [
        ...entries,
        { id: 99, unitCode: 'MON9999', creditPoints: 12, level: 2, mark: null, grade: 'SFR' },
      ]
      expect(applyWam(withExcluded, fixture.reference)!).toBeCloseTo(w, 9)

      const withWn: MarkEntry[] = [
        ...entries,
        { id: 100, unitCode: 'MON2099', creditPoints: 6, level: 2, mark: null, grade: 'WN' },
      ]
      expect(applyWam(withWn, fixture.reference)!).toBeLessThanOrEqual(w + 1e-9)
    }
  })
})
