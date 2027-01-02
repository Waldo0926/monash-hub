export interface SearchAnswerLike {
  answer_type?: string | null
  blocks?: Array<{ type?: string | null } | null> | null
}

/**
 * Whether an Ask answer already tells the student the unit is closed/discontinued
 * or carries a faculty teach-out notice.
 */
export function hasTeachOutAnswer(answer: SearchAnswerLike | null | undefined): boolean {
  if (!answer) return false
  if (answer.answer_type === 'unit_closed') return true
  return (answer.blocks ?? []).some(block => block?.type === 'teach_out')
}

/**
 * Whether the search page should show the "no matching results" empty state.
 * Hidden when the page is already showing a discontinued/teach-out answer for
 * the searched unit, and kept whenever there are genuinely no results.
 */
export function shouldShowNoResults(params: {
  query: string
  hasResults: boolean
  showAnswer: boolean
  answer: SearchAnswerLike | null | undefined
}): boolean {
  if (!params.query.trim() || params.hasResults) return false
  if (params.showAnswer && hasTeachOutAnswer(params.answer)) return false
  return true
}
