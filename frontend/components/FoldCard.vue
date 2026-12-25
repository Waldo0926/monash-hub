<script setup lang="ts">
/**
 * A card that folds. The content stays in the page while closed, so search
 * engines and the browser's own find still reach it, and a link to its id
 * opens it on arrival.
 */
const props = defineProps<{ id?: string; title: string; note?: string; open?: boolean; bare?: boolean }>()

const box = ref<HTMLDetailsElement | null>(null)
function openIfTarget() {
  if (props.id && box.value && window.location.hash === `#${props.id}`) {
    box.value.open = true
    box.value.scrollIntoView({ block: 'start' })
  }
}
onMounted(() => {
  openIfTarget()
  window.addEventListener('hashchange', openIfTarget)
})
onBeforeUnmount(() => window.removeEventListener('hashchange', openIfTarget))
</script>

<template>
  <details :id="id" ref="box" class="fold" :open="open">
    <summary>
      <h2>{{ title }}</h2>
      <span v-if="note" class="note">{{ note }}</span>
      <PlanIcon name="chevron-down" :size="20" class="turn" />
    </summary>
    <div class="inside" :class="{ 'inside--bare': bare }"><slot /></div>
  </details>
</template>

<style scoped>
.fold {
  border-radius: var(--radius-block); background: var(--surface); box-shadow: inset 0 0 0 1px var(--border);
  scroll-margin-top: calc(var(--header-h) + var(--s4));
}
summary {
  display: flex; align-items: center; gap: var(--s3); min-height: 64px; padding: 14px 22px;
  border-radius: var(--radius-block); list-style: none; cursor: pointer; touch-action: manipulation;
}
summary::-webkit-details-marker { display: none; }
summary:hover h2 { color: var(--brand); }
summary h2 { flex: 1; min-width: 0; margin: 0; font-size: var(--text-block); }
.note { color: var(--muted); font-size: var(--text-sm); white-space: nowrap; }
.turn { flex: none; color: var(--muted); transition: transform 0.24s var(--ease-card); }
.fold[open] .turn { transform: rotate(180deg); }
.inside { padding: 2px 22px 22px; }
.inside--bare { padding-bottom: 10px; }
@media (prefers-reduced-motion: no-preference) {
  .fold[open] .inside { animation: unfold 0.3s var(--ease-card); }
}
@keyframes unfold { from { opacity: 0; transform: translateY(-8px); } }
@media (max-width: 700px) {
  .fold, summary { border-radius: 22px; }
  summary { min-height: 58px; padding: 12px 17px; }
  .inside { padding: 0 17px 17px; }
}
</style>
