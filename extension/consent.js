// Says what will be read before anything is, and passes the answer on.
for (const el of document.querySelectorAll('[data-text]')) el.textContent = chrome.i18n.getMessage(el.dataset.text)
document.title = chrome.i18n.getMessage('title')
document.documentElement.lang = chrome.i18n.getUILanguage()

const query = new URLSearchParams(location.search)
const system = query.get('system')
const extra = { attend: 'https://attendance.monash.edu.my/*', ontrack: 'https://ontrack.infotech.monash.edu/*' }[system]
for (const el of document.querySelectorAll('[data-for]')) el.hidden = !el.dataset.for.split(' ').includes(extra ? system : 'basic')
const answer = agreed => chrome.runtime.sendMessage({ agreed, system, hub: Number(query.get('hub')) })
document.getElementById('agree').addEventListener('click', async () => {
  // The browser asks here for the site itself. No there means no.
  answer(!extra || await chrome.permissions.request({ origins: [extra] }))
})
document.getElementById('no').addEventListener('click', () => answer(false))
