// Moodle: reads the assignment list and the marks of the units now running. It
// opens the same pages a student opens and submits nothing.
readPage(async () => {
  // A content script cannot see the page's own variables, so the session key is
  // taken from the script that sets them. A sign-in page has no units to list.
  const key = [...document.scripts].map(s => /"sesskey":"(\w+)"/.exec(s.textContent)?.[1]).find(Boolean)
  if (!key || document.querySelector('input[type=password]')) return null

  const idOf = a => /[?&]id=(\d+)/.exec(a?.getAttribute('href') ?? '')?.[1] ?? ''
  const page = async path => {
    const res = await fetch(path, { credentials: 'same-origin' })
    const at = new URL(res.url)
    if (!res.ok || at.origin !== location.origin || /^\/(login|auth)/.test(at.pathname)) throw new Error('page')
    return new DOMParser().parseFromString(await res.text(), 'text/html')
  }

  const method = 'core_course_get_enrolled_courses_by_timeline_classification'
  const res = await fetch(`/lib/ajax/service.php?sesskey=${key}&info=${method}`, {
    method: 'POST',
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify([{ index: 0, methodname: method, args: { classification: 'inprogress', limit: 0, offset: 0, sort: 'fullname' } }])
  })
  const [answer] = await res.json()
  if (!answer || answer.error) throw new Error('courses')

  const courses = []
  for (const c of answer.data.courses) {
    const course = { id: String(c.id), name: String(c.fullname), short: String(c.shortname || ''), work: [], marks: [], missed: false }
    try {
      const list = await page(`/mod/assign/index.php?id=${course.id}`)
      for (const row of list.querySelectorAll('table.generaltable tbody tr')) {
        const td = row.querySelectorAll('td')
        if (td.length < 5) continue
        course.work.push({ id: idOf(td[1].querySelector('a')), name: text(td[1]), due: text(td[2]), status: text(td[3]), grade: text(td[4]) })
      }
      const report = await page(`/grade/report/user/index.php?id=${course.id}`)
      for (const row of report.querySelectorAll('table.user-grade tr')) {
        const head = row.querySelector('th.column-itemname')
        const grade = row.querySelector('td.column-grade')
        if (!head || !grade) continue
        course.marks.push({
          name: text(head.querySelector('.rowtitle') || head),
          grade: text(grade),
          range: text(row.querySelector('td.column-range')),
          weight: text(row.querySelector('td.column-weight'))
        })
      }
    } catch {
      course.missed = true
    }
    courses.push(course)
  }
  return { courses }
})
