import { describe, expect, it } from 'vitest'
import type { MarksReference } from '../utils/marks'
import { readClasses, readTasks } from '../utils/icalFeed'
import { dayOf, mergeTasks, readAllocate, readMoodle, readPageTime, readWes, weekOf, wesCgpa, wesToMarks } from '../utils/mySchool'

// Every unit, room, name and mark here is made up.
const MY = 'Asia/Kuala_Lumpur'
const AU = 'Australia/Melbourne'
const ics = (...events: string[][]) => ['BEGIN:VCALENDAR', ...events.flatMap(e => ['BEGIN:VEVENT', ...e, 'END:VEVENT']), 'END:VCALENDAR'].join('\r\n')

describe('calendar files', () => {
  it('keeps a weekly class at the same local time over daylight saving', () => {
    const got = readClasses(ics(['UID:a', 'SUMMARY:INTRO\\, Applied-JTU', 'DESCRIPTION:FIT1008', 'LOCATION:Room 1',
      `DTSTART;TZID=${AU}:20270330T100000`, `DTEND;TZID=${AU}:20270330T120000`, 'RRULE:FREQ=WEEKLY;COUNT=2']), MY)
    expect(got.map(c => new Date(c.start).toISOString())).toEqual(['2027-03-29T23:00:00.000Z', '2027-04-06T00:00:00.000Z'])
    expect(got[0]).toMatchObject({ code: 'FIT1008', type: 'Applied', name: 'INTRO', place: 'Room 1' })
  })

  it('tells what is due from what only opens', () => {
    const got = readTasks(ics(['UID:1', 'SUMMARY:Essay is due', 'CATEGORIES:FIT1008', 'DTSTART:20270305T155500Z'], ['UID:2', 'SUMMARY:Quiz opens', 'DTSTART:20270304T000000Z']), MY)
    expect(got.map(t => [t.name, t.kind, t.code])).toEqual([['Quiz', 'open', ''], ['Essay', 'due', 'FIT1008']])
  })
})

describe('Allocate+', () => {
  it('matches rooms and teachers to the day', () => {
    const got = readAllocate({ classes: [{ id: 'p', code: 'FIT1008', type: 'Applied', dates: ['03/03/2027', '10/03/2027', 'x'], start: '12:00', minutes: 120, zone: MY,
      places: [{ name: 'Room_1', dates: ['03/03/2027'] }, { name: 'Room_2', dates: ['10/03/2027'] }], staff: [{ name: 'A', dates: [] }] }] }, MY)
    expect(got.classes.map(c => [new Date(c.start).toISOString(), c.place, c.staff])).toEqual([
      ['2027-03-03T04:00:00.000Z', 'Room 1', 'A'], ['2027-03-10T04:00:00.000Z', 'Room 2', 'A']
    ])
  })

  it('takes anything without falling over', () => {
    for (const raw of [undefined, null, 1, 'x', [], { classes: 1 }, { classes: [null, { start: 5 }], units: [null], waiting: [null] }]) {
      expect(readAllocate(raw, MY).classes).toEqual([])
      expect(readMoodle(raw, MY)).toEqual([])
      expect(readWes(raw)).toEqual({ units: [], averages: [] })
    }
  })
})

describe('Moodle', () => {
  it('reads the time on the page in the campus zone', () => {
    expect(new Date(readPageTime('Sunday, 6 September 2026, 11:55 PM', MY)!).toISOString()).toBe('2026-09-06T15:55:00.000Z')
    expect(new Date(readPageTime('Friday, 1 January 2027, 12:05 AM', AU)!).toISOString()).toBe('2026-12-31T13:05:00.000Z')
    expect(readPageTime('-', MY)).toBeNull()
  })

  it('joins the calendar and the assignment list', () => {
    const feed = readTasks(ics(['UID:1', 'SUMMARY:Essay 1 is due', 'CATEGORIES:FIT1008', 'DTSTART:20270305T155500Z']), MY)
    const courses = readMoodle({ courses: [{ id: '7', name: 'FIT1008 Intro', work: [
      { id: '1', name: 'Essay 1', due: 'Friday, 5 March 2027, 11:55 PM', status: 'Submitted for grading', grade: '-' },
      { id: '2', name: 'Paper test', due: 'Saturday, 6 March 2027, 11:55 PM', status: 'No submission', grade: '8.00' },
      { id: '3', name: 'Report', due: 'Sunday, 7 March 2027, 11:55 PM', status: 'No submission', grade: '-' }
    ] }] }, MY)
    expect(mergeTasks(feed, courses).map(t => [t.name, t.state])).toEqual([['Essay 1', 'sent'], ['Paper test', 'graded'], ['Report', 'open']])
  })
})

