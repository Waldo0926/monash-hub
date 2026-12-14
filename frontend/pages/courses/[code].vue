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
const { $t } = useNuxtApp()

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
  <div class="page">
    <ErrorState v-if="error" :error="error" />
    <template v-else-if="course">
      <YearNotice v-if="course.not_in_year" :code="course.course_code" :year="course.academic_year" :missing="course.not_in_year" />
      <IntakeYearNotice :year="course.academic_year" :closed="Object.values(course.units || {}).some((u: any) => !u.in_year)" />
      <p v-if="course.is_active === false" class="withdrawn small" role="status">
        {{ $t('handbook.withdrawn', { code: course.course_code, year: course.academic_year }) }}
      </p>
      <header class="head">
        <p class="crumb"><NuxtLink to="/courses">{{ $t('courses.title') }}</NuxtLink></p>
        <h1>{{ course.title }}</h1>
        <p class="sub">
          <span class="code">{{ course.course_code }}</span>
          <span v-if="course.abbreviated_name">{{ course.abbreviated_name }}</span>
        </p>
        <dl class="facts">
          <div v-if="course.credit_points"><dt>{{ $t('courses.creditPoints') }}</dt><dd>{{ course.credit_points }}</dd></div>
          <div v-if="course.duration_years"><dt>{{ $t('courses.duration') }}</dt><dd>{{ $t('courses.years', { n: course.duration_years }) }}</dd></div>
          <div v-if="course.aqf_level"><dt>{{ $t('courses.aqf') }}</dt><dd>{{ course.aqf_level }}</dd></div>
          <div v-if="course.faculty"><dt>{{ $t('courses.faculty') }}</dt><dd>{{ course.faculty }}</dd></div>
          <div v-if="course.campuses?.length"><dt>{{ $t('tree.campus') }}</dt><dd>{{ course.campuses.join(' · ') }}</dd></div>
        </dl>
        <button class="btn plan-this" type="button" @click="planThis">{{ $t('courses.planThis') }}</button>
      </header>

      <div class="bar">
        <label class="campus">
          <span>{{ $t('courses.viewAs') }}</span>
          <select v-model="campus" class="input">
            <option v-for="choice in CAMPUS_CHOICES" :key="choice" :value="choice">{{ campusName(choice) }}</option>
            <option value="">{{ $t('tree.campusAny') }}</option>
          </select>
        </label>
        <YearPicker
          v-if="(course.available_years || []).length > 1"
          :model-value="course.academic_year"
          :years="course.available_years"
          @update:model-value="pickYear"
        />
        <p v-if="campus && elsewhereTotal" class="warn">
          {{ $t('courses.notHere', { n: elsewhereTotal, campus: campusLabel }) }}
        </p>
      </div>

      <!-- The fees are Malaysia campus fees, so the card goes away when the page
           is read as another campus. -->
      <AdmissionsNotice v-if="course.admissions && course.campuses?.includes('Malaysia') && (!campus || campus === 'Malaysia')" :evidence="course.admissions" />
      <TuitionCard v-if="course.tuition && (!campus || campus === 'Malaysia')" :fee="course.tuition" />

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

      <section v-if="course.areas_of_study?.length" class="aos">
        <h2>{{ $t('courses.areasOfStudy') }}</h2>
        <ul>
          <li v-for="a in course.areas_of_study" :key="a.code">
            <NuxtLink :to="withYear(`/courses/aos/${a.code}`)">
              <span class="code">{{ a.code }}</span>
              <span>{{ a.title }}</span>
              <span class="muted">{{ a.aos_type }}<template v-if="a.credit_points"> · {{ a.credit_points }} cp</template></span>
            </NuxtLink>
          </li>
        </ul>
      </section>

      <CurriculumReferences :links="course.reference_links" />

      <p v-if="course.source_url || course.last_checked" class="source-meta tiny muted">
        <a v-if="course.source_url" :href="course.source_url" target="_blank" rel="noopener external">
          Monash Handbook {{ course.academic_year }} ↗
        </a>
        <template v-if="course.source_url && course.last_checked"> · </template>
        <LastChecked v-if="course.last_checked" :value="course.last_checked" />
      </p>
    </template>
  </div>
</template>

<style scoped>
.withdrawn {
  margin: 0 0 var(--s3); padding: var(--s3) var(--s4); border-radius: var(--radius-sm);
  background: var(--warning-bg); color: var(--warning);
}
.page { max-width: var(--container); margin: 0 auto; padding: var(--s5) var(--s4) var(--s7); }
.crumb { margin: 0 0 var(--s2); font-size: 0.85rem; }
.head h1 { margin: 0 0 var(--s2); }
.plan-this { margin: var(--s4) 0 var(--s3); }
.sub { display: flex; gap: var(--s3); align-items: baseline; margin: 0 0 var(--s4); color: var(--muted); }
.code { font: 600 0.9rem var(--font-mono); color: var(--navy); }

.facts { display: flex; flex-wrap: wrap; gap: var(--s4); margin: 0 0 var(--s4); }
.facts div { display: grid; gap: 2px; }
.facts dt { font-size: 0.75rem; color: var(--muted); }
.facts dd { margin: 0; font-weight: 500; }

.bar { display: flex; flex-wrap: wrap; gap: var(--s3); align-items: end; margin-bottom: var(--s4); }
.campus { display: grid; gap: var(--s1); font-size: 0.85rem; color: var(--muted); }
.input {
  min-height: 44px; padding: var(--s2) var(--s3); border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm); font: inherit; background: var(--surface); color: var(--text);
}
.warn {
  margin: 0; padding: var(--s2) var(--s3); border-radius: var(--radius-sm);
  background: var(--warning-bg); color: var(--warning); font-size: 0.85rem;
}
.overview { color: var(--text); white-space: pre-line; max-width: 78ch; margin: 0 0 var(--s6); }

.structure h2, .aos h2 { font-size: 1.05rem; margin: 0 0 var(--s3); }
.structure { margin-bottom: var(--s6); }

.aos ul { list-style: none; margin: 0; padding: 0; display: grid; gap: var(--s2); }
.aos a {
  display: flex; gap: var(--s3); align-items: baseline; padding: var(--s3);
  border: 1px solid var(--border); border-radius: var(--radius);
  background: var(--surface); color: inherit; text-decoration: none;
}
.aos a:hover { border-color: var(--blue); }
.muted { color: var(--muted); font-size: 0.8rem; margin-left: auto; }
.source-meta { margin: var(--s5) 0 0; }
.source-meta .muted { margin-left: 0; }
</style>
