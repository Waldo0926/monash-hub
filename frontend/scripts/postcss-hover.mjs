/**
 * Wraps every :hover rule in `@media (hover: hover) and (pointer: fine)`.
 *
 * A phone keeps the hover colour on whatever was tapped last, so a button looks
 * stuck after it has done its job. Doing this at build time covers every page
 * without each one having to remember the media query.
 */
const QUERY = '(hover: hover) and (pointer: fine)'

const plugin = () => ({
  postcssPlugin: 'hover-for-mice-only',
  OnceExit(root, { AtRule }) {
    root.walkRules(/:hover/, rule => {
      for (let node = rule.parent; node; node = node.parent) {
        if (node.type === 'atrule' && /hover/.test(node.params)) return
      }
      const hover = rule.selectors.filter(s => s.includes(':hover'))
      const rest = rule.selectors.filter(s => !s.includes(':hover'))
      const media = new AtRule({ name: 'media', params: QUERY, source: rule.source })
      const inner = rule.clone({ selectors: hover })
      media.append(inner)
      rule.after(media)
      if (rest.length) rule.selectors = rest
      else rule.remove()
    })
  }
})
plugin.postcss = true

export default plugin
