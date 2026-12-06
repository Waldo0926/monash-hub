import { describe, expect, it } from 'vitest'
import { cleanPopularTerms, isCleanPopularTerm } from '../utils/popularTerms'

describe('popular search terms filter', () => {
  it('keeps unit codes, degree codes and concise topics', () => {
    expect(isCleanPopularTerm('FIT1008')).toBe(true)
    expect(isCleanPopularTerm('C2001')).toBe(true)
    expect(isCleanPopularTerm('census date')).toBe(true)
    expect(isCleanPopularTerm('maybank开户流程')).toBe(true)
    expect(isCleanPopularTerm('WAM')).toBe(true)
  })

  it('drops raw sentence questions, overly long strings and typo fragments', () => {
    expect(isCleanPopularTerm('去maybank办银行卡需要带什么材料?')).toBe(false)
    expect(isCleanPopularTerm('etx')).toBe(false)
    expect(isCleanPopularTerm('ab')).toBe(false)
    expect(isCleanPopularTerm('')).toBe(false)
  })

  it('deduplicates and preserves order up to limit', () => {
    const raw = [
      'FIT1008',
      'census date',
      '去maybank办银行卡需要带什么材料?',
      'etx',
      'FIT2004',
      'fit1008'
    ]
    expect(cleanPopularTerms(raw, 6)).toEqual(['FIT1008', 'census date', 'FIT2004'])
  })
})
