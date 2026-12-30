<script setup lang="ts">
/**
 * The handful of line icons the course map and the header use.
 *
 * Drawn here rather than pulled from an icon package: the site needs about
 * twenty glyphs, and a dependency for ten paths is a lot of node_modules for nothing.
 * They inherit the text colour, so a button's hover colour reaches the icon too.
 */
const props = withDefaults(defineProps<{ name: string; size?: number }>(), { size: 16 })

const PATHS: Record<string, string[]> = {
  plus: ['M12 5v14', 'M5 12h14'],
  trash: ['M4 7h16', 'M9 7V4.5h6V7', 'M6.5 7l.9 12.5h9.2L17.5 7', 'M10 11v5', 'M14 11v5'],
  download: ['M12 4v11', 'M7.5 10.5 12 15l4.5-4.5', 'M5 20h14'],
  upload: ['M12 20V9', 'M7.5 13.5 12 9l4.5 4.5', 'M5 4h14'],
  calendar: ['M4 6.5h16v13.5H4z', 'M4 10.5h16', 'M8.5 3.5v5', 'M15.5 3.5v5'],
  close: ['M6.5 6.5l11 11', 'M17.5 6.5l-11 11'],
  check: ['M5 12.5l4.5 4.5L19 7.5'],
  alert: ['M12 4 2.8 19.5h18.4z', 'M12 10v4.5', 'M12 17.2v.3'],
  move: ['M12 3v18', 'M8.5 6.5 12 3l3.5 3.5', 'M8.5 17.5 12 21l3.5-3.5'],
  tree: ['M6 4.5v15', 'M6 9.5h6.5a3 3 0 0 1 3 3v2', 'M15.5 14.5v5', 'M13 17l2.5 2.5L18 17'],
  lock: ['M6 11h12v9H6z', 'M8.5 11V8a3.5 3.5 0 0 1 7 0v3'],
  undo: ['M9 14 4.5 9.5 9 5', 'M4.5 9.5h10a5 5 0 0 1 0 10H11'],
  redo: ['M15 14l4.5-4.5L15 5', 'M19.5 9.5h-10a5 5 0 0 0 0 10H13'],
  print: ['M7 9V3.5h10V9', 'M7 17H4.5V10h15v7H17', 'M7 14h10v6.5H7z'],
  copy: ['M8.5 8.5h11v11h-11z', 'M15.5 8.5V4.5h-11v11h4'],
  chevron: ['M9.5 6l6 6-6 6'],
  spinner: ['M12 4a8 8 0 1 1-8 8'],
  search: ['M10.5 4.5a6 6 0 1 1 0 12a6 6 0 1 1 0-12z', 'M15 15l4.5 4.5'],
  globe: [
    'M12 3.5a8.5 8.5 0 1 1 0 17a8.5 8.5 0 1 1 0-17z',
    'M3.5 12h17',
    'M12 3.5c2.3 2.4 3.4 5.2 3.4 8.5s-1.1 6.1-3.4 8.5',
    'M12 3.5c-2.3 2.4-3.4 5.2-3.4 8.5s1.1 6.1 3.4 8.5'
  ],
  bell: ['M6.5 16V11a5.5 5.5 0 0 1 11 0v5l1.5 2h-14z', 'M10 20.5a2.2 2.2 0 0 0 4 0'],
  logout: ['M13.5 4.5H6v15h7.5', 'M10 12h10', 'M16.5 8.5 20 12l-3.5 3.5'],
  'chevron-down': ['M7 10l5 5 5-5'],
  chat: ['M5 5.5h14a1.5 1.5 0 0 1 1.5 1.5v8a1.5 1.5 0 0 1-1.5 1.5h-7.5L7 20v-3.5H5A1.5 1.5 0 0 1 3.5 15V7A1.5 1.5 0 0 1 5 5.5z', 'M8 11h.01', 'M12 11h.01', 'M16 11h.01'],
  send: ['M12 19V5.5', 'M6.5 11 12 5.5l5.5 5.5'],
  pen: ['M4.5 19.5l1-4.5L16 4.5l3.5 3.5L9 18.5z', 'M13.5 7l3.5 3.5'],
  offline: ['M4 4l16 16', 'M5 12.5a10 10 0 0 1 4-2.3', 'M19 12.5a10 10 0 0 0-5-2.5', 'M8.5 16a5 5 0 0 1 7 0', 'M12 19.5h.01'],
  external: ['M14 4.5h5.5V10', 'M19.5 4.5 11 13', 'M17 13.5v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-10a1 1 0 0 1 1-1h5'],
  book: ['M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5', 'M12 6.5c2-1.5 5-2 8-1.5v13c-3-.5-6 0-8 1.5', 'M12 6.5v13'],
  page: ['M6.5 3.5h8l4 4v13h-12z', 'M14.5 3.5v4h4', 'M9.5 12h5', 'M9.5 15.5h5'],
  degree: ['M2.5 9.5 12 5l9.5 4.5L12 14z', 'M6.5 11.8v4.4c3 2.4 8 2.4 11 0v-4.4', 'M21.5 9.5v5'],
  columns: ['M4 5h16v14H4z', 'M9.3 5v14', 'M14.7 5v14', 'M4 9.5h16'],
  bars: ['M5.5 20v-7', 'M12 20V5', 'M18.5 20V10'],
  wallet: ['M3.5 6.5h17v13h-17z', 'M3.5 10.5h17', 'M16 15h1.5'],
  visa: ['M5.5 3.5h13v17h-13z', 'M12 7.5a2.8 2.8 0 1 1 0 5.6a2.8 2.8 0 1 1 0-5.6z', 'M9 17h6'],
  percent: ['M18 6 6 18', 'M7.5 5a2.5 2.5 0 1 1 0 5a2.5 2.5 0 1 1 0-5z', 'M16.5 14a2.5 2.5 0 1 1 0 5a2.5 2.5 0 1 1 0-5z'],
  pin: ['M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z', 'M12 7.5a2.5 2.5 0 1 1 0 5a2.5 2.5 0 1 1 0-5z'],
  home: ['M3.5 10.5 12 4l8.5 6.5', 'M5.5 9.5V20h13V9.5', 'M9.5 20v-5.5h5V20'],
  grid: ['M4.5 4.5h6v6h-6z', 'M13.5 4.5h6v6h-6z', 'M4.5 13.5h6v6h-6z', 'M13.5 13.5h6v6h-6z'],
  user: ['M12 12a4 4 0 1 0 0-8a4 4 0 0 0 0 8z', 'M4.5 20a7.5 7.5 0 0 1 15 0'],
  heart: ['M12 20s-7.5-4.8-7.5-10a4.2 4.2 0 0 1 7.5-2.6A4.2 4.2 0 0 1 19.5 10c0 5.2-7.5 10-7.5 10z'],
  sparkles: ['M12 3.5 13.8 9.2 19.5 11l-5.7 1.8L12 18.5l-1.8-5.7L4.5 11l5.7-1.8z'],
  repeat: ['M4 8h15', 'M15.5 4.5 19 8l-3.5 3.5', 'M20 16H5', 'M8.5 12.5 5 16l3.5 3.5'],
  sun: [
    'M12 8a4 4 0 1 0 0 8a4 4 0 0 0 0-8z',
    'M12 3v2', 'M12 19v2', 'M3 12h2', 'M19 12h2',
    'M5.6 5.6l1.4 1.4', 'M17 17l1.4 1.4', 'M18.4 5.6 17 7', 'M7 17l-1.4 1.4'
  ],
  moon: ['M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z'],
  bookmark: ['M6.5 4.5h11v16L12 16.8 6.5 20.5z'],
  building: ['M4.5 20V5.5h10V20', 'M14.5 10.5H19.5V20', 'M2.5 20h19', 'M8 9h3', 'M8 13h3'],
  command: ['M7.5 9.5h9v5h-9z', 'M7.5 9.5a2.5 2.5 0 1 1 2.5-2.5v2.5', 'M16.5 9.5a2.5 2.5 0 1 0-2.5-2.5v2.5', 'M7.5 14.5a2.5 2.5 0 1 0 2.5 2.5v-2.5', 'M16.5 14.5a2.5 2.5 0 1 1-2.5 2.5v-2.5']
}

const paths = computed(() => PATHS[props.name] || [])
</script>

<template>
  <svg
    class="icon"
    :class="{ 'icon--spin': name === 'spinner' }"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <path v-for="d in paths" :key="d" :d="d" />
  </svg>
</template>

<style scoped>
.icon { flex: none; display: block; }
.icon--spin { animation: spin 0.9s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) {
  .icon--spin { animation: none; }
}
</style>
