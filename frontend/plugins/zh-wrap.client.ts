/**
 * Applies utils/zhWrap to the page once it is hydrated, and to whatever is
 * drawn after that.
 *
 * It only changes the contents of text nodes, never the nodes themselves. Vue
 * compares its own strings and overwrites the node when one changes, so the two
 * do not get in each other's way. The server's HTML stays free of the extra
 * characters, and so does anything copied from the page.
 */
import { ZWSP, makeSegmenter, needsWrap, wrapWords } from '~/utils/zhWrap'

const SKIP = 'svg, pre, code, script, style, textarea, [contenteditable]'

export default defineNuxtPlugin(nuxtApp => {
  const segmenter = makeSegmenter()
  if (!segmenter) return

  function treat(node: Text) {
    if (!needsWrap(node.data)) return
    const parent = node.parentElement
    if (!parent || parent.closest(SKIP)) return
    node.data = wrapWords(node.data, segmenter!, !!parent.closest('h1, h2, h3'))
  }

  function treatAll(root: Node) {
    if (root.nodeType === Node.TEXT_NODE) return treat(root as Text)
    if (root.nodeType !== Node.ELEMENT_NODE) return
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT)
    const nodes: Text[] = []
    while (walker.nextNode()) nodes.push(walker.currentNode as Text)
    nodes.forEach(treat)
  }

  const observer = new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'characterData') treat(record.target as Text)
      else record.addedNodes.forEach(treatAll)
    }
    // Our own edits are already done; seeing them again would only cost time.
    observer.takeRecords()
  })

  nuxtApp.hook('app:suspense:resolve', () => {
    if (document.documentElement.hasAttribute('data-zw')) return
    treatAll(document.body)
    document.documentElement.setAttribute('data-zw', '')
    observer.observe(document.body, { childList: true, characterData: true, subtree: true })
  })

  document.addEventListener('copy', event => {
    const selection = document.getSelection()
    if (!selection || !event.clipboardData || !selection.toString().includes(ZWSP)) return
    const holder = document.createElement('div')
    for (let i = 0; i < selection.rangeCount; i++) holder.append(selection.getRangeAt(i).cloneContents())
    event.clipboardData.setData('text/plain', selection.toString().replaceAll(ZWSP, ''))
    event.clipboardData.setData('text/html', holder.innerHTML.replaceAll(ZWSP, ''))
    event.preventDefault()
  })
})
