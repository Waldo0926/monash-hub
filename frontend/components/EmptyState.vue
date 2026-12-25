<script setup lang="ts">
// An empty result has to explain itself and offer the next move. "No results"
// on its own is a dead end.
defineProps<{ title: string; hint?: string }>()
</script>

<template>
  <div class="empty blk">
    <PlanIcon name="search" :size="36" class="mark" />
    <h3>{{ title }}</h3>
    <p v-if="hint" class="muted small">{{ hint }}</p>
    <div class="actions"><slot /></div>
  </div>
</template>

<style scoped>
.empty { padding: 40px 20px; text-align: center; }
.mark { margin: 0 auto; color: var(--muted); }
.empty h3 { margin: 10px 0 var(--s2); font-size: var(--text-block); }
.actions { display: flex; gap: var(--s3); justify-content: center; flex-wrap: wrap; }
.actions :slotted(.btn--ghost) { background: var(--surface); }
</style>
