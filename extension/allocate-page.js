// The old Allocate+ keeps the student's timetable in a variable of its page, and
// only a script inside the page can see that. This one hands over the fields the
// reader needs, and only when the reader asks. It changes nothing.
window.addEventListener('mamo-ask', () => {
  const student = window.data?.student
  if (!student?.allocated || !student.student_enrolment) return
  const units = Object.entries(student.student_enrolment).map(([id, u]) => ({
    id,
    code: u.callista_code,
    name: u.description,
    // Options of a closed group can still change, so only its name and state go along
    groups: Object.entries(u.groups || {}).map(([type, g]) => ({ type: g.activity_group_code || type, closed: g.status === 'OFF' }))
  }))
  const classes = Object.values(student.allocated).map(c => ({
    subject: c.subject_code,
    name: c.subject_description,
    group: c.activity_group_code,
    no: c.activity_code,
    type: c.activityType,
    dates: c.activitiesDays,
    start: c.start_time,
    minutes: c.duration,
    zone: c.timezone,
    room: c.location,
    rooms: (c.locations || []).map(x => ({ name: x.description, dates: x.activityDays })),
    staff: c.staff
  }))
  window.dispatchEvent(new CustomEvent('mamo-tell', { detail: JSON.stringify({ units, classes }) }))
})
