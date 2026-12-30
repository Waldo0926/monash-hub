import { describe, expect, it } from 'vitest'
import { planParts, teachOutFor, teachOutRegion } from '../utils/teachOut'

describe('teach-out notices by campus', () => {
  it('sends Malaysia to the Malaysian page and every other campus to monash.edu', () => {
    expect(teachOutRegion('Malaysia')).toBe('malaysia')
    expect(teachOutRegion('Clayton')).toBe('australia')
    expect(teachOutRegion('Caulfield')).toBe('australia')
  })

  it('keeps the rows for that campus and rows meant for every campus', () => {
    const entries = [
      { plan: 'au', applies_to: 'australia' },
      { plan: 'my', applies_to: 'malaysia' },
      { plan: 'both', applies_to: 'all' }
    ]
    expect(teachOutFor(entries, 'malaysia').map(e => e.plan)).toEqual(['my', 'both'])
    expect(teachOutFor(entries, 'australia').map(e => e.plan)).toEqual(['au', 'both'])
  })

  it('splits a plan at its unit codes and keeps every other word', () => {
    const plan = 'Replace with FIT3230 and FIT3231 from 2027 (S1 and S2)'
    const parts = planParts(plan)
    expect(parts.map(p => p.text).join('')).toBe(plan)
    expect(parts.filter(p => p.code).map(p => p.code)).toEqual(['FIT3230', 'FIT3231'])
    expect(planParts('To be confirmed')).toEqual([{ text: 'To be confirmed' }])
  })
})
