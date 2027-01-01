import { describe, expect, it } from 'vitest'
import { assessmentName, handbookTerm } from '../i18n/handbook-terms'

describe('handbookTerm', () => {
  it('leaves English alone', () => {
    expect(handbookTerm('campus', 'Clayton', 'en')).toBe('Clayton')
  })

  it('names a campus and a period in Chinese', () => {
    expect(handbookTerm('campus', 'Clayton', 'zh')).toBe('Clayton 校区')
  })

  it('joins a period range the way Chinese writes one', () => {
    expect(handbookTerm('period', 'Second semester to First semester', 'zh')).toBe('第二学期至第一学期')
  })

  it('keeps the attendance code, in brackets of that language', () => {
    const mode = 'Teaching activities are on-campus (ON-CAMPUS)'
    expect(handbookTerm('mode', mode, 'zh')).toContain('（ON-CAMPUS）')
  })

  it('falls back to the English it does not know', () => {
    expect(handbookTerm('campus', 'Somewhere new', 'zh')).toBe('Somewhere new')
  })
})

describe('assessmentName', () => {
  it('translates the generated label and nothing a faculty wrote', () => {
    expect(assessmentName('1 - Project', 'zh')).toBe('第 1 项 · 项目作业')
    expect(assessmentName('Weekly quiz', 'zh')).toBe('Weekly quiz')
  })
})
