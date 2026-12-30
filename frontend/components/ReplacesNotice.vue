<script setup lang="ts">
/**
 * On a new unit's page: which closing units the faculty sends here.
 *
 * TeachOutNotice says it on the old unit ("Replace with FIT2115"), but a
 * student who opens FIT2115 first had no way to tell it is what FIT1008 became.
 * The rows are the faculty's own, in its words. The reader's campus is shown
 * when its list has any, otherwise the other campus's, always named.
 */
import { teachOutFor, teachOutRegion, type TeachOutRegion } from '~/utils/teachOut'

type Entry = { code: string; title: string; course: string; plan: string; source: string; applies_to?: string | null }
type Source = { title: string; url: string; last_checked: string | null }

const props = defineProps<{ code: string; entries: Entry[]; sources: Record<string, Source>; campus: string }>()

const region = computed<TeachOutRegion>(() => {
  const home = teachOutRegion(props.campus)
  if (teachOutFor(props.entries, home).length) return home
  return home === 'malaysia' ? 'australia' : 'malaysia'
})
const rows = computed(() => teachOutFor(props.entries, region.value))
const pages = computed(() => [...new Set(rows.value.map(r => r.source))].map(slug => props.sources[slug]).filter(p => !!p))
</script>

<template>
  <section class="replaces blk blk--butter" aria-labelledby="replaces-title">
    <h2 id="replaces-title">{{ $t('replaces.title', { code }) }}</h2>
    <p class="small region">{{ $t(`teachOut.region.${region}`) }}</p>
    <ul>
      <li v-for="(row, i) in rows" :key="i">
        <p><NuxtLink :to="`/units/${row.code}`" class="code">{{ row.code }}</NuxtLink> {{ row.title }}</p>
        <p class="small">{{ row.plan }}<template v-if="row.course"> · {{ row.course }}</template></p>
      </li>
    </ul>
    <p class="tiny">{{ $t('replaces.caution') }}</p>
    <p v-for="page in pages" :key="page.url" class="tiny">
      {{ $t('teachOut.source') }}<a :href="page.url" rel="noopener external" target="_blank">{{ page.title }}</a>
      <template v-if="page.last_checked"> · <LastChecked :value="page.last_checked" /></template>
    </p>
  </section>
</template>

<style scoped>
.replaces { margin-bottom: 16px; }
.replaces h2 { margin: 0 0 var(--s2); font-size: var(--text-block); }
.replaces p { margin: 0; }
.replaces .small, .replaces .tiny { color: var(--on-block); }
.region { font-weight: 600; }
ul { margin: var(--s3) 0; padding: 0; list-style: none; display: grid; gap: var(--s3); }
.code { color: inherit; font-weight: 700; text-decoration: underline; text-underline-offset: 2px; }
.tiny a { color: inherit; text-decoration: underline; }
.tiny { overflow-wrap: anywhere; }
</style>
