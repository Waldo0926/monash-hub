<script setup lang="ts">
import { CAMPUS_CHOICES } from '~/composables/useCampuses'
/**
 * One degree, as the requirement outline the Handbook actually publishes.
 *
 * Not a graph. A prerequisite chain is a graph and is drawn as one on /tree; a
 * degree is a nested set of "complete N points from the following", and the
 * nesting is the meaning. C2001's Part D is five options of two units each,
 * and drawn flat it reads as ten units you must all pass - a different degree,
 * and one nobody could finish.
 *
 * Every unit named is resolved to its title and its offerings, and marked when
 * the chosen campus does not teach it. A requirement you cannot satisfy here
 * is the single most useful thing this page can tell a Malaysia student, and
 * it is the thing a list of bare codes hides completely.
 */
const route = useRoute()
const router = useRouter()
const { $t, $term } = useNuxtApp() as any
const { locale } = useLocale()

const code = computed(() => String(route.params.code).toUpperCase())
const campus = ref(String(route.query.campus ?? 'Malaysia'))
const { year, withYear, setYear } = useHandbookYear()

const { data: course, error } = await useLocalisedApiFetch<any>(
  () => withYear(`/v1/courses/${code.value}${campus.value ? `?campus=${campus.value}` : ''}`),
  { watch: [campus, year] }
)
useErrorStatus(error)

watch(campus, () => {
  // Kept apart from the year: changing campus must not drop `?year=`.
  const query = { ...route.query }
  if (campus.value) query.campus = campus.value
  else delete query.campus
  router.replace({ query })
})

/** The newest year that lists it is the default, so choosing it clears `?year=`. */
function pickYear(y: number) {
  setYear(y === course.value?.available_years?.[0] ? null : y)
}

const campusName = useCampusName()
const campusLabel = computed(() => campusName(campus.value))

// "Plan this degree": open the course map with this degree picked. A plan
// that is empty, or already for this degree, is reused. One that has units in
// it for a different degree is left as it is and a new plan is started, so
// looking at another degree never rewires the plan a student already made.
const { plan, create } = usePlan()
function planThis() {
  const busy = plan.value.entries.length && plan.value.courseCode && plan.value.courseCode !== code.value
  if (busy) create(code.value)
  plan.value.courseCode = code.value
  if (campus.value) plan.value.campus = campus.value
  navigateTo('/plan')
}

const elsewhereTotal = computed(() => {
  const facts = course.value?.units || {}
  return Object.values(facts).filter((f: any) => f.in_year && !f.offered_at_campus).length
})

/**
 * The top level parts as one bar. Only drawn when their points add up to the
 * degree: some degrees list alternatives, and those would not make a whole.
 */
const PART_SHADES = ['var(--chart-4)', 'var(--chart-3)', 'var(--chart-2)', 'var(--chart-1)', 'var(--butter)', 'var(--peach)']
const parts = computed(() => {
  const list = ((course.value?.containers || []) as any[])
    .filter(n => Number(n.credit_points) > 0)
    .map((n, i) => ({ id: n.id, title: n.title || $t('courses.unnamedGroup'), points: Number(n.credit_points), shade: PART_SHADES[i % PART_SHADES.length] }))
  const total = list.reduce((sum, n) => sum + n.points, 0)
  return list.length > 1 && total === Number(course.value?.credit_points) ? list : []
})

const open = reactive<Record<number, boolean>>({})
function toggle(id: number) {
  open[id] = !open[id]
}
function isOpen(id: number, depth: number) {
  return open[id] ?? depth === 0
}

useHead(() => ({ title: course.value ? `${code.value} ${course.value.title}` : code.value }))
useSeoMeta({
  description: () =>
    course.value
      ? `${code.value} ${course.value.title}: structure, requirements and the units in it, from the ${course.value.academic_year} Monash Handbook.`
      : undefined
})
</script>

