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
  /** Sent with 转人工: it goes to the author and nothing is looked up. */
  toAuthor?: boolean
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
    const bubbles = inboxBox.value?.querySelectorAll<HTMLElement>('.inbox-reply')
    const last = bubbles?.[bubbles.length - 1]
    // From the question it answers, so both are on screen.
    const from = last?.previousElementSibling?.matches('.bubble--me') ? last.previousElementSibling as HTMLElement : last
    if (log.value && from) log.value.scrollTop = from.offsetTop - log.value.offsetTop - 44
  })
}

const busy = computed(() => turns.value.some(turn => turn.state === 'loading'))

const starters = computed(() => unitCode.value
  ? [
      { text: $t('unit.suggestExam', { code: unitCode.value }), icon: 'page' },
      { text: $t('unit.suggestPrereq', { code: unitCode.value }), icon: 'tree' },
      { text: $t('unit.suggestMalaysia', { code: unitCode.value }), icon: 'pin' }
    ]
  : ['calendar', 'percent', 'pin', 'columns'].map((icon, n) => ({ text: $t(`assistant.starter${n + 1}`), icon })))

/** Something is on the sheet: the sky shrinks to a strip above it. */
const begun = computed(() => shownTurns.value.length > 0 || thread.value.length > 0)
// The answer that came in just now moves, the ones restored from storage do not.
const freshId = ref(0)

const lines = computed(() => thread.value.map((line, n) => {
  if (line.mine) return { ...line, about: '', body: line.text }
  const { about, body } = readAuthorReply(line.text)
  const before = thread.value[n - 1]
  return { ...line, body, about: before?.mine && before.text === about ? '' : about }
}))
const dayOf = (at: number) =>
  new Date(at * 1000).toLocaleDateString(locale.value === 'zh' ? 'zh-CN' : locale.value, { month: 'short', day: 'numeric' })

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
    id: nextId++, question, state: 'loading', answer: null, tools: [], mamo: [], bot: null, error: '', toAuthor
  })
  if (turns.value.length > MAX_TURNS) turns.value.splice(0, turns.value.length - MAX_TURNS)
  // The reactive copy, so the changes below reach the template.
  const turn = turns.value[turns.value.length - 1]!
  freshId.value = turn.id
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
      forward: visitor !== 'no-storage' && !isSmallTalk(question) && found?.answer_type === 'community_fallback' && !matchTools(question).length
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
  handoff.value = !!turn.toAuthor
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

const isSmallTalk = (question: string) => SMALL_TALK.test(question.trim()) || question === $t('assistant.who')

