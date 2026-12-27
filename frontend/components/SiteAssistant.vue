<script setup lang="ts">
/**
 * The floating 提问 button and the chat panel it opens.
 *
 * The button stays in the bottom right corner of every page while the page
 * scrolls, because readers did not notice the one in the header. The header
 * button and links on some pages open the same panel (OPEN_ASSISTANT).
 *
 * It is the same router as the search page (POST /v1/ask), drawn as a
 * conversation so a student can ask from wherever they are without losing the
 * page. The same question also goes to the 马莫百科 WeChat bot through
 * /v1/assistant/bot, which knows what the owner has taught it, the 马莫百科
 * posts, and can quote sentences from official pages. Its reply is shown
 * apart, under its own name. When neither has an answer the reader is sent
 * to the 公众号, where the owner can answer them later.
 *
 * On top of the router's answer it adds the site's own tools and the 马莫百科
 * posts the question names (utils/assistant.ts), the student posts the router
 * found, and a way on when nothing matched.
 *
 * A question nothing answers is passed to the owner. Those questions and the
 * owner's replies are kept in localStorage and shown above the chat, and the
 * button carries a red dot while a reply has not been seen.
 *
 * The chat is kept in sessionStorage so it survives a page change and a
 * reload, and is gone when the tab closes. Nothing is sent anywhere except the
 * question itself and a random id for this browser, which the bot uses to
 * tell readers apart and to find their replies.
 */
import { MAMO_ACCOUNT, MAMO_POSTS, type MamoPost } from '~/data/mamo'
import { OPEN_ASSISTANT, matchMamo, matchTools, type SiteTool } from '~/utils/assistant'
import { emptyInbox, inboxThread, latestReply, readInbox, unreadCount, writeInbox } from '~/utils/inbox'

interface Turn {
  id: number
  question: string
  state: 'loading' | 'done' | 'error'
  answer: any
  tools: SiteTool[]
  mamo: MamoPost[]
  bot: { available: boolean; route: string | null; reply: string | null } | null
  error: string
}

const STORAGE_KEY = 'monashhub.assistant.v1'
const VISITOR_KEY = 'monashhub.assistant.visitor'
const MAX_TURNS = 12
const MOVA = 'https://www.monash.edu.my/student-services/connect?chatbot=open'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const route = useRoute()
const { year } = useHandbookYear()

const open = ref(false)
const draft = ref('')
const turns = ref<Turn[]>([])
const input = ref<HTMLTextAreaElement | null>(null)
const log = ref<HTMLElement | null>(null)
let nextId = 1

// Asked on a unit page, "is there an exam?" is about that unit.
const unitCode = computed(() => {
  if (!route.path.startsWith('/units/')) return null
  const code = String(route.params.code || '').toUpperCase()
  return /^[A-Z]{3}\d{4}$/.test(code) ? code : null
})

const inbox = ref(emptyInbox())
// A forwarded question is shown in one place: in the chat until a reply comes,
// then above it with the reply.
const answeredSince = (question: string) => {
  const line = inbox.value.asked.findLast(item => item.text === question)
  return !!line && latestReply(inbox.value) > line.at
}
const forwardedTurn = (turn: Turn) => turn.bot?.route === 'forwarded'
const shownTurns = computed(() =>
  turns.value.filter(turn => !forwardedTurn(turn) || !answeredSince(turn.question)))
const thread = computed(() => {
  const inChat = new Set(shownTurns.value.filter(forwardedTurn).map(turn => turn.question))
  return inboxThread(inbox.value).filter(line => !line.mine || !inChat.has(line.text))
})
const unread = computed(() => unreadCount(inbox.value))
const inboxBox = ref<HTMLElement | null>(null)

function markSeen() {
  if (!unread.value) return
  inbox.value.seen = latestReply(inbox.value)
  writeInbox(inbox.value)
}

