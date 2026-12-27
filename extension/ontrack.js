// OnTrack: reads tasks, dates and their status. It changes nothing and does not
// open comments, because opening them marks them as read.
readPage(async () => {
  if (document.querySelector('input[type=password]')) return null

  // The site's own page gets its short-lived key the same way. The key is used
  // here only and is not kept.
  const enter = async () => {
    let refused = false
    for (let n = 0; n < 20; n += 1) {
      const res = await fetch('/api/auth/access-token', {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' },
        body: '{"delete_auth_token":false}'
      }).catch(() => null)
      const got = res?.ok ? await res.json().catch(() => null) : null
      if (got?.auth_token && got.user) return { Accept: 'application/json', Username: got.user.username, 'Auth-Token': got.auth_token }
      refused = !!res && res.status < 500
      await wait(1000)
    }
    // Refused means not signed in yet, so the page after the sign-in tries again
    if (refused) return null
    throw new Error('page')
  }
  const headers = await enter()
  if (!headers) return null

  const get = async path => {
    const res = await fetch(`/api/${path}`, { credentials: 'same-origin', headers })
    if (!res.ok) throw new Error('page')
    return res.json()
  }
  const units = []
  for (const project of await get('projects?include_inactive=false')) {
    const mine = await get(`projects/${project.id}`)
    const unit = await get(`units/${project.unit.id}`)
    units.push({
      id: project.id,
      code: unit.code,
      name: unit.name,
      target: mine.target_grade,
      flexible: unit.allow_flexible_dates,
      tasks: (mine.tasks ?? []).map(t => ({ of: t.task_definition_id, status: t.status, due: t.due_date, plan: t.target_due_date })),
      all: (unit.task_definitions ?? []).map(d => ({
        id: d.id, abbr: d.abbreviation, name: d.name, grade: d.target_grade, due: d.target_date,
        byGrade: d.grade_due_dates, c: d.c_target_date, d: d.d_target_date, hd: d.hd_target_date
      }))
    })
  }
  return { units }
})
