<script setup lang="ts">
/**
 * The Monash Hub mark, drawn from assets/logo.svg.
 *
 * To change the logo, replace that one file and run
 * `node scripts/make-icons.mjs`, which redraws the favicon, the home screen
 * icons and the share image from it.
 */
import logo from '~/assets/logo.svg?raw'

withDefaults(defineProps<{ size?: number; tone?: 'onDark' | 'onLight' }>(), { size: 32, tone: 'onLight' })
</script>

<template>
  <!-- eslint-disable-next-line vue/no-v-html -->
  <span class="logo" role="img" aria-label="Monash Hub" :style="{ width: `${size}px`, height: `${size}px` }" v-html="logo" />
</template>

<style scoped>
.logo { display: block; flex: none; line-height: 0; }
.logo :deep(svg) { display: block; width: 100%; height: 100%; }
</style>