/** Only a browser that has had a question passed on has anything to fetch. */
async function refreshReplies() {
  if (!inbox.value.asked.length) return
  try {
    const found = await apiFetch<any>('/v1/assistant/replies', { method: 'POST', body: { visitor: visitorId() } })
    if (!found.available) return
    const before = inbox.value.replies.length
    inbox.value.replies = found.replies
    writeInbox(inbox.value)
    if (open.value && found.replies.length > before) {
      scrollToInbox()
      markSeen()
    }
  } catch {
    // Offline or the bot is away: what is already stored stays on screen.
  }
}

function scrollToInbox() {
  nextTick(() => {
    const bubbles = inboxBox.value?.querySelectorAll<HTMLElement>('.bubble--bot')
    const last = bubbles?.[bubbles.length - 1]
    if (log.value && last) log.value.scrollTop = last.offsetTop - log.value.offsetTop - 12
  })
}

const busy = computed(() => turns.value.some(turn => turn.state === 'loading'))

const starters = computed(() => unitCode.value
  ? [
      $t('unit.suggestExam', { code: unitCode.value }),
      $t('unit.suggestPrereq', { code: unitCode.value }),
      $t('unit.suggestMalaysia', { code: unitCode.value })
    ]
  : [1, 2, 3, 4].map(n => $t(`assistant.starter${n}`)))

function restore() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || '[]')
    if (Array.isArray(saved)) {
      turns.value = saved.filter((turn: Turn) => turn && turn.state !== 'loading').slice(-MAX_TURNS)
      nextId = turns.value.reduce((max, turn) => Math.max(max, turn.id), 0) + 1
    }
  } catch {
    turns.value = []
  }
}

function persist() {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(turns.value.filter(turn => turn.state !== 'loading')))
  } catch {
    // Private windows and full storage: the chat still works, it just will not
    // be there after a reload.
  }
}

function scrollDown() {
  nextTick(() => {
    if (log.value) log.value.scrollTop = log.value.scrollHeight
  })
}

/** An answer can be longer than the panel, so it is read from its question down. */
function scrollToLatest() {
  nextTick(() => {
    const questions = log.value?.querySelectorAll<HTMLElement>(':scope > .bubble--me')
    const last = questions?.[questions.length - 1]
    if (log.value && last) log.value.scrollTop = last.offsetTop - log.value.offsetTop - 12
  })
}

// Set after 转人工: what is sent next goes to the author and nothing is looked up.
const handoff = ref(false)

function startHandoff(question = turns.value[turns.value.length - 1]?.question ?? '') {
  handoff.value = true
  draft.value = /人工|真人/.test(question) ? '' : question
  nextTick(() => input.value?.focus())
}

async function ask(text?: string) {
  const question = (text ?? draft.value).trim().slice(0, 500)
  if (!question || busy.value) return
  draft.value = ''
  const toAuthor = handoff.value
  handoff.value = false

  turns.value.push({
    id: nextId++, question, state: 'loading', answer: null, tools: [], mamo: [], bot: null, error: ''
  })
  if (turns.value.length > MAX_TURNS) turns.value.splice(0, turns.value.length - MAX_TURNS)
  // The reactive copy, so the changes below reach the template.
  const turn = turns.value[turns.value.length - 1]!
  scrollDown()

  const body: Record<string, unknown> = { query: question }
  if (unitCode.value) body.unit_code = unitCode.value
  if (year.value) body.year = year.value

  // The router is quick, so the bot waits for it: a question goes to the owner
  // only when this site has no answer of its own. A bot that is down or slow
  // only means its part is missing.
  const routed: Promise<any> = toAuthor
    ? Promise.resolve(null)
    : apiFetch<any>(`/v1/ask?locale=${locale.value}`, { method: 'POST', body })
  const visitor = visitorId()
  const asked = routed.then(found => apiFetch<any>('/v1/assistant/bot', {
    method: 'POST',
    body: {
      query: question,
      visitor,
      human: toAuthor,
      forward: visitor !== 'no-storage' && found?.answer_type === 'community_fallback' && !matchTools(question).length
    }
  }))
  const [router, bot] = await Promise.allSettled([routed, asked])
  const failed = router.status === 'rejected' ? router : toAuthor && bot.status === 'rejected' ? bot : null
  if (!failed && router.status === 'fulfilled') {
    turn.answer = router.value
    turn.tools = toAuthor ? [] : matchTools(question)
    turn.mamo = toAuthor ? [] : matchMamo(question, MAMO_POSTS)
    turn.bot = bot.status === 'fulfilled' ? bot.value : null
    turn.state = 'done'
    if (turn.bot?.route === 'human') handoff.value = true
    if (turn.bot?.route === 'forwarded') {
      inbox.value.asked.push({ at: Date.now() / 1000, text: question })
      writeInbox(inbox.value)
    }
  } else {
    turn.error = apiErrorMessage((failed as PromiseRejectedResult).reason, $t)
    turn.state = 'error'
  }
  persist()
  scrollToLatest()
}

