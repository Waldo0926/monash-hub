import { describe, expect, it } from 'vitest'
import { assessmentSets } from '../utils/assessmentSets'

const S1 = 'First semester'
const S2 = 'Second semester'
const at = (campus_raw: string, teaching_period_raw: string, short: string) => ({ campus_raw, teaching_period_raw, short })
const MY1 = at('Malaysia', S1, 'S1')
const MY2 = at('Malaysia', S2, 'S2')
const AU1 = at('Clayton', S1, 'S1')
const AU2 = at('Clayton', S2, 'S2')
const line = (o: { campus_raw: string, teaching_period_raw: string }) =>
  `• ${o.teaching_period_raw}, ${o.campus_raw}, Teaching activities are on-campus (ON-CAMPUS)`
const item = (name: string, ...scope: typeof MY1[]) => ({ name, offering_scope_raw: scope.map(line).join('\n') || null })
const names = (sets: { items: { name: string }[] }[]) => sets.map(s => s.items.map(i => i.name))

describe('assessment sets', () => {
  it('keeps one set when no item names an offering', () => {
    expect(names(assessmentSets([item('a'), item('b')], [MY1, MY2], 'Malaysia'))).toEqual([['a', 'b']])
  })

  it('splits semesters that are assessed apart, S1 before S2', () => {
    const items = [item('portfolio', AU2, MY2), item('project', AU1, MY1), item('quiz', AU1, MY1)]
    const sets = assessmentSets(items, [AU2, MY2, MY1, AU1], 'Malaysia')
    expect(names(sets)).toEqual([['project', 'quiz'], ['portfolio']])
    expect(sets[0]!.offerings).toHaveLength(2)
  })

  it('puts the reader campus first and shares items meant for every offering', () => {
    const items = [item('shared'), item('clayton', AU2), item('malaysia', MY2)]
    expect(names(assessmentSets(items, [AU2, MY2], 'Malaysia'))).toEqual([['shared', 'malaysia'], ['shared', 'clayton']])
    expect(names(assessmentSets(items, [AU2, MY2], 'Clayton'))).toEqual([['shared', 'clayton'], ['shared', 'malaysia']])
  })

  it('reads a period name that has a comma in it', () => {
    const OCT = at('Malaysia', 'October intake teaching period, Malaysia campus', 'OCT')
    expect(names(assessmentSets([item('s2', MY2), item('oct', OCT)], [MY2, OCT], 'Malaysia'))).toEqual([['s2'], ['oct']])
  })

  it('counts an item for every set when its wording cannot be read', () => {
    const odd = { name: 'odd', offering_scope_raw: 'All offerings' }
    expect(names(assessmentSets([odd, item('s1', MY1), item('s2', MY2)], [MY1, MY2], 'Malaysia'))).toEqual([['odd', 's1'], ['odd', 's2']])
  })

  it('never drops an item: one for an offering that is not listed keeps the whole list', () => {
    const items = [item('s1', MY1), item('s2', MY2), { name: 'gone', offering_scope_raw: '• Winter semester, Clayton, On-campus' }]
    expect(assessmentSets(items, [MY1, MY2], 'Malaysia').flatMap(s => s.items.map(i => i.name))).toContain('gone')
  })
})