<template>
  <div class="container">
    <ErrorState v-if="error" :error="error" />
    <template v-else-if="course">
      <YearNotice v-if="course.not_in_year" :code="course.course_code" :year="course.academic_year" :missing="course.not_in_year" />
      <IntakeYearNotice :year="course.academic_year" :closed="Object.values(course.units || {}).some((u: any) => !u.in_year)" />
      <p v-if="course.is_active === false" class="withdrawn small" role="status">
        {{ $t('handbook.withdrawn', { code: course.course_code, year: course.academic_year }) }}
      </p>
      <NuxtLink to="/courses" class="crumb"><PlanIcon name="chevron" :size="15" class="back" />{{ $t('courses.title') }}</NuxtLink>
      <header class="blk blk--hero blk--sky hero rise">
        <span class="blk-title">{{ course.course_code }}<template v-if="course.abbreviated_name"> · {{ course.abbreviated_name }}</template></span>
        <h1>{{ course.title }}</h1>
        <p class="chips">
          <span v-if="course.duration_years" class="pill pill--veil">{{ $t('courses.years', { n: course.duration_years }) }}</span>
          <span v-if="course.credit_points" class="pill pill--veil">{{ $t('plan.cp', { n: course.credit_points }) }}</span>
          <span v-if="course.campuses?.length" class="pill pill--veil">{{ course.campuses.map((name: string) => campusName(name)).join(' / ') }}</span>
          <span v-if="course.aqf_level" class="pill pill--veil">{{ course.aqf_level }}</span>
          <span v-if="course.faculty" class="pill pill--veil">{{ $term('faculty', course.faculty) || course.faculty }}</span>
        </p>
        <ArtDegree class="art" />
      </header>

      <div class="bar">
        <label class="campus">
          <span>{{ $t('courses.viewAs') }}</span>
          <select v-model="campus" class="field">
            <option v-for="choice in CAMPUS_CHOICES" :key="choice" :value="choice">{{ campusName(choice) }}</option>
            <option value="">{{ $t('tree.campusAny') }}</option>
          </select>
        </label>
        <YearPicker
          v-if="(course.available_years || []).length > 1"
          inline
          :model-value="course.academic_year"
          :years="course.available_years"
          @update:model-value="pickYear"
        />
        <p v-if="campus && elsewhereTotal" class="warn">
          {{ $t('courses.notHere', { n: elsewhereTotal, campus: campusLabel }) }}
        </p>
      </div>

      <div class="g g--side">
        <div class="main">
          <div v-if="parts.length" class="blk blk--plain rise" style="--i: 1">
            <h2>{{ locale === 'zh' ? `${course.credit_points} 学分，分成 ${parts.length} 部分` : `${course.credit_points} credit points in ${parts.length} parts` }}</h2>
            <div class="split grow-x" aria-hidden="true">
              <i v-for="part in parts" :key="part.id" :style="{ flexGrow: part.points, background: part.shade }" />
            </div>
            <ul class="legend">
              <li v-for="part in parts" :key="part.id"><i :style="{ background: part.shade }" />{{ part.title }} <b>{{ part.points }}</b></li>
            </ul>
          </div>
          <p v-if="course.overview" class="overview">{{ course.overview }}</p>

          <section class="structure">
            <h2>{{ $t('courses.structure') }}</h2>
            <CourseRequirement
              v-for="node in course.containers"
              :key="node.id"
              :node="node"
              :units="course.units"
              :campus="campus"
              :depth="0"
              :year="course.academic_year"
              :open="isOpen(node.id, 0)"
              @toggle="toggle"
            />
          </section>
          <CurriculumReferences :links="course.reference_links" />
        </div>

        <aside class="g side">
          <button class="btn btn--ink plan-this press" type="button" @click="planThis">{{ $t('courses.planThis') }}</button>
          <!-- The fees are Malaysia campus fees, so the card goes away when the page
               is read as another campus. -->
          <TuitionCard v-if="course.tuition && (!campus || campus === 'Malaysia')" :fee="course.tuition" />
          <AdmissionsNotice v-if="course.admissions && course.campuses?.includes('Malaysia') && (!campus || campus === 'Malaysia')" :evidence="course.admissions" />
          <section v-if="course.areas_of_study?.length" class="blk blk--plain">
            <h2 class="blk-title">{{ $t('courses.areasOfStudy') }}</h2>
            <ul class="rows aos">
              <li v-for="a in course.areas_of_study" :key="a.code">
                <NuxtLink :to="withYear(`/courses/aos/${a.code}`)">
                  <span class="grow">
                    <b>{{ a.title }}</b>
                    <small>{{ a.code }}<template v-if="a.aos_type"> · {{ a.aos_type }}</template><template v-if="a.credit_points"> · {{ $t('plan.cp', { n: a.credit_points }) }}</template></small>
                  </span>
                  <PlanIcon name="chevron" :size="17" />
                </NuxtLink>
              </li>
            </ul>
          </section>
          <div v-if="course.source_url || course.last_checked" class="blk source">
            <h2 class="blk-title">{{ $t('unit.officialSource') }}</h2>
            <p v-if="course.source_url" class="small">
              <a :href="course.source_url" target="_blank" rel="noopener external">Monash Handbook {{ course.academic_year }} ↗</a>
            </p>
            <LastChecked v-if="course.last_checked" :value="course.last_checked" />
          </div>
        </aside>
      </div>
    </template>
  </div>
