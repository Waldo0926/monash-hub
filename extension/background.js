// Opens the school's page when Monash Hub asks, keeps what the readers bring
// back, and hands it to Monash Hub. There is no network request in this file.
const HUB = 'https://monashhub.secureview.tech'
const SYSTEMS = { 'my-timetable.monash.edu': 'allocate', 'learning.monash.edu': 'moodle', 'my.monash.edu': 'wes', 'attendance.monash.edu.my': 'attend', 'ontrack.infotech.monash.edu': 'ontrack' }
const HOMES = {
  allocate: year => allocateHome(year),
  moodle: () => 'https://learning.monash.edu/my/',
  wes: () => 'https://my.monash.edu/wes/exam/results/',
  attend: () => 'https://attendance.monash.edu.my/student/Units.aspx',
  ontrack: () => 'https://ontrack.infotech.monash.edu/home'
}
/**
 * Not every student uses these two, so the browser asks for each one only when
 * the student wants it. Their readers are added after that yes.
 */
const EXTRAS = { attend: 'https://attendance.monash.edu.my/*', ontrack: 'https://ontrack.infotech.monash.edu/*' }

/**
 * Allocate+ is two sites that take turns by year, linked from
 * https://www.monash.edu/students/admin/timetables/allocate/login
 * The one for 2026 still runs the old version, under another address.
 */
const allocateHome = year => {
  const turn = year % 2 ? 'odd' : 'even'
  return `https://my-timetable.monash.edu/${year < 2027 ? `${turn}/student` : `${turn}-student/`}`
}
/**
 * Around New Year both sites matter: the October or November intake and Summer
 * semester A stay on the old year's site while the next year is being allocated.
 */
function allocateYears(now = new Date()) {
  const year = now.getFullYear()
  if (now.getMonth() >= 9) return [year, year + 1]
  return now.getMonth() < 3 ? [year, year - 1] : [year]
}
/** How long a press on "Sign in" counts. Signing in with a code takes a while. */
const PATIENCE = 20 * 60_000

const wanted = async system => {
  const { [system]: ask } = await chrome.storage.session.get(system)
  return ask && Date.now() - ask.at < PATIENCE ? ask : null
}

async function fromSchool(system, msg, tab, url) {
  const ask = await wanted(system)
  // The page may still be the year that was just finished
  const here = !!ask && ask.tab === tab.id && (system !== 'allocate' || (/\/odd[/-]/.test(url) ? 1 : 0) === ask.years[0] % 2)
  if (msg.what === 'wanted' || !here) return here
  const old = (await chrome.storage.local.get(system))[system]
  if (system === 'moodle' && msg.what === 'done') keepLost(old?.data?.courses, msg.data.courses)
  const saved = system === 'allocate' ? withYear(old, ask.years[0], msg)
    // A failed read keeps what was there
    : msg.what === 'done' ? { at: Date.now(), data: msg.data } : { at: 0, ...old, failed: true }
  await chrome.storage.local.set({ [system]: saved })
  const left = ask.years?.slice(1) ?? []
  if (left.length) {
    await goToSchool(system, tab.id, ask.hub, left)
    return true
  }
  await chrome.storage.session.remove(system)
  try {
    await chrome.tabs.update(ask.hub, { active: true })
    if (!saved.failed) await chrome.tabs.remove(tab.id)
  } catch { /* the reader closed one of the tabs */ }
  return true
}

/** Each year is kept on its own, so one that cannot be read does not wipe the other. */
function withYear(old, year, msg) {
  const years = { ...old?.years }
  for (const y of Object.keys(years)) if (!allocateYears().includes(Number(y))) delete years[y]
  years[year] = msg.what === 'done' ? { at: Date.now(), data: msg.data } : { at: 0, ...years[year], failed: true }
  const all = Object.values(years)
  const join = key => all.flatMap(y => y.data?.[key] ?? [])
  const missed = Object.keys(years).filter(y => years[y].failed)
  return {
    at: Math.max(...all.map(y => y.at)),
    data: { units: join('units'), classes: join('classes'), waiting: join('waiting') },
    years,
    missed,
    failed: missed.length === all.length
  }
}

async function addReader(system) {
  const filter = { ids: [system] }
  if ((await chrome.scripting.getRegisteredContentScripts(filter)).length) await chrome.scripting.unregisterContentScripts(filter)
  await chrome.scripting.registerContentScripts([{ id: system, matches: [EXTRAS[system]], js: ['common.js', `${system}.js`] }])
}
/** The student said yes on consent.html, and for the extra two also to the browser. */
async function allowed(system) {
  const key = EXTRAS[system] ? `agreed_${system}` : 'agreed'
  if (!(await chrome.storage.local.get(key))[key]) return false
  return !EXTRAS[system] || chrome.permissions.contains({ origins: [EXTRAS[system]] })
}

// The page is opened only once the request is on record, or it would ask too early
async function goToSchool(system, tab, hub, years = system === 'allocate' ? allocateYears() : undefined) {
  if (EXTRAS[system]) await addReader(system)
  await chrome.storage.session.set({ [system]: { at: Date.now(), tab, hub, years } })
  await chrome.tabs.update(tab, { url: HOMES[system](years?.[0]) })
}

/** Assignments or marks that could not be read this time stay as they were. */
function keepLost(old = [], courses) {
  for (const c of courses) {
    const last = old.find(x => x.id === c.id)
    for (const part of last ? c.lost : []) c[part] = last[part]
  }
}

/** The reader's answer on consent.html. Nothing is read before a yes. */
async function fromConsent(msg, tab) {
  if (msg.agreed && HOMES[msg.system]) {
    await chrome.storage.local.set({ [EXTRAS[msg.system] ? `agreed_${msg.system}` : 'agreed']: Date.now() })
    return goToSchool(msg.system, tab.id, msg.hub)
  }
  await chrome.tabs.update(msg.hub, { active: true }).catch(() => {})
  await chrome.tabs.remove(tab.id)
}

async function fromHub(msg, tab) {
  if (msg.what === 'read' && HOMES[msg.system]) {
    const agreed = await allowed(msg.system)
    const opened = await chrome.tabs.create({ url: agreed ? 'about:blank' : `consent.html?system=${msg.system}&hub=${tab.id}`, openerTabId: tab.id })
    if (agreed) await goToSchool(msg.system, opened.id, tab.id)
  }
  if (msg.what === 'forget') {
    await chrome.storage.local.clear()
    await chrome.permissions.remove({ origins: Object.values(EXTRAS) }).catch(() => {})
  }
  // `extras` tells the page that this version can read them
  return { ...await chrome.storage.local.get(Object.keys(HOMES)), extras: Object.keys(EXTRAS) }
}

chrome.runtime.onMessage.addListener((msg, sender, reply) => {
  const { origin, hostname, pathname } = new URL(sender.url)
  // A school page can only bring data, and only Monash Hub can take it out
  const answer = msg.from === 'school' && SYSTEMS[hostname]
    ? fromSchool(SYSTEMS[hostname], msg, sender.tab, sender.url)
    : msg.from === 'hub' && origin === HUB ? fromHub(msg, sender.tab)
      : origin === location.origin && pathname === '/consent.html' ? fromConsent(msg, sender.tab) : Promise.resolve(null)
  answer.then(reply, () => reply(null))
  return true
})

chrome.action.onClicked.addListener(() => chrome.tabs.create({ url: `${HUB}/school` }))
