import { describe, expect, it } from 'vitest'
import type { MarksReference } from '../utils/marks'
import { blankUnit, fillScores, fromHandbook, isUngraded, moodleScores, needed, plannedMark, project, readScore, shortName, standing, upTo1, type TargetUnit } from '../utils/examTarget'
import { buildExamIcs } from '../utils/calendarIcs'
import { readClock, readExam, toForm, withOwnExams, type ExamForm } from '../utils/ownExams'

// Units, marks and rooms here are made up.
const reference: MarksReference = {
  grade_points: { malaysia: { HD: 4, D: 3.67, C: 2.85, P: 2.15, NP: 1.7, N: 1.15 }, australia: { HD: 4, D: 3, C: 2, P: 1, NP: 0.7, N: 0.3 } },
  grade_names: { HD: '', D: '', C: '', P: '', NP: '', N: '' },
  grade_bands: [80, 70, 60, 50, 45, 0].map((floor, i) => ({ floor, grade: ['HD', 'D', 'C', 'P', 'NP', 'N'][i]! })),
  excluded_grades: [], level_weights: { first_year: 0.5, other: 1 }, sources: {}, guides: {}
}
const row = (name: string, weight: string | null, type = 'Written', hurdle: string | null = null, hurdle_detail: string | null = null) => ({ name, weight, type, hurdle, hurdle_detail })
const unit = (code: string, level: number, goal: number, ...items: [string, number, string][]): TargetUnit => ({
  ...blankUnit(level), code, level, goal, items: items.map(([name, weight, score], i) => ({ id: i, name, weight, score, exam: false, hurdle: false, least: null }))
})

describe('the mark needed', () => {
  it('reads marks the way students write them', () => {
    expect(['17/20', '85', '85%', ' 8.5 / 10 ', '17／20'].map(readScore)).toEqual([85, 85, 85, 85, 85])
    expect(['', 'x', '21/20', '101', '-5', '3/0', '17/'].map(readScore)).toEqual(Array(7).fill(null))
  })

  it('works back from what is in hand', () => {
    const at = standing(unit('FIT1008', 1, 70, ['A1', 20, '17/20'], ['A2', 30, '60'], ['Exam', 50, '']))
    expect(at).toMatchObject({ total: 100, earned: 35, leftWeight: 50, ready: true })
    expect([50, 70, 80, 90, 30].map(goal => needed(at, goal))).toEqual([30, 70, 90, 110, -10])
  })

  it('gives no number while the weights are not 100 or a mark is unreadable', () => {
    expect(needed(standing(unit('X', 1, 70, ['A', 50, ''], ['B', 40, ''])), 70)).toBeNull()
    expect(needed(standing(unit('X', 1, 70, ['A', 50, '?'], ['B', 50, ''])), 70)).toBeNull()
    expect(needed(standing(unit('X', 1, 70, ['A', 100, '80'])), 70)).toBeNull()
  })

  it('counts a mark of zero as marked', () => {
    expect(standing(unit('X', 1, 50, ['A', 50, '0'], ['B', 50, ''])).left.map(x => x.name)).toEqual(['B'])
  })

  it('never rounds the answer down', () => {
    expect([66.01, 66.1, 70, 33.333].map(upTo1)).toEqual(['66.1', '66.1', '70', '33.4'])
  })
})

describe('from the Handbook', () => {
  const name = () => 'Examination'
  it('finds the final, not the mid-semester test', () => {
    const got = fromHandbook([row('Mid-semester test (45 minutes)', '20', 'Examination'), row('1 - Exercise', '50'), row('End of semester exam', '30', 'Examination', 'Threshold', 'At least 45% in this task.')], name)
    expect(got.map(x => [x.name, x.weight, x.exam, x.least])).toEqual([
      ['Mid-semester test (45 minutes)', 20, false, null], ['Exercise', 50, false, null], ['End of semester exam', 30, true, 45]
    ])
  })
  it('does not guess a minimum or a missing weight', () => {
    const got = fromHandbook([row('Lab', null, 'Demonstration', 'Competency', 'Pass 80% of the labs'), row('Exam', '60', 'Examination', 'Threshold', 'A mark of 45 is given. 40% or 50% may apply.')], name)
    expect(got.map(x => [x.weight, x.hurdle, x.least])).toEqual([[null, true, null], [60, true, null]])
  })
  it('knows pass or fail units', () => {
    expect(isUngraded('This unit uses the competency grading schema, Pass (PGO) or Fail (NGO).')).toBe(true)
    expect(isUngraded('Assessment includes a competency hurdle.')).toBe(false)
  })
})

