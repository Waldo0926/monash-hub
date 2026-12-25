<script setup lang="ts">
/**
 * A figure whose digits slide when it changes.
 *
 * Each digit is a strip of 0 to 9 moved up by the digit's value, so the change
 * is one CSS transform per digit and nothing runs on a timer. Screen readers
 * get the plain value.
 */
const props = defineProps<{ value: string | number }>()
const cells = computed(() => {
  const chars = String(props.value).split('')
  // Keyed from the right, so the units digit stays the units digit when the
  // number grows from 96 to 102.
  return chars.map((char, i) => ({ char, key: chars.length - i, digit: /\d/.test(char) }))
})
</script>

<template>
  <span class="roll" role="img" :aria-label="String(value)">
    <span v-for="cell in cells" :key="cell.key" class="cell" aria-hidden="true">
      <span v-if="cell.digit" class="strip" :style="{ transform: `translateY(-${Number(cell.char) * 10}%)` }">
        <span v-for="n in 10" :key="n">{{ n - 1 }}</span>
      </span>
      <template v-else>{{ cell.char }}</template>
    </span>
  </span>
</template>

<style scoped>
.roll { display: inline-flex; height: 1em; overflow: hidden; line-height: 1; font-variant-numeric: tabular-nums; vertical-align: baseline; }
.cell { display: block; height: 1em; }
.strip { display: block; transition: transform var(--t-roll) var(--ease-card); }
.strip > span { display: block; height: 1em; }
</style>