function retry(turn: Turn) {
  turns.value = turns.value.filter(item => item.id !== turn.id)
  ask(turn.question)
}

function clear() {
  turns.value = []
  persist()
  input.value?.focus()
}

/** The router's own card is worth drawing unless all it says is "nothing found". */
function routerAnswered(turn: Turn) {
  return !!turn.answer && turn.answer.answer_type !== 'community_fallback'
}

// For when the bot is not there to tell: a greeting or "who are you" is not a
// search, and searching for it only says nothing was found.
const SMALL_TALK = /^(你好|您好|嗨|哈喽|在吗|hi|hello|hey|你是谁|你是什么|你能做什么|你能干什么|你会什么|你可以做什么|who are you|what can you do)[\s!！?？。.~]*$/i

/** Small talk: answered with an introduction or a short line, nothing searched. */
function smallTalk(turn: Turn): 'intro' | 'chat' | null {
  if (turn.bot?.route === 'intro') return 'intro'
  if (turn.bot?.route === 'chat' && turn.bot.reply) return 'chat'
  if (!turn.bot?.available && SMALL_TALK.test(turn.question.trim())) return 'intro'
  return null
}

/**
 * The bot's own answer, when it has one this page does not already show. A
 * reply that came from Monash Hub alone repeats the card above it.
 */
function botReply(turn: Turn): string | null {
  const bot = turn.bot
  if (!bot?.reply || bot.route === 'hub') return null
  return bot.reply
}

function foundNothing(turn: Turn) {
  return !routerAnswered(turn) && !botReply(turn) && !turn.tools.length && !turn.mamo.length &&
    !turn.answer?.related_community?.length
}

/** Plain text with its links made clickable, a line at a time. */
function linked(text: string): { text: string; href?: string }[] {
  return text.split(/(https?:\/\/[^\s，。）)]+)/).filter(Boolean).map(part =>
    /^https?:\/\//.test(part) ? { text: part, href: part } : { text: part })
}

function visitorId(): string {
  try {
    const saved = localStorage.getItem(VISITOR_KEY)
    if (saved) return saved
    const made = typeof crypto !== 'undefined' && 'randomUUID' in crypto
      ? crypto.randomUUID()
      : Array.from({ length: 4 }, () => Math.random().toString(16).slice(2, 10)).join('-')
    localStorage.setItem(VISITOR_KEY, made)
    return made
  } catch {
    return 'no-storage'
  }
}

const copiedName = ref(false)
async function copyAccountName() {
  try {
    await navigator.clipboard.writeText(MAMO_ACCOUNT.name)
    copiedName.value = true
    setTimeout(() => { copiedName.value = false }, 2000)
  } catch {
    copiedName.value = false
  }
}

const copiedId = ref(false)
async function copyWechatId() {
  try {
    await navigator.clipboard.writeText(MAMO_ACCOUNT.wechatId)
    copiedId.value = true
    setTimeout(() => { copiedId.value = false }, 2000)
  } catch {
    copiedId.value = false
  }
}

