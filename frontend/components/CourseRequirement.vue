<script setup lang="ts">
/**
 * One requirement group, and everything under it.
 *
 * Recursive because the data is: a group holds units, or holds groups that
 * hold units, and C2001 nests two deep while other degrees nest deeper. The
 * alternative - rendering two fixed levels - would silently drop the third.
 *
 * A group whose units this campus does not teach carries the count on its own
 * header, so a reader collapsing the outline still sees where the problem is
 * rather than having to open every Part to find it.
 */
const props = defineProps<{
  node: any
  units: Record<string, any>
  campus: string
  depth: number
  open?: boolean
  /** The Handbook year this structure is from, named in the "not listed" tag. */
  year: number
}>()
const emit = defineEmits<{ toggle: [id: number] }>()
const { $t } = useNuxtApp()
const { locale } = useLocale()
const { withYear } = useHandbookYear()
const campusName = useCampusName()

const expanded = ref(props.open ?? props.depth === 0)
function toggle() {
  expanded.value = !expanded.value
  emit('toggle', props.node.id)
}

/**
 * How many units under this group the campus does not teach.
 *
 * Computed here rather than passed in, so that it reaches every level. C2001's
 * Part D is "complete one of the following options" and two of the five are
 * entirely untaught at Malaysia - a count on Part D alone tells the reader
 * there is a problem without telling them which option to avoid.
 */
const elsewhere = computed(() => {
  if (!props.campus) return 0
  const codes = unitCodes(props.node)
  return codes.filter((code) => {
    const f = props.units?.[code]
    return f?.in_year && !f.offered_at_campus
  }).length
})

function unitCodes(node: any): string[] {
  const here = (node.items || []).filter((i: any) => i.type === 'unit').map((i: any) => i.code)
  return [...here, ...(node.containers || []).flatMap(unitCodes)]
}

function fact(code: string) {
  return props.units?.[code] || { in_year: false, offered_at_campus: false, periods: [] }
}
const MAIN = ['S1', 'S2', 'OCT', 'FY']
const mainPeriods = (code: string) => (fact(code).periods as string[]).filter(p => MAIN.includes(p))
/** Summer, winter and the like, which the three dots have no place for. */
const otherPeriods = (code: string) => ((fact(code).periods || []) as string[]).filter(p => !MAIN.includes(p))
function away(code: string) {
  const f = fact(code)
  return Boolean(props.campus) && f.in_year && !f.offered_at_campus
}
</script>

<template>
  <div class="group" :class="`group--d${depth}`">
    <button class="header" type="button" :aria-expanded="expanded" @click="toggle">
      <span class="title">{{ node.title || $t('courses.unnamedGroup') }}</span>
      <span v-if="node.credit_points" class="points">{{ $t('plan.cp', { n: node.credit_points }) }}</span>
      <span v-if="elsewhere" class="flag">{{ $t('courses.groupNotHere', { n: elsewhere }) }}</span>
      <PlanIcon name="chevron-down" :size="20" class="caret" :class="{ 'caret--open': expanded }" />
    </button>

    <div v-if="expanded" class="body">
      <p v-if="node.description" class="note">{{ node.description }}</p>

      <ul v-if="node.items?.length" class="items">
        <li v-for="item in node.items" :key="item.code" :class="{ away: away(item.code) }">
          <!-- A unit the year does not list is opened without ?year=: a year in the
               address is strict, and the unit page falls back to the latest year
               that has it and says so. -->
          <NuxtLink
            v-if="item.type === 'unit'"
            class="item"
            :to="fact(item.code).in_year ? withYear(`/units/${item.code}`) : `/units/${item.code}`"
          >
            <span class="code">{{ item.code }}</span>
            <span class="name">{{ fact(item.code).title || item.name }}</span>
            <span class="meta">
              <span v-if="otherPeriods(item.code).length" class="tag">{{ otherPeriods(item.code).join(' ') }}</span>
              <span v-if="fact(item.code).teach_out?.length" class="tag tag--teach" :title="fact(item.code).teach_out[0].plan">{{ teachOutLabel(fact(item.code).teach_out[0].change, locale) }}</span>
              <span v-if="!fact(item.code).in_year" class="tag tag--gone">{{ $t('courses.notInYear', { year }) }}</span>
              <span v-else-if="away(item.code)" class="tag tag--away">{{ $t('tree.keyAway', { campus: campusName(campus) }) }}</span>
              <UnitDots v-else-if="campus && fact(item.code).periods?.length" :periods="fact(item.code).periods" />
              <span v-else-if="fact(item.code).periods?.length" class="tag">{{ mainPeriods(item.code).join(' ') }}</span>
            </span>
          </NuxtLink>
          <span v-if="item.type === 'unit' && !fact(item.code).in_year && fact(item.code).years?.length" class="years">
            {{ $t('courses.openIn') }}
            <NuxtLink v-for="y in fact(item.code).years" :key="y" :to="`/units/${item.code}?year=${y}`">{{ y }}</NuxtLink>
          </span>
          <NuxtLink v-if="item.type !== 'unit'" class="item item--aos" :to="withYear(item.type === 'course' ? `/courses/${item.code}` : `/courses/aos/${item.code}`)">
            <span class="code">{{ item.code }}</span>
            <span class="name">{{ item.name }}</span>
            <span class="meta">
              <span class="tag">{{ item.type }}</span>
              <span v-if="item.credit_points">{{ $t('plan.cp', { n: item.credit_points }) }}</span>
            </span>
          </NuxtLink>
          <NuxtLink
            v-if="item.type === 'unit' && fact(item.code).in_year"
            class="tree"
            :to="`/tree?unit=${item.code}&campus=${campus}`"
            :title="$t('courses.openTree')"
            :aria-label="`${$t('courses.openTree')} ${item.code}`"
          ><PlanIcon name="tree" :size="19" /></NuxtLink>
        </li>
      </ul>

      <CourseRequirement
        v-for="child in node.containers"
        :key="child.id"
        :node="child"
        :units="units"
        :campus="campus"
        :depth="depth + 1"
        :year="year"
      />

      <CurriculumReferences :links="node.reference_links" />
      <CurriculumElectives v-if="node.elective_browse" :scope="node.elective_browse" :campus="campus" :year="year" />

      <p v-if="node.footnote" class="note note--foot">{{ node.footnote }}</p>
    </div>
  </div>
