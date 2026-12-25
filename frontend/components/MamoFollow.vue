<script setup lang="ts">
/**
 * How to follow the 马莫百科 account, in one bar.
 *
 * A phone cannot scan a code on its own screen, so the account name comes with a
 * copy button. Inside WeChat's browser a long press on the code works.
 */
import { MAMO_ACCOUNT } from '~/data/mamo'

const { $t } = useNuxtApp()
const copied = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined
async function copyName() {
  try {
    await navigator.clipboard.writeText(MAMO_ACCOUNT.name)
    copied.value = true
    clearTimeout(timer)
    timer = setTimeout(() => { copied.value = false }, 2000)
  } catch {
    // The name is selectable text, so a blocked clipboard still leaves a way.
    copied.value = false
  }
}
onBeforeUnmount(() => clearTimeout(timer))
</script>

<template>
  <div class="blk blk--pink follow">
    <!-- Opens the image on its own, so a phone can zoom or save it. -->
    <a href="/img/mamo/qr-official-account.png" target="_blank" class="qr">
      <img src="/img/mamo/qr-official-account.png" :alt="$t('mamo.accountQrAlt')" width="96" height="96" loading="lazy">
    </a>
    <div class="grow">
      <h3 class="blk-title">{{ $t('home.mamo.followTitle') }}</h3>
      <p class="blk-note">{{ $t('home.mamo.followNote') }}</p>
    </div>
    <div class="actions">
      <button type="button" class="btn btn--ink" @click="copyName">{{ copied ? $t('mamo.copied') : $t('home.mamo.copyName') }}</button>
      <NuxtLink to="/mamo#follow" class="btn veil">{{ $t('home.mamo.ask') }}</NuxtLink>
    </div>
    <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
  </div>
</template>

<style scoped>
.follow { display: flex; align-items: center; gap: 18px; }
.qr { flex: none; padding: 6px; border-radius: 16px; background: var(--qr-bg); line-height: 0; }
.qr img { width: 84px; height: 84px; }
.grow { flex: 1; min-width: 0; }
.actions { display: flex; flex-wrap: wrap; gap: var(--s2); }
.veil, .veil:hover { background: var(--veil); color: var(--text); }
@media (max-width: 860px) {
  .follow { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 14px; }
  .actions { grid-column: 1 / -1; }
}
</style>
