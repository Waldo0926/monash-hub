// Says what will be read before anything is, and passes the answer on.
for (const el of document.querySelectorAll('[data-text]')) el.textContent = chrome.i18n.getMessage(el.dataset.text)
document.title = chrome.i18n.getMessage('title')
document.documentElement.lang = chrome.i18n.getUILanguage()

const query = new URLSearchParams(location.search)
const answer = agreed => chrome.runtime.sendMessage({ agreed, system: query.get('system'), hub: Number(query.get('hub')) })
document.getElementById('agree').addEventListener('click', () => answer(true))
document.getElementById('no').addEventListener('click', () => answer(false))
