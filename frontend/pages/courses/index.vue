<script setup lang="ts">
import { CAMPUS_CHOICES } from '~/composables/useCampuses'
/**
 * The degree picker.
 *
 * Campus filters this list rather than marking it, which is the opposite of
 * the unit tree. There a prerequisite Malaysia does not teach still has to be
 * shown, because the rule names it and the student has to satisfy it some
 * other way. Here there is no other way: a degree that is not taught at your
 * campus is not one you can enrol in, and listing it would be offering
 * something that does not exist.
 */
const route = useRoute()
const router = useRouter()
const { $t } = useNuxtApp()
const { locale } = useLocale()

const q = ref(String(route.query.q || ''))
const campus = ref(String(route.query.campus ?? 'Malaysia'))
const draft = ref(q.value)
const { year, setYear } = useHandbookYear()
const { data: facets } = await useApiFetch<any>('/v1/courses/filters')

const query = computed(() => {
  const params = new URLSearchParams({ limit: '200' })
  if (q.value) params.set('q', q.value)
  if (campus.value) params.set('campus', campus.value)
  if (year.value) params.set('year', String(year.value))
  return params.toString()
})

const { data, error } = await useLocalisedApiFetch<any>(
  () => `/v1/courses?${query.value}`,
  { watch: [q, campus, year] }
)
// A list that failed to load answers 503, so the installed app keeps its last
// good copy instead of saving an empty page over it.
useErrorStatus(error)

watch([q, campus], () => {
  router.replace({
    query: {
      ...(q.value ? { q: q.value } : {}),
      ...(campus.value ? { campus: campus.value } : {}),
      ...(year.value ? { year: String(year.value) } : {})
    }
  })
})

/** The newest year is the default, so choosing it clears `?year=`. */
function pickYear(y: number) {
  setYear(y === facets.value?.years?.[0] ? null : y)
}

function search() {
  q.value = draft.value.trim()
}

const campusName = useCampusName()
const campusLabel = computed(() => campusName(campus.value))

/** Rows a group shows before "show more". */
const VISIBLE_ROWS = 8

const TYPE_KEYS: Record<string, string> = {
  'UG specialist': 'courses.type.ugSpecialist',
  'UG comprehensive': 'courses.type.ugComprehensive',
  'UG double': 'courses.type.ugDouble',
  'Vertical double': 'courses.type.verticalDouble',
  'Honours - 1 yr': 'courses.type.honoursOneYear',
  'UG diploma': 'courses.type.ugDiploma',
  'PG Grad Cert / Grad Dip': 'courses.type.pgCertificateDiploma',
  'PG Masters': 'courses.type.pgMasters',
  'PG coursework double': 'courses.type.pgCourseworkDouble',
  'Masters by research': 'courses.type.mastersResearch',
  'Doctorate by research': 'courses.type.doctorateResearch',
  'Higher doctorate': 'courses.type.higherDoctorate',
  'Non award pathway': 'courses.type.nonAward',
  'Other': 'courses.otherType'
}

function typeLabel(type: string) {
  const key = TYPE_KEYS[type]
  return key ? $t(key) : type
}

type Group = { type: string; courses: any[] }

/** Undergraduate first, then honours, coursework and research: the order a student scans in. */
const ORDER = [
  'UG specialist',
  'UG comprehensive',
  'UG double',
  'Vertical double',
  'UG diploma',
  'Honours - 1 yr',
  'PG Masters',
  'PG coursework double',
  'PG Grad Cert / Grad Dip',
  'Masters by research',
  'Doctorate by research',
  'Higher doctorate'
]
const groups = computed<Group[]>(() => {
  const buckets = new Map<string, any[]>()
  for (const course of data.value?.results || []) {
    const key = course.course_type_raw || course.course_type || 'Other'
    if (!buckets.has(key)) buckets.set(key, [])
    buckets.get(key)!.push(course)
  }
  // A type the Handbook adds later still shows, after the known ones and before "Other".
  const rank = (type: string) => (type === 'Other' ? 99 : ORDER.includes(type) ? ORDER.indexOf(type) : 50)
  return [...buckets].map(([type, courses]) => ({ type, courses }))
    .sort((a, b) => rank(a.type) - rank(b.type) || a.type.localeCompare(b.type))
})

/** The four colour blocks. A block jumps to the first of its groups. */
const LEVELS = computed(() => {
  const zh = locale.value === 'zh'
  return [
    { key: 'ug', tone: 'lime', icon: 'degree', name: zh ? '本科' : 'Undergraduate', types: ORDER.slice(0, 5) },
    { key: 'hons', tone: 'butter', icon: 'bookmark', name: zh ? '荣誉学位' : 'Honours', types: ['Honours - 1 yr', 'Bachelor honours'] },
    { key: 'pg', tone: 'sky', icon: 'book', name: zh ? '授课型研究生' : 'Coursework', types: ORDER.slice(6, 9) },
    { key: 'research', tone: 'pink', icon: 'search', name: zh ? '研究型' : 'Research', types: ORDER.slice(9) }
  ].map(level => {
    const mine = groups.value.filter(g => level.types.includes(g.type))
    return { ...level, first: mine[0]?.type, count: mine.reduce((n, g) => n + g.courses.length, 0) }
  })
})

