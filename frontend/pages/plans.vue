<script setup lang="ts">
/**
 * Every course plan kept in this browser, side by side.
 *
 * The course map edits one plan at a time; this is where a student keeps the
 * others: the real plan, the one where they switch major, the one a friend
 * exported. Each card has enough of the plan drawn on it (a small grid of the
 * semesters and their units) to tell two plans apart without opening them.
 *
 * Credit points and problem counts come from the same /plan/check the map
 * uses, one call per plan, so the numbers here and on the map cannot differ.
 */
import { MAX_PLANS, type StoredPlan } from '~/composables/usePlan'
import { toCsv } from '~/utils/csv'
import { unitTone } from '~/utils/unitTone'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const { library, switchTo, create, duplicate, removePlan, rename } = usePlan()

const { data: courseList } = await useLocalisedApiFetch<any>(() => '/v1/courses?limit=200')
const courseByCode = computed(() => {
  const map = new Map<string, any>()
  for (const c of courseList.value?.results || []) map.set(c.course_code, c)
  return map
})

// --- per-plan checks ------------------------------------------------------

interface Checked { points: number; problems: number; titles: Record<string, string> }
const checked = ref<Record<string, Checked>>({})

/** What was last checked for each plan, so an unchanged plan is not sent again. */
const sent = new Map<string, string>()

async function checkAll() {
  for (const stored of library.value.plans) {
    const body = JSON.stringify([stored.state.entries, stored.state.campus])
    if (sent.get(stored.id) === body) continue
    sent.set(stored.id, body)
    if (!stored.state.entries.length) {
      checked.value[stored.id] = { points: 0, problems: 0, titles: {} }
      continue
    }
    try {
      const report = await apiFetch<any>('/v1/plan/check', {
        method: 'POST',
        body: { campus: stored.state.campus, entries: stored.state.entries }
      })
      checked.value[stored.id] = {
        points: report.credit_points ?? 0,
        problems: (report.issues || []).filter((i: any) => i.severity === 'error').length,
        titles: report.unit_titles || {}
      }
    } catch {
      // The card still shows the plan; it just goes without numbers.
      sent.delete(stored.id)
    }
  }
}

onMounted(checkAll)
watch(() => library.value.plans.map((p) => p.updatedAt).join(), checkAll)

// --- drawing a card ----------------------------------------------------------

function displayName(stored: StoredPlan): string {
  return stored.state.name || $t('plans.untitled')
}

function required(stored: StoredPlan): number {
  return Number(courseByCode.value.get(stored.state.courseCode)?.credit_points) || 0
}

function fraction(stored: StoredPlan): number {
  const need = required(stored)
  const have = checked.value[stored.id]?.points ?? 0
  return need ? Math.min(1, have / need) : 0
}

function shortPeriod(period: string): string {
  const key = `plan.period.${period}`
  const label = $t(key)
  return label === key ? period : label
}

/**
 * The rows of the mini map: every year and teaching period the plan has,
 * each with its unit codes. Empty rows are kept, because an empty second year
 * is part of what the plan looks like.
 */
function rows(stored: StoredPlan) {
  const { startYear, years, periods, entries } = stored.state
  const out: { label: string; codes: string[] }[] = []
  for (let y = 0; y < years; y++) {
    for (const period of periods) {
      const year = startYear + y
      out.push({
        label: `${shortPeriod(period)}, ${year}`,
        codes: entries.filter((e) => e.year === year && e.teaching_period === period).map((e) => e.unit_code)
      })
    }
  }
  return out
}

function updated(stored: StoredPlan): string {
  try {
    return new Intl.DateTimeFormat(locale.value === 'zh' ? 'zh-CN' : locale.value, {
      dateStyle: 'medium',
      timeStyle: 'short'
    }).format(new Date(stored.updatedAt))
  } catch {
    return new Date(stored.updatedAt).toLocaleString()
  }
}

// --- actions --------------------------------------------------------------------

function open(id: string) {
  switchTo(id)
  navigateTo('/plan')
}

function startNew() {
  if (create()) navigateTo('/plan')
}

function copy(id: string) {
  duplicate(id, (name) => $t('plans.copyOf', { name: name || $t('plans.untitled') }))
}

function confirmDelete(stored: StoredPlan) {
  if (window.confirm($t('plans.deleteConfirm', { name: displayName(stored) }))) removePlan(stored.id)
}

