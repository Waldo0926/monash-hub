<script setup lang="ts">
/**
 * The 马莫百科 block on the home page: what the account is, a few of its real
 * posts, and a way to follow it.
 *
 * Everything comes from data/mamo.ts, the same file the /mamo page reads, so the
 * two cannot drift apart. The QR code is the account's own one from /mamo#follow.
 * Nothing here is a pop-up or a gate: a student who only came to look up a unit
 * scrolls past it.
 *
 * A phone cannot scan a code on its own screen, so the follow panel also carries
 * the account name with a copy button. Inside WeChat's browser a long press on
 * the code does work, and the hint says so on touch screens.
 */
import { MAMO_ACCOUNT, MAMO_POSTS } from '~/data/mamo'
import { translate } from '~/i18n'
import { OPEN_ASSISTANT } from '~/utils/assistant'

// The parents page is Chinese whatever the interface language is, and its
// one-line description is about applying rather than student life.
const props = defineProps<{ parents?: boolean }>()
const { $t } = useNuxtApp()
const { cnReadonly } = useSiteMode()
const t = (key: string) => (props.parents ? translate('zh', key) : $t(key))

// Every title starts with the account name; on the home page it is already in
// the heading above, so the list reads better without it.
const recent = MAMO_POSTS.slice(0, 3).map(post => ({
  ...post,
  short: post.title.replace(/^马莫百科[｜|]\s*/, '')
}))

function askHere() {
  window.dispatchEvent(new Event(OPEN_ASSISTANT))
}

const copied = ref(false)
let copiedTimer: ReturnType<typeof setTimeout> | undefined
async function copyName() {
  try {
    await navigator.clipboard.writeText(MAMO_ACCOUNT.name)
    copied.value = true
    clearTimeout(copiedTimer)
    copiedTimer = setTimeout(() => { copied.value = false }, 2000)
  } catch {
    // The name is selectable text, so a blocked clipboard still leaves a way.
    copied.value = false
  }
}
onBeforeUnmount(() => clearTimeout(copiedTimer))
</script>

<template>
  <section class="mamo-intro blk blk--pink blk--hero" aria-labelledby="mamo-intro-title">
    <div class="about">
      <div class="title-row">
        <img src="/mamo-avatar.jpg" alt="" width="52" height="52" class="avatar">
        <h2 id="mamo-intro-title">{{ t('home.mamo.title') }}</h2>
      </div>
      <p class="body">{{ t(parents ? 'home.mamo.bodyParents' : 'home.mamo.body') }}</p>

      <h3 class="recent-title">{{ t('home.mamo.recent') }}</h3>
      <ul class="recent">
        <li v-for="post in recent" :key="post.title">
          <a
            v-if="post.url"
            :href="post.url"
            target="_blank"
            rel="noopener noreferrer"
            lang="zh-CN"
          >
            <span class="date mono">{{ post.date.slice(5) }}</span>
            <span class="post-title">{{ post.short }}</span>
          </a>
          <span v-else lang="zh-CN">
            <span class="date mono">{{ post.date.slice(5) }}</span>
            <span class="post-title">{{ post.short }}</span>
          </span>
        </li>
      </ul>

      <div class="actions">
        <NuxtLink to="/mamo" class="btn veil">{{ t('home.mamo.open') }}</NuxtLink>
        <NuxtLink to="/mamo#follow" class="btn veil">{{ t('home.mamo.ask') }}</NuxtLink>
      </div>
      <p v-if="!cnReadonly" class="ask-here small">
        <button type="button" @click="askHere">{{ t('home.mamo.askHere') }}</button>
      </p>
    </div>

    <div class="follow">
      <!-- Opening the image on its own gives a phone a full-size code to zoom
           or save, without a pop-up of our own. -->
      <a href="/img/mamo/qr-official-account.png" target="_blank" class="qr-link">
        <img
          src="/img/mamo/qr-official-account.png"
          :alt="t('mamo.accountQrAlt')"
          width="160"
          height="160"
          class="qr"
          loading="lazy"
        >
      </a>
      <div class="follow-text">
        <h3 class="follow-title">{{ t('mamo.accountTitle') }}</h3>
        <p class="name">
          <span class="value">{{ MAMO_ACCOUNT.name }}</span>
          <button type="button" class="btn btn--ink copy" @click="copyName">
            {{ copied ? t('mamo.copied') : t('mamo.copy') }}
          </button>
        </p>
        <p class="hint tiny muted hint--desktop">{{ t('home.mamo.scanDesktop') }}</p>
        <p class="hint tiny muted hint--touch">{{ t('home.mamo.scanPhone') }}</p>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? t('mamo.copied') : '' }}</span>
    </div>
  </section>
</template>

<style scoped>
.mamo-intro { display: grid; grid-template-columns: minmax(0, 1fr) 260px; gap: 28px; align-items: center; }
.title-row { display: flex; align-items: center; gap: 14px; margin: 0 0 var(--s3); }
.avatar { flex: none; width: 52px; height: 52px; border-radius: 50%; object-fit: cover; }
.body { margin: 0 0 var(--s4); }
.recent-title { margin: 0 0 var(--s1); font-size: var(--text-sm); font-weight: 600; }
.recent { margin: 0 0 var(--s4); padding: 0; list-style: none; }
.recent a, .recent li > span { display: grid; grid-template-columns: 3.4em minmax(0, 1fr); gap: var(--s3); align-items: center; min-height: 44px; color: var(--text); }
.recent a:hover { text-decoration: none; }
.recent a:hover .post-title { text-decoration: underline; text-underline-offset: 3px; }
.date { color: var(--on-block); font-size: var(--text-sm); font-variant-numeric: tabular-nums; }
.post-title { overflow: hidden; font-weight: 600; text-overflow: ellipsis; white-space: nowrap; }
.actions { display: flex; flex-wrap: wrap; gap: var(--s2); }
.veil, .veil:hover { background: var(--veil); color: var(--text); }
.ask-here { margin: var(--s2) 0 0; }
.ask-here button { min-height: 44px; padding: 0; border: 0; background: none; color: var(--on-block); font: inherit; text-align: left; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }

.follow { display: grid; justify-items: center; gap: var(--s3); padding: 18px; border-radius: var(--radius); background: var(--veil); text-align: center; }
.qr-link { display: block; padding: 6px; border-radius: 16px; background: var(--qr-bg); line-height: 0; }
.qr { width: 140px; height: 140px; }
.follow-text p { margin: 0; }
.follow-title { margin: 0 0 var(--s1); font-size: var(--text-sm); }
.follow-text .name { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: var(--s2); margin-bottom: var(--s2); }
.value { font-weight: 700; user-select: all; }
.hint { color: var(--on-block); }
.hint:lang(ko), .body:lang(ko) { word-break: keep-all; }
.hint--touch { display: none; }
/* Touch screens get the long-press hint instead of "scan with WeChat". */
@media (hover: none) and (pointer: coarse) {
  .hint--desktop { display: none; }
  .hint--touch { display: block; }
}
@media (max-width: 860px) {
  .mamo-intro { grid-template-columns: minmax(0, 1fr); gap: 18px; }
  .follow { grid-template-columns: auto minmax(0, 1fr); justify-items: start; align-items: center; text-align: left; }
  .follow-text .name { justify-content: flex-start; }
  .qr { width: 104px; height: 104px; }
}
</style>
