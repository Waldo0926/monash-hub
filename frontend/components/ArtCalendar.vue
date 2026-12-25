<template>
  <svg viewBox="4 0 88 88" aria-hidden="true">
    <g class="pop">
      <rect x="14" y="16" width="66" height="64" rx="15" fill="var(--art-green)" />
      <rect x="14" y="12" width="66" height="62" rx="15" fill="var(--art-white)" />
      <path d="M14 32V27a15 15 0 0 1 15-15h36a15 15 0 0 1 15 15v5z" fill="var(--art-orange)" />
      <g fill="var(--art-green-deep)">
        <rect x="29" y="5" width="7" height="15" rx="3.5" />
        <rect x="58" y="5" width="7" height="15" rx="3.5" />
      </g>
      <g fill="var(--art-sage)">
        <rect x="24" y="40" width="11" height="10" rx="3" />
        <rect x="41" y="40" width="11" height="10" rx="3" />
        <rect x="58" y="40" width="11" height="10" rx="3" />
        <rect x="24" y="56" width="11" height="10" rx="3" />
      </g>
      <circle cx="65" cy="65" r="18" fill="var(--art-blue)" />
      <path d="M57 65l6 6 11-12" fill="none" stroke="var(--art-white)" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
    </g>
  </svg>
</template>

<style scoped>
.pop { transform-origin: 50px 50px; }
</style>
