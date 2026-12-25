/**
 * A pattern for Chinese text on the page. plugins/zh-wrap.client.ts puts
 * zero-width spaces between words so lines break there. Playwright ignores them
 * when it is given a string, but not in a regular expression.
 */
export function words(...options: string[]): RegExp {
  const escape = (char: string) => char.replace(/[.*+?^${}()|[\]\\]/, '\\$&')
  return new RegExp(options.map(text => [...text].map(escape).join('\u200b?')).join('|'))
}