</template>

<style scoped>
.group { margin-bottom: 10px; border-radius: var(--radius-block); background: var(--surface); box-shadow: inset 0 0 0 1px var(--border); }
.group--d1, .group--d2, .group--d3 { border-radius: var(--radius); background: var(--surface-2); box-shadow: none; }
.group--d2 { background: var(--surface); }

.header {
  display: flex; align-items: center; gap: var(--s2); width: 100%; min-height: 62px;
  padding: 12px 20px; border: 0; border-radius: inherit; background: none; color: var(--text);
  font: inherit; text-align: left; cursor: pointer; touch-action: manipulation;
}
.group--d1 .header, .group--d2 .header, .group--d3 .header { min-height: 50px; padding: 8px 16px; }
.header:hover .title { color: var(--brand); }
.caret { flex: none; color: var(--muted); transition: transform 0.24s var(--ease-card); }
.caret--open { transform: rotate(180deg); }
.title { flex: 1; min-width: 0; font-weight: 700; }
.group--d0 > .header .title { font-size: 1.0625rem; }
.points { padding: 3px 11px; border-radius: var(--radius-pill); background: var(--sky); font-size: var(--text-xs); font-weight: 600; white-space: nowrap; }
.flag { padding: 3px 11px; border-radius: var(--radius-pill); background: var(--pill-warn-bg); color: var(--pill-warn); font-size: var(--text-xs); font-weight: 600; white-space: nowrap; }

.body { padding: 0 20px 14px; }
.group--d1 > .body, .group--d2 > .body, .group--d3 > .body { padding: 0 14px 12px; }
.note { margin: 0 0 var(--s3); color: var(--on-block); font-size: var(--text-sm); white-space: pre-line; }
.note--foot { margin-top: var(--s3); margin-bottom: 0; font-size: var(--text-xs); }

.items { display: grid; margin: 0 0 var(--s2); padding: 0; list-style: none; }
.items li { display: flex; align-items: center; gap: var(--s1); border-top: 1px solid var(--border); }
.items li:first-child { border-top: 0; }
.item {
  display: grid; flex: 1; grid-template-columns: 78px minmax(0, 1fr) auto; align-items: center; gap: var(--s3);
  min-width: 0; min-height: 50px; padding: 6px 0; color: var(--text); text-decoration: none;
}
.item:hover .name { color: var(--brand); }
.away .name, .away .code { color: var(--muted); }
.code { font-weight: 700; }
.meta { display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 6px; color: var(--muted); font-size: var(--text-xs); }
.tag { padding: 2px 10px; border-radius: var(--radius-pill); background: var(--surface-3); color: var(--on-block); font-weight: 600; white-space: nowrap; }
.item--aos .tag { background: var(--badge-community-bg); color: var(--badge-community); }
.tag--away, .tag--teach { background: var(--pill-warn-bg); color: var(--pill-warn); }
.tag--gone { background: var(--danger-bg); color: var(--danger); }
.years { display: flex; align-items: center; gap: 6px; color: var(--muted); font-size: var(--text-xs); white-space: nowrap; }
.years a { display: inline-flex; align-items: center; min-height: 36px; padding: 0 12px; border-radius: var(--radius-pill); background: var(--surface-3); color: var(--text); font-weight: 600; }
.tree { display: grid; flex: none; place-items: center; width: 44px; height: 44px; border-radius: 50%; color: var(--on-block); }
.tree:hover { background: var(--surface-3); color: var(--brand); }

@media (max-width: 700px) {
  .header { min-height: 56px; padding: 10px 16px; flex-wrap: wrap; }
  .title { flex: 1 1 60%; }
  .body { padding: 0 16px 12px; }
  .item { grid-template-columns: minmax(0, 1fr) auto; gap: 0 10px; padding: 8px 0; }
  .item .name { grid-row: 2; grid-column: 1 / -1; color: var(--on-block); font-size: var(--text-sm); }
}
</style>
