<script setup lang="ts">
/**
 * Every upcoming key date for one campus, by month: the full list behind the
 * home-page card.
 *
 * Same source as the card, /v1/key-dates, which reads the census, final
 * assessment and principal dates pages the index already holds. Only the main
 * teaching periods are listed (the API decides which); the page says so and
 * links the official pages for the rest, so nobody reads a missing summer
 * term as "no dates".
 *
 * The campus choice is the home page's cookie, so switching on one switches
 * the other.
 */
import {
  KEY_DATE_TEXT, checkedOnLabel, dayNumber, keyDateCategory, keyDateLabel, keyDateRange,
  type KeyDate, type KeyDateCategory, type KeyDateLang, type KeyDates
} from '~/utils/keyDates'
import { keyDateShort, weekdayName } from '~/utils/keyDates'
import { buildKeyDatesIcs } from '~/utils/calendarIcs'

const config = useRuntimeConfig()
const { locale } = useLocale()
const lang = computed(() => (['zh', 'ja', 'ko'].includes(locale.value) ? locale.value : 'en') as KeyDateLang)
const t = computed(() => KEY_DATE_TEXT[lang.value])

const campus = useCookie<'malaysia' | 'australia'>('mh_home_campus', {
  default: () => 'malaysia',
  maxAge: 60 * 60 * 24 * 365,
  sameSite: 'lax',
  path: '/'
})
if (campus.value !== 'malaysia' && campus.value !== 'australia') campus.value = 'malaysia'

const { data, error, status } = await useLocalisedApiFetch<KeyDates>(
  () => `/v1/key-dates?campus=${campus.value}&limit=150`,
  { watch: [campus] }
)

const showHolidays = ref(true)
const activeCategory = ref<KeyDateCategory>('all')
const activePeriod = ref<string>('all')

const categoryTabs = computed(() => (
  lang.value === 'zh'
    ? [
        { key: 'all' as KeyDateCategory, label: '全部分类' },
        { key: 'semester' as KeyDateCategory, label: '开学与迎新' },
        { key: 'enrol_fees' as KeyDateCategory, label: '选课与缴费' },
        { key: 'exams' as KeyDateCategory, label: '考试与补考' },
        { key: 'grad_me' as KeyDateCategory, label: '毕业与语言班' },
        { key: 'holiday' as KeyDateCategory, label: '公共假期' }
      ]
    : [
        { key: 'all' as KeyDateCategory, label: 'All' },
        { key: 'semester' as KeyDateCategory, label: 'Orientation & term' },
        { key: 'enrol_fees' as KeyDateCategory, label: 'Enrolment & fees' },
        { key: 'exams' as KeyDateCategory, label: 'Exams & results' },
        { key: 'grad_me' as KeyDateCategory, label: 'Graduation & ME' },
        { key: 'holiday' as KeyDateCategory, label: 'Holidays' }
      ]
))

const periodTabs = computed(() => {
  const base = [
    { key: 'all', label: lang.value === 'zh' ? '全部学期' : 'All periods' },
    { key: 'S1-01', label: t.value.period['S1-01'] },
    { key: 'S2-01', label: t.value.period['S2-01'] }
  ]
  if (campus.value === 'malaysia') {
    base.push({ key: 'OCT-MY-01', label: t.value.period['OCT-MY-01'] })
    base.push({ key: 'ME', label: t.value.period.ME })
  }
  return base
})

watch(campus, () => {
  activePeriod.value = 'all'
})

function when(item: KeyDate): string {
  const today = dayNumber(data.value!.today)
  if (dayNumber(item.date) <= today) return t.value.underway
  return t.value.inDays(dayNumber(item.date) - today)
}

// The next academic date gets the same emphasis the card gives it.
const nextAcademic = computed(() => data.value?.items.find(i => i.kind !== 'holiday') ?? null)

const hero = computed(() => {
  const item = nextAcademic.value
  if (!item || !data.value) return null
  const days = dayNumber(item.date) - dayNumber(data.value.today)
  const label = keyDateShort(item, lang.value)
  const zh = lang.value === 'zh'
  return {
    days,
    underway: days <= 0,
    title: zh ? `下一个：${label}` : `Next: ${label}`,
    note: [
      keyDateRange(item, lang.value, data.value.today),
      item.end ? null : weekdayName(item.date, zh ? 'zh' : 'en'),
      keyDateLabel(item, lang.value).sub
    ].filter(Boolean).join(zh ? '，' : ', ')
  }
})

/** The tile colour repeats the category, which the filter above names. */
const TILE: Partial<Record<KeyDateCategory, string>> = {
  semester: 'sky', enrol_fees: 'peach', exams: 'lime', grad_me: 'pink'
}

