<script setup lang="ts">
withDefaults(defineProps<{ page: any; showSourceBadge?: boolean }>(), {
  showSourceBadge: true
})
const { $t } = useNuxtApp()
</script>

<template>
  <NuxtLink :to="`/guides/${page.slug}`" class="guide row-card">
    <span class="grow">
      <SourceBadge v-if="showSourceBadge" kind="official" />
      <h3>{{ page.title }}</h3>
      <span class="summary">{{ page.summary }}</span>
      <span class="meta">
        <span>{{ $t(`category.${page.category}`) }}</span>
        <CampusNotice :applies-to="page.applies_to" compact />
        <span v-if="page.requires_sign_in" class="chip-signin">{{ $t('guides.signIn.label') }}</span>
      </span>
    </span>
    <PlanIcon name="chevron" :size="18" />
  </NuxtLink>
</template>

<style scoped>
.guide { align-items: center; padding: 16px 18px; }
h3 { margin: 0; font-size: var(--text-body); font-weight: 700; line-height: 1.45; }
.summary {
  display: -webkit-box; margin: 4px 0 10px; overflow: hidden; color: var(--on-block); font-size: var(--text-sm); line-height: 1.55;
  -webkit-box-orient: vertical; -webkit-line-clamp: 2; line-clamp: 2;
}
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; color: var(--muted); font-size: var(--text-xs); }
.chip-signin { padding: 2px var(--s2); border-radius: var(--radius-pill); background: var(--signin-chip-bg); color: var(--signin-chip); font-weight: 600; }
</style>
