// The Allocate+ site for 2026 is the old version. Same job and same limits as
// allocate.js, and the same shape comes out.
const known = x => (x && x !== '-' ? x : '')
// The old site writes 4/1/2027 in one place and 04/01/2027 in another
const sameDays = list => (list || []).map(d => d.split('/').map(n => n.padStart(2, '0')).join('/'))

readPage(async () => {
  let page = null
  window.addEventListener('mamo-tell', event => { page = JSON.parse(event.detail) })
  for (let i = 0; i < 40 && !page; i += 1) {
    window.dispatchEvent(new CustomEvent('mamo-ask'))
    if (!page) await wait(500)
  }
  if (!page) return null

  const codeOf = id => page.units.find(u => u.id === id)?.code || id.split('_')[0]
  return {
    units: page.units.map(u => ({ code: u.code || codeOf(u.id), name: u.name })),
    classes: page.classes.map(c => ({
      id: [c.subject, c.group, c.no].join('|'),
      code: codeOf(c.subject),
      type: known(c.type) || c.group,
      name: known(c.name),
      dates: sameDays(c.dates),
      start: c.start,
      minutes: Number(c.minutes),
      // The site gives Melbourne as the time zone of Malaysian units
      zone: /_MA_/.test(c.subject) ? 'Asia/Kuala_Lumpur' : c.zone,
      places: c.rooms.length ? c.rooms.map(x => ({ name: x.name, dates: sameDays(x.dates) })) : [{ name: known(c.room), dates: [] }],
      staff: [{ name: known(c.staff), dates: [] }]
    })),
    waiting: page.units.flatMap(u => u.groups
      .filter(g => !page.classes.some(c => c.subject === u.id && c.group === g.type))
      .map(g => ({ code: u.code || codeOf(u.id), type: g.type, closed: g.closed })))
  }
})