function onKeydown(event: KeyboardEvent) {
  // Enter sends, Shift+Enter is a new line. A Chinese or Japanese IME uses
  // Enter to pick a word, and that press must not send half a question.
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault()
    ask()
  }
}

const isPhone = () => import.meta.client && window.matchMedia('(max-width: 700px)').matches
let previousBodyOverflow = ''
// Whatever was focused when the panel opened gets the focus back.
let opener: HTMLElement | null = null

async function show() {
  if (!open.value) opener = document.activeElement as HTMLElement | null
  open.value = true
  await nextTick()
  input.value?.focus()
  await refreshReplies()
  if (unread.value) {
    scrollToInbox()
    markSeen()
  } else {
    scrollToLatest()
  }
}

function hide(restoreFocus = true) {
  if (!open.value) return
  open.value = false
  if (restoreFocus) nextTick(() => opener?.focus())
}

watch(open, (value) => {
  if (!import.meta.client) return
  // Full screen on a phone, so the page underneath must not scroll with it.
  if (value && isPhone()) {
    previousBodyOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
  } else if (!value) {
    document.body.style.overflow = previousBodyOverflow
  }
})

// A link followed from the chat on a phone has to show its page. On a wider
// screen the panel sits beside the page and can stay.
watch(() => route.fullPath, () => {
  if (isPhone()) hide(false)
})

const openFromPage = () => { show() }
let poll: ReturnType<typeof setInterval> | undefined
onMounted(() => {
  restore()
  inbox.value = readInbox()
  refreshReplies()
  poll = setInterval(() => {
    if (open.value && document.visibilityState === 'visible') refreshReplies()
  }, 60_000)
  window.addEventListener(OPEN_ASSISTANT, openFromPage)
})
onBeforeUnmount(() => {
  clearInterval(poll)
  if (import.meta.client) window.removeEventListener(OPEN_ASSISTANT, openFromPage)
  if (import.meta.client) document.body.style.overflow = previousBodyOverflow
})
</script>

