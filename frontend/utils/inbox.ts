// Questions passed on to the owner and the replies to them, kept in this browser.
const KEY = 'monashhub.assistant.inbox'
// The bot keeps replies for 30 days.
const KEEP_SECONDS = 30 * 24 * 60 * 60

export interface InboxLine { at: number; text: string }
export interface Inbox { asked: InboxLine[]; replies: InboxLine[]; seen: number }

export function emptyInbox(): Inbox {
  return { asked: [], replies: [], seen: 0 }
}

export function readInbox(now = Date.now() / 1000): Inbox {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || 'null')
    if (!saved || !Array.isArray(saved.asked) || !Array.isArray(saved.replies)) return emptyInbox()
    const recent = (line: InboxLine) => now - line.at < KEEP_SECONDS
    return { asked: saved.asked.filter(recent), replies: saved.replies.filter(recent), seen: Number(saved.seen) || 0 }
  } catch {
    return emptyInbox()
  }
}

export function writeInbox(inbox: Inbox) {
  try {
    localStorage.setItem(KEY, JSON.stringify(inbox))
  } catch {
    // Full or blocked storage: the replies are fetched again next time.
  }
}

export function latestReply(inbox: Inbox): number {
  return inbox.replies.reduce((max, line) => Math.max(max, line.at), 0)
}

export function unreadCount(inbox: Inbox): number {
  return inbox.replies.filter(line => line.at > inbox.seen).length
}

/** Questions and replies in the order they were written. */
export function inboxThread(inbox: Inbox): (InboxLine & { mine: boolean })[] {
  return [
    ...inbox.asked.map(line => ({ ...line, mine: true })),
    ...inbox.replies.map(line => ({ ...line, mine: false }))
  ].sort((a, b) => a.at - b.at)
}