function onRename(stored: StoredPlan, event: Event) {
  rename(stored.id, (event.target as HTMLInputElement).value)
}

function downloadCsv(stored: StoredPlan) {
  const titles = checked.value[stored.id]?.titles || {}
  const head = ['year', 'teaching_period', 'unit_code', 'title']
  const order = (p: string) => stored.state.periods.indexOf(p)
  const body = [...stored.state.entries]
    .sort((a, b) => a.year - b.year || order(a.teaching_period) - order(b.teaching_period))
    .map((e) => [e.year, shortPeriod(e.teaching_period), e.unit_code, titles[e.unit_code] || ''])
  const blob = new Blob([toCsv([head, ...body])], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  const stem = displayName(stored).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
  link.href = url
  link.download = `monash-hub-${stem || 'plan'}.csv`
  link.click()
  URL.revokeObjectURL(url)
}

const full = computed(() => library.value.plans.length >= MAX_PLANS)

useSeoMeta({ title: () => $t('plans.title') })
</script>

<template>
  <div class="container plans">
    <NuxtLink to="/plan" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ $t('plan.title') }}</NuxtLink>
    <header class="intro">
      <div>
        <h1 class="page-h1 rise">{{ $t('plans.title') }}</h1>
        <p class="lead rise" style="--i: 1">{{ $t('plans.lede') }}</p>
      </div>
      <button class="btn btn--ink" type="button" :disabled="full" @click="startNew">
        <PlanIcon name="plus" />{{ $t('plans.new') }}
      </button>
    </header>

    <ul class="g g--2 g--stack list">
      <li
        v-for="(stored, i) in library.plans"
        :key="stored.id"
        class="blk item rise"
        :class="stored.id === library.activeId ? 'blk--sky' : 'blk--butter'"
        :style="{ '--i': i + 2 }"
      >
        <div class="name-line">
          <input
            class="name"
            type="text"
            maxlength="60"
            :value="stored.state.name"
            :placeholder="$t('plans.untitled')"
            :aria-label="$t('plans.name')"
            @change="onRename(stored, $event)"
          />
          <span v-if="stored.id === library.activeId" class="pill pill--veil">{{ $t('plans.active') }}</span>
        </div>

        <div class="sum">
          <div class="grow">
            <p class="points">
              <RollNumber v-if="checked[stored.id]" class="fig" :value="checked[stored.id]!.points" />
              <span v-else class="fig">…</span>
              <b><template v-if="required(stored)"> / {{ required(stored) }}</template> {{ $t('courses.creditPoints') }}</b>
            </p>
            <p class="blk-note">
              <template v-if="stored.state.courseCode">{{ stored.state.courseCode }} {{ courseByCode.get(stored.state.courseCode)?.title || '' }}</template>
              <template v-else>{{ $t('plan.noCourse') }}</template>
            </p>
            <p v-if="checked[stored.id]?.problems" class="problems">
              <PlanIcon name="alert" :size="15" />{{ $t('plan.errors', { n: checked[stored.id]!.problems }) }}
            </p>
          </div>
          <PlanRing v-if="required(stored)" :value="fraction(stored)" :size="92" :stroke="14">
            <b>{{ Math.round(fraction(stored) * 100) }}%</b>
          </PlanRing>
        </div>

        <!-- A thumbnail of the plan. Codes rather than blank boxes, so two
             plans for the same degree can still be told apart. -->
        <div class="mini" role="img" :aria-label="$t('plans.preview', { name: stored.state.name || $t('plans.untitled') })">
          <div v-for="(row, r) in rows(stored)" :key="r" class="mini-row">
            <span class="mini-label">{{ row.label }}</span>
            <span
              v-for="n in Math.max(4, row.codes.length)"
              :key="n"
              class="mini-cell"
              :class="row.codes[n - 1] ? `mini-cell--${unitTone(row.codes[n - 1]!)}` : 'mini-cell--empty'"
            >{{ row.codes[n - 1] || '' }}</span>
          </div>
        </div>

        <p class="blk-note updated">{{ $t('plans.updated') }} {{ updated(stored) }}</p>

        <div class="actions">
          <button class="btn btn--ink" type="button" @click="open(stored.id)">{{ $t('plans.open') }}</button>
          <button class="act" type="button" :disabled="full" @click="copy(stored.id)">
            <PlanIcon name="copy" :size="16" />{{ $t('plans.duplicate') }}
          </button>
          <button class="act" type="button" :disabled="!stored.state.entries.length" @click="downloadCsv(stored)">
            <PlanIcon name="download" :size="16" />CSV
          </button>
          <button class="act act--danger" type="button" @click="confirmDelete(stored)">
            <PlanIcon name="trash" :size="16" />{{ $t('plans.delete') }}
          </button>
        </div>
      </li>

      <li class="new-li">
        <button class="new" type="button" :disabled="full" @click="startNew">
          <PlanIcon name="plus" />{{ full ? $t('plans.limit', { n: MAX_PLANS }) : $t('plans.new') }}
        </button>
      </li>
    </ul>

    <p class="privacy"><PlanIcon name="lock" :size="14" />{{ $t('plan.privacy') }}</p>
  </div>