it('takes marks from Moodle only when the name is the same', () => {
  const scores = moodleScores([{ name: 'Assignment 1', grade: '17.00', range: '0–20' }, { name: 'Quiz', grade: '-', range: '0–10' }, { name: 'Essay', grade: 'HD', range: '' }, { name: 'Lab', grade: '90.00 %', range: '' }])
  expect(scores).toEqual([{ name: 'Assignment 1', score: '17/20' }, { name: 'Lab', score: '90.00%' }])
  const items = unit('X', 1, 50, ['assignment 1', 20, ''], ['Labs', 20, ''], ['Lab', 60, '50']).items
  expect(fillScores(items, scores).map(x => x.score)).toEqual(['17/20', '', '50'])
})

describe('the averages afterwards', () => {
  const done = [{ id: 1, unitCode: 'FIT1045', creditPoints: 6, level: 1, mark: 60, grade: null }, { id: 2, unitCode: 'FIT1008', creditPoints: 6, level: 1, mark: 40, grade: null }]
  it('halves Level 1 and keeps a failed attempt', () => {
    const got = project(done, [unit('FIT1008', 1, 80), unit('FIT2014', 2, 70)], reference)
    expect(got.now.wam).toBe(50)
    // (60 + 40 + 80) * 3 + 70 * 6 over 15
    expect(got.then.wam).toBeCloseTo(64)
    expect(got.then.cgpa).toBeCloseTo((2.85 + 1.15 + 4 + 3.67) / 4)
  })
  it('replaces a pass, skips empty slots and stays within reach', () => {
    expect(project(done, [unit('FIT1045', 1, 80), blankUnit(9)], reference).then.wam).toBe(60)
    expect(plannedMark(unit('X', 2, 80, ['A', 50, '20'], ['B', 50, '']))).toBe(60)
    expect(plannedMark(unit('X', 2, 50, ['A', 80, '90'], ['B', 20, '']))).toBe(72)
  })
})

describe('typed-in exams', () => {
  const MY = 'Asia/Kuala_Lumpur'
  const form: ExamForm = { code: ' fit1008 ', kind: 'final', date: '2027-06-14', time: '9:00', online: false, place: 'Hall 1', seat: 'B12', note: '' }
  it('keeps the clock of the campus', () => {
    const got = readExam(form, MY, 'a')!
    expect([got.code, new Date(got.at).toISOString()]).toEqual(['FIT1008', '2027-06-14T01:00:00.000Z'])
    expect(toForm(got, MY)).toMatchObject({ date: '2027-06-14', time: '09:00', seat: 'B12' })
    expect(new Date(readExam(form, 'Australia/Melbourne', 'a')!.at).toISOString()).toBe('2027-06-13T23:00:00.000Z')
    expect(readExam({ ...form, online: true }, MY, 'a')).toMatchObject({ place: '', seat: '' })
  })
  it('refuses what is not a date or time', () => {
    for (const bad of [{ date: '2027-02-30' }, { date: '' }, { time: '25:00' }, { time: '' }, { code: ' ' }]) expect(readExam({ ...form, ...bad }, MY, 'a')).toBeNull()
    expect(['0930', '9:30', '9：30', '930', '24:00'].map(readClock)).toEqual(['09:30', '09:30', '09:30', '09:30', null])
  })
  it('shows an exam once when Moodle has it too', () => {
    const own = readExam(form, MY, 'a')!
    const task = (code: string, hours: number, exam = true) => ({ id: `${code}${hours}`, code, name: 'Exam', at: own.at + hours * 3600_000, kind: 'due' as const, exam })
    const got = withOwnExams([task('FIT1008', 2), task('FIT1008', 2.5, false), task('FIT1008', 14), task('FIT1045', 0)], [own], () => 'Final')
    expect(got.map(t => t.id)).toEqual(['FIT10450', 'own:a', 'FIT10082.5', 'FIT100814'])
  })
  it('writes a calendar file with two reminders', () => {
    const text = buildExamIcs(readExam(form, MY, 'a')!, 'FIT1008, final')
    expect(text).toContain('DTSTART:20270614T010000Z')
    expect(text).toContain('SUMMARY:FIT1008\\, final')
    expect(text.match(/TRIGGER/g)).toHaveLength(2)
  })
})

it('drops the bracket at the end of a long item name', () => {
  expect(shortName('期末考试（2 小时 10 分钟）')).toBe('期末考试')
  expect(shortName('Project 3 (GIS) (Malaysia)')).toBe('Project 3 (GIS)')
  expect(shortName('Quiz')).toBe('Quiz')
  expect(shortName('(Online)')).toBe('(Online)')
})