const opened = reactive<Record<string, boolean>>({})
const shownOf = (group: Group) => (opened[group.type] ? group.courses : group.courses.slice(0, VISIBLE_ROWS))

/** A stable anchor for each group, so the jump links and shared URLs work. */
function anchor(type: string) {
  return `type-${type.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}`
}

useSeoMeta({ title: () => $t('courses.title') })
</script>

<template>
  <div class="container">
    <h1 class="page-h1">{{ $t('courses.title') }}</h1>
    <p class="lead">{{ $t('courses.lede') }}</p>

    <SearchInput
      v-model="draft"
      class="finder"
      :placeholder="$t('courses.searchPlaceholder')"
      @submit="search"
    />
    <div class="controls">
      <label class="campus">
        <span class="tiny muted">{{ $t('tree.campus') }}</span>
        <select v-model="campus" class="field">
          <option v-for="choice in CAMPUS_CHOICES" :key="choice" :value="choice">{{ campusName(choice) }}</option>
          <option value="">{{ $t('tree.campusAny') }}</option>
        </select>
      </label>
      <YearPicker
        inline
        :model-value="year ?? data?.academic_year"
        :years="facets?.years || []"
        @update:model-value="pickYear"
      />
      <p v-if="data" class="small muted count" aria-live="polite">
        {{ campus ? $t('courses.countAt', { n: data.total ?? 0, campus: campusLabel }) : $t('courses.count', { n: data.total ?? 0 }) }}
      </p>
    </div>

    <ErrorState v-if="error" :error="error" />
    <Skeleton v-else-if="!data" :lines="8" />
    <template v-else>
      <nav v-if="data.total" class="g g--4 levels" :aria-label="$t('courses.jump')">
        <component
          :is="level.first ? 'a' : 'div'"
          v-for="(level, i) in LEVELS"
          :key="level.key"
          :href="level.first ? `#${anchor(level.first)}` : undefined"
          class="blk level rise"
          :class="level.count ? `blk--${level.tone}` : 'level--none'"
          :style="{ '--i': i }"
        >
          <PlanIcon :name="level.icon" :size="30" />
          <span class="blk-title">{{ level.name }}</span>
          <span class="blk-note">{{
            level.count
              ? $t('courses.groupCount', { n: level.count })
              : (locale === 'zh' ? '这个条件下没有' : 'None listed here')
          }}</span>
        </component>
      </nav>

      <NuxtLink to="/fees" class="row-card fees">
        <span class="ico ico--peach"><PlanIcon name="wallet" :size="24" /></span>
        <span class="grow"><b>{{ $t('fees.listLink') }}</b><small>{{ $t('courses.feesHint') }}</small></span>
        <PlanIcon name="chevron" :size="18" />
      </NuxtLink>

      <EmptyState v-if="!data.total" :title="$t('courses.noneTitle')" :hint="$t('courses.noneBody')" />
      <template v-else>
        <nav v-if="groups.length > 4" class="chips chips--slide types" :aria-label="$t('courses.jump')">
          <a v-for="group in groups" :key="group.type" :href="`#${anchor(group.type)}`" class="chip-link">
            {{ typeLabel(group.type) }} <span class="n">{{ group.courses.length }}</span>
          </a>
        </nav>

        <section v-for="group in groups" :id="anchor(group.type)" :key="group.type" class="group">
          <div class="sec-line">
            <h2>{{ typeLabel(group.type) }}</h2>
            <span>{{ $t('courses.groupCount', { n: group.courses.length }) }}</span>
          </div>
          <div class="g g--2 g--stack">
            <CourseCard v-for="course in shownOf(group)" :key="course.course_code" :course="course" />
          </div>
          <button
            v-if="group.courses.length > VISIBLE_ROWS"
            type="button"
            class="chip-link more"
            :aria-expanded="!!opened[group.type]"
            @click="opened[group.type] = !opened[group.type]"
          >
            {{ opened[group.type] ? $t('units.showLess') : $t('units.showMore', { count: group.courses.length - VISIBLE_ROWS }) }}
          </button>
        </section>
      </template>
    </template>
  </div>
</template>

<style scoped>
.finder { max-width: 760px; }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px var(--s4); margin: var(--s3) 0 var(--s4); }
.campus { display: inline-flex; align-items: center; gap: var(--s2); }
.campus .tiny { white-space: nowrap; }
.campus .field { width: auto; min-height: 44px; padding: 4px 34px 4px 14px; font-size: var(--text-sm); }
.controls :deep(.year-picker .field) { min-height: 44px; }
.count { margin: 0 0 0 auto; }
.level { display: flex; flex-direction: column; min-height: 138px; }
.level .blk-title { margin-top: auto; font-size: var(--text-block); }
.level--none { color: var(--on-block); }
.fees { margin-top: 14px; }
.types { margin-top: var(--s4); }
.types .n { color: var(--muted); font-variant-numeric: tabular-nums; }
.group { scroll-margin-top: calc(var(--header-h) - var(--s2)); }
.more { margin-top: var(--s3); }
@media (max-width: 700px) {
  .level { min-height: 122px; }
  .count { width: 100%; margin: 0; }
}
</style>
