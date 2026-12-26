<script setup lang="ts">
/**
 * Every Monash Malaysia tuition fee on one page.
 *
 * The rows are the official /ugfees and /pgfees tables as last read, grouped the
 * way Monash groups them: by level, then by school. A degree page shows its own
 * row; this page is for comparing, and for the rows that are not one degree
 * (Monash English, a PhD in each school, the two DHES streams).
 */
import { deltaAt, feeNote, feeTitle, filterFees, formatAmount, type FeeRow } from '~/utils/tuition'

type Source = { title: string; url: string; level: string; last_checked: string | null }
type Table = {
  year: number | null
  sections: { source: string; year?: number | null; level: string; schools: { school: string; rows: FeeRow[] }[] }[]
  general: string[]
  sources: Record<string, Source>
  previous: { year: number; kind: 'versions' | 'printed'; sources: Record<string, { title: string; url: string; read_on?: string }> } | null
}

const { $t } = useNuxtApp()
const { locale } = useLocale()
const zh = computed(() => locale.value === 'zh')
const route = useRoute()
const router = useRouter()

const { data, error } = await useApiFetch<Table>('/v1/fees')
useErrorStatus(error)

const query = ref(String(route.query.q || ''))
watch(query, (q) => {
  router.replace({ query: q.trim() ? { q: q.trim() } : {} })
})

const sections = computed(() =>
  (data.value?.sections || [])
    .map(section => ({
      ...section,
      schools: section.schools
        .map(group => ({ ...group, rows: filterFees(group.rows, query.value) }))
        .filter(group => group.rows.length)
    }))
    .filter(section => section.schools.length)
)

const empty = computed(() => !data.value?.sections?.length)


function label(row: FeeRow) {
  const title = feeTitle(row, locale.value)
  return row.variant ? `${title}, ${row.variant}` : title
}

/**
 * How long the bar under a yearly fee is, against the dearest yearly fee on
 * the page. A full-course price is not comparable with one year, so it has none.
 */
const dearest = computed(() => Math.max(0, ...(data.value?.sections || [])
  .flatMap(s => s.schools.flatMap(g => g.rows))
  .filter(row => row.basis === 'per_year')
  .map(row => row.international[0]?.value ?? 0)))
function share(row: FeeRow): number {
  const value = row.international[0]?.value
  return row.basis === 'per_year' && value && dearest.value ? (value / dearest.value) * 100 : 0
}

/** The undergraduate table gives a bare number of years ("3"). */
function duration(text: string) {
  return /^\d+(\.\d+)?$/.test(text) ? $t('courses.years', { n: text }) : text
}

function schoolName(key: string) {
  const text = $t(`fees.school.${key}`)
  return text === `fees.school.${key}` ? key : text
}

function modeName(mode: string | null) {
  if (!mode) return ''
  const key = `fees.mode.${mode.toLowerCase().replace(/\s+/g, '')}`
  const text = $t(key)
  return text === key ? mode : text
}

const title = computed(() =>
  data.value?.year ? $t('fees.title', { year: data.value.year }) : $t('fees.titleNoYear')
)
useSeoMeta({ title, description: () => $t('fees.lede') })
</script>