/** Small talk: answered with an introduction or a short line, nothing searched. */
function smallTalk(turn: Turn): 'intro' | 'chat' | null {
  if (turn.bot?.route === 'intro') return 'intro'
  if (turn.bot?.route === 'chat' && turn.bot.reply) return 'chat'
  if (turn.question === $t('assistant.who')) return 'intro'
  if (!turn.bot?.available && isSmallTalk(turn.question)) return 'intro'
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
      :class="{ begun }"
      role="dialog"
      :aria-label="$t('assistant.title')"
      @keydown.esc="hide()"
    >
      <div class="sky" aria-hidden="true"><span class="stars" /><span class="cloud" /><span class="island" /></div>
      <header class="panel-head">
        <AppLogo :size="28" />
        <h2>{{ $t('assistant.title') }}</h2>
        <button
          v-if="turns.length"
          type="button"
          class="icon-btn"
          :aria-label="$t('assistant.clear')"
          :title="$t('assistant.clear')"
          @click="clear"
        ><PlanIcon name="trash" :size="19" /></button>
        <button
          type="button"
          class="icon-btn"
          :aria-label="$t('assistant.close')"
          :title="$t('assistant.close')"
          @click="hide()"
        ><PlanIcon name="close" :size="19" /></button>
      </header>

      <div ref="log" class="log" aria-live="polite">
        <div v-if="!begun" class="welcome">
          <h3>{{ $t('assistant.ask') }}</h3>
          <p>{{ unitCode ? $t('assistant.greetingUnit', { code: unitCode }) : $t('assistant.subtitle') }}</p>
          <button
            v-for="(starter, n) in starters"
            :key="starter.text"
            type="button"
            class="starter press"
            @click="ask(starter.text)"
          >
            <span class="tile" :class="`tile--${n}`"><PlanIcon :name="starter.icon" :size="21" /></span>
            <span>{{ starter.text }}</span>
            <PlanIcon name="chevron" :size="16" />
          </button>
          <button type="button" class="who" @click="ask($t('assistant.who'))">
            <AppLogo :size="22" />
            <span>{{ $t('assistant.who') }}</span>
            <PlanIcon name="chevron" :size="14" />
          </button>
          <p class="tiny muted">{{ $t('assistant.privacy') }}</p>
        </div>

        <div v-if="lines.length" ref="inboxBox" class="inbox">
          <p class="tiny muted section-label">{{ $t('assistant.inbox') }}</p>
          <template v-for="line in lines" :key="`${line.mine}-${line.at}`">
            <p v-if="line.mine" class="bubble bubble--me">{{ line.text }}</p>
            <div v-else class="letter inbox-reply" :class="{ 'letter--short': line.body.length <= 90 }">
              <p class="letter-head">
                <span class="avatar" aria-hidden="true">W</span>
                <strong>{{ $t('assistant.replied') }}</strong>
                <span class="tiny">{{ dayOf(line.at) }}</span>
              </p>
              <p v-if="line.about" class="tiny about">{{ line.about }}</p>
              <AskText :text="line.body" />
            </div>
          </template>
        </div>
        <div v-if="lines.length && !turns.length" class="more">
          <p class="tiny muted section-label">{{ $t('assistant.starters') }}</p>
          <button v-for="starter in starters" :key="starter.text" type="button" class="line" @click="ask(starter.text)">
            <span class="line-text">{{ starter.text }}</span>
            <PlanIcon name="chevron" :size="15" />
          </button>
        </div>

        <template v-for="turn in shownTurns" :key="turn.id">
          <p class="bubble bubble--me">{{ turn.question }}</p>

          <div v-if="turn.state === 'loading'" class="thinking">
            <span class="porthole" aria-hidden="true"><i /><i /></span>
            <span>{{ $t('assistant.thinking') }}</span>
          </div>

          <div v-else-if="turn.state === 'error'" class="said error" role="alert">
            <PlanIcon name="offline" :size="28" />
            <h3>{{ $t('assistant.failed') }}</h3>
            <p>{{ turn.error }}</p>
            <p class="acts">
              <button type="button" class="act act--main press" @click="retry(turn)">
                <PlanIcon name="undo" :size="17" />{{ $t('assistant.retry') }}
              </button>
            </p>
          </div>

          <div v-else-if="smallTalk(turn) === 'intro'" class="said" :class="{ fresh: turn.id === freshId }">
            <p class="letter-head"><AppLogo :size="34" /><strong>{{ $t('assistant.introTitle') }}</strong></p>
            <AskText :text="$t('assistant.intro').replace(/。(?=.)/g, '\n').replace(/\. (?=[A-Z])/g, '.\n')" />
            <p class="acts">
              <button type="button" class="act press" @click="startHandoff('')"><PlanIcon name="user" :size="17" />{{ $t('assistant.handoff') }}</button>
              <button type="button" class="act press" @click="copyWechatId">
                <PlanIcon :name="copiedId ? 'check' : 'copy'" :size="17" />{{ copiedId ? $t('mamo.copied') : MAMO_ACCOUNT.wechatId }}
              </button>
            </p>
          </div>

          <div v-else-if="turn.bot?.route === 'forwarded'" class="letter forwarded" :class="{ fresh: turn.id === freshId }">
            <h3>{{ $t('assistant.sentTitle') }}</h3>
            <ol>
              <li><PlanIcon name="check" :size="15" />{{ $t('assistant.sent') }}</li>
              <li><PlanIcon name="pen" :size="15" />{{ $t('assistant.sentWait') }}</li>
              <li><PlanIcon name="bell" :size="15" />{{ $t('assistant.sentDot') }}</li>
            </ol>
            <button type="button" class="wechat-id" :aria-label="`${$t('mamo.copy')} ${MAMO_ACCOUNT.wechatId}`" @click="copyWechatId">
              <span><span class="tiny">{{ $t('assistant.hurry') }}</span><strong>{{ MAMO_ACCOUNT.wechatId }}</strong></span>
              <span class="tiny">{{ copiedId ? $t('mamo.copied') : $t('mamo.copy') }}</span>
              <PlanIcon :name="copiedId ? 'check' : 'copy'" :size="18" />
            </button>
          </div>

          <div v-else-if="turn.bot?.route === 'human'" class="said" :class="{ fresh: turn.id === freshId }">
            <h3>{{ $t('assistant.handoffTitle') }}</h3>
            <p>{{ $t('assistant.handoffAsk') }}</p>
          </div>

          <div v-else class="reply" :class="{ fresh: turn.id === freshId }">
            <div v-if="turn.tools.length" class="group">
              <p class="tiny muted section-label">{{ $t('assistant.tools') }}</p>
              <NuxtLink v-for="tool in turn.tools" :key="tool.id" :to="tool.to" class="line">
                <span class="line-text">
                  <strong>{{ $t(`assistant.tool.${tool.id}`) }}</strong>
                  <span class="tiny muted">{{ $t(`assistant.tool.${tool.id}.desc`) }}</span>
                </span>
                <PlanIcon name="chevron" :size="15" />
              </NuxtLink>
            </div>

            <div v-if="smallTalk(turn) === 'chat' || botReply(turn)" class="bot-reply">
              <p class="tiny muted section-label">{{ $t('assistant.botLabel') }}</p>
              <AskText headline :text="botReply(turn)!" />
            </div>

            <template v-if="!smallTalk(turn)">
              <AnswerBlocks v-if="routerAnswered(turn)" chat :answer="turn.answer" :on-ask="ask" />

              <div v-if="turn.mamo.length" class="group">
                <p class="tiny muted section-label">{{ $t('assistant.mamo') }}</p>
                <a v-for="post in turn.mamo" :key="post.url" :href="post.url" class="line" rel="noopener external" target="_blank">
                  <span class="line-text">
                    <strong>{{ post.title.replace(/^马莫百科\s*[｜|]\s*/, '') }}</strong>
                    <span v-if="post.summary" class="tiny muted">{{ post.summary }}</span>
                  </span>
                  <PlanIcon name="external" :size="15" />
                </a>
              </div>

              <div v-if="turn.answer?.related_community?.length" class="group">
                <p class="tiny muted section-label">
                  {{ $t('assistant.community') }} <SourceBadge kind="community" />
                </p>
                <NuxtLink
                  v-for="post in turn.answer.related_community.slice(0, 3)"
                  :key="post.id"
                  :to="`/community/post/${post.id}`"
                  class="line"
                >
                  <span class="line-text">
                    <strong>{{ post.title }}</strong>
                    <span class="tiny muted">
                      {{ post.answer_count === 1 ? $t('assistant.answersOne') : $t('assistant.answers', { count: post.answer_count }) }}
                    </span>
                  </span>
                  <PlanIcon name="chevron" :size="15" />
                </NuxtLink>
              </div>

              <div v-if="foundNothing(turn)" class="said">
                <h3>{{ $t('assistant.unsure') }}</h3>
                <p>{{ $t('assistant.wechatBody') }}</p>
                <div class="wechat-follow">
                  <img src="/img/mamo/qr-official-account.png" :alt="$t('mamo.accountQrAlt')" width="84" height="84" loading="lazy">
                  <div>
                    <strong>{{ MAMO_ACCOUNT.name }}</strong>
                    <p class="tiny muted">{{ $t('home.mamo.scanDesktop') }}</p>
                  </div>
                  <button type="button" class="act press" @click="copyAccountName">
                    {{ copiedName ? $t('mamo.copied') : $t('mamo.copy') }}
                  </button>
                </div>
              </div>
            </template>

            <div v-if="!smallTalk(turn)" class="acts">
              <button type="button" class="act press" @click="startHandoff(turn.question)">
                <PlanIcon name="user" :size="17" />{{ $t('assistant.notSolved') }}
              </button>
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

      <div class="foot">
        <div v-if="handoff" class="handoff-bar">
          <p>{{ $t('assistant.handoffHint') }}</p>
          <button type="button" @click="handoff = false">{{ $t('assistant.cancel') }}</button>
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
          <button v-if="!handoff" type="button" class="to-author" @click="startHandoff()">{{ $t('assistant.handoff') }}</button>
          <button
            type="submit"
            class="send"
            :disabled="!draft.trim() || busy"
            :aria-label="$t('assistant.send')"
            :title="$t('assistant.send')"
          ><PlanIcon name="send" :size="20" /></button>
        </form>
      </div>
    </section>
  </div>
</template>

<style scoped>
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
  --ask-side: 20px;
  position: relative;
  display: flex;
  flex-direction: column;
  width: min(420px, calc(100vw - 2 * var(--s5)));
  height: min(660px, calc(100dvh - var(--header-h) - 2 * var(--s5)));
  border-radius: 26px;
  background: var(--bg);
  box-shadow: 0 0 0 1px var(--hover-tint), 0 30px 70px -18px rgba(12, 27, 42, 0.45);
  overflow: hidden;
}

