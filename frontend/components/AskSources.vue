<script setup lang="ts">
/** Where an answer comes from, as cards that slide sideways when there are several. */
export interface AskSource { url: string; title: string; note?: string; checked?: string | null }
defineProps<{ items: AskSource[] }>()
const { $t } = useNuxtApp()
</script>

<template>
  <div v-if="items.length" class="ask-sources" :class="{ 'ask-sources--one': items.length === 1 }">
    <p class="tiny muted">{{ $t('assistant.sources') }}</p>
    <div class="row">
      <a v-for="item in items" :key="item.url" :href="item.url" class="card" rel="noopener external" target="_blank">
        <strong>{{ item.title }}</strong>
        <PlanIcon name="external" :size="15" />
        <span v-if="item.note" class="tiny">{{ item.note }}</span>
        <span class="tiny muted site">{{ hostOf(item.url) }}</span>
        <LastChecked v-if="item.checked" :value="item.checked" />
      </a>
    </div>
  </div>
</template>

<style scoped>
.ask-sources > p { margin: 0 0 var(--s2); }
.row {
  display: flex;
  gap: 10px;
  margin: 0 calc(-1 * var(--ask-side, 0px));
  padding: 2px var(--ask-side, 0px) 8px;
  overflow-x: auto;
  scrollbar-width: none;
  scroll-snap-type: x proximity;
  scroll-padding: var(--ask-side, 0px);
}
.card {
  display: grid;
  grid-template-columns: 1fr auto;
  align-content: start;
  gap: 1px var(--s2);
  flex: 0 0 216px;
  padding: 13px 15px;
  border-radius: 18px;
  background: var(--ask-source);
  box-shadow: 0 0 0 1px var(--hover-tint), 0 10px 20px -16px rgba(12, 27, 42, 0.5);
  color: var(--text);
  scroll-snap-align: start;
}
.ask-sources--one .card { flex: 1; min-width: 0; }
.card:hover { text-decoration: none; box-shadow: 0 0 0 1px var(--border-strong), 0 10px 20px -16px rgba(12, 27, 42, 0.5); }
.card strong { font-size: var(--text-sm); font-weight: 700; line-height: 1.4; overflow-wrap: anywhere; }
.card :deep(.icon) { margin-top: 2px; color: var(--muted); }
.card > span { grid-column: 1 / -1; line-height: 1.45; }
.site { margin-top: 5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
</style>
