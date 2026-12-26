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

async function fromHub(msg, tab) {
  if (msg.what === 'read' && HOMES[msg.system]) {
    // The page is opened only once the request is on record, or it would ask too early
    const opened = await chrome.tabs.create({ url: 'about:blank', openerTabId: tab.id })
    await chrome.storage.session.set({ [msg.system]: { at: Date.now(), tab: opened.id, hub: tab.id } })
    await chrome.tabs.update(opened.id, { url: HOMES[msg.system]() })
  }
  if (msg.what === 'forget') await chrome.storage.local.clear()
  return chrome.storage.local.get(Object.keys(HOMES))
}

chrome.runtime.onMessage.addListener((msg, sender, reply) => {
  const { origin, hostname } = new URL(sender.url)
  // A school page can only bring data, and only Monash Hub can take it out
  const answer = msg.from === 'school' && SYSTEMS[hostname]
    ? fromSchool(SYSTEMS[hostname], msg, sender.tab)
    : msg.from === 'hub' && origin === HUB ? fromHub(msg, sender.tab) : Promise.resolve(null)
  answer.then(reply, () => reply(null))
  return true
})