</template>

<style scoped>
.plans { padding-top: var(--s4); }
.back { gap: 4px; min-height: 44px; }
.back :deep(svg) { transform: rotate(180deg); }
.intro { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px var(--s5); margin-bottom: 22px; }
.intro .lead { margin: 0; }
.list { margin: 0; padding: 0; list-style: none; }
.item { display: flex; flex-direction: column; gap: var(--s3); }
.name-line { display: flex; align-items: center; gap: var(--s2); }
.name {
  flex: 1; min-width: 0; min-height: 44px; margin-left: -10px; padding: 0 10px; border: 0; border-radius: 12px;
  background: none; color: var(--text); font: 700 1.125rem var(--font);
}
.name::placeholder { color: var(--text); opacity: 1; }
.name:hover, .name:focus { background: var(--veil); }
.sum { display: flex; align-items: center; justify-content: space-between; gap: var(--s4); }
.sum .grow { min-width: 0; }
.points { margin: 0 0 4px; }
.problems { display: flex; align-items: center; gap: 6px; margin: 6px 0 0; color: var(--danger); font-size: var(--text-sm); font-weight: 600; }
.mini { display: grid; gap: 5px; padding: 14px; border-radius: 18px; background: var(--surface); }
.mini-row { display: grid; grid-template-columns: 104px repeat(4, minmax(0, 1fr)); gap: 5px; align-items: center; }
.mini-label { color: var(--muted); font-size: var(--text-xs); line-height: 1.3; }
.mini-cell { display: grid; place-items: center; min-width: 0; height: 28px; overflow: hidden; border-radius: 9px; background: var(--peach); font-size: 0.75rem; font-weight: 700; }
.mini-cell--lime { background: var(--lime); }
.mini-cell--sky { background: var(--sky); }
.mini-cell--pink { background: var(--pink); }
.mini-cell--butter { background: var(--butter); }
.mini-cell--empty { background: var(--surface-2); }
.updated { margin-top: auto; }
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s1) var(--s2); }
.act {
  display: inline-flex; align-items: center; gap: 6px; min-height: 44px; padding: 0 12px; border: 0; border-radius: var(--radius-pill);
  background: none; color: var(--text); font: inherit; font-size: var(--text-sm); font-weight: 600; cursor: pointer;
}
.act:hover:not(:disabled) { background: var(--veil); }
.act:disabled { color: var(--muted); cursor: default; }
.act--danger:hover { color: var(--danger); }
.new-li { display: flex; }
.new {
  display: flex; flex: 1; align-items: center; justify-content: center; gap: var(--s2); min-height: 110px; padding: var(--s4);
  border: 1.5px dashed var(--border-strong); border-radius: var(--radius-block); background: none; color: var(--on-block); font: inherit; font-weight: 600; cursor: pointer;
}
.new:hover:not(:disabled) { background: var(--surface-2); color: var(--brand); }
.new:disabled { cursor: default; }
.privacy { display: flex; gap: var(--s2); align-items: flex-start; margin: var(--s4) 0 0; color: var(--muted); font-size: var(--text-xs); }
.privacy :deep(svg) { flex: none; margin-top: 3px; }
@media (max-width: 700px) {
  .mini { padding: 10px; }
  .mini-row { grid-template-columns: 62px repeat(4, minmax(0, 1fr)); gap: 4px; }
  .mini-cell { font-size: 0.6875rem; }
}
</style>
