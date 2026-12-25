<script setup lang="ts">
/**
 * How one fee moved since last year, under the amount it belongs to.
 * Nothing is shown when last year's fee is not known, which is different
 * from "no change".
 */
import { formatAmount, formatDelta, type FeeDelta } from '~/utils/tuition'

const props = defineProps<{ delta: FeeDelta | null; year?: number | null }>()
const { $t } = useNuxtApp()
/** The amount and the percentage, so a narrow column breaks between them and not inside one. */
const pieces = computed(() => {
  if (!props.delta || !props.year) return []
  const text = props.delta.diff === 0
    ? $t('fees.sameAs', { year: props.year })
    : $t('fees.changeSince', { year: props.year, change: formatDelta(props.delta) })
  return text.split(/ (?=\()/)
})
</script>

<template>
  <span
    v-if="delta && year"
    class="delta"
    :class="{ 'delta--same': delta.diff === 0 }"
    :title="$t('fees.previousAmount', { year, amount: formatAmount({ value: delta.previous, written: '', label: null }) })"
  >
    <template v-for="(piece, i) in pieces" :key="i"><span class="piece">{{ piece }}</span>{{ ' ' }}</template>
  </span>
</template>

<style scoped>
.delta { display: block; font: 400 0.75rem/1.4 var(--font); color: var(--warning); cursor: help; }
.piece { white-space: nowrap; }
.delta--same { color: var(--muted); }
</style>