<template>
  <div class="page container fees">
    <ErrorState v-if="error" :error="error" />
    <template v-else>
      <NuxtLink to="/courses" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ $t('courses.title') }}</NuxtLink>
      <h1 class="page-h1 rise">{{ title }}</h1>
      <p class="lead rise" style="--i: 1">{{ $t('fees.lede') }}</p>

      <NuxtLink to="/fees/planner" class="blk blk--butter blk--hero planner rise" style="--i: 2">
        <span class="grow">
          <b class="big">{{ zh ? '算算读完一共要多少' : 'What will the whole degree cost' }}</b>
          <span class="blk-note">{{ zh ? '学费、奖学金减免和生活费一起算' : 'Tuition, discounts and living costs together' }}</span>
          <span class="btn btn--ink">{{ zh ? '开始估算' : 'Start the estimate' }}</span>
        </span>
        <ArtWallet class="art" />
      </NuxtLink>

      <EmptyState v-if="empty" :title="$t('fees.emptyTitle')" :hint="$t('fees.emptyBody')" />
      <template v-else>
        <div class="find">
          <label class="filter-box">
            <PlanIcon name="search" :size="20" />
            <input
              v-model="query"
              class="filter"
              type="search"
              :placeholder="$t('fees.filter')"
              :aria-label="$t('fees.filter')"
              autocomplete="off"
            />
          </label>
          <a v-for="section in sections" :key="section.source" class="chip-link" :href="`#fees-${section.level}`">{{ $t(`fees.level.${section.level}`) }}</a>
        </div>

        <ul class="keys blk small">
          <li>{{ $t('fees.keyBasis') }}</li>
          <li>{{ $t('fees.excludes') }}</li>
          <li>{{ $t('fees.noTotal') }}</li>
          <li v-if="data?.previous">
            {{ $t(data.previous.kind === 'printed' ? 'fees.previousNote' : 'fees.previousNoteStored', { year: data.previous.year }) }}
            <template v-for="([key, source], n) in Object.entries(data.previous.sources)" :key="key">
              <template v-if="n">, </template>
              <a :href="source.url" rel="noopener external" target="_blank">{{ source.title }}</a>
            </template>
          </li>
        </ul>

        <p v-if="!sections.length" class="small muted">{{ $t('fees.noMatch', { q: query }) }}</p>

        <section v-for="section in sections" :key="section.source" class="level" :id="`fees-${section.level}`">
          <h2>{{ $t(`fees.level.${section.level}`) }}<span v-if="section.year"> {{ section.year }}</span></h2>
          <p class="tiny muted">
            <a :href="data!.sources[section.source]?.url" rel="noopener external" target="_blank">{{ data!.sources[section.source]?.title }}</a>
            <template v-if="data!.sources[section.source]?.last_checked">
              <LastChecked :value="data!.sources[section.source]!.last_checked" />
            </template>
          </p>

          <div v-for="group in section.schools" :key="group.school" class="school">
            <h3>{{ schoolName(group.school) }}</h3>
            <div class="table blk blk--plain" role="table" :aria-label="schoolName(group.school)">
              <div class="tr th" role="row">
                <span role="columnheader">{{ $t('fees.course') }}</span>
                <span role="columnheader">{{ $t('fees.domestic') }}</span>
                <span role="columnheader">{{ $t('fees.international') }}</span>
                <span role="columnheader">{{ $t('fees.basis') }}</span>
              </div>
              <div v-for="(row, i) in group.rows" :key="i" class="tr" role="row">
                <span class="name" role="cell">
                  <b>{{ label(row) }}</b>
                  <span v-if="locale === 'zh' && row.title_zh" class="tiny muted en">{{ row.title }}</span>
                  <span class="tiny muted">
                    <template v-if="row.duration && !row.variant">{{ duration(row.duration) }}</template>
                    <template v-if="row.mode">{{ row.duration && !row.variant ? (zh ? '，' : ', ') : '' }}{{ modeName(row.mode) }}</template>
                  </span>
                  <span v-if="row.covers.length" class="tiny muted covers">
                    {{ $t('fees.covers') }}{{ locale === 'zh' ? '：' : ': ' }}{{ row.covers.join(', ') }}
                  </span>
                  <span v-if="row.note" class="tiny note">{{ feeNote(row.note, locale) }}</span>
                  <span v-if="row.unreadable" class="tiny warn">{{ $t('fees.unreadable') }}</span>
                </span>
                <span class="money" role="cell" :data-label="$t('fees.domestic')">
                  <span v-for="(a, n) in row.domestic" :key="n">
                    {{ formatAmount(a) }}<small v-if="a.label"> {{ a.label }}</small>
                    <FeeDelta :delta="deltaAt(row.change, 'domestic', n)" :year="row.change?.year" />
                  </span>
                </span>
                <span class="money" role="cell" :data-label="$t('fees.international')">
                  <span v-for="(a, n) in row.international" :key="n">
                    {{ formatAmount(a) }}<small v-if="a.label"> {{ a.label }}</small>
                    <FeeDelta :delta="deltaAt(row.change, 'international', n)" :year="row.change?.year" />
                  </span>
                  <span v-if="share(row)" class="meter" aria-hidden="true"><i class="grow-x" :style="{ width: `${share(row)}%` }" /></span>
                </span>
                <span role="cell" :data-label="$t('fees.basis')">
                  <span v-if="row.basis" class="pill" :class="{ 'pill--warn': row.basis === 'full_course' }">{{ $t(`fees.basis.${row.basis}`) }}</span>
                </span>
              </div>
            </div>
          </div>
        </section>

        <section v-if="data?.general?.length" class="blk general">
          <h2 class="blk-title">{{ $t('fees.general') }}</h2>
          <ul class="small">
            <li v-for="line in data.general" :key="line">{{ line }}</li>
          </ul>
        </section>
      </template>
    </template>
  </div>