describe('WES', () => {
  const raw = {
    rows: [['2025', 'FIT1045', 'ALGORITHMS', '1', '6', '40', 'N'], ['2026', 'FIT1045', 'ALGORITHMS', '1', '6', '70', 'D'], ['2026', 'MPU3113', 'STUDIES', '1', '3', '80', 'HD'],
      ['2026', 'FIT1051', 'JAVA', '2', '6', '', 'SFR'], ['2027', 'FIT1008', 'INTRO', 'S1-01', '6', 'INCOMPLETE'], ['', 'FIT1047', 'SYSTEMS', 'N/A', '6', 'EXEMPTED'], ['note']],
    averages: [['BACHELOR', '3.000', '70.000'], ['example', '', '']]
  }
  it('tells finished, running and exempted units apart', () => {
    const got = readWes(raw)
    expect(got.units.map(u => [u.code, u.mark, u.grade, u.state])).toEqual([
      ['FIT1045', 40, 'N', 'done'], ['FIT1045', 70, 'D', 'done'], ['MPU3113', 80, 'HD', 'done'], ['FIT1051', null, 'SFR', 'done'], ['FIT1008', null, '', 'now'], ['FIT1047', null, '', 'exempt']
    ])
    expect(got.averages).toEqual([{ course: 'BACHELOR', gpa: '3.000', wam: '70.000' }])
  })

  it('fills the calculator without losing what was typed', () => {
    const typed = { id: 4, unitCode: 'MAT1830', creditPoints: 6, level: 1, mark: 60, grade: null }
    const got = wesToMarks(readWes(raw).units, [typed, { ...typed, id: 9, unitCode: 'fit1045' }])
    expect(got.map(m => [m.id, m.unitCode, m.mark, m.level])).toEqual([[4, 'MAT1830', 60, 1], [10, 'FIT1045', 70, 1], [11, 'FIT1051', null, 1]])
  })

  it('works out the CGPA next to the GPA', () => {
    const reference = {
      grade_points: { australia: { HD: 4, D: 3, C: 2 }, malaysia: { HD: 4, D: 3.67, C: 2.85 } },
      grade_bands: [], excluded_grades: ['SFR'], level_weights: { first_year: 0.5, other: 1 }, grade_names: { HD: '', D: '', C: '' }, sources: {}, guides: {}
    } as unknown as MarksReference
    const read = (gpa: string) => readWes({ rows: [['2026', 'FIT1045', 'A', '1', '6', '85', 'HD'], ['2026', 'FIT1047', 'B', '1', '6', '75', 'D']], averages: [['BACHELOR', gpa, '80.000']] })
    expect(wesCgpa(read('3.500'), reference)).toEqual({ value: expect.closeTo(3.835, 5), sure: true })
    expect(wesCgpa(read('3.200'), reference)?.sure).toBe(false)
    expect(wesCgpa(readWes({}), reference)).toBeNull()
  })
})

it('starts the week on Monday in the campus zone', () => {
  const sundayNight = Date.parse('2027-03-07T17:00:00Z')
  expect(dayOf(sundayNight, MY)).toBe('2027-03-08')
  expect(weekOf(sundayNight, MY)[0]).toBe('2027-03-08')
  expect(weekOf(sundayNight, 'UTC')[0]).toBe('2027-03-01')
})
