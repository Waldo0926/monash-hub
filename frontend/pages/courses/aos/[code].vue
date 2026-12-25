<script setup lang="ts">
import { CAMPUS_CHOICES } from '~/composables/useCampuses'
/**
 * One major, minor or specialisation.
 *
 * The same outline as a degree, one level down, so it reuses the same
 * component. It is a page of its own because a course points at these by code:
 * C2001's Part C is four specialisations and nothing else, and without
 * somewhere to follow that to, Part C is a dead end.
 */
const route = useRoute()
const router = useRouter()
const { $t } = useNuxtApp()

const code = computed(() => String(route.params.code).toUpperCase())
const campus = ref(String(route.query.campus ?? 'Malaysia'))
const { year, withYear, setYear } = useHandbookYear()

const { data: aos, error } = await useLocalisedApiFetch<any>(
  () => withYear(`/v1/courses/aos/${code.value}${campus.value ? `?campus=${campus.value}` : ''}`),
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
  setYear(y === aos.value?.available_years?.[0] ? null : y)
}

const campusName = useCampusName()
const campusLabel = computed(() => campusName(campus.value))

const elsewhereTotal = computed(() =>
  Object.values(aos.value?.units || {}).filter(
    (f: any) => f.in_year && !f.offered_at_campus
  ).length
)

useHead(() => ({ title: aos.value ? `${code.value} ${aos.value.title}` : code.value }))
</script>

<template>
  <div class="container">
    <ErrorState v-if="error" :error="error" />
    <template v-else-if="aos">
      <YearNotice v-if="aos.not_in_year" :code="aos.aos_code" :year="aos.academic_year" :missing="aos.not_in_year" />
      <IntakeYearNotice :year="aos.academic_year" :closed="Object.values(aos.units || {}).some((u: any) => !u.in_year)" />
      <NuxtLink to="/courses" class="crumb"><PlanIcon name="chevron" :size="15" class="back" />{{ $t('courses.title') }}</NuxtLink>
      <header class="blk blk--hero blk--butter hero rise">
        <span class="blk-title">{{ aos.aos_code }}</span>
        <h1>{{ aos.title }}</h1>
        <p class="chips">
          <span v-if="aos.aos_type" class="pill pill--veil">{{ aos.aos_type }}</span>
          <span v-if="aos.credit_points" class="pill pill--veil">{{ $t('plan.cp', { n: aos.credit_points }) }}</span>
          <span class="pill pill--veil">{{ $t('unit.handbookYear', { year: aos.academic_year }) }}</span>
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
          v-if="(aos.available_years || []).length > 1"
          inline
          :model-value="aos.academic_year"
          :years="aos.available_years"
          @update:model-value="pickYear"
        />
        <p v-if="campus && elsewhereTotal" class="warn">
          {{ $t('courses.notHere', { n: elsewhereTotal, campus: campusLabel }) }}
        </p>
      </div>

      <div class="main">
        <p v-if="aos.overview" class="overview">{{ aos.overview }}</p>
        <section class="structure">
          <h2>{{ $t('courses.structure') }}</h2>
          <CourseRequirement
            v-for="node in aos.containers"
            :key="node.id"
            :node="node"
            :units="aos.units"
            :campus="campus"
            :depth="0"
            :year="aos.academic_year"
          />
        </section>
        <CurriculumReferences :links="aos.reference_links" />
        <div v-if="aos.source_url || aos.last_checked" class="blk source">
          <h2 class="blk-title">{{ $t('unit.officialSource') }}</h2>
          <p v-if="aos.source_url" class="small">
            <a :href="aos.source_url" target="_blank" rel="noopener external">Monash Handbook {{ aos.academic_year }} ↗</a>
          </p>
          <LastChecked v-if="aos.last_checked" :value="aos.last_checked" />
        </div>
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
@media (max-width: 700px) {
  .hero { min-height: 0; padding-right: 17px; }
  .hero h1 { padding-right: 84px; font-size: 1.625rem; }
  .hero .art { top: 14px; right: 14px; width: 80px; transform: none; }
  .main { gap: 10px; }
  .warn { border-radius: var(--radius-sm); }
}
</style>
