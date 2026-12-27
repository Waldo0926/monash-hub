// Attendance (Malaysia): reads the list of classes and the attendance rates. It
// never opens the page where a code is typed, and sends nothing.
readPage(async () => {
  if (!/^\/student\//i.test(location.pathname) || document.querySelector('input[type=password]')) return null

  const hidden = el => el.hidden || /display:none|visibility:hidden/i.test((el.getAttribute('style') ?? '').replace(/\s/g, ''))
  // Neighbouring cells get a space between them, or their words would run together
  const words = el => {
    const out = []
    const walk = node => {
      for (const x of node.childNodes) {
        if (x.nodeType === Node.TEXT_NODE) out.push(x.data)
        else if (x.nodeType === Node.ELEMENT_NODE && !/^(SCRIPT|STYLE|TEMPLATE)$/.test(x.tagName) && !hidden(x)) walk(x)
      }
    }
    walk(el)
    return out.join(' ').replace(/\s+/g, ' ').trim()
  }
  const page = async path => {
    const res = await fetch(path, { credentials: 'same-origin' })
    if (!res.ok || new URL(res.url).origin !== location.origin) throw new Error('page')
    return new DOMParser().parseFromString(await res.text(), 'text/html')
  }

  const CODE = /\b[A-Z]{3}\d{4}\b/
  const TIME = /\b\d{1,2}:\d{2}\s*[ap]m\b/gi
  const TYPE = /\b(workshop|tutorial|studio|applied(?:\s+class)?|practical|laboratory|lab|seminar|lecture|forum)\b\s*0*(\d{1,2})?/i
  const isClass = s => s.length < 750 && CODE.test(s) && s.search(TIME) >= 0
  const ticked = s => !/question|help|unknown|pending|incomplete/i.test(s)
    && /[✓✔☑]|(?:icon|glyphicon|fa|fas|far|fal|fab|bi)[-_ ]*(?:ok|check)(?:[-_ ]|\b)|\bcheck(?:ed|mark)?\b|\btick\b|\bcompleted?\b|\bpresent\b|\bsuccess\b/i.test(s)

  const readDay = panel => {
    const shown = el => {
      for (let up = el; up && up !== panel; up = up.parentElement) if (hidden(up)) return false
      return true
    }
    const all = [...panel.querySelectorAll('*')].filter(el => shown(el) && isClass(words(el)))
    const small = all.filter(el => !all.some(x => x !== el && el.contains(x)))
    return small.map(el => {
      // The tick and the link may sit beside the text, so widen to the box that holds only this class
      let box = el
      while (box.parentElement && box.parentElement !== panel && isClass(words(box.parentElement))
        && small.filter(x => box.parentElement.contains(x)).length === 1) box = box.parentElement
      const line = words(box)
      const type = TYPE.exec(line)
      const clues = [box, ...box.querySelectorAll('*')]
        .flatMap(x => ['class', 'data-icon', 'title', 'aria-label', 'alt', 'src'].map(a => x.getAttribute(a) ?? '')).join(' ')
      // A link to the page for codes means there is none yet
      const link = box.matches('a[href*="Entry.aspx" i]') || !!box.querySelector('a[href*="Entry.aspx" i]')
      return {
        code: CODE.exec(line)[0],
        type: type ? [type[1], type[2]].filter(Boolean).join(' ') : '',
        times: line.match(TIME).slice(0, 2),
        done: !link && ticked(`${line} ${clues}`)
      }
    })
  }

  const readTerm = doc => {
    const field = id => text(doc.querySelector(`[id$="${id}"]`))
    const units = []
    const box = doc.querySelector('[id$="attendanceInfoBox"]')
    let rate = ''
    const walker = box && doc.createTreeWalker(box, NodeFilter.SHOW_TEXT)
    // Each percentage comes before the name of its unit
    while (walker?.nextNode()) {
      const s = walker.currentNode.data.replace(/\s+/g, ' ').trim()
      if (/^\d+(\.\d+)?\s*%$/.test(s)) rate = s
      else if (CODE.test(s)) {
        units.push({ name: s, rate })
        rate = ''
      }
    }
    return { period: field('attendancePeriod'), rate: field('attendanceRate'), units }
  }

  const [classes, rates] = await Promise.all([page('/student/Units.aspx'), page('/student/AttendanceInfo.aspx')])
  const daySel = classes.querySelector('#daySel')
  const termSel = rates.querySelector('#semesterSel')
  if (!daySel || !termSel) throw new Error('page')
  const days = [...daySel.options].map(o => {
    const panel = classes.getElementById(`dayPanel_${o.value}`)
    if (!panel) throw new Error('page')
    return { day: o.value, classes: readDay(panel) }
  })
  const terms = await Promise.all([...termSel.options].map(async (o, i) => {
    const now = i === termSel.selectedIndex
    const doc = now ? rates : await page(`/student/AttendanceInfo.aspx?s=${encodeURIComponent(o.value)}`)
    return { name: text(o), now, ...readTerm(doc) }
  }))
  return { days, terms }
})
