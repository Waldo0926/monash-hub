/**
 * Filter raw popular search terms before showing them under the home search box.
 *
 * The backend returns recent frequent queries, which occasionally include full
 * natural-language questions ("去maybank办银行卡需要带什么材料?") or short
 * mistyped fragments ("etx"). Keep unit/course codes and concise topics so the
 * suggestion row stays readable on a single line.
 */
const CODE_RE = /^(?:[A-Z]{3}\d{4}|[A-Z]\d{4})$/
const QUESTION_PUNCT_RE = /[?？!！。；;]/
const KNOWN_SHORT_LOWER = new Set([
  'ai', 'cs', 'ds', 'it', 'se', 'my', 'au', 'uk', 'us',
  'wam', 'gpa', 'wes', 'coe', 'fee', 'fit', 'eng', 'law', 'med', 'psy', 'sci', 'phd', 'sst', 'emgs', 'eval', 'oshc'
])

export function isCleanPopularTerm(raw: string): boolean {
  const term = raw.trim()
  if (!term) return false
  if (CODE_RE.test(term)) return true
  if (QUESTION_PUNCT_RE.test(term)) return false

  // Count CJK characters with double visual weight so mixed Chinese/English
  // suggestions stay within a compact chip width.
  let weight = 0
  for (const ch of term) {
    weight += /[\u3400-\u9fff]/.test(ch) ? 2 : 1
  }
  if (weight > 22) return false

  // Drop 1-3 character all-lowercase Latin typos that are not known acronyms.
  if (/^[a-z]{1,3}$/.test(term) && !KNOWN_SHORT_LOWER.has(term)) return false

  return true
}

export function cleanPopularTerms(labels: readonly string[], limit = 6): string[] {
  const seen = new Set<string>()
  const out: string[] = []
  for (const raw of labels) {
    const term = raw.trim()
    if (!isCleanPopularTerm(term)) continue
    const key = term.toLowerCase()
    if (seen.has(key)) continue
    seen.add(key)
    out.push(term)
    if (out.length >= limit) break
  }
  return out
}
