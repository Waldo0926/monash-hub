<script setup lang="ts">
import type { NuxtError } from '#app'

const props = defineProps<{ error: NuxtError }>()
const { $t } = useNuxtApp()
const is404 = computed(() => props.error?.statusCode === 404)

// The error page replaces app.vue, so it does not get the site's title
// template and names its tab itself.
useHead({
  title: () => `${is404.value ? $t('error.pageMissing') : $t('error.pageBroken')} | Monash Hub`
})
</script>

<template>
  <!-- Inside the layout, so a wrong link still lands on a page with the
       header and the search box rather than a bare card. -->
  <NuxtLayout>
    <div class="container lost">
      <RollNumber v-if="is404" value="404" class="fig fig--xl" />
      <h1>{{ is404 ? $t('error.pageMissing') : $t('error.pageBroken') }}</h1>
      <p class="lead">{{ is404 ? $t('error.pageMissingHint') : $t('error.genericHint') }}</p>
      <SearchInput v-if="is404" class="find" @submit="v => clearError({ redirect: v ? `/search?q=${encodeURIComponent(v)}` : '/search' })" />
      <div class="chips">
        <NuxtLink to="/" class="btn">{{ $t('error.goHome') }}</NuxtLink>
        <NuxtLink to="/search" class="btn btn--ghost">{{ $t('search.title') }}</NuxtLink>
        <NuxtLink to="/units" class="btn btn--ghost">{{ $t('nav.units') }}</NuxtLink>
        <NuxtLink to="/dates" class="btn btn--ghost">{{ $t('tools.dates') }}</NuxtLink>
      </div>
    </div>
  </NuxtLayout>
</template>

<style scoped>
.lost { max-width: 640px; padding-block: 48px 72px; text-align: center; }
.lost h1 { margin: 14px 0 10px; }
.find { margin-bottom: 18px; }
.chips { justify-content: center; }
</style>
