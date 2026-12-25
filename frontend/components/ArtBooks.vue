<template>
  <svg viewBox="0 14 96 70" aria-hidden="true">
    <g class="book" style="--i: 0">
      <rect x="8" y="60" width="76" height="17" rx="6" fill="var(--art-blue)" />
      <rect x="18" y="64" width="62" height="9" rx="3" fill="var(--art-white)" />
    </g>
    <g class="book" style="--i: 1">
      <rect x="16" y="42" width="70" height="17" rx="6" fill="var(--art-orange)" />
      <rect x="26" y="46" width="56" height="9" rx="3" fill="var(--art-white)" />
    </g>
    <g class="book" style="--i: 2">
      <rect x="10" y="24" width="68" height="17" rx="6" fill="var(--art-green)" />
      <rect x="20" y="28" width="54" height="9" rx="3" fill="var(--art-white)" />
    </g>
  </svg>
</template>

<style scoped>
/* The books land one after another. */
@media (prefers-reduced-motion: no-preference) {
  .book { animation: stack 0.42s var(--ease-card) both; animation-delay: calc(0.15s + var(--i) * 0.11s); }
}
@keyframes stack { from { opacity: 0; transform: translateY(-16px); } }
</style>
