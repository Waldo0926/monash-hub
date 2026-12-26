// The parts of the browser extension that depend on the date or on the old
// Allocate+ page. Names, rooms and units are made up.
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { runInNewContext } from 'node:vm'
import { describe, expect, it } from 'vitest'
import { readAllocate } from '../utils/mySchool'

const file = (name: string) => readFileSync(resolve(__dirname, '../../extension', name), 'utf8')
const MY = 'Asia/Kuala_Lumpur'

function background(today: string) {
  class Clock extends Date {
    constructor(...args: [] | [number]) { super(...(args.length ? args : [today]) as [number]) }
  }
  const listen = { addListener: () => {} }
  const box = { Date: Clock, URL, location: { origin: 'x' }, chrome: { runtime: { onMessage: listen }, action: { onClicked: listen } } }
  return runInNewContext(`${file('background.js')};({ allocateYears, allocateHome, withYear })`, box)
}

describe('which Allocate+ sites are read', () => {
  it.each([
    ['2026-12-26T08:00:00Z', [2026, 2027]],
    ['2027-01-10T08:00:00Z', [2027, 2026]],
    ['2027-07-10T08:00:00Z', [2027]]
  ])('%s', (today, years) => {
    expect([...background(today).allocateYears()]).toEqual(years)
  })
  it('uses the addresses on the university\'s login page', () => {
    const { allocateHome } = background('2026-12-26T08:00:00Z')
    expect(allocateHome(2026)).toBe('https://my-timetable.monash.edu/even/student')
    expect(allocateHome(2027)).toBe('https://my-timetable.monash.edu/odd-student/')
  })
  it('keeps the other year when one cannot be read', () => {
    const { withYear } = background('2026-12-26T08:00:00Z')
    const data = (code: string) => ({ units: [{ code }], classes: [{ code }], waiting: [] })
    const one = withYear(undefined, 2026, { what: 'done', data: data('FIT1045') })
    const both = withYear(one, 2027, { what: 'done', data: data('FIT1008') })
    expect(both.data.classes.map((c: { code: string }) => c.code)).toEqual(['FIT1045', 'FIT1008'])
    const lost = withYear(both, 2026, { what: 'failed' })
    expect(lost.data.classes).toHaveLength(2)
    expect([lost.failed, [...lost.missed]]).toEqual([false, ['2026']])
    expect(withYear(undefined, 2026, { what: 'failed' }).failed).toBe(true)
  })
  it('drops a year that no longer matters', () => {
    const old = { years: { 2026: { at: 1, data: { classes: [{ code: 'FIT1045' }] } } } }
    expect(background('2027-07-10T08:00:00Z').withYear(old, 2027, { what: 'done', data: { classes: [] } }).data.classes).toEqual([])
  })
})

/** Runs the reader against a page of the old site, the way Chrome does with its two worlds. */
async function readOld(student: unknown) {
  const window = Object.assign(new EventTarget(), { data: { student } })
  runInNewContext(file('allocate-page.js'), { window, CustomEvent })
  let got: Promise<unknown> = Promise.resolve()
  runInNewContext(file('allocate-old.js'), { window, CustomEvent, wait: () => null, readPage: (read: () => Promise<unknown>) => { got = read() } })
  return got
}
const unit = 'FIT1045_MA_NOV12_ON-CAMPUS'
const student = {
  student_enrolment: {
    [unit]: {
      callista_code: 'FIT1045', description: 'ALGORITHMS', timezone: 'Australia/Melbourne',
      groups: { Applied: { activity_group_code: 'Applied', status: 'ON' }, Seminar: { activity_group_code: 'Seminar', status: 'OFF', activities: [{ location: 'NOT OPEN' }] } }
    }
  },
  allocated: {
    a: {
      subject_code: unit, subject_description: 'ALGORITHMS', activity_group_code: 'Applied', activity_code: '01-P1', activityType: 'Applied',
      activitiesDays: ['28/12/2026', '4/1/2027'], start_time: '10:00', duration: '120', timezone: 'Australia/Melbourne', staff: 'Teacher A', location: '-',
      locations: [{ description: 'Room_1', activityDays: ['28/12/2026'] }, { description: 'Room_2', activityDays: ['04/01/2027'] }]
    }
  }
}

describe('the old Allocate+ page', () => {
  it('reads classes, rooms by day, and groups without a class', async () => {
    const raw = await readOld(student)
    const got = readAllocate(raw, MY, Date.parse('2026-12-26T08:00:00Z'))
    expect(got.classes.map(c => [new Date(c.start).toISOString(), (c.end - c.start) / 60_000, c.code, c.place, c.staff])).toEqual([
      ['2026-12-28T02:00:00.000Z', 120, 'FIT1045', 'Room 1', 'Teacher A'],
      ['2027-01-04T02:00:00.000Z', 120, 'FIT1045', 'Room 2', 'Teacher A']
    ])
    expect(got.waiting).toEqual([{ code: 'FIT1045', type: 'Seminar', closed: true }])
    expect(JSON.stringify(raw)).not.toContain('NOT OPEN')
    // Once the classes are over, nothing is waiting either
    expect(readAllocate(raw, MY, Date.parse('2027-03-01T08:00:00Z')).waiting).toEqual([])
  })
  it('shows a class once when both sites have it', async () => {
    const raw = await readOld(student) as { classes: unknown[] }
    expect(readAllocate({ classes: [...raw.classes, ...raw.classes] }, MY).classes).toHaveLength(2)
  })
  it('is fine with a student who has no classes', async () => {
    expect(readAllocate(await readOld({ student_enrolment: {}, allocated: {} }), MY).classes).toEqual([])
  })
})
