/**
 * The assessment table of an answer as weights for the bar in the Ask panel.
 * The Android app has the same rules in src/lib/weights.ts, change both together.
 */
export interface Weight { name: string; type: string; hurdle: string; value: number; exam: boolean }

/** Null when any item has no plain weight, and the table is drawn as it is. */
export function readWeights(answer: any): Weight[] | null {
  const rows = answer?.blocks?.find((block: any) => block.type === 'table')?.rows
  if (answer?.answer_type !== 'handbook_assessment' || !Array.isArray(rows) || !rows.length) return null
  const out: Weight[] = []
  for (const row of rows) {
    const text = String(row.weight ?? '')
    if (!row.name || !/^\d+(\.\d+)?%$/.test(text)) return null
    const type = String(row.type ?? '')
    out.push({ name: String(row.name), type, hurdle: String(row.hurdle ?? ''), value: parseFloat(text), exam: /^exam(ination)?$/i.test(type) })
  }
  return out
}

/** Only when the Handbook lists an exam. Not listing one does not mean there is none. */
export function examShare(answer: any, weights: Weight[] | null): number | null {
  if (!weights || !answer.blocks.some((block: any) => block.key === 'answer.assessment.hasExam')) return null
  const total = weights.filter(item => item.exam).reduce((sum, item) => sum + item.value, 0)
  return total > 0 ? Math.round(total * 10) / 10 : null
}
