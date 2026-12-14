<script setup lang="ts">
/**
 * A section heading with a small icon tile in front of it.
 *
 * A unit page is a dozen cards of similar shape, and on a long scroll the
 * icon is what lets you find "assessment" again without reading every title.
 * The icons are drawn here as plain strokes rather than pulled from an icon
 * package, so the page does not ship a library for a dozen glyphs.
 */
defineProps<{ icon: keyof typeof ICONS; title: string; tag?: 'h2' | 'h3' }>()
</script>

<script lang="ts">
const ICONS = {
  overview: 'M2 4h6a4 4 0 0 1 4 4v12a3 3 0 0 0-3-3H2z M22 4h-6a4 4 0 0 0-4 4v12a3 3 0 0 1 3-3h7z',
  offerings: 'M3 5h18v16H3z M3 10h18 M8 3v4 M16 3v4',
  contacts: 'M16 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M8 13a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M2 21a6 6 0 0 1 12 0 M14 21a6 6 0 0 1 8-5.3',
  assessment: 'M9 3h6v3H9z M7 4.5H5V21h14V4.5h-2 M9 13l2 2 4-4',
  requisites: 'M6 3v12 M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6z M6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6z M18 9a9 9 0 0 1-9 9',
  notes: 'M5 4h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z M8 9h8 M8 13h8 M8 17h5',
  outcomes: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10z M12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2z',
  workload: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M12 7v5l3 2',
  resources: 'M4 4v16 M8 4v16 M12 4v16 M16 4.5l4 15',
  costs: 'M12 3v18 M16.5 7.5a4 3 0 0 0-4.5-2.5c-2.5 0-4.5 1.3-4.5 3.2 0 2 2 2.8 4.5 3.4 2.5.6 4.5 1.4 4.5 3.4 0 2-2 3.3-4.5 3.3a4.5 3.5 0 0 1-4.5-2.6',
  fits: 'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15',
  faq: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.6 M12 17.2v.1',
  details: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M12 11v6 M12 7.4v.1',
  ask: 'M4 5h16v11H9l-5 4z',
  plan: 'M3 5h18v14H3z M9 5v14 M15 5v14 M3 10h18',
  community: 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M2 21a7 7 0 0 1 14 0 M17 3.5a4 4 0 0 1 0 7.5 M22 21a7 7 0 0 0-4-6.3',
  ratings: 'M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5L2.6 9.4l6.5-.9z'
} as const
</script>

<template>
  <div class="section-head">
    <span class="tile" aria-hidden="true">
      <svg viewBox="0 0 24 24"><path :d="ICONS[icon]" /></svg>
    </span>
    <component :is="tag || 'h2'" class="title">{{ title }}</component>
    <div v-if="$slots.default" class="extra"><slot /></div>
  </div>
</template>

<style scoped>
.section-head { display: flex; align-items: center; gap: var(--s3); margin-bottom: var(--s4); }
.tile {
  flex: none; width: 36px; height: 36px; display: grid; place-items: center;
  border-radius: var(--radius-sm); background: var(--blue-50);
}
.tile svg {
  width: 20px; height: 20px; fill: none; stroke: var(--brand);
  stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round;
}
.title { margin: 0; flex: 1; min-width: 0; }
.extra { flex: none; }
</style>
