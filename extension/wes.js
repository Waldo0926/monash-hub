// WES: reads the results page and nothing else. The enrolment form on the same
// site can drop a unit, so it is not in the manifest and never opened.
readPage(async () => {
  // The sign-in page can have the same address, only its title differs
  if (document.title.trim() !== 'Web Enrolment System' || document.querySelector('input[type=password]')) return null
  const rows = []
  const averages = []
  let found = false
  for (const table of document.querySelectorAll('table')) {
    let kind = ''
    for (const row of table.rows) {
      const cells = [...row.cells].map(text)
      if (row.cells[0]?.tagName === 'TH') {
        kind = cells[1] === 'Unit code' ? 'unit' : cells[1] === 'GPA' ? 'average' : ''
        found ||= kind === 'unit'
      } else if (kind === 'unit' && cells.length >= 6) rows.push(cells)
      else if (kind === 'average' && cells.length === 3) averages.push(cells)
    }
  }
  if (!found) throw new Error('page')
  return { rows, averages }
})
