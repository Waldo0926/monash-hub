// Passes messages between the Monash Hub page and the extension.
const post = message => window.postMessage(message, location.origin)
const ask = async (what, system) => {
  const data = await chrome.runtime.sendMessage({ from: 'hub', what, system })
  if (data) post({ mhSchool: 'data', data })
}

window.addEventListener('message', event => {
  if (event.source !== window || event.origin !== location.origin || event.data?.mhSchool !== 'ask') return
  void ask(event.data.what, event.data.system)
})
// Something new was read in another tab. Only changes to the saved copy count.
chrome.storage.onChanged.addListener((_, area) => { if (area === 'local') void ask('data') })
post({ mhSchool: 'here' })
