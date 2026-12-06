<script setup lang="ts">
withDefaults(defineProps<{ page: any; showSourceBadge?: boolean }>(), {
  showSourceBadge: true
})
const { $t } = useNuxtApp()
</script>

<template>
  <NuxtLink :to="`/guides/${page.slug}`" class="guide card">
    <div class="top">
      <SourceBadge v-if="showSourceBadge" kind="official" />
      <span class="cat tiny muted">{{ $t(`category.${page.category}`) }}</span>
      <CampusNotice :applies-to="page.applies_to" compact class="scope" />
    </div>
    <h3>{{ page.title }}</h3>
    <span v-if="page.requires_sign_in" class="chip-signin">{{ $t('guides.signIn.label') }}</span>
    <p class="small muted summary">{{ page.summary }}</p>
  </NuxtLink>
</template>

<style scoped>
.guide {
  display: flex;
  flex-direction: column;
  padding: var(--s4);
  color: inherit;
  transition: border-color 0.16s var(--ease-out), box-shadow 0.16s var(--ease-out);
}
.guide:hover { text-decoration: none; border-color: var(--border-strong); box-shadow: var(--shadow); }
.top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s2); margin-bottom: var(--s2); }
.guide h3 { font-size: var(--text-body); margin-bottom: var(--s2); }
.scope { margin-left: auto; }
.chip-signin {
  display: inline-block;
  align-self: flex-start;
  margin: 0 0 var(--s2);
  padding: 2px var(--s2);
  border-radius: var(--radius-pill);
  font-size: var(--text-xs);
  font-weight: 600;
  background: var(--signin-chip-bg);
  color: var(--signin-chip);
}
.summary {
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
