/**
 * Where a line of Chinese may break.
 *
 * Browsers break Chinese between any two characters, so a narrow card ends up
 * with 选 on one line and 课 on the next. This marks the gaps between words with
 * a zero-width space, and base.css turns off breaking anywhere else.
 */
export const ZWSP = '\u200b'

const HAN = /[\u4e00-\u9fff]/
const KANA = /[\u3040-\u30ff]/
const CLOSING = /^[，。、：；？！）」”’…%》\]\s]/
const OPENING = /[（「“‘《[\d]$/
// Short function words may start a line; other single characters stay with the word before them.
const LOOSE = '和的在或与是把被就也都'

// Words this site uses all the time that the browser's dictionary cuts in two.
const KEEP = /(马来西亚|莫纳什|马莫百科|星创途|吉隆坡|双威|中留服|官网|原页|校历|校区|选课|退课|加课|排课|挂科|先修课|先修|选修课|选修|必修课|必修|学分|绩点|学期|考表|小测|录取线|奖学金|续签|入境|澳洲|雅思|托福|高考|公众号)/

interface Segmenter { segment(text: string): Iterable<{ segment: string }> }

export function makeSegmenter(): Segmenter | null {
  const intl = Intl as unknown as { Segmenter?: new (locale: string, options: object) => Segmenter }
  return intl.Segmenter ? new intl.Segmenter('zh', { granularity: 'word' }) : null
}

export function needsWrap(text: string): boolean {
  return text.length > 4 && HAN.test(text) && !KANA.test(text) && !text.includes(ZWSP)
}

export function wrapWords(text: string, segmenter: Segmenter, heading = false): string {
  // A heading made of short phrases breaks after its punctuation, never inside a phrase.
  if (heading) {
    const phrases = text.split(/(?<=[，、：？。；])/)
    if (phrases.length > 1 && phrases.every(phrase => phrase.length < 13)) return phrases.join(ZWSP)
  }
  const words = text.split(KEEP).flatMap((piece, i) =>
    i % 2 ? [piece] : [...segmenter.segment(piece)].map(part => part.segment))
  const out: string[] = []
  let current = ''
  for (const segment of words) {
    const glued =
      CLOSING.test(segment) ||
      OPENING.test(current) ||
      segment === '等' ||
      (/^[:.]/.test(segment) && /\d$/.test(current)) ||
      (/\d[:.]$/.test(current) && /^\d/.test(segment)) ||
      (segment.length === 1 && HAN.test(segment) && HAN.test(current.slice(-1)) &&
        current.length < 4 && !LOOSE.includes(segment))
    if (current && !glued) {
      out.push(current)
      current = ''
    }
    current += segment
  }
  if (current) out.push(current)
  return out.join(ZWSP)
}