const months = computed(() => {
  const groups: { key: string; heading: string; rows: any[] }[] = []
  for (const item of data.value?.items ?? []) {
    if (!showHolidays.value && item.kind === 'holiday' && activeCategory.value !== 'holiday') continue
    if (activeCategory.value !== 'all' && keyDateCategory(item.kind) !== activeCategory.value) continue
    if (activePeriod.value !== 'all' && item.period !== activePeriod.value) continue
    const [y, m] = item.date.split('-').map(Number) as [number, number]
    const key = `${y}-${m}`
    let group = groups.at(-1)
    if (!group || group.key !== key) {
      group = { key, heading: t.value.month(y, m), rows: [] }
      groups.push(group)
    }
    group.rows.push({
      item,
      ...keyDateLabel(item, lang.value),
      note: item.end ? keyDateRange(item, lang.value, data.value?.today) : weekdayName(item.date, lang.value === 'zh' ? 'zh' : 'en'),
      day: Number(item.date.slice(8)),
      tile: TILE[keyDateCategory(item.kind)] ?? 'plain',
      when: when(item),
      next: item === nextAcademic.value
    })
  }
  return groups
})
const shown = computed(() => months.value.reduce((n, g) => n + g.rows.length, 0))

const sources = computed(() => Object.values(data.value?.sources ?? {}))
const checkedOn = computed(() => checkedOnLabel(sources.value, lang.value))
const options = ['malaysia', 'australia'] as const

function exportCalendar() {
  if (!data.value?.items?.length || !import.meta.client) return
  const file = buildKeyDatesIcs(data.value, lang.value, showHolidays.value)
  const url = URL.createObjectURL(new Blob([file], { type: 'text/calendar;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = `monash-${campus.value}-key-dates.ics`
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}


useSeoMeta({
  title: () => t.value.pageTitle,
  description: () => t.value.pageLead
})
useHead({ link: [{ rel: 'canonical', href: `${config.public.siteUrl}/dates` }] })
</script>

<template>
  <div class="container dates-page">
    <header class="head">
      <div>
        <h1 class="page-h1 rise">{{ t.pageTitle }}</h1>
        <p class="lead rise" style="--i: 1">{{ lang === 'zh' ? '从Monash官方日期页面读取，按月份排好' : 'Read from the official Monash date pages, month by month.' }}</p>
      </div>
      <div class="controls">
        <div class="seg" role="group" :aria-label="t.switcher">
          <button v-for="option in options" :key="option" type="button" :aria-pressed="campus === option" @click="campus = option">
            {{ t.campus[option] }}
          </button>
        </div>
        <button type="button" class="chip-link" :disabled="!data?.items?.length" @click="exportCalendar">
          <PlanIcon name="download" />{{ lang === 'zh' ? '导出日历' : 'Download calendar' }}
        </button>
      </div>
    </header>

    <section v-if="hero" class="blk blk--lime blk--hero next rise" style="--i: 2">
      <h2 class="blk-title">{{ hero.title }}</h2>
      <p class="count">
        <b v-if="hero.underway" class="fig">{{ t.underway }}</b>
        <template v-else><b class="fig fig--xl">{{ hero.days }}</b> <b class="unit">{{ lang === 'zh' ? '天' : hero.days === 1 ? 'day' : 'days' }}</b></template>
      </p>
      <p class="blk-note">{{ hero.note }}</p>
      <ArtCalendar class="art" />
    </section>

    <div class="chips chips--slide filters" role="group" :aria-label="lang === 'zh' ? '分类' : 'Category'">
      <button
        v-for="cat in categoryTabs"
        :key="cat.key"
        type="button"
        class="chip-link"
        :aria-pressed="activeCategory === cat.key"
        @click="activeCategory = cat.key"
      >
        <i v-if="cat.key !== 'all'" class="dot" :class="`tile--${TILE[cat.key] ?? 'plain'}`" />{{ cat.label }}
      </button>
    </div>
    <div class="chips chips--slide filters" role="group" :aria-label="lang === 'zh' ? '学期' : 'Teaching period'">
      <button
        v-for="p in periodTabs"
        :key="p.key"
        type="button"
        class="chip-link"
        :aria-pressed="activePeriod === p.key"
        @click="activePeriod = p.key"
      >
        {{ p.label }}
      </button>
    </div>
    <div class="line">
      <p class="small muted">
        {{ t.periodsLabel }}{{ t.periods[campus] }}<template v-if="data?.items?.length">{{ lang === 'zh' ? '，' : ', ' }}{{ t.count(shown) }}</template>
      </p>
      <label class="toggle small">
        <input v-model="showHolidays" type="checkbox">
        {{ t.showHolidays }}
      </label>
    </div>

    <div v-if="status === 'pending' && !data" class="loading">
      <Skeleton :lines="6" height="44px" />
    </div>
    <EmptyState v-else-if="error || !months.length" :title="t.empty" />
    <div v-else class="months">
      <section v-for="group in months" :key="group.key" class="blk blk--plain month" :aria-label="group.heading">
        <h2>{{ group.heading }}</h2>
        <ol class="rows">
          <li
            v-for="row in group.rows"
            :key="`${row.item.date}-${row.item.kind}-${row.item.period}-${row.item.name}`"
          >
            <div class="row">
              <span class="tile" :class="`tile--${row.tile}`" aria-hidden="true">{{ row.day }}<template v-if="lang === 'zh'">日</template></span>
              <span class="grow">
                <b :class="{ plain: row.item.kind === 'holiday' }">{{ row.main }}</b>
                <small>
                  <span class="part">{{ row.note }}{{ row.sub ? (lang === 'zh' ? '，' : ', ') : '' }}</span>
                  <span v-if="row.sub" class="part">{{ row.sub }}</span>
                </small>
              </span>
              <span class="when" :class="{ soon: row.next }">{{ row.when }}</span>
            </div>
          </li>
        </ol>
      </section>
    </div>

    <footer class="foot small muted">
      <p>{{ t.otherPeriods }}</p>
      <p>{{ lang === 'zh' ? '导出的日历都是全天事件，避免时区换算出错，具体截止时刻写在事件说明里。导出的是当前列表，以后官网改了日期不会自动同步' : 'Calendar events use all-day markers to avoid timezone mistakes; source times appear in event descriptions. This is a one-time snapshot, not an auto-updating subscription.' }}</p>
      <p v-if="sources.length">
        {{ t.source }}{{ lang === 'zh' ? '：' : ': ' }}<template v-for="(s, i) in sources" :key="s.url">
          <a :href="s.url" rel="noopener external" target="_blank">{{ s.title }} ↗</a><template v-if="i < sources.length - 1">{{ lang === 'zh' ? '、' : ', ' }}</template>
        </template>
        <template v-if="checkedOn">{{ lang === 'zh' ? '，' : ', ' }}{{ t.checked }} {{ checkedOn }}</template>
      </p>
    </footer>
  </div>
</template>

<style scoped>
.dates-page { padding-block: var(--s6) var(--s8); }
.head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: var(--s3) var(--s5); margin-bottom: 22px; }
.head .lead { margin: 0; }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); }
.seg { display: inline-flex; padding: 4px; border-radius: var(--radius-pill); background: var(--surface-3); }
.seg button { min-height: 40px; padding: 0 16px; border: 0; border-radius: var(--radius-pill); background: none; color: var(--on-block); font: inherit; font-size: var(--text-sm); font-weight: 600; cursor: pointer; }
.seg button[aria-pressed='true'] { background: var(--surface); color: var(--text); }
.chip-link:disabled { opacity: 0.5; cursor: default; }

