import { describe, expect, it } from 'vitest'
import { hasTeachOutAnswer, shouldShowNoResults } from '../utils/searchEmptyState'

describe('search page empty-state visibility with teach-out notices', () => {
  it('hides the no-results state when a discontinued unit shows a teach-out notice', () => {
    const answer = {
      answer_type: 'unit_closed',
      blocks: [
        { type: 'verdict' },
        { type: 'teach_out' },
        { type: 'link' }
      ]
    }
    expect(hasTeachOutAnswer(answer)).toBe(true)
    expect(shouldShowNoResults({
      query: 'FIT2004',
      hasResults: false,
      showAnswer: true,
      answer
    })).toBe(false)
  })

  it('hides the no-results state for a unit_closed answer without a faculty table and for any teach_out block', () => {
    expect(shouldShowNoResults({
      query: 'OLD1001',
      hasResults: false,
      showAnswer: true,
      answer: { answer_type: 'unit_closed', blocks: [{ type: 'verdict' }] }
    })).toBe(false)

    expect(shouldShowNoResults({
      query: 'FIT1043',
      hasResults: false,
      showAnswer: true,
      answer: { answer_type: 'handbook_overview', blocks: [{ type: 'teach_out' }] }
    })).toBe(false)
  })

  it('keeps the no-results state when there are genuinely no matching results', () => {
    expect(shouldShowNoResults({
      query: 'zzzzunknown',
      hasResults: false,
      showAnswer: false,
      answer: { answer_type: 'community_fallback', blocks: [] }
    })).toBe(true)

    expect(shouldShowNoResults({
      query: 'ZZZ9999',
      hasResults: false,
      showAnswer: true,
      answer: { answer_type: 'unit_not_found', blocks: [{ type: 'verdict' }] }
    })).toBe(true)

    expect(shouldShowNoResults({
      query: 'FIT2004',
      hasResults: false,
      showAnswer: false,
      answer: null
    })).toBe(true)
  })

  it('does not show the no-results state when results exist or the query is empty', () => {
    expect(shouldShowNoResults({
      query: 'FIT2102',
      hasResults: true,
      showAnswer: true,
      answer: { answer_type: 'handbook_overview', blocks: [] }
    })).toBe(false)

    expect(shouldShowNoResults({
      query: '   ',
      hasResults: false,
      showAnswer: false,
      answer: null
    })).toBe(false)
  })
})
