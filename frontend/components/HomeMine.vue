<script setup lang="ts">
/**
 * The reader's own plan and WAM, on the home page.
 *
 * Both live in this browser only, so the server draws the empty version and
 * the figures come in after mount. Nothing is written here: the plan is edited
 * on /plan and the marks on /marks.
 */
import { MALAYSIA, applyGpa, applyWam, countable, type MarkEntry, type MarksReference } from '~/utils/marks'

/** What WES itself says, from /school. It comes before marks typed in by hand. */
const props = defineProps<{ results?: { wam: string; gpa: string }; cgpa?: string; malaysia?: boolean }>()

const { locale } = useLocale()
const zh = computed(() => locale.value === 'zh')
const { plan } = usePlan()

const credits = ref<number | null>(null)
const required = ref(0)
const planned = computed(() => plan.value.entries.length)
const codes = computed(() => [...new Set(plan.value.entries.map(entry => entry.unit_code))].sort().join(','))

async function loadPlan() {
  credits.value = null
  required.value = 0
  if (!codes.value) return
  const course = plan.value.courseCode
  const [units, degree] = await Promise.allSettled([
    apiFetch<{ results: { unit_code: string; credit_points: number | null }[] }>(`/v1/marks/units?codes=${encodeURIComponent(codes.value)}`),
    course ? apiFetch<{ credit_points: number | null }>(`/v1/courses/${encodeURIComponent(course)}`) : null
  ])
  if (units.status === 'fulfilled') {
    const points = new Map(units.value.results.map(unit => [unit.unit_code, unit.credit_points ?? 0]))
    credits.value = plan.value.entries.reduce((sum, entry) => sum + (points.get(entry.unit_code) ?? 0), 0)
  }
  if (degree.status === 'fulfilled') required.value = Number(degree.value?.credit_points) || 0
}

const entries = ref<MarkEntry[]>([])
const wam = ref<number | null>(null)
const gpa = ref<number | null>(null)
const cgpa = ref<number | null>(null)
async function loadMarks() {
  try {
    const saved = JSON.parse(localStorage.getItem('mh_marks') || 'null')
    if (!saved?.entries?.length) return
    const reference = await apiFetch<MarksReference>('/v1/marks/reference')
    entries.value = countable(saved.entries, reference).filter(entry => entry.mark !== null)
    wam.value = applyWam(saved.entries, reference)
    gpa.value = applyGpa(saved.entries, reference, 'australia')
    cgpa.value = applyGpa(saved.entries, reference, MALAYSIA)
  } catch {
    // Unreadable marks or no network: the card stays an invitation.
  }
}
const official = computed(() => /\d/.test(props.results?.wam ?? ''))
const shownWam = computed(() => (official.value ? Number(props.results!.wam).toFixed(1) : wam.value === null ? null : wam.value.toFixed(1)))
// WES gives the GPA on the Australian scale, so the CGPA always has its own line
const averages = computed(() => {
  const own = official.value ? /\d/.test(props.results!.gpa) ? Number(props.results!.gpa).toFixed(2) : '' : gpa.value?.toFixed(2)
  const my = official.value ? props.cgpa?.replace(/\d+\.\d+/, n => Number(n).toFixed(2)) : cgpa.value?.toFixed(2)
  return [own && `GPA ${own}`, props.malaysia && my && `CGPA ${my}`].filter((x): x is string => !!x)
})
const bars = computed(() => entries.value.slice(-6).map(entry => Math.min(1, Math.max(0.12, ((entry.mark ?? 0) - 40) / 60))))

onMounted(() => {
  watch(codes, loadPlan, { immediate: true })
  loadMarks()
})

const planNote = computed(() => {
  if (!planned.value) return zh.value ? '从第一个学期开始排' : 'Start with your first semester'
  const left = required.value - (credits.value ?? 0)
  const units = zh.value ? `已排${planned.value}门` : `${planned.value} ${planned.value === 1 ? 'unit' : 'units'}`
  if (!required.value || credits.value === null || left <= 0) return units
  return zh.value ? `${units}，还差${left}` : `${units}, ${left} to go`
})
const ring = computed(() => (required.value && credits.value ? Math.min(100, (credits.value / required.value) * 100) : 0))
</script>

<template>
  <div class="mine">
    <NuxtLink to="/plan" class="blk blk--sky mini rise" style="--i: 1">
      <span class="blk-title">{{ zh ? '我的排课' : 'My plan' }}</span>
      <span class="figure">
        <template v-if="credits !== null"><RollNumber :value="credits" class="fig" /> <b>{{ zh ? '学分' : 'credits' }}</b></template>
        <b v-else class="start">{{ zh ? '排一下课' : 'Plan units' }}</b>
      </span>
      <span class="blk-note">{{ planNote }}</span>
      <svg class="ring" viewBox="0 0 122 122" aria-hidden="true">
        <circle cx="61" cy="61" r="50" stroke="var(--track)" />
        <circle v-if="ring" class="done" cx="61" cy="61" r="50" pathLength="100" :stroke-dasharray="`${ring} 100`" transform="rotate(-90 61 61)" />
      </svg>
    </NuxtLink>
    <NuxtLink :to="official ? '/school' : '/marks'" class="blk blk--peach mini rise" style="--i: 2">
      <span class="blk-title">{{ zh ? '我的WAM' : 'My WAM' }}</span>
      <span class="figure">
        <RollNumber v-if="shownWam" :value="shownWam" class="fig" />
        <b v-else class="start">{{ zh ? '算一下' : 'Work it out' }}</b>
      </span>
      <span class="blk-note"><template v-if="averages.length"><span v-for="x in averages" :key="x" class="average">{{ x }}</span></template><template v-else>{{ zh ? '输成绩就能看' : 'Type in your marks' }}</template></span>
      <span class="bars" aria-hidden="true">
        <i v-for="(bar, i) in bars.length ? bars : [0.5, 0.75, 0.6, 0.9]" :key="i" class="grow-y" :class="{ faint: !bars.length }" :style="{ height: `${bar * 100}%`, '--i': i }" />
      </span>
    </NuxtLink>
  </div>
</template>

<style scoped>
.mine { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.mini { display: flex; flex-direction: column; min-height: 158px; }
.figure { display: flex; align-items: baseline; gap: 5px; min-height: 48px; margin: 10px 0 4px; }
.start { align-self: center; font-size: 1.5rem; line-height: 1.3; white-space: nowrap; }
.ring { position: absolute; right: 16px; bottom: 16px; width: 66px; height: 66px; }
.ring circle { fill: none; stroke-width: 16; }
.ring .done { stroke: var(--brand); stroke-linecap: round; transition: stroke-dasharray var(--t-roll) var(--ease-card); }
.average { display: block; }
.bars { position: absolute; right: 20px; bottom: 20px; display: flex; align-items: flex-end; gap: 6px; height: 70px; }
.bars i { width: 12px; border-radius: 5px; background: var(--peach-ink); }
.bars .faint { background: var(--track); }
@media (max-width: 1100px) and (min-width: 701px) {
  .mini { min-height: 210px; }
}
@media (max-width: 700px) {
  .mine { gap: 10px; }
  .mini { min-height: 206px; }
  .ring, .bars { right: 17px; bottom: 17px; }
}
</style>
