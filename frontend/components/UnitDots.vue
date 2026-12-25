<script setup lang="ts">
/**
 * The three main teaching periods as dots, filled when the unit runs then at
 * the reader's campus. October is a Malaysia campus period, so it is left out
 * for the Australian campuses.
 */
const AUSTRALIA = new Set(['Clayton', 'Caulfield', 'Peninsula', 'Parkville'])

const props = defineProps<{
  offerings?: any[] | null
  /** Periods already narrowed to one campus, instead of the offerings. */
  periods?: string[] | null
}>()

const { locale } = useLocale()
const { campus } = useCampusPreference()

const dots = computed(() => {
  const zh = locale.value === 'zh'
  const malaysia = campus.value === 'malaysia'
  const here = new Set(props.periods || (props.offerings || [])
    .filter((o: any) => {
      const where = o.campus_raw || o.campus
      return malaysia ? where === 'Malaysia' : AUSTRALIA.has(where)
    })
    .map((o: any) => o.short))
  return [
    { short: '1', name: zh ? '第一学期' : 'Semester 1', on: here.has('S1') || here.has('FY') },
    { short: '2', name: zh ? '第二学期' : 'Semester 2', on: here.has('S2') || here.has('FY') },
    { short: 'O', name: zh ? '十月入学' : 'October intake', on: here.has('OCT') }
  ].filter(d => malaysia || d.short !== 'O')
})
const label = computed(() => {
  const zh = locale.value === 'zh'
  const names = dots.value.filter(d => d.on).map(d => d.name)
  return names.length ? names.join(zh ? '、' : ', ') : (zh ? '没列这几个学期' : 'Not in these semesters')
})
</script>

<template>
  <span class="dots" role="img" :aria-label="label" :title="label">
    <i v-for="d in dots" :key="d.short" :class="{ on: d.on }">{{ d.short }}</i>
  </span>
</template>

<style scoped>
.dots { display: flex; flex: none; gap: 4px; }
.dots i {
  width: 24px; height: 24px; border-radius: 50%; background: var(--surface-3); color: var(--muted);
  font-size: 0.78rem; font-style: normal; font-weight: 600; line-height: 24px; text-align: center;
}
.dots .on { background: var(--art-blue); color: var(--on-brand); }
</style>