</template>

<style scoped>
.back { transform: rotate(180deg); }
.crumb { display: inline-flex; align-items: center; gap: 4px; min-height: 44px; margin-top: calc(-1 * var(--s3)); color: var(--on-block); font-size: var(--text-sm); }
.hero { min-height: 212px; padding-right: 214px; }
.hero h1 { margin: 6px 0 16px; }
.hero .blk-title { font-size: var(--text-sm); }
.hero .pill { padding: 5px 13px; font-size: var(--text-sm); white-space: normal; }
.hero .art { position: absolute; top: 50%; right: 34px; width: 152px; transform: translateY(-50%); }
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2) var(--s4); margin: 14px 4px 16px; }
.campus { display: inline-flex; align-items: center; gap: var(--s2); }
.campus span { color: var(--muted); font-size: var(--text-xs); white-space: nowrap; }
.campus .field { width: auto; min-height: 44px; padding: 4px 34px 4px 14px; font-size: var(--text-sm); }
.bar :deep(.year-picker .field) { min-height: 44px; }
.warn { margin: 0; padding: 7px 15px; border-radius: var(--radius-pill); background: var(--pill-warn-bg); color: var(--pill-warn); font-size: var(--text-sm); font-weight: 600; }
.main { display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; }
.structure h2 { margin: 14px 0 12px; }
.overview { margin: 0; white-space: pre-line; }
.source p { margin: 6px 0 0; }
.withdrawn { margin: 0 0 var(--s3); padding: 12px 16px; border-radius: var(--radius-sm); background: var(--butter); }
.split { display: flex; gap: 4px; height: 26px; margin: 16px 0 14px; overflow: hidden; border-radius: 10px; }
.split i { flex-basis: 0; min-width: 6px; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 22px; margin: 0; padding: 0; list-style: none; font-size: var(--text-sm); }
.legend i { display: inline-block; width: 12px; height: 12px; margin-right: 7px; border-radius: 4px; }
.plan-this { width: 100%; min-height: 52px; }
.aos { margin-top: 6px; }
.aos small { display: block; color: var(--muted); font-size: var(--text-xs); }
@media (max-width: 960px) {
  /* The plan button and the fee come before the long outline. */
  .side { display: contents; }
  .plan-this, .side :deep(.fee) { order: -1; }
}
@media (max-width: 700px) {
  .hero { min-height: 0; padding-right: 17px; }
  .hero h1 { padding-right: 84px; font-size: 1.625rem; }
  .hero .art { top: 14px; right: 14px; width: 80px; transform: none; }
  .main { gap: 10px; }
  .warn { border-radius: var(--radius-sm); }
}
</style>