/* The sky stays behind everything. Once a question is asked the sheet covers
   all but a strip of it, and the island moves up beside the title. */
.sky { position: absolute; inset: 0 0 auto; height: 310px; background: var(--ask-sky); pointer-events: none; }
.sky span { position: absolute; }
.stars {
  inset: 0 0 45%;
  opacity: var(--ask-stars);
  background:
    radial-gradient(1.4px 1.4px at 9% 24%, white, transparent), radial-gradient(1px 1px at 27% 12%, white, transparent),
    radial-gradient(1.6px 1.6px at 46% 30%, white, transparent), radial-gradient(1px 1px at 61% 10%, white, transparent),
    radial-gradient(1.4px 1.4px at 78% 22%, white, transparent), radial-gradient(1px 1px at 93% 40%, white, transparent);
}
.island {
  top: 34px;
  right: -14px;
  width: 200px;
  height: 200px;
  background: var(--ask-island) center / contain no-repeat;
  transition: transform 0.48s var(--ease-card);
}
.cloud { top: 50px; left: 45%; width: 52px; height: 52px; background: url('/img/ask/cloud.webp') center / contain no-repeat; opacity: var(--ask-cloud); }
.begun .island { transform: translate(-52px, -78px) scale(0.6); }
.begun .cloud { top: 8px; left: 42%; }

