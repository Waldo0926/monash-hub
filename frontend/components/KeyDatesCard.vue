<script setup lang="ts">
/**
 * The next date that matters at the student's campus, for the home page.
 *
 * Everything comes from /v1/key-dates, which reads the official date pages. The
 * days are counted from the campus's own today, which the API reports, so the
 * server and the browser draw the same number and a student abroad sees the
 * right one. Holidays do not take the headline, only the lines under it.
 */
import {
  KEY_DATE_TEXT, dayNumber, keyDateLabel, keyDateRange, keyDateShort, keyDateWeekOf, weekdayName,
  type KeyDate, type KeyDates
} from '~/utils/keyDates'

const campus = defineModel<'malaysia' | 'australia'>('campus', { required: true })
const props = defineProps<{ data: KeyDates | null | undefined }>()

const { locale } = useLocale()
const lang = computed<'en' | 'zh'>(() => (locale.value === 'zh' ? 'zh' : 'en'))
const t = computed(() => KEY_DATE_TEXT[lang.value])

const items = computed(() => props.data?.items ?? [])
const first = computed(() => items.value.find(item => item.kind !== 'holiday') ?? items.value[0] ?? null)
const next = computed(() => {
  const item = first.value
  if (!item || !props.data) return null
  const days = dayNumber(item.date) - dayNumber(props.data.today)
  const underway = days <= 0
  const label = keyDateShort(item, lang.value)
  return {
    days,
    underway,
    title: lang.value === 'zh' && !underway ? `距离${label}` : label,
    note: [
      keyDateRange(item, lang.value, props.data.today),
      item.end ? null : weekdayName(item.date, lang.value),
      keyDateLabel(item, lang.value).sub
    ].filter(Boolean).join(lang.value === 'zh' ? '，' : ', ')
  }
})
const later = computed(() => items.value.filter(item => item !== first.value && !isPast(item)).slice(0, 3))
function isPast(item: KeyDate) {
  return !!props.data && dayNumber(item.end ?? item.date) <= dayNumber(props.data.today)
}
const range = (item: KeyDate) => keyDateRange(item, lang.value, props.data?.today)

const week = computed(() => (props.data ? keyDateWeekOf(props.data.today) : []))
const options = ['malaysia', 'australia'] as const
</script>

<template>
  <section class="blk blk--lime dates rise" aria-labelledby="dates-title">
    <div class="top">
      <div class="seg" role="group" :aria-label="t.switcher">
        <button v-for="option in options" :key="option" type="button" :aria-pressed="campus === option" @click="campus = option">
          {{ t.campus[option] }}
        </button>
      </div>
      <NuxtLink to="/dates" class="all">{{ lang === 'zh' ? '全部日期' : 'All dates' }}<PlanIcon name="chevron" :size="15" /></NuxtLink>
    </div>

    <template v-if="next">
      <h2 id="dates-title" class="blk-title">{{ next.title }}</h2>
      <p class="count">
        <b v-if="next.underway" class="fig now">{{ t.underway }}</b>
        <template v-else><b class="fig fig--xl">{{ next.days }}</b> <b class="unit">{{ lang === 'zh' ? '天' : next.days === 1 ? 'day' : 'days' }}</b></template>
      </p>
      <p class="blk-note">{{ next.note }}</p>
      <ArtCalendar class="art" />
      <div class="foot">
        <ol class="week" aria-hidden="true">
          <li v-for="day in week" :key="day.iso" :class="{ on: day.iso === data?.today }">
            {{ lang === 'zh' ? weekdayName(day.iso, 'zh').slice(1) : weekdayName(day.iso, 'en').slice(0, 2) }}<b>{{ day.day }}</b>
          </li>
        </ol>
        <ul v-if="later.length" class="later">
          <li v-for="item in later" :key="`${item.date}${item.kind}${item.period}${item.name}`">
            <span>{{ range(item) }}</span>{{ keyDateShort(item, lang) }}
          </li>
        </ul>
      </div>
    </template>
    <template v-else>
      <h2 id="dates-title" class="blk-title">{{ t.title }}</h2>
      <p class="blk-note">{{ t.empty }}</p>
    </template>
  </section>
</template>

<style scoped>
.dates { display: flex; flex-direction: column; }
.top { display: flex; align-items: center; justify-content: space-between; gap: var(--s2); margin: -6px 0 14px -4px; }
.seg { display: inline-flex; padding: 3px; border-radius: var(--radius-pill); background: var(--veil); }
.seg button {
  min-height: 38px;
  padding: 0 13px;
  border: 0;
  border-radius: var(--radius-pill);
  background: none;
  color: var(--on-block);
  font: inherit;
  font-size: var(--text-xs);
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;
}
.seg button[aria-pressed='true'] { background: var(--lime-deep); color: var(--on-lime-deep); }
.all { display: inline-flex; align-items: center; min-height: 44px; color: var(--on-block); font-size: var(--text-sm); white-space: nowrap; }
.count { margin: 8px 0 4px; }
.now { font-size: 2.75rem; }
.unit { font-size: 1.5rem; }
.art { position: absolute; top: 74px; right: 16px; width: 128px; height: 128px; }
.foot { margin-top: auto; padding-top: 18px; }
.week { display: grid; grid-template-columns: repeat(7, 1fr); gap: 7px; margin: 0; padding: 0; list-style: none; }
.week li { padding: 8px 0; border-radius: 16px; background: var(--veil); font-size: var(--text-xs); line-height: 1.45; text-align: center; }
.week b { display: block; font-size: 1.0625rem; font-variant-numeric: tabular-nums; }
.week .on { background: var(--lime-deep); color: var(--on-lime-deep); }
.later { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 3px 14px; margin: 14px 0 0; padding: 0; color: var(--on-block); font-size: var(--text-sm); list-style: none; }
.later li { display: contents; }
.later span { font-variant-numeric: tabular-nums; }
@media (max-width: 960px) {
  .art { top: 66px; right: 10px; width: 100px; height: 100px; }
  .blk-title { padding-right: 96px; }
}
@media (max-width: 700px) {
  .week { gap: 5px; }
  .week li { border-radius: 13px; }
  .week b { font-size: 0.9375rem; }
}
</style>
