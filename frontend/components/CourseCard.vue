<script setup lang="ts">
/** One degree as a row that opens its page. */
const props = defineProps<{ course: any }>()

const { $t } = useNuxtApp()
const { withYear } = useHandbookYear()
const campusName = useCampusName()

/** The first letter of the code is the faculty, and each gets its own colour. */
const TONES: Record<string, string> = { A: 'pink', B: 'butter', C: 'sky', D: 'peach', E: 'peach', S: 'lime', P: 'lime', M: 'pink', L: 'butter' }
const letter = computed(() => String(props.course.course_code || '').charAt(0))
const facts = computed(() => [
  props.course.duration_years && $t('courses.years', { n: props.course.duration_years }),
  props.course.credit_points && $t('plan.cp', { n: props.course.credit_points })
].filter(Boolean) as string[])
</script>

<template>
  <NuxtLink class="row-card" :to="withYear(`/courses/${course.course_code}`)">
    <span class="ico" :class="`ico--${TONES[letter] || 'sky'}`" aria-hidden="true"><b>{{ letter }}</b></span>
    <span class="grow">
      <b>{{ course.title }}</b>
      <small class="facts">
        <span>{{ course.course_code }}</span>
        <span v-for="fact in facts" :key="fact">{{ fact }}</span>
        <span v-if="course.campuses?.length">{{ course.campuses.map((c: string) => campusName(c)).join(' / ') }}</span>
      </small>
    </span>
    <PlanIcon name="chevron" :size="18" />
  </NuxtLink>
</template>

<style scoped>
.ico b { font-size: 1.25rem; }
.facts { display: flex; flex-wrap: wrap; gap: 0 10px; }
</style>
