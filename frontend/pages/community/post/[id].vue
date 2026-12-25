<script setup lang="ts">
import { olderThanMonths } from '~/utils/contentAge'
const route = useRoute()
const { locale } = useLocale()
const { $t } = useNuxtApp()
const { user, restore } = useAuth()
onMounted(restore)

const id = computed(() => Number(route.params.id))
const { data: post, error, refresh } = await useApiFetch<any>(() => `/v1/community/posts/${id.value}`)
useErrorStatus(error)

// The server renders this page as a signed-out reader sees it, because the
// token is in localStorage and the server cannot read it. Once the session is
// restored, ask again with it: that is what fills in your own likes and tells
// you which anonymous post was yours.
watch(user, (signedIn) => {
  if (signedIn) refresh()
})

const reply = ref('')
const replyAnonymously = ref(false)
const busy = ref(false)
const notice = ref('')

/**
 * Every write goes through here.
 *
 * The like button did nothing at all for a signed-out reader: apiFetch throws
 * on the 401 and nobody was catching it, so the click was swallowed and the
 * heart never moved. A button that ignores you is worse than one that tells
 * you to sign in.
 */
async function send(work: () => Promise<unknown>) {
  if (!user.value) {
    notice.value = $t('community.signInFirst')
    return false
  }
  busy.value = true
  notice.value = ''
  try {
    await work()
    await refresh()
    return true
  } catch (failure: any) {
    notice.value = apiErrorMessage(failure, $t, 'community.actionFailed')
    return false
  } finally {
    busy.value = false
  }
}

async function answer() {
  if (!reply.value.trim()) return
  const ok = await send(() =>
    apiFetch(`/v1/community/posts/${id.value}/answers`, {
      method: 'POST',
      body: { body: reply.value, anonymous: replyAnonymously.value }
    })
  )
  if (ok) {
    reply.value = ''
    replyAnonymously.value = false
  }
}

async function replyTo(payload: { parentId: number; body: string; anonymous: boolean }) {
  await send(() =>
    apiFetch(`/v1/community/posts/${id.value}/answers`, {
      method: 'POST',
      body: { body: payload.body, parent_id: payload.parentId, anonymous: payload.anonymous }
    })
  )
}

async function vote(targetType: string, targetId: number) {
  await send(() =>
    apiFetch(`/v1/community/vote?target_type=${targetType}&target_id=${targetId}`, {
      method: 'POST'
    })
  )
}

async function accept(answerId: number) {
  await send(() => apiFetch(`/v1/community/answers/${answerId}/accept`, { method: 'POST' }))
}

/**
 * Reporting asks why. Every report used to be filed as "other" with no words,
 * so a moderator could not tell spam from somebody's phone number, and one
 * stray tap filed it.
 */
const REPORT_REASONS = ['spam', 'abuse', 'privacy', 'advertising', 'misinformation', 'other'] as const
const reporting = ref<{ type: string; id: number } | null>(null)
const reportReason = ref<string>('spam')
const reportDetail = ref('')

function report(targetType: string, targetId: number) {
  if (!user.value) {
    notice.value = $t('community.signInFirst')
    return
  }
  reporting.value = { type: targetType, id: targetId }
  reportReason.value = 'spam'
  reportDetail.value = ''
}

async function sendReport() {
  const target = reporting.value
  if (!target) return
  const ok = await send(() =>
    apiFetch('/v1/community/reports', {
      method: 'POST',
      body: {
        target_type: target.type,
        target_id: target.id,
        reason: reportReason.value,
        detail: reportDetail.value.trim() || null
      }
    })
  )
  reporting.value = null
  if (ok) notice.value = $t('community.reported')
}

async function removePost() {
  if (!window.confirm($t('community.deleteConfirm'))) return
  const ok = await send(() => apiFetch(`/v1/community/posts/${id.value}`, { method: 'DELETE' }))
  if (ok) await navigateTo('/community')
}