</template>

<style scoped>
.fees { padding-block: var(--s4) var(--s8); }
.back { gap: 4px; min-height: 44px; }
.back :deep(svg) { transform: rotate(180deg); }
.planner { display: flex; align-items: center; justify-content: space-between; gap: var(--s4); color: var(--text); }
.planner .grow { display: grid; justify-items: start; gap: 6px; }
.planner .btn { margin-top: 10px; }
.big { text-wrap-style: balance; font-size: var(--text-h2, 1.5rem); line-height: 1.3; }
.art { flex: none; width: 150px; height: 130px; }

.find { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); margin: 22px 0 14px; }
.filter-box { display: flex; flex: 1 1 280px; align-items: center; gap: 10px; min-height: 52px; padding: 0 18px; border-radius: var(--radius-pill); background: var(--surface); box-shadow: inset 0 0 0 1px var(--border-strong); color: var(--muted); }
.filter-box:focus-within { box-shadow: inset 0 0 0 2px var(--brand); }
.filter { flex: 1; min-width: 0; height: 48px; border: 0; background: none; color: var(--text); font: inherit; font-size: 1rem; outline: none; }
.keys { display: grid; gap: 5px; margin: 0; padding: 18px 20px 18px 38px; color: var(--on-block); font-size: var(--text-sm); }

.level { margin-top: var(--s7); scroll-margin-top: calc(var(--header-h) + 16px); }
.level h2 { margin: 0; }
.level h2 span { margin-left: 8px; color: var(--muted); font-weight: 600; }
.level > .tiny { display: flex; flex-wrap: wrap; gap: 0 12px; margin: 2px 0 0; overflow-wrap: anywhere; }
.school { margin-top: 22px; }
.school h3 { margin: 0 0 10px; font-size: 1.125rem; }
.table { padding: 4px 22px; overflow: visible; }
.tr { display: grid; grid-template-columns: minmax(0, 2.1fr) minmax(0, 1fr) minmax(0, 1.15fr) 5.5rem; gap: var(--s4); align-items: start; padding: 15px 0; border-top: 1px solid var(--border); }
.tr:first-child { border-top: 0; }
.th { padding-block: 12px; color: var(--muted); font-size: var(--text-xs); font-weight: 600; }
.name { display: grid; gap: 2px; min-width: 0; }
.name b { font-weight: 600; line-height: 1.45; }
.covers, .note, .warn { overflow-wrap: anywhere; }
.warn { color: var(--warning); }
.money { display: grid; gap: 4px; font-size: 1.0625rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.money small { display: block; color: var(--muted); font-size: var(--text-xs); font-weight: 400; }
.meter { display: block; height: 9px; overflow: hidden; border-radius: var(--radius-pill); background: var(--surface-3); }
.meter i { display: block; height: 100%; border-radius: inherit; background: var(--chart-3); }
.general { margin-top: var(--s6); }
.general ul { display: grid; gap: 5px; margin: 8px 0 0; padding-left: 18px; color: var(--on-block); }

/* On a phone each row becomes a small card, with the fee labels written out. */
@media (max-width: 700px) {
  .art { width: 96px; height: 90px; }
  .th { display: none; }
  .table { padding: 2px 16px; }
  .tr { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px var(--s3); }
  .th + .tr { border-top: 0; }
  .name { grid-column: 1 / -1; }
  .tr > [data-label]::before { display: block; color: var(--muted); font-size: var(--text-xs); font-weight: 400; content: attr(data-label); }
  .tr > [data-label]:last-child { display: flex; grid-column: 1 / -1; align-items: center; gap: var(--s2); }
}
</style>
