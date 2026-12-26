<script setup lang="ts">
const props = withDefaults(defineProps<{ unit: any; showSourceBadge?: boolean }>(), {
  showSourceBadge: true
})
const { $t, $term } = useNuxtApp() as any
const { locale } = useLocale()
const { cnReadonly } = useSiteMode()
const { withYear } = useHandbookYear()
const { hasUnit, quickAdd } = usePlan()

// Older API responses have no exam_status; work it out from has_exam then.
const status = computed<string>(() => props.unit.exam_status
  || (props.unit.has_exam === true ? 'exam' : props.unit.has_exam === false ? 'none' : 'unknown'))
const statusPill = computed(() => (({ none: 'pill--ok', exam: 'pill--warn', final: 'pill--warn' } as Record<string, string>)[status.value] || 'pill--veil'))

// "60" from the Handbook reads as 60%; anything else ("Pass/Fail") as written.
const weight = (value: string | null) => (value && /^\d+(\.\d+)?$/.test(value.trim()) ? `${value.trim()}%` : value)
const items = computed(() => ((props.unit.assessment_items || []) as { name: string; weight: string | null }[]))
const moreItems = computed(() => Math.max(0, (props.unit.assessment_count || 0) - items.value.length))

const offerings = computed(() => (props.unit.offerings || []) as { campus: string; teaching_period: string }[])
/** Every campus once. The dots already say which semester. */
const campuses = computed(() => {
  const names = [...new Set(offerings.value.map(o => $term('campus', o.campus) as string))]
  const shown = names.slice(0, 3).join(locale.value === 'zh' ? '、' : ', ')
  return names.length > 3 ? `${shown} ${$t('units.more', { count: names.length - 3 })}` : shown
})
const everyOffering = computed(() => offerings.value
  .map(o => `${$term('campus', o.campus)} ${$term('period', o.teaching_period)}`).join('\n'))

const inPlan = computed(() => hasUnit(props.unit.unit_code))
function onQuickAdd() {
  if (inPlan.value) {
    navigateTo('/plan')
    return
  }
  const periods = ((props.unit.offerings || []) as { teaching_period?: string }[])
    .map(o => o.teaching_period || '')
    .filter(Boolean)
  quickAdd(props.unit.unit_code, periods)
}
</script>

<template>
  <NuxtLink :to="withYear(`/units/${unit.unit_code}`)" class="unit blk" :class="`blk--${unitTone(unit.unit_code)}`">
    <div class="top">
      <span class="code">{{ unit.unit_code }}</span>
      <span class="pill" :class="statusPill" :title="$t(`units.statusHint.${status === 'final' ? 'exam' : status}`)">
        {{ $t(`units.status.${status}`) }}
      </span>
    </div>
    <h3 class="title">{{ unit.title }}</h3>
    <p v-if="!cnReadonly && unit.rating?.count" class="rating" :title="$t('reviews.cardTitle')">
      <StarRating :value="unit.rating.average" size="sm" />
      <strong>{{ Number(unit.rating.average).toFixed(1) }}</strong>
      <span>({{ unit.rating.count }}) {{ $t('badge.community') }}</span>
    </p>
    <p v-if="items.length" class="assessments">
      <span v-for="(item, i) in items" :key="i" class="item">{{ item.name }}<b v-if="item.weight">{{ weight(item.weight) }}</b></span>
      <span v-if="moreItems" class="item">{{ $t('units.more', { count: moreItems }) }}</span>
    </p>
    <p class="where" :title="everyOffering || undefined">
      <span>{{ campuses || $t('units.noOfferings') }}</span>
      <span>{{ unit.credit_points }} {{ $t('units.creditPoints') }}</span>
      <span v-if="unit.level">{{ $term('level', unit.level) }}</span>
      <span v-if="showSourceBadge">Handbook {{ unit.academic_year }}</span>
    </p>
    <div class="foot">
      <UnitDots :offerings="unit.offerings" class="on-block" />
      <ClientOnly>
        <button
          type="button"
          class="plan-btn press"
          :class="{ 'plan-btn--in': inPlan }"
          :aria-label="inPlan ? (locale === 'zh' ? '查看选课规划' : 'View in plan') : (locale === 'zh' ? `将${unit.unit_code}加入选课规划` : `Add ${unit.unit_code} to plan`)"
          @click.prevent.stop="onQuickAdd"
        >
          <PlanIcon :name="inPlan ? 'check' : 'plus'" :size="17" />
          <span>{{ inPlan ? (locale === 'zh' ? '已加入' : 'Planned') : (locale === 'zh' ? '加规划' : 'Plan') }}</span>
        </button>
        <template #fallback><span class="plan-gap" /></template>
      </ClientOnly>
    </div>
  </NuxtLink>
</template>

<style scoped>
.unit { display: flex; flex-direction: column; min-height: 176px; padding: 18px; }
.top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px; }
.code { font-size: 1.5625rem; font-weight: 700; line-height: 1.15; letter-spacing: -0.02em; }
.title { margin: 5px 0 0; font-size: var(--text-body); font-weight: 700; line-height: 1.4; }
.unit p { margin: 8px 0 0; color: var(--on-block); font-size: var(--text-xs); line-height: 1.5; }
.rating { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; }
.rating strong { color: var(--text); }
.assessments { display: flex; flex-wrap: wrap; gap: 0 10px; }
.assessments b { margin-left: 4px; color: var(--text); font-variant-numeric: tabular-nums; }
/* Every part starts with a dot in a 15px gutter, and the gutter is cut off at
   the edge. A part that moves to the next line leaves no dot behind. */
.unit .where { display: flex; flex-wrap: wrap; margin-left: -15px; clip-path: inset(0 0 0 15px); }
.where span { padding-left: 15px; }
.where span::before { content: '·'; display: inline-block; width: 15px; margin-left: -15px; text-align: center; }
.foot { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: auto; padding-top: 14px; }
.on-block :deep(i:not(.on)) { background: var(--veil); color: var(--on-block); }
.plan-btn {
  display: inline-flex; align-items: center; gap: 5px; min-height: 44px; padding: 0 15px 0 12px;
  border: 0; border-radius: var(--radius-pill); background: var(--ink); color: var(--text-inverse);
  font: inherit; font-size: var(--text-sm); font-weight: 600; white-space: nowrap; cursor: pointer;
}
.plan-btn--in { background: var(--lime-deep); color: var(--on-lime-deep); }
.plan-gap { height: 44px; }
</style>