async function removeAnswer(answerId: number) {
  if (!window.confirm($t('community.deleteReplyConfirm'))) return
  await send(() => apiFetch(`/v1/community/answers/${answerId}`, { method: 'DELETE' }))
}

const askedByMe = computed(() => Boolean(user.value) && post.value?.is_mine)

const poster = computed(() => {
  if (!post.value) return ''
  if (!post.value.anonymous) return post.value.author
  return post.value.is_mine ? $t('community.anonymousMine') : $t('community.anonymous')
})

useSeoMeta({
  title: () => (post.value ? post.value.title : $t('community.title')),
  // The start of the question, so a shared thread previews as what was asked.
  description: () => {
    const body = (post.value?.body || '').replace(/\s+/g, ' ').trim()
    return body ? (body.length > 160 ? `${body.slice(0, 157)}…` : body) : undefined
  }
})
</script>

<template>
  <div class="container narrow">
    <ErrorState v-if="error" :error="error" />

    <article v-else-if="post">
      <NuxtLink to="/community" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ $t('community.title') }}</NuxtLink>

      <header class="blk blk--sky blk--hero post-head">
        <div class="pills">
          <SourceBadge kind="community" />
          <span class="pill pill--veil">{{ $t(`communityCategory.${post.category}`) }}</span>
          <NuxtLink v-if="post.unit_code" :to="`/units/${post.unit_code}`" class="pill pill--veil">{{ post.unit_code }}</NuxtLink>
        </div>
        <h1>{{ post.title }}</h1>
        <p class="blk-note">
          {{ $t('community.by') }}
          <span :class="{ anon: post.anonymous }">{{ poster }}</span>{{ locale === 'zh' ? '，' : ', ' }}{{ post.answer_count === 1
            ? $t('community.answersOne')
            : $t('community.answers', { count: post.answer_count }) }}
        </p>
        <p class="pre">{{ post.body }}</p>
        <p class="callout">{{ $t('community.experienceNote') }}</p>
        <p v-if="olderThanMonths(post.updated_at || post.created_at, 18)" class="callout" role="note">
          {{ locale === 'zh' ? '这是较早的学生讨论，课程安排和学校政策可能已经变化。请核对最新Handbook和官方通知' : 'This is an older student discussion. Course offerings and university policies may have changed; check the current Handbook and official notices.' }}
        </p>
        <div class="actions">
          <button
            class="like"
            :class="{ 'like--on': post.viewer_voted }"
            type="button"
            :aria-pressed="post.viewer_voted"
            @click="vote('post', post.id)"
          >{{ post.viewer_voted ? '♥' : '♡' }} {{ post.vote_count }}</button>
          <button class="btn veil btn--small" @click="report('post', post.id)">
            {{ $t('community.report') }}
          </button>
          <button v-if="askedByMe" class="btn veil btn--small" :disabled="busy" @click="removePost">
            {{ $t('community.delete') }}
          </button>
        </div>
      </header>

      <h2 class="answers-title">
        {{ post.answers.length === 1
          ? $t('community.answersOne')
          : $t('community.answers', { count: post.answers.length }) }}
      </h2>
      <div class="stack">
        <div v-for="a in post.answers" :key="a.id" class="blk blk--plain">
          <CommunityReply
            :reply="a"
            :depth="0"
            :can-accept="askedByMe"
            :signed-in="Boolean(user)"
            :busy="busy"
            @vote="vote('answer', $event)"
            @accept="accept"
            @report="report('answer', $event)"
            @remove="removeAnswer"
            @reply="replyTo"
          />
        </div>
      </div>

      <p v-if="notice" class="notice small">{{ notice }}</p>

      <div v-if="reporting" class="overlay" role="dialog" aria-modal="true"
           :aria-label="$t('community.reportTitle')" @click.self="reporting = null">
        <form class="blk blk--plain dialog" @submit.prevent="sendReport">
          <h2>{{ $t('community.reportTitle') }}</h2>
          <fieldset class="reasons">
            <legend class="tiny muted">{{ $t('community.reportWhy') }}</legend>
            <label v-for="reason in REPORT_REASONS" :key="reason" class="reason">
              <input v-model="reportReason" type="radio" name="reason" :value="reason">
              <span>{{ $t(`community.reportReason.${reason}`) }}</span>
            </label>
          </fieldset>
          <label for="report-detail" class="tiny muted">{{ $t('community.reportDetail') }}</label>
          <textarea id="report-detail" v-model="reportDetail" class="field" rows="3" maxlength="2000" />
          <div class="dialog-actions">
            <button class="btn btn--small" type="submit" :disabled="busy">{{ $t('community.reportSend') }}</button>
            <button class="btn btn--ghost btn--small" type="button" @click="reporting = null">
              {{ $t('community.cancel') }}
            </button>
          </div>
        </form>
      </div>

      <section class="blk blk--plain reply">
        <h2>{{ $t('community.yourAnswer') }}</h2>
        <template v-if="user">
          <textarea
            v-model="reply"
            class="field body"
            rows="4"
            :placeholder="$t('community.answerPlaceholder')"
          />
          <label class="anon-check">
            <input v-model="replyAnonymously" type="checkbox" />
            <span>{{ $t('community.postAnonymously') }}</span>
          </label>
          <button class="btn" :disabled="busy" @click="answer">
            {{ busy ? $t('community.posting') : $t('community.postAnswer') }}
          </button>
        </template>
        <template v-else>
          <p class="small">{{ $t('community.signInToAnswer') }}</p>
          <NuxtLink to="/login" class="btn">{{ $t('nav.signIn') }}</NuxtLink>
        </template>
      </section>
    </article>
  </div>