<template>
  <button
    v-show="!open"
    type="button"
    class="ask-fab press"
    :aria-label="unread ? $t('assistant.fabReply') : $t('assistant.open')"
    aria-haspopup="dialog"
    @click="show"
  >
    <PlanIcon name="chat" :size="20" />
    <span>{{ $t('assistant.fab') }}</span>
    <span v-if="unread" class="fab-dot" aria-hidden="true" />
  </button>
  <div v-if="open" class="assistant">
    <section
      id="site-assistant"
      class="panel"
      role="dialog"
      :aria-label="$t('assistant.title')"
      @keydown.esc="hide()"
    >
      <header class="panel-head">
        <span class="mark" aria-hidden="true"><PlanIcon name="chat" :size="18" /></span>
        <div class="head-text">
          <h2>{{ $t('assistant.title') }}</h2>
          <p class="tiny">{{ $t('assistant.subtitle') }}</p>
        </div>
        <button
          v-if="turns.length"
          type="button"
          class="icon-btn"
          :aria-label="$t('assistant.clear')"
          :title="$t('assistant.clear')"
          @click="clear"
        ><PlanIcon name="trash" :size="18" /></button>
        <button
          type="button"
          class="icon-btn"
          :aria-label="$t('assistant.close')"
          :title="$t('assistant.close')"
          @click="hide()"
        ><PlanIcon name="close" :size="18" /></button>
      </header>

      <div ref="log" class="log" aria-live="polite">
        <div class="bubble bubble--bot">
          <p>{{ unitCode ? $t('assistant.greetingUnit', { code: unitCode }) : $t('assistant.greeting') }}</p>
          <p v-if="!turns.length" class="tiny muted starters-label">{{ $t('assistant.starters') }}</p>
          <div v-if="!turns.length" class="chips">
            <button
              v-for="starter in starters"
              :key="starter"
              type="button"
              class="chip-btn"
              @click="ask(starter)"
            >{{ starter }}</button>
          </div>
        </div>

        <div v-if="thread.length" ref="inboxBox" class="inbox">
          <p class="tiny muted section-label">{{ $t('assistant.inbox') }}</p>
          <p
            v-for="item in thread"
            :key="`${item.mine}-${item.at}`"
            class="bubble"
            :class="item.mine ? 'bubble--me' : 'bubble--bot inbox-reply'"
          >
            <template v-for="(part, n) in linked(item.text)" :key="n">
              <a v-if="part.href" :href="part.href" rel="noopener external" target="_blank">{{ part.text }}</a>
              <template v-else>{{ part.text }}</template>
            </template>
          </p>
        </div>

        <template v-for="turn in shownTurns" :key="turn.id">
          <p class="bubble bubble--me">{{ turn.question }}</p>

          <div v-if="turn.state === 'loading'" class="bubble bubble--bot thinking">
            <PlanIcon name="spinner" :size="16" />
            <span>{{ $t('assistant.thinking') }}</span>
          </div>

          <div v-else-if="turn.state === 'error'" class="bubble bubble--bot error" role="alert">
            <p>{{ turn.error }}</p>
            <button type="button" class="btn btn--small" @click="retry(turn)">{{ $t('assistant.retry') }}</button>
          </div>

          <div v-else-if="smallTalk(turn)" class="bubble bubble--bot">
            <p>{{ smallTalk(turn) === 'intro' ? $t('assistant.intro') : turn.bot?.reply }}</p>
          </div>

          <div v-else-if="turn.bot?.route === 'forwarded'" class="bubble bubble--bot forwarded">
            <p>{{ $t('assistant.forwarded') }}</p>
            <p>{{ $t('assistant.addWechat', { id: MAMO_ACCOUNT.wechatId }) }}</p>
            <p class="wechat-id">
              <strong>{{ MAMO_ACCOUNT.wechatId }}</strong>
              <button type="button" class="chip-btn" @click="copyWechatId">
                {{ copiedId ? $t('mamo.copied') : $t('mamo.copy') }}
              </button>
            </p>
          </div>

          <div v-else-if="turn.bot?.route === 'human'" class="bubble bubble--bot">
            <p>{{ $t('assistant.handoffAsk') }}</p>
          </div>

          <div v-else class="reply">
            <div v-if="turn.tools.length" class="tools">
              <p class="tiny muted section-label">{{ $t('assistant.tools') }}</p>
              <NuxtLink v-for="tool in turn.tools" :key="tool.id" :to="tool.to" class="tool">
                <span class="tool-text">
                  <strong>{{ $t(`assistant.tool.${tool.id}`) }}</strong>
                  <span class="tiny muted">{{ $t(`assistant.tool.${tool.id}.desc`) }}</span>
                </span>
                <PlanIcon name="chevron" :size="16" />
              </NuxtLink>
            </div>

            <div v-if="botReply(turn)" class="bubble bubble--bot bot-reply">
              <p class="tiny muted section-label">{{ $t('assistant.botLabel') }}</p>
              <p class="bot-text">
                <template v-for="(part, n) in linked(botReply(turn)!)" :key="n">
                  <a v-if="part.href" :href="part.href" rel="noopener external" target="_blank">{{ part.text }}</a>
                  <template v-else>{{ part.text }}</template>
                </template>
              </p>
            </div>

            <AnswerBlocks
              v-if="routerAnswered(turn)"
              class="answer-card"
              :answer="turn.answer"
              :on-ask="ask"
            />

            <div v-if="turn.mamo.length" class="tools">
              <p class="tiny muted section-label">{{ $t('assistant.mamo') }}</p>
              <a
                v-for="post in turn.mamo"
                :key="post.url"
                :href="post.url"
                class="tool"
                rel="noopener external"
                target="_blank"
              >
                <span class="tool-text">
                  <strong>{{ post.title.replace(/^马莫百科\s*[｜|]\s*/, '') }}</strong>
                  <span v-if="post.summary" class="tiny muted">{{ post.summary }}</span>
                </span>
                <PlanIcon name="external" :size="16" />
              </a>
            </div>

            <div v-if="turn.answer?.related_community?.length" class="tools">
              <p class="tiny muted section-label">
                {{ $t('assistant.community') }} <SourceBadge kind="community" />
              </p>
              <NuxtLink
                v-for="post in turn.answer.related_community.slice(0, 3)"
                :key="post.id"
                :to="`/community/post/${post.id}`"
                class="tool"
              >
                <span class="tool-text">
                  <strong>{{ post.title }}</strong>
                  <span class="tiny muted">
                    {{ post.answer_count === 1 ? $t('assistant.answersOne') : $t('assistant.answers', { count: post.answer_count }) }}
                  </span>
                </span>
                <PlanIcon name="chevron" :size="16" />
              </NuxtLink>
            </div>

            <div v-if="foundNothing(turn)" class="bubble bubble--bot wechat">
              <p>{{ $t('assistant.wechatBody') }}</p>
              <div class="wechat-follow">
                <img src="/img/mamo/qr-official-account.png" :alt="$t('mamo.accountQrAlt')" width="96" height="96" loading="lazy">
                <div>
                  <p class="wechat-name">
                    <span>{{ MAMO_ACCOUNT.name }}</span>
                    <button type="button" class="chip-btn" @click="copyAccountName">
                      {{ copiedName ? $t('mamo.copied') : $t('mamo.copy') }}
                    </button>
                  </p>
                  <p class="tiny muted">{{ $t('home.mamo.scanDesktop') }}</p>
                </div>
              </div>
            </div>

            <div class="way-on">
              <button type="button" class="chip-btn" @click="startHandoff(turn.question)">{{ $t('assistant.notSolved') }}</button>
              <NuxtLink :to="{ path: '/search', query: { q: turn.question } }" class="tiny">
                {{ $t('assistant.allResults') }}
              </NuxtLink>
              <NuxtLink v-if="!foundNothing(turn)" to="/mamo#follow" class="tiny">{{ $t('assistant.wechatMore') }}</NuxtLink>
              <template v-if="!routerAnswered(turn) && !botReply(turn)">
                <NuxtLink to="/community" class="tiny">{{ $t('units.askCommunity') }}</NuxtLink>
                <a :href="MOVA" class="tiny" rel="noopener external" target="_blank">{{ $t('assistant.askMova') }}</a>
              </template>
            </div>
          </div>
        </template>
      </div>

      <div class="handoff-bar">
        <template v-if="handoff">
          <p class="tiny">{{ $t('assistant.handoffHint') }}</p>
          <button type="button" class="chip-btn" @click="handoff = false">{{ $t('assistant.cancel') }}</button>
        </template>
        <button v-else type="button" class="chip-btn" @click="startHandoff()">{{ $t('assistant.handoff') }}</button>
      </div>

      <form class="composer" @submit.prevent="ask()">
        <label for="site-assistant-input" class="sr-only">{{ $t('assistant.placeholder') }}</label>
        <textarea
          id="site-assistant-input"
          ref="input"
          v-model="draft"
          rows="1"
          maxlength="500"
          :placeholder="handoff ? $t('assistant.handoffPlaceholder') : $t('assistant.placeholder')"
          enterkeyhint="send"
          @keydown="onKeydown"
        />
        <button
          type="submit"
          class="send"
          :disabled="!draft.trim() || busy"
          :aria-label="$t('assistant.send')"
          :title="$t('assistant.send')"
        ><PlanIcon name="send" :size="18" /></button>
      </form>
    </section>
  </div>