.panel-head { z-index: 1; display: flex; align-items: center; gap: 10px; flex: none; height: 56px; padding: 0 var(--s2) 0 var(--s4); }
.panel-head h2 { flex: 1; min-width: 0; margin: 0; font: 700 1rem/1.3 var(--font); }
.icon-btn {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 14px;
  background: transparent;
  color: var(--text);
  cursor: pointer;
}
.icon-btn:hover { background: var(--hover-tint); }

.log {
  z-index: 1;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 22px var(--ask-side) var(--s5);
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-width: thin;
}
.welcome { margin-top: -8px; }
.begun .log { margin-top: 14px; border-radius: 28px 28px 0 0; background: var(--bg); }
.log > * { flex: none; }

.welcome h3 { margin: 0; font: 800 2rem/1.2 var(--font); letter-spacing: -0.03em; }
.welcome h3 + p { max-width: 190px; min-height: 92px; margin: 6px 0 14px; color: var(--on-block); font-size: var(--text-sm); line-height: 1.55; text-wrap: balance; }
.welcome button, .line {
  display: flex;
  align-items: center;
  width: 100%;
  border: 0;
  background: none;
  color: var(--text);
  font: inherit;
  text-align: left;
  cursor: pointer;
}
.starter { gap: 14px; min-height: 55px; padding: 0; font-weight: 500; }
.starter > span:nth-child(2) { flex: 1; min-width: 0; }
.starter > :deep(.icon), .who :deep(.icon), .line :deep(.icon) { flex: none; color: var(--muted); }
.tile { display: grid; place-items: center; flex: none; width: 44px; height: 44px; border-radius: 15px; background: var(--sky); color: var(--sky-ink); }
.tile--1 { background: var(--butter); color: var(--butter-ink); }
.tile--2 { background: var(--peach); color: var(--peach-ink); }
.tile--3 { background: var(--lime); color: var(--lime-ink); }
.welcome .who { gap: var(--s2); width: fit-content; min-height: 44px; margin-top: var(--s2); padding: 0; font-size: var(--text-sm); font-weight: 600; }
.welcome > p:last-child { margin: 2px 0 0; }

