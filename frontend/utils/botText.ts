/**
 * Splits a reply from the 马莫百科 bot into paragraphs and sources.
 * The Android app has the same rules in src/lib/botText.ts, change both together.
 */

/** Text with its web addresses taken out, so they can be drawn as links. */
export function splitLinks(text: string): { text: string; href?: string }[] {
  return text.split(/(https?:\/\/[^\s，。）)]+)/).filter(Boolean).map(part =>
    /^https?:\/\//.test(part) ? { text: part, href: part } : { text: part })
}

export type LinkKind = 'handbook' | 'official' | 'post' | 'hub' | 'other'
export interface BotLink {
  url: string
  host: string
  kind: LinkKind
  /** What the reply calls it, empty when it gives no name. */
  label: string
  /** The source this is the Chinese version of. */
  of?: string
}
export interface BotPara {
  bullet: boolean
  /** The words before the colon that opens a bullet. */
  label: string
  parts: { text: string; href?: string }[]
}

export const hostOf = (url: string) => url.replace(/^https?:\/\//i, '').replace(/[/?#].*$/, '').replace(/^www\./, '')

function kindOf(host: string): LinkKind {
  if (host === 'handbook.monash.edu') return 'handbook'
  if (/(^|\.)monash\.edu(\.my)?$/.test(host)) return 'official'
  if (host === 'mp.weixin.qq.com') return 'post'
  if (/(^|\.)secureview\.tech$|(^|\.)mumguide\.cn$/.test(host)) return 'hub'
  return 'other'
}

// These only say that an address follows, which is no use as a name.
const EMPTY_LABEL = /^(详情|详见|链接|原文|官网|官网原文|官方原文|参考|来源)$/
const clean = (s: string) => s.replace(/[\p{Extended_Pictographic}\uFE0F]/gu, '').replace(/[：:\s]+$/, '').trim()

/**
 * A line that is only an address with a short name becomes a source. An address
 * inside a sentence stays there and shows its site. Apart from the addresses
 * and empty headings such as 参考, no word of the reply is dropped.
 */
export function readBotText(text: string): { paras: BotPara[]; links: BotLink[] } {
  const paras: BotPara[] = []
  const links: BotLink[] = []
  const lines = text.split('\n').map(x => x.trim()).filter(Boolean)
  const add = (url: string, label: string) => {
    if (links.some(x => x.url === url)) return
    const host = hostOf(url)
    const kind = kindOf(host)
    const before = links[links.length - 1]
    links.push({ url, host, kind, label, of: kind === 'hub' && /全文/.test(label) ? before?.label || undefined : undefined })
  }
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i]!
    const found = splitLinks(line)
    const urls = found.filter(x => x.href)
    const last = found[found.length - 1]!
    if (urls.length === 1 && last.href) {
      const before = clean(found.slice(0, -1).map(x => x.text).join(''))
      if (before.length <= 24 && !line.startsWith('·')) {
        add(last.text, EMPTY_LABEL.test(before) ? '' : before.replace(/^Monash Hub\s*/, ''))
        continue
      }
    }
    // "[1] Title" with its address on the next line.
    const ref = line.match(/^\[(\d+)\]\s*(.+)$/)
    if (ref && /^https?:\/\/\S+$/.test(lines[i + 1] ?? '')) {
      add(lines[i + 1]!, `[${ref[1]}] ${ref[2]}`)
      i += 1
      continue
    }
    if (EMPTY_LABEL.test(clean(line)) && /[：:]$/.test(line)) continue
    const bullet = /^·\s*/.test(line)
    const body = line.replace(/^·\s*/, '')
    const named = bullet ? body.match(/^([^：:。，]{2,40})[：:](?!\/\/)\s*(?=\S)/) : null
    paras.push({
      bullet,
      label: named?.[1] ?? '',
      parts: splitLinks(named ? body.slice(named[0].length) : body).map(x => (x.href ? { text: hostOf(x.href), href: x.href } : x))
    })
  }
  return { paras, links }
}

/** The author's reply starts with the question it answers. */
export function readAuthorReply(text: string): { about: string; body: string } {
  const found = text.match(/^关于你问的「([\s\S]+?)」\s*，\s*Waldo\s*的回复\s*[：:]\s*([\s\S]+)$/)
  return found ? { about: found[1]!, body: found[2]!.trim() } : { about: '', body: text }
}