</template>

<style scoped>
.bot-text { margin: 0; white-space: pre-line; overflow-wrap: anywhere; }
.bot-text a { color: var(--brand); }
.wechat p { margin: 0 0 var(--s2); }
.handoff-bar { display: flex; align-items: center; justify-content: space-between; gap: var(--s2); padding: var(--s2) var(--s3) 0; background: var(--surface); border-top: 1px solid var(--border); }
.handoff-bar p { margin: 0; }
.wechat-id { display: flex; align-items: center; gap: var(--s2); }
.inbox { display: flex; flex-direction: column; gap: var(--s2); }
.inbox-reply { white-space: pre-line; overflow-wrap: anywhere; }
.inbox-reply a { color: var(--brand); }
.fab-dot {
  position: absolute;
  top: 4px;
  right: 6px;
  width: 12px;
  height: 12px;
  border: 2px solid var(--bg);
  border-radius: 50%;
  background: var(--danger);
}
.wechat-follow { display: flex; align-items: center; gap: var(--s3); margin-top: var(--s2); }
.wechat-follow img { flex: none; padding: 4px; border: 1px solid var(--border); border-radius: 8px; background: var(--qr-bg); }
.wechat-name { display: flex; align-items: center; gap: var(--s2); font-weight: 600; }

/* Under the phone tab bar and its tools sheet (30 and 40), so an open sheet
   or drawer covers it. */
