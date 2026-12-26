<script setup lang="ts">
/** The four free study tools as cards, on /tools and at the end of /mamo. */
import { STUDY_TOOLS } from '~/data/studyTools'

const { locale } = useLocale()
const lang = computed(() => (locale.value === 'zh' ? 'zh' : 'en'))
</script>

<template>
  <ul class="g g--4 cards">
    <li v-for="(tool, i) in STUDY_TOOLS" :key="tool.slug">
      <NuxtLink :to="`/tools/${tool.slug}`" class="blk card rise" :class="`blk--${tool.tint}`" :style="{ '--i': i }">
        <strong class="blk-title">{{ tool.name[lang] }}</strong>
        <span class="blk-note">{{ tool.summary[lang] }}</span>
        <span class="open">{{ lang === 'zh' ? '看介绍' : 'Read more' }}<PlanIcon name="chevron" :size="15" /></span>
      </NuxtLink>
    </li>
  </ul>
</template>

<style scoped>
.cards { margin: 0; padding: 0; list-style: none; }
.card { display: flex; flex-direction: column; gap: 8px; height: 100%; }
.card .blk-title { font-size: var(--text-block); }
.open { display: inline-flex; align-items: center; gap: 2px; margin-top: auto; padding-top: 6px; font-size: var(--text-sm); font-weight: 600; }
@media (max-width: 700px) { .cards { grid-template-columns: minmax(0, 1fr); } }
</style>
