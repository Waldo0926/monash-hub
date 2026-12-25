<script setup lang="ts">
/**
 * Language switcher.
 *
 * A native <select>: it is one tag, it is keyboard and screen-reader correct
 * without any work, and on a phone it opens the platform picker instead of a
 * custom menu that has to be re-tested on every device. Each language is
 * written in itself, because a switcher labelled in a language you cannot read
 * is not a switcher.
 */
import { LOCALES, type LocaleCode } from '~/i18n'

const { locale, setLocale } = useLocale()
const { $t } = useNuxtApp()
const selectEl = ref<HTMLSelectElement | null>(null)

// Keep the native <select> DOM value strictly aligned with the resolved locale
// across SSR hydration and client route changes.
function syncDom() {
  if (selectEl.value && selectEl.value.value !== locale.value) {
    selectEl.value.value = locale.value
  }
}
onMounted(syncDom)
watch(locale, syncDom)

function onChange(event: Event) {
  const next = (event.target as HTMLSelectElement).value as LocaleCode
  if (next === locale.value) return
  setLocale(next)

  // A language change affects navigation assembled in composables as well as
  // text rendered directly in templates. Reload from the cookie so the whole
  // page is server-rendered in one locale; otherwise a stale hydrated header
  // can show English links beside a Chinese selector until the next visit.
  if (import.meta.client) window.location.reload()
}
</script>

<template>
  <div class="switcher">
    <label class="visually-hidden" for="language-switcher">{{ $t('nav.language') }}</label>
    <!-- The pill shows one or two letters; the select lies over it unseen, so a
         tap anywhere opens the platform's own list. -->
    <span class="short" aria-hidden="true">{{ locale === 'zh' ? '中' : 'EN' }}</span>
    <select
      id="language-switcher"
      ref="selectEl"
      :value="locale"
      @change="onChange"
    >
      <option v-for="option in LOCALES" :key="option.code" :value="option.code" :selected="option.code === locale">
        {{ option.label }}
      </option>
    </select>
  </div>
</template>

<style scoped>
.switcher {
  position: relative;
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  color: var(--on-block);
  font-size: var(--text-sm);
  font-weight: 600;
}
.switcher:hover { background: var(--surface-3); color: var(--text); }
.switcher:has(select:focus-visible) { outline: 3px solid var(--blue); outline-offset: 2px; }
select { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; opacity: 0; cursor: pointer; }
option { background: var(--surface); color: var(--text); }
@media (max-width: 400px) { .switcher { width: 40px; } }
</style>