.next { min-height: 190px; margin-bottom: 18px; padding-right: 190px; }
.count { margin: 12px 0 6px; }
.unit { font-size: 1.5rem; }
.art { position: absolute; top: 50%; right: 26px; width: 140px; height: 140px; margin-top: -70px; }

.filters { margin-top: 10px; }
.dot { width: 12px; height: 12px; border-radius: 4px; }
.line { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0 var(--s4); margin: 8px 0 14px; }
.line p { margin: 0; }
.toggle { display: inline-flex; align-items: center; gap: var(--s2); min-height: 44px; cursor: pointer; }
.toggle input { width: 20px; height: 20px; accent-color: var(--brand); }
.loading { display: grid; gap: var(--s2); }

/* Two columns that fill up month by month, so a short month leaves no hole. */
.months { columns: 2; column-gap: 14px; }
.month { margin-bottom: 14px; break-inside: avoid; }
.month h2 { margin-bottom: 4px; font-size: 1.125rem; }
.rows > li > .row { padding: 11px 0; }
.rows b { display: block; font-weight: 600; line-height: 1.45; }
.rows b.plain { font-weight: 400; }
.rows .part { display: inline-block; }
.rows small { display: block; color: var(--muted); font-size: var(--text-sm); line-height: 1.45; }
.tile { display: grid; flex: none; place-items: center; width: 58px; height: 46px; border-radius: 15px; font-weight: 700; font-variant-numeric: tabular-nums; }
.tile--plain { background: var(--surface-3); }
.tile--sky { background: var(--sky); }
.tile--peach { background: var(--peach); }
.tile--lime { background: var(--lime); }
.tile--pink { background: var(--pink); }
.when { flex: none; color: var(--muted); font-size: var(--text-sm); font-variant-numeric: tabular-nums; white-space: nowrap; }
.when.soon { padding: 3px 11px; border-radius: var(--radius-pill); background: var(--pill-ok-bg); color: var(--pill-ok); font-weight: 700; }

.foot { margin-top: var(--s5); }
.foot p { margin: 0 0 var(--s2); }

@media (max-width: 860px) { .months { columns: 1; } }
@media (max-width: 700px) {
  .dates-page { padding-block: var(--s5) var(--s7); }
  .next { min-height: 0; padding-right: 124px; }
  .art { right: 12px; width: 104px; height: 104px; margin-top: -60px; }
  .rows > li > .row { gap: 12px; }
}
</style>
