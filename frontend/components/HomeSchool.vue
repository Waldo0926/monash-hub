<script setup lang="ts">
/**
 * Next class and next assignment on the home page.
 *
 * Only drawn once the reader has read something on /school or picked a calendar
 * file, so everyone else sees the home page as it was.
 */
import type { ClassItem } from '~/utils/icalFeed'
import type { TaskRow } from '~/utils/mySchool'

defineProps<{ next?: ClassItem; due?: TaskRow; when: (at: number) => string }>()
const { $t } = useNuxtApp()
</script>

<template>
  <div v-if="next || due" class="g g--2 g--stack">
    <NuxtLink v-if="next" to="/school" class="blk blk--lime">
      <span class="blk-note">{{ $t('school.nextClass') }}</span>
      <b class="blk-title">{{ next.code || next.name }} {{ next.type }}</b>
      <span class="blk-note">{{ [when(next.start), next.place].filter(Boolean).join(' · ') }}</span>
    </NuxtLink>
    <NuxtLink v-if="due" to="/school" class="blk blk--pink">
      <span class="blk-note">{{ $t('school.nextDue') }}</span>
      <b class="blk-title">{{ due.code }} {{ due.name }}</b>
      <span class="blk-note">{{ when(due.at) }}</span>
    </NuxtLink>
  </div>
</template>

<style scoped>
.blk > span { display: block; }
</style>
