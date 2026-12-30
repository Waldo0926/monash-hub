import { describe, expect, it } from 'vitest'
import { classTime, isLow, mainTerm, readAttendance, toFill } from '../utils/attendance'
import type { TaskRow } from '../utils/mySchool'
import { addOnTrack, nextSteps, readOnTrack } from '../utils/ontrack'

// Every unit, rate, task and date here is made up.
const MY = 'Asia/Kuala_Lumpur'
const kl = (text: string) => Date.parse(`${text}+08:00`)

describe('attendance', () => {
  const now = kl('2027-03-17T15:00:00')
  const data = readAttendance({
    days: [
      { day: '9_Mar_27', classes: [{ code: 'FIT1008', type: 'Workshop 01', times: ['9:00AM'], done: false }] },
      { day: '15_Mar_27', classes: [{ code: 'FIT1008', type: 'Applied Class 02', times: ['2:00 PM'], done: false }, { code: 'FIT2014', type: 'Tutorial', times: ['4:00PM'], done: true }] },
      { day: '17_Mar_27', classes: [{ code: 'FIT2014', type: 'Studio', times: ['5:00PM'], done: false }] }
    ],
    terms: [
      { name: 'Semester 2, 2026', rate: '91%', units: [], now: false },
      { name: 'Semester 1, 2027', rate: '78 %', units: [{ name: 'FIT1008 Computer science', rate: '75%' }], now: true }
    ]
  })

  it('reads times as Malaysian time', () => {
    expect(classTime('27_Dec_26', '12:30AM')).toBe(kl('2026-12-27T00:30:00'))
    expect(classTime('x', '2:00PM')).toBeNull()
  })
  it('lists only classes that can still get a code', () => {
    expect(toFill(data, now).map(x => `${x.code} ${x.type}`)).toEqual(['FIT1008 Applied 02'])
  })
  it('shows the school\'s rate, and last semester\'s in the holidays', () => {
    expect(mainTerm(data.terms)?.rate).toBe('78%')
    expect([isLow('78%'), isLow('80%'), isLow('')]).toEqual([true, false, false])
    expect(mainTerm(data.terms.map(t => (t.now ? { ...t, rate: '' } : t)))?.name).toBe('Semester 2, 2026')
    expect(data.terms[1]!.units[0]).toEqual({ code: 'FIT1008', name: 'Computer science', rate: '75%' })
  })
  it('survives anything', () => {
    expect(readAttendance(null)).toEqual({ sessions: [], terms: [] })
    expect(readAttendance({ days: [{ day: 'x', classes: [null, {}] }], terms: [null] }).sessions).toEqual([])
  })
})

describe('OnTrack', () => {
  const def = (id: number, abbr: string, name: string, grade: number, due: string, more = {}) => ({ id, abbr, name, grade, due, ...more })
  const unit = {
    id: 5, code: 'FIT2099', target: 1, flexible: false,
    tasks: [{ of: 1, status: 'complete' }, { of: 2, status: 'fix_and_resubmit', due: '2027-04-09' }],
    all: [def(1, 'T1', 'Hello', 0, '2027-03-12'), def(2, 'T2', 'Design rationale', 0, '2027-04-02'), def(3, 'T3', 'Inheritance', 1, '2027-04-16'), def(4, 'T4', 'Only for HD', 3, '2027-04-20')]
  }
  const end = (day: string) => kl(`${day}T23:59:00`)
  const units = readOnTrack({ units: [unit] }, MY)

  it('uses extended dates and leaves out tasks above the target grade', () => {
    expect(units[0]!.tasks.map(t => [t.abbr, t.status, t.due])).toEqual([
      ['T1', 'complete', end('2027-03-12')], ['T2', 'fix_and_resubmit', end('2027-04-09')], ['T3', 'not_started', end('2027-04-16')]
    ])
    expect(nextSteps(units).map(x => x.title)).toEqual(['FIT2099 T2 Design rationale'])
  })
  it('takes the student\'s own plan first when the unit allows it', () => {
    const flex = { ...unit, target: 2, flexible: true, tasks: [{ of: 1, plan: '2027-03-20' }], all: [def(1, 'T1', 'a', 0, '2027-03-12'), def(2, 'T2', 'b', 0, '2027-03-12', { d: '2027-03-15' })] }
    expect(readOnTrack({ units: [flex] }, MY)[0]!.tasks.map(t => t.due)).toEqual([end('2027-03-20'), end('2027-03-15')])
  })
  it('shows a task that is also on Moodle once', () => {
    const row = (id: string, code: string, name: string): TaskRow => ({ id, code, name, at: 100, kind: 'due', exam: false, state: 'open' })
    const got = addOnTrack([row('m1', 'FIT2099', 'T1 Hello (OnTrack submission)'), row('m2', 'FIT1008', 'Inheritance'), row('m3', 'FIT2099', 'Inheritance quiz')], units)
    expect(got.map(x => [x.id, x.state])).toEqual([['m1', 'sent'], ['m2', 'open'], ['m3', 'open'], ['ontrack:5:2', 'open'], ['ontrack:5:3', 'open']])
  })
  it('survives anything', () => {
    expect(readOnTrack(null, MY)).toEqual([])
    expect(readOnTrack({ units: [null, { all: [null, {}] }] }, MY)).toHaveLength(2)
  })
})
