/**
 * Splits a unit's assessment items into the sets a student actually sits.
 *
 * Most units have one set. Some publish a different one per semester or campus
 * and the Handbook lists them all together: FIT1008 in 2026 is a portfolio in
 * S2 and projects plus quizzes in S1, and drawn as one list the weights add up
 * to 200%. Each item says which offerings it is for, one per line:
 *
 *   • Second semester, Clayton, Teaching activities are on-campus (ON-CAMPUS)
 *
 * An item that names no offering, or an offering we cannot read, counts for
 * every set, so nothing is ever left out.
 */
export interface ScopedItem { offering_scope?: string | null, offering_scope_raw?: string | null }

export interface OfferingRef { campus_raw: string, teaching_period_raw: string, short?: string | null }

export interface AssessmentSet<T> {
  key: string
  items: T[]
  offerings: OfferingRef[]
}

const PERIOD_ORDER = ['S1', 'S2', 'OCT', 'SA', 'SB', 'W', 'FY']

function periodRank(offering: OfferingRef): number {
  const at = PERIOD_ORDER.indexOf(offering.short || '')
  return at === -1 ? PERIOD_ORDER.length : at
}

/** The offerings an item names, as indexes. Null when it is for all of them. */
function namedOfferings(item: ScopedItem, offerings: OfferingRef[]): Set<number> | null {
  const lines = (item.offering_scope_raw || '')
    .split('\n')
    .map(line => line.replace(/^[\s•]+/, '').trim())
    .filter(Boolean)
  if (!lines.length) return null
  const found = new Set<number>()
  for (const line of lines) {
    const matches = offerings
      .map((o, i) => (`${line},`.startsWith(`${o.teaching_period_raw}, ${o.campus_raw},`) ? i : -1))
      .filter(i => i !== -1)
    if (!matches.length) return null
    matches.forEach(i => found.add(i))
  }
  return found
}

/**
 * The sets, the reader's campus first and then in semester order. One set when
 * every offering shares the same items.
 */
export function assessmentSets<T extends ScopedItem>(
  items: T[], offerings: OfferingRef[], campus: string
): AssessmentSet<T>[] {
  const unique = offerings.filter((o, i) => i === offerings.findIndex(p =>
    p.campus_raw === o.campus_raw && p.teaching_period_raw === o.teaching_period_raw))
  const whole = [{ key: 'all', items, offerings: unique }]
  const named = items.map(item => namedOfferings(item, unique))
  if (unique.length < 2 || named.every(set => set === null)) return whole

  const sets = new Map<string, AssessmentSet<T>>()
  unique.forEach((offering, i) => {
    const mine = items.map((_, n) => n).filter(n => named[n] === null || named[n]!.has(i))
    // An offering no item is for: the Handbook has not said, so there is no set to show.
    if (!mine.length) return
    const key = mine.join('-')
    const set = sets.get(key) || { key, items: mine.map(n => items[n]!), offerings: [] }
    set.offerings.push(offering)
    sets.set(key, set)
  })

  const covered = new Set([...sets.values()].flatMap(set => set.items))
  if (sets.size < 2 || covered.size < items.length) return whole

  const rank = (set: AssessmentSet<T>) => {
    const here = set.offerings.filter(o => o.campus_raw === campus)
    return here.length ? Math.min(...here.map(periodRank)) : 100 + Math.min(...set.offerings.map(periodRank))
  }
  return [...sets.values()].sort((a, b) => rank(a) - rank(b))
}