.bubble { margin: 0; }
.bubble--me {
  align-self: flex-end;
  max-width: 86%;
  padding: 10px 16px;
  border-radius: 20px 20px 5px 20px;
  background: var(--ask-mine);
  color: var(--text);
  font-weight: 600;
  line-height: 1.5;
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.log > * + .bubble--me { margin-top: 14px; }

.section-label { display: flex; align-items: center; gap: var(--s2); margin: 0 0 var(--s1); }
.reply { display: grid; grid-template-columns: minmax(0, 1fr); gap: 22px; }
.said h3, .forwarded h3 { margin: 0; font: 800 1.5rem/1.3 var(--font); letter-spacing: -0.015em; }
.said p { margin: 6px 0 0; color: var(--on-block); line-height: 1.65; }
.error > :deep(.icon) { color: var(--danger); }

.line { gap: var(--s3); min-height: 48px; padding: 10px 0; border-top: 1px solid var(--border); }
.line:hover { text-decoration: none; }
.line:hover .line-text { color: var(--brand); }
.line-text { display: grid; gap: 2px; flex: 1; min-width: 0; font-size: var(--text-sm); line-height: 1.45; }
.line-text strong { font-weight: 600; overflow-wrap: anywhere; }

.acts { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2) var(--s4); }
.said .acts { gap: var(--s2); margin-top: var(--s4); }
.act {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 44px;
  padding: 0 15px;
  border: 0;
  border-radius: 13px;
  background: var(--surface-2);
  color: var(--text);
  font: 600 var(--text-sm) var(--font);
  cursor: pointer;
}
.act:hover { background: var(--surface-3); }
.act--main { background: var(--ink); color: var(--text-inverse); }
.act--main:hover { background: var(--ink-700); }

/* The question on its way to the author, and what the author wrote back. */
.inbox { display: flex; flex-direction: column; gap: var(--s4); }
.inbox .section-label { margin: 0; }
.letter { padding: 20px; border-radius: 26px; background: var(--ask-letter); }
.letter-head { display: flex; align-items: center; gap: 10px; margin: 0 0 var(--s3) !important; color: var(--text) !important; }
.letter-head strong { flex: 1; }
.avatar { display: grid; place-items: center; flex: none; width: 34px; height: 34px; border-radius: 50%; background: var(--lime-solid); color: var(--on-lime-solid); font-weight: 800; }
.about { margin: 0 0 var(--s2); color: var(--on-block); }
.letter--short :deep(.ask-text p) { color: var(--text); font-size: 1.2rem; font-weight: 600; line-height: 1.5; }
.forwarded ol { display: grid; gap: 10px; margin: var(--s3) 0 var(--s4); padding: 0; list-style: none; }
.forwarded li { display: flex; align-items: center; gap: var(--s3); color: var(--on-block); font-size: var(--text-sm); line-height: 1.45; }
.forwarded li :deep(.icon) { box-sizing: content-box; flex: none; padding: 6px; border-radius: 50%; background: var(--veil); color: var(--text); }
.forwarded li:first-child { color: var(--text); font-weight: 700; }
.forwarded li:first-child :deep(.icon) { background: var(--lime-solid); color: var(--on-lime-solid); }
.wechat-id {
  display: flex;
  align-items: center;
  gap: var(--s2);
  width: 100%;
  padding: var(--s3) 0 0;
  border: 0;
  border-top: 1px solid var(--hover-tint);
  background: none;
  color: var(--on-block);
  font: inherit;
  text-align: left;
  cursor: pointer;
}
.wechat-id > span:first-child { display: grid; flex: 1; }
.wechat-id strong { color: var(--text); font-size: 1.1rem; }
.wechat-follow { display: flex; align-items: center; gap: var(--s3); margin-top: var(--s4); padding: var(--s3) 0; border-block: 1px solid var(--border); }
.wechat-follow img { flex: none; padding: 4px; border-radius: 10px; background: var(--qr-bg); }
.wechat-follow > div { flex: 1; min-width: 0; }
.wechat-follow p { margin: 2px 0 0; line-height: 1.45; }

