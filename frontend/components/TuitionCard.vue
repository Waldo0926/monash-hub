<script setup lang="ts">
/**
 * The Monash Malaysia fee for one degree, read from the official fee page.
 *
 * Two things a reader gets wrong most often are written next to every number
 * rather than once in a heading: whether it is for one year or the whole
 * course, and that it is tuition only. A number we could not read stays as
 * Monash printed it, with a line saying so.
 */
import { deltaAt, feeNote, feeTitle, formatAmount, type FeeRow } from '~/utils/tuition'

type Source = { title: string; url: string; last_checked: string | null }

const props = defineProps<{
  fee: {
    year: number | null
    rows: FeeRow[]
    not_listed: { en: string; zh: string; url?: string } | null
    sources: Record<string, Source>
    previous?: { year: number; sources: Record<string, { title: string; url: string }> } | null
  }
}>()

const { locale } = useLocale()

// One row needs no label. Two or more (the DHES streams, Monash English
// lengths) need one each.
const labelled = computed(() => props.fee.rows.length > 1)

function rowLabel(row: FeeRow) {
  return row.variant || feeTitle(row, locale.value)
}
</script>

<template>
  <section class="fee blk blk--peach" aria-labelledby="fee-title">
    <h2 id="fee-title">
      {{ fee.year ? $t('fees.cardTitle', { year: fee.year }) : $t('fees.cardTitleNoYear') }}
    </h2>

    <p v-if="fee.not_listed" class="small">
      {{ feeNote(fee.not_listed, locale) }}
      <a v-if="fee.not_listed.url" :href="fee.not_listed.url" rel="noopener external" target="_blank">{{ $t('fees.coursePage') }}</a>
    </p>

    <div v-for="(row, i) in fee.rows" :key="i" class="row">
      <p v-if="labelled" class="label">{{ rowLabel(row) }}</p>
      <dl class="amounts">
        <div>
          <dt>{{ $t('fees.domestic') }}</dt>
          <dd>
            <span v-for="(a, n) in row.domestic" :key="n" class="amount">
              {{ formatAmount(a) }}<span v-if="a.label" class="tiny muted stream">{{ a.label }}</span>
              <FeeDelta :delta="deltaAt(row.change, 'domestic', n)" :year="row.change?.year" />
            </span>
          </dd>
        </div>
        <div>
          <dt>{{ $t('fees.international') }}</dt>
          <dd>
            <span v-for="(a, n) in row.international" :key="n" class="amount">
              {{ formatAmount(a) }}<span v-if="a.label" class="tiny muted stream">{{ a.label }}</span>
              <FeeDelta :delta="deltaAt(row.change, 'international', n)" :year="row.change?.year" />
            </span>
          </dd>
        </div>
        <div v-if="row.basis">
          <dt>{{ $t('fees.basis') }}</dt>
          <dd><span class="basis" :class="`basis--${row.basis}`">{{ $t(`fees.basis.${row.basis}`) }}</span></dd>
        </div>
      </dl>
      <p v-if="row.unreadable" class="small warn" role="note">{{ $t('fees.unreadable') }}</p>
      <p v-if="row.note" class="small note">
        {{ feeNote(row.note, locale) }}
        <a v-if="row.note.url" :href="row.note.url" rel="noopener external" target="_blank">{{ $t('fees.coursePage') }}</a>
      </p>
    </div>

    <p class="tiny">{{ $t('fees.excludes') }}</p>
    <p class="tiny sources">
      {{ $t('fees.source') }}
      <template v-for="([slug, source], n) in Object.entries(fee.sources)" :key="slug">
        <template v-if="n">, </template>
        <a :href="source.url" rel="noopener external" target="_blank">{{ source.title }}</a>
        <template v-if="source.last_checked"> · <LastChecked :value="source.last_checked" /></template>
      </template>
      · <NuxtLink to="/fees">{{ $t('fees.all') }}</NuxtLink>
    </p>
    <p v-if="fee.previous" class="tiny sources">
      {{ $t('fees.previousSource', { year: fee.previous.year }) }}
      <template v-for="([key, source], n) in Object.entries(fee.previous.sources)" :key="key">
        <template v-if="n">, </template>
        <a :href="source.url" rel="noopener external" target="_blank">{{ source.title }}</a>
      </template>
    </p>
  </section>
</template>

<style scoped>
.fee h2 { margin: 0 0 var(--s3); font-size: var(--text-body); }
.row { padding: 14px 0 0; }
.row + .row { margin-top: 14px; border-top: 1px solid var(--veil); }
.row:first-of-type { padding-top: 0; }
.label { margin: 0 0 var(--s2); font-weight: 700; }
.amounts { display: flex; flex-wrap: wrap; gap: 14px var(--s5); margin: 0; }
.amounts dt { color: var(--on-block); font-size: var(--text-sm); }
.amounts dd { margin: 0; display: grid; gap: 4px; }
.amount { font-size: 1.625rem; font-weight: 700; line-height: 1.25; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.amount :deep(.delta) { color: var(--on-block); letter-spacing: 0; }
.stream { display: block; color: var(--on-block); font-weight: 400; letter-spacing: 0; }
.basis { display: inline-block; padding: 3px 11px; border-radius: var(--radius-pill); background: var(--veil); font-size: var(--text-xs); font-weight: 600; }
.warn { margin: var(--s2) 0 0; font-weight: 600; }
.note { margin: var(--s2) 0 0; }
.fee .tiny { margin: var(--s2) 0 0; color: var(--on-block); overflow-wrap: anywhere; }
.fee .sources a { color: inherit; text-decoration: underline; }
</style>
