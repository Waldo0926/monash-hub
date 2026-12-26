// Shared by the three readers. They run only on pages behind the school's
// sign-in, and only when the reader has just asked for it on Monash Hub.
const text = el => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '')
const wait = ms => new Promise(done => setTimeout(done, ms))

async function readPage(read) {
  if (!(await chrome.runtime.sendMessage({ from: 'school', what: 'wanted' }))) return
  try {
    // The school's server answers with its own error page while it is down
    if (/^5\d\d\b/.test(document.title)) throw new Error('down')
    const data = await read()
    // null: this is still a sign-in page, so wait for the next one
    if (data) await chrome.runtime.sendMessage({ from: 'school', what: 'done', data })
  } catch {
    await chrome.runtime.sendMessage({ from: 'school', what: 'failed' })
  }
}