.ask-fab {
  position: fixed;
  right: max(var(--s5), env(safe-area-inset-right));
  bottom: calc(var(--tabbar-h) + var(--s5));
  z-index: 29;
  display: inline-flex;
  align-items: center;
  gap: var(--s2);
  min-height: 52px;
  padding: 0 var(--s5) 0 var(--s4);
  border: 0;
  border-radius: var(--radius-pill);
  background: var(--ink);
  color: var(--text-inverse);
  font: 600 1rem var(--font);
  white-space: nowrap;
  box-shadow: 0 10px 28px -8px rgba(12, 27, 42, 0.5);
  cursor: pointer;
}
.ask-fab:hover { background: var(--ink-700); }
.ask-fab:focus-visible { outline: 2px solid var(--brand); outline-offset: 3px; }

/* Above the page and the phone tab bar (z-index 30), below dialogs (50). */
.assistant { position: fixed; right: var(--s5); bottom: var(--s5); z-index: 42; }

.panel {
  display: flex;
  flex-direction: column;
  width: min(420px, calc(100vw - 2 * var(--s5)));
  height: min(640px, calc(100dvh - var(--header-h) - 2 * var(--s5)));
  border: 1px solid var(--border);
  border-radius: var(--radius-block);
  background: var(--bg);
  box-shadow: 0 24px 60px -20px rgba(12, 27, 42, 0.45);
  overflow: hidden;
}

.panel-head {
  display: flex;
  align-items: center;
  gap: var(--s3);
  padding: var(--s3) var(--s3) var(--s3) var(--s4);
  border-bottom: 1px solid var(--border);
  background: var(--surface);
}
.mark {
  display: grid;
  place-items: center;
  flex: none;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--ink);
  color: var(--text-inverse);
}
.head-text { flex: 1; min-width: 0; }
.head-text h2 { margin: 0; font-size: 1rem; font-family: var(--font); }
.head-text p { margin: 0; color: var(--muted); line-height: 1.35; }
.icon-btn {
  display: grid;
  place-items: center;
  flex: none;
  width: 40px;
  height: 40px;
  border: 0;
  border-radius: 10px;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}
.icon-btn:hover { background: var(--surface-2); color: var(--text); }

.log {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--s3);
  padding: var(--s4);
  overflow-y: auto;
  overscroll-behavior: contain;
}

