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
const statusTone = computed(() => (status.value === 'final' ? 'exam' : status.value))

// "60" from the Handbook reads as 60%; anything else ("Pass/Fail") as written.
const weight = (value: string | null) => (value && /^\d+(\.\d+)?$/.test(value.trim()) ? `${value.trim()}%` : value)
const items = computed(() => ((props.unit.assessment_items || []) as { name: string; weight: string | null }[]))
const moreItems = computed(() => Math.max(0, (props.unit.assessment_count || 0) - items.value.length))

const offeringSummary = computed(() => {
  const list = (props.unit.offerings || []) as { campus: string; teaching_period: string }[]
  if (!list.length) return ''
  const shown = list.slice(0, 3).map(o => `${$term('campus', o.campus)} · ${$term('period', o.teaching_period)}`)
  if (list.length > 3) shown.push($t('units.more', { count: list.length - 3 }))
  return shown.join(' / ')
})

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
  <NuxtLink :to="withYear(`/units/${unit.unit_code}`)" class="unit card">
    <div class="top">
      <span class="code mono">{{ unit.unit_code }}</span>
      <span
        class="status"
        :class="`status--${statusTone}`"
        :title="$t(`units.statusHint.${status === 'final' ? 'exam' : status}`)"
      >
        <span class="dot" aria-hidden="true" />{{ $t(`units.status.${status}`) }}
      </span>
    </div>
    <h3 class="title">{{ unit.title }}</h3>
    <p
      v-if="!cnReadonly && unit.rating?.count"
      class="rating tiny"
      :title="$t('reviews.cardTitle')"
    >
      <StarRating :value="unit.rating.average" size="sm" />
      <strong>{{ Number(unit.rating.average).toFixed(1) }}</strong>
      <span class="muted">({{ unit.rating.count }})</span>
      <span class="rating-source">{{ $t('badge.community') }}</span>
    </p>
    <p v-if="items.length" class="assessments small">
      <template v-for="(item, i) in items" :key="i">
        <span v-if="i" class="sep" aria-hidden="true"> · </span>
        <span class="item">{{ item.name }}<b v-if="item.weight" class="weight">{{ weight(item.weight) }}</b></span>
      </template>
      <span v-if="moreItems" class="muted"> · {{ $t('units.more', { count: moreItems }) }}</span>
    </p>
    <p class="offerings tiny muted">
      <template v-if="offeringSummary">{{ offeringSummary }}</template>
      <template v-else>{{ $t('units.noOfferings') }}</template>
    </p>
    <div class="meta tiny muted">
      <span>{{ unit.credit_points }} {{ $t('units.creditPoints') }}<span v-if="unit.level"> · {{ $term('level', unit.level) }}</span></span>
      <div class="meta-right">
        <SourceBadge v-if="showSourceBadge" kind="handbook" />
        <ClientOnly>
          <button
            type="button"
            class="plan-btn"
            :class="{ 'plan-btn--in': inPlan }"
            :aria-label="inPlan ? (locale === 'zh' ? '查看选课规划' : 'View in plan') : (locale === 'zh' ? `将${unit.unit_code}加入选课规划` : `Add ${unit.unit_code} to plan`)"
            @click.prevent.stop="onQuickAdd"
          >
            <PlanIcon :name="inPlan ? 'check' : 'plus'" :size="13" />
            <span>{{ inPlan ? (locale === 'zh' ? '已加入' : 'Planned') : (locale === 'zh' ? '加规划' : 'Plan') }}</span>
          </button>
        </ClientOnly>
      </div>
    </div>
  </NuxtLink>
</template>

<style scoped>
.unit {
  display: flex;
  flex-direction: column;
  padding: var(--s4);
  color: inherit;
  transition: border-color 0.16s var(--ease-out), box-shadow 0.16s var(--ease-out);
}
.unit:hover { text-decoration: none; border-color: var(--border-strong); box-shadow: var(--shadow); }
.top { display: flex; align-items: center; justify-content: space-between; gap: var(--s3); }
.code { font-weight: 700; color: var(--navy); font-size: var(--text-sm); }
.title { margin: var(--s2) 0 var(--s2); font-size: var(--text-body); line-height: 1.35; }

.status {
  flex: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 10px;
  border-radius: var(--radius-pill);
  font-size: var(--text-xs);
  font-weight: 600;
  white-space: nowrap;
}
.status .dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.status--none { background: var(--success-bg); color: var(--success); }
.status--quiz { background: var(--warning-bg); color: var(--warning); }
.status--exam { background: var(--danger-bg); color: var(--danger); }
.status--unknown { background: var(--surface-2); color: var(--muted); }

.rating { display: flex; align-items: center; gap: 5px; margin: 0 0 var(--s2); }
.rating-source { color: var(--badge-community); font-weight: 600; }
.assessments { margin: 0 0 var(--s2); color: var(--muted); line-height: 1.5; }
.assessments .weight { margin-left: 0.3em; font-weight: 600; color: var(--text); font-variant-numeric: tabular-nums; }
.offerings { margin: 0 0 var(--s3); line-height: 1.45; }
.meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--s2);
  margin: auto 0 0;
  padding-top: var(--s2);
  border-top: 1px solid var(--border);
}
.meta-right { display: inline-flex; align-items: center; gap: var(--s2); }
.plan-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  min-height: 28px;
  padding: 0 10px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  background: var(--surface);
  color: var(--text);
  font: inherit;
  font-size: var(--text-xs);
  font-weight: 500;
  cursor: pointer;
  transition: border-color 0.15s var(--ease-out), background-color 0.15s var(--ease-out), color 0.15s var(--ease-out);
}
.plan-btn:hover { border-color: var(--brand); color: var(--brand-700); background: var(--blue-50); }
.plan-btn--in { border-color: var(--success-border); background: var(--success-bg); color: var(--success); }
</style>
