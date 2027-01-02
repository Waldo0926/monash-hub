import { describe, expect, it } from 'vitest'
import { cleanPopularTerms, isCleanPopularTerm } from '../utils/popularTerms'

describe('popular search terms filter', () => {
  it('keeps unit codes, degree codes and concise topics', () => {
    expect(isCleanPopularTerm('FIT2102')).toBe(true)
    expect(isCleanPopularTerm('C2001')).toBe(true)
    expect(isCleanPopularTerm('Etw 2001')).toBe(true)
    expect(isCleanPopularTerm('census date')).toBe(true)
    expect(isCleanPopularTerm('maybank开户流程')).toBe(true)
    expect(isCleanPopularTerm('特殊考虑')).toBe(true)
    expect(isCleanPopularTerm('WAM')).toBe(true)
    expect(isCleanPopularTerm('EMGS')).toBe(true)
  })

  it('drops raw sentence questions, overly long strings and prefix fragments', () => {
    expect(isCleanPopularTerm('去maybank办银行卡需要带什么材料?')).toBe(false)
    expect(isCleanPopularTerm('etx')).toBe(false)
    expect(isCleanPopularTerm('Etw')).toBe(false)
    expect(isCleanPopularTerm('Mg')).toBe(false)
    expect(isCleanPopularTerm('FIT')).toBe(false)
    expect(isCleanPopularTerm('mgmt')).toBe(false)
    expect(isCleanPopularTerm('ETW 20')).toBe(false)
    expect(isCleanPopularTerm('ab')).toBe(false)
    expect(isCleanPopularTerm('')).toBe(false)
  })

  it('normalises spaced codes, deduplicates and preserves order up to limit', () => {
    const raw = [
      'FIT2102',
      'Etw 2001',
      'Etw',
      'Mg',
      'census date',
      '去maybank办银行卡需要带什么材料?',
      'etx',
      'ETW2001',
      'fit2102'
    ]
    expect(cleanPopularTerms(raw, 6)).toEqual(['FIT2102', 'ETW2001', 'census date'])
  })
})