.bubble {
  max-width: 92%;
  margin: 0;
  padding: var(--s3) var(--s4);
  border-radius: 16px;
  font-size: 0.92rem;
  line-height: 1.5;
}
.bubble p { margin: 0; }
.bubble p + p, .bubble p + .chips { margin-top: var(--s2); }
.bubble--bot { align-self: flex-start; background: var(--surface); border: 1px solid var(--border); border-bottom-left-radius: 6px; }
.bubble--me {
  align-self: flex-end;
  background: var(--ink);
  color: var(--text-inverse);
  border-bottom-right-radius: 6px;
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.starters-label { margin-top: var(--s3) !important; }
.thinking { display: inline-flex; align-items: center; gap: var(--s2); color: var(--muted); }
.error { border-color: var(--danger); background: var(--danger-bg); color: var(--danger); }
.error .btn { margin-top: var(--s2); }

.reply { display: grid; gap: var(--s3); }
.section-label { display: flex; align-items: center; gap: var(--s2); margin: 0; }
.tools { display: grid; gap: var(--s2); }
.tool {
  display: flex;
  align-items: center;
  gap: var(--s3);
  padding: var(--s3);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface);
  color: var(--text);
  font-size: 0.9rem;
}
.tool:hover { text-decoration: none; border-color: var(--border-strong); background: var(--surface-2); }
.tool-text { display: grid; gap: 2px; flex: 1; min-width: 0; line-height: 1.35; }
.tool-text strong { font-weight: 600; overflow-wrap: anywhere; }
.tool :deep(.icon) { flex: none; color: var(--muted); }

/* The router's answer card, sized for a narrow panel. */
.reply .answer-card { padding: var(--s4); border-radius: 12px; box-shadow: none; }
.answer-card :deep(h2) { font-size: 1rem; font-family: var(--font); }
.answer-card :deep(.verdict), .answer-card :deep(.caveat) { font-size: 0.88rem; }
.answer-card :deep(table) { font-size: 0.82rem; }

.chips { display: flex; flex-wrap: wrap; gap: var(--s2); }
.chip-btn {
  min-height: 36px;
  padding: 6px 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  background: var(--surface);
  color: inherit;
  font: inherit;
  font-size: 0.84rem;
  text-align: left;
  cursor: pointer;
}
.chip-btn:hover { background: var(--surface-2); }

.way-on { display: flex; flex-wrap: wrap; gap: var(--s2) var(--s4); padding: 0 var(--s1); }

.composer {
  display: flex;
  align-items: flex-end;
  gap: var(--s2);
  padding: var(--s3);
  background: var(--surface);
}
.composer textarea {
  flex: 1;
  min-height: 44px;
  max-height: 120px;
  padding: 11px var(--s4);
  border: 1px solid var(--border-strong);
  border-radius: 22px;
  background: var(--bg);
  color: var(--text);
  font: inherit;
  font-size: 0.95rem;
  line-height: 1.4;
  resize: none;
  field-sizing: content;
}
.composer textarea:focus { outline: none; border-color: var(--blue); box-shadow: 0 0 0 3px var(--blue-50); }
.send {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 50%;
  background: var(--ink);
  color: var(--text-inverse);
  cursor: pointer;
}
.send:disabled { background: var(--border-strong); cursor: default; }

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

/* The margin beside the page is narrower than the pill here, so it becomes a
   small round button and covers less of what is under it. */
@media (max-width: 1360px) {
  .ask-fab {
    flex-direction: column;
    justify-content: center;
    gap: 1px;
    width: 62px;
    height: 62px;
    padding: 0;
    border-radius: 50%;
    font-size: 0.75rem;
    line-height: 1.3;
  }
}

/* A phone gets the whole screen, or the answer has no room. */
@media (max-width: 700px) {
  /* In one row with the tab bar, which leaves this space free. */
  .ask-fab { right: 12px; bottom: calc(14px + env(safe-area-inset-bottom)); width: 66px; height: 66px; }
  .assistant { inset: 0; }
  .panel {
    width: 100%;
    height: 100dvh;
    border: 0;
    border-radius: 0;
    padding-bottom: env(safe-area-inset-bottom);
  }
}
</style>

<style>
/* The calculator's summary bar (pages/marks.vue) sits in the same corner on a
   narrow window without the tab bar, so the button moves above it then. */
@media (min-width: 701px) and (max-width: 760px) {
  body:has(.dock) .ask-fab { bottom: 82px; }
}
@media print {
  .ask-fab { display: none; }
}
</style>
