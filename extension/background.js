// Opens the school's page when Monash Hub asks, keeps what the readers bring
// back, and hands it to Monash Hub. There is no network request in this file.
const HUB = 'https://monashhub.secureview.tech'
const SYSTEMS = { 'my-timetable.monash.edu': 'allocate', 'learning.monash.edu': 'moodle', 'my.monash.edu': 'wes' }
const HOMES = {
  // Allocate+ has two addresses that take turns by year. December already shows the next one.
  allocate: (now = new Date()) => `https://my-timetable.monash.edu/${(now.getFullYear() + (now.getMonth() === 11 ? 1 : 0)) % 2 ? 'odd' : 'even'}-student/`,
  moodle: () => 'https://learning.monash.edu/my/',
  wes: () => 'https://my.monash.edu/wes/exam/results/'
}
/** How long a press on "Sign in" counts. Signing in with a code takes a while. */
const PATIENCE = 20 * 60_000

const wanted = async system => {
  const { [system]: ask } = await chrome.storage.session.get(system)
  return ask && Date.now() - ask.at < PATIENCE ? ask : null
}

async function fromSchool(system, msg, tab) {
  const ask = await wanted(system)
  if (msg.what === 'wanted' || !ask) return !!ask && ask.tab === tab.id
  if (ask.tab !== tab.id) return false
  const old = (await chrome.storage.local.get(system))[system]
  // A failed read keeps what was there
  await chrome.storage.local.set({ [system]: msg.what === 'done' ? { at: Date.now(), data: msg.data } : { at: 0, ...old, failed: true } })
  await chrome.storage.session.remove(system)
  try {
    await chrome.tabs.update(ask.hub, { active: true })
    if (msg.what === 'done') await chrome.tabs.remove(tab.id)
  } catch { /* the reader closed one of the tabs */ }
  return true
}

// The page is opened only once the request is on record, or it would ask too early
async function goToSchool(system, tab, hub) {
  await chrome.storage.session.set({ [system]: { at: Date.now(), tab, hub } })
  await chrome.tabs.update(tab, { url: HOMES[system]() })
}

/** The reader's answer on consent.html. Nothing is read before a yes. */
async function fromConsent(msg, tab) {
  if (msg.agreed && HOMES[msg.system]) {
    await chrome.storage.local.set({ agreed: Date.now() })
    return goToSchool(msg.system, tab.id, msg.hub)
  }
  await chrome.tabs.update(msg.hub, { active: true }).catch(() => {})
  await chrome.tabs.remove(tab.id)
}

async function fromHub(msg, tab) {
  if (msg.what === 'read' && HOMES[msg.system]) {
    const { agreed } = await chrome.storage.local.get('agreed')
    const opened = await chrome.tabs.create({ url: agreed ? 'about:blank' : `consent.html?system=${msg.system}&hub=${tab.id}`, openerTabId: tab.id })
    if (agreed) await goToSchool(msg.system, opened.id, tab.id)
  }
  if (msg.what === 'forget') await chrome.storage.local.clear()
  return chrome.storage.local.get(Object.keys(HOMES))
}

chrome.runtime.onMessage.addListener((msg, sender, reply) => {
  const { origin, hostname, pathname } = new URL(sender.url)
  // A school page can only bring data, and only Monash Hub can take it out
  const answer = msg.from === 'school' && SYSTEMS[hostname]
    ? fromSchool(SYSTEMS[hostname], msg, sender.tab)
    : msg.from === 'hub' && origin === HUB ? fromHub(msg, sender.tab)
      : origin === location.origin && pathname === '/consent.html' ? fromConsent(msg, sender.tab) : Promise.resolve(null)
  answer.then(reply, () => reply(null))
  return true
})

chrome.action.onClicked.addListener(() => chrome.tabs.create({ url: `${HUB}/school` }))