</template>

<style scoped>
.narrow { max-width: 860px; }
.back { margin-bottom: 10px; }
.back :deep(svg) { margin-right: 2px; transform: rotate(180deg); }
.pills { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); }
.post-head h1 { margin: 14px 0 6px; font-size: clamp(1.5rem, 1.25rem + 1.1vw, 2rem); overflow-wrap: anywhere; }
.anon { font-style: italic; }
.pre { margin: 18px 0; line-height: 1.75; white-space: pre-line; overflow-wrap: anywhere; }
.callout { margin: 0 0 10px; color: var(--on-block); font-size: var(--text-sm); line-height: 1.6; }
.actions { display: flex; flex-wrap: wrap; gap: var(--s2); margin-top: 16px; }
.veil, .veil:hover { background: var(--veil); color: var(--text); }
.like { min-height: 44px; padding: 0 16px; border: 0; border-radius: var(--radius-pill); background: var(--veil); color: var(--text); font: inherit; font-weight: 600; cursor: pointer; }
.like--on { background: var(--danger-bg); color: var(--danger); }
.actions .btn { min-height: 44px; }
.answers-title { margin: 28px 0 14px; }
.reply { display: grid; gap: 12px; justify-items: start; margin-top: 14px; }
.reply h2 { font-size: var(--text-block); }
.reply p { margin: 0; }
.body { min-height: 110px; padding: var(--s3); font-family: inherit; }
.anon-check { display: flex; align-items: center; gap: var(--s2); min-height: 44px; font-size: var(--text-sm); }
.anon-check input, .reason input { width: 20px; height: 20px; accent-color: var(--blue); }
.notice { color: var(--success); }
.overlay { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; padding: var(--s4); background: rgb(0 0 0 / 0.45); }
.dialog { display: grid; gap: var(--s2); width: min(440px, 100%); max-height: 100%; overflow-y: auto; }
.dialog h2 { margin: 0 0 var(--s2); font-size: var(--text-block); }
.reasons { margin: 0; padding: 0; border: 0; }
.reason { display: flex; align-items: center; gap: var(--s2); min-height: 44px; }
.dialog-actions { display: flex; gap: var(--s2); margin-top: var(--s2); }
.dialog-actions .btn { min-height: 44px; }
</style>
