// Allocate+: reads the units and the classes already allocated. It never picks a
// class, changes a preference or saves a plan. The answer also holds options the
// school has not opened yet. Those can still change, so they are left behind.
readPage(async () => {
  const rest = `/${location.pathname.split('/')[1]}/rest/student/`
  const get = async path => {
    const res = await fetch(rest + path, { credentials: 'same-origin' })
    if (!res.ok) throw new Error('page')
    return (await res.json()).data
  }

  // The page has already asked for its own data, and that address holds the id
  let id = ''
  for (let i = 0; i < 40 && !id; i += 1) {
    for (const entry of performance.getEntriesByType('resource')) id ||= /\/rest\/student\/([^/?]+)\//.exec(entry.name)?.[1] ?? ''
    if (!id) await wait(500)
  }
  if (!id) return null

  const [enrolments, groups] = await Promise.all([get(`${id}/enrolments`), get(`${id}/scheduler/dashboard`)])
  const units = enrolments.data.map(x => ({ code: x.unitCode, name: groups.find(g => g.unitCode === x.unitCode && g.semester === x.semester)?.description ?? '' }))
  const classes = []
  const waiting = []
  for (const unit of groups) {
    for (const group of unit.actGroups) {
      const mine = group.activities.filter(a => a.allocated)
      if (!mine.length) waiting.push({ code: unit.unitCode, type: group.activityGroupCode, closed: group.status === 'OFF' })
      for (const p of mine.flatMap(a => a.parts)) {
        classes.push({
          id: p.id,
          code: p.unitCode,
          type: p.activityType,
          name: unit.description,
          dates: p.dates,
          start: p.startTime,
          minutes: p.duration,
          zone: p.timezone,
          places: (p.locations || []).map(x => ({ name: x.description, dates: x.dates })),
          staff: (p.staffs || []).map(x => ({ name: x.displayName, dates: x.dates }))
        })
      }
    }
  }
  return { units, classes, waiting }
})
