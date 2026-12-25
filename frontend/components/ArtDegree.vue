<template>
  <svg viewBox="0 0 122 122" aria-hidden="true">
    <circle class="track" cx="61" cy="61" r="50" />
    <circle class="ring" cx="61" cy="61" r="50" pathLength="100" />
    <g class="pop">
      <path d="M61 42l27 12-27 12-27-12z" fill="var(--art-green-deep)" />
      <path d="M45 61v11c7 7 25 7 32 0V61l-16 7z" fill="var(--art-blue-deep)" />
      <path d="M86 55v15" stroke="var(--art-orange)" stroke-width="3" stroke-linecap="round" />
      <circle cx="86" cy="73" r="4" fill="var(--art-orange)" />
    </g>
  </svg>
</template>

<style scoped>
.track, .ring { fill: none; stroke-width: 11; }
.track { stroke: var(--art-white); opacity: 0.45; }
.ring { stroke: var(--art-white); stroke-dasharray: 100; stroke-linecap: round; transform: rotate(-90deg); transform-origin: 61px 61px; }
.pop { transform-origin: 61px 61px; }
@media (prefers-reduced-motion: no-preference) {
  .ring { animation: draw 0.9s var(--ease-card) 0.15s both; }
}
@keyframes draw { from { stroke-dashoffset: 100; } }
</style>