.thinking { display: flex; align-items: center; gap: var(--s3); color: var(--muted); font-size: var(--text-sm); }
.porthole { position: relative; flex: none; width: 86px; height: 46px; border-radius: 15px; background: var(--ask-sky); overflow: hidden; }
.porthole i { position: absolute; top: 5px; left: 6px; width: 34px; height: 34px; background: url('/img/ask/cloud.webp') center / contain no-repeat; }
.porthole i + i { top: 1px; left: 50px; width: 24px; height: 24px; opacity: 0.6; }

.foot { z-index: 1; flex: none; padding: var(--s2) 14px 14px; background: linear-gradient(transparent, var(--bg) 18px); margin-top: -18px; }
.handoff-bar { display: flex; align-items: center; justify-content: space-between; gap: var(--s2); padding: var(--s3) 6px 0; font-size: var(--text-sm); font-weight: 600; }
.handoff-bar p { margin: 0; }
.handoff-bar p::before { content: ''; display: inline-block; width: 8px; height: 8px; margin-right: var(--s2); border-radius: 50%; background: var(--campus-my-accent); }
.handoff-bar button, .to-author { flex: none; min-height: 44px; padding: 0 var(--s2); border: 0; background: none; color: var(--brand); font: 600 var(--text-sm) var(--font); white-space: nowrap; cursor: pointer; }
.composer {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  padding: 6px 6px 6px 16px;
  border-radius: 20px;
  background: var(--ask-field);
  box-shadow: 0 0 0 1px var(--border), 0 14px 30px -16px rgba(12, 27, 42, 0.4);
}
.composer:focus-within { box-shadow: 0 0 0 2px var(--blue), 0 14px 30px -16px rgba(12, 27, 42, 0.4); }
.composer textarea {
  flex: 1;
  min-width: 0;
  min-height: 44px;
  max-height: 120px;
  padding: 11px 0;
  border: 0;
  background: none;
  color: var(--text);
  font: inherit;
  line-height: 1.4;
  resize: none;
  field-sizing: content;
}
.composer textarea::placeholder { color: var(--muted); opacity: 1; }
.composer textarea:focus { outline: none; }
.send {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 15px;
  background: var(--ink);
  color: var(--text-inverse);
  cursor: pointer;
}
.send:disabled { background: var(--surface-2); color: var(--muted); cursor: default; }

@media (prefers-reduced-motion: no-preference) {
  .fresh { animation: ask-rise 0.45s var(--ease-card) backwards; }
  .cloud { animation: ask-drift 14s ease-in-out infinite alternate; }
  .porthole i { animation: ask-drift 2.2s ease-in-out infinite alternate; }
  .porthole i + i { animation-direction: alternate-reverse; animation-duration: 3.4s; }
}
@keyframes ask-rise { from { opacity: 0; transform: translateY(12px); } }
@keyframes ask-drift { to { transform: translateX(26px); } }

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
    border-radius: 0;
    box-shadow: none;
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
