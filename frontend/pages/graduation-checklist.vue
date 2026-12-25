<script setup lang="ts">
import { possibleMissingExplicitUnits } from '~/utils/courseGaps'
/**
 * Graduation preparation only. The faculty, not this app, decides whether
 * course requirements, exemptions and transfer credits have been satisfied.
 */
const { plan } = usePlan()
const { locale } = useLocale()
const campusName = useCampusName()
const zh = computed(() => locale.value === 'zh')
const report = shallowRef<{ issues: Array<{ unit_code: string; kind: string; severity: string; year: number; teaching_period: string; detail?: Record<string, unknown> }>; credit_points?: number } | null>(null)
const checking = ref(false)
const degree = shallowRef<any>(null)
const degreeUnavailable = ref(false)
const candidateGaps = computed(() => degree.value?.containers ? possibleMissingExplicitUnits(degree.value.containers, plan.value.entries.map(e => e.unit_code)) : [])
const potentialCreditShortfall = computed(() => {
  const expected = Number(degree.value?.credit_points)
  const planned = Number(report.value?.credit_points)
  return expected > 0 && Number.isFinite(planned) ? Math.max(0, expected - planned) : null
})
const failed = ref(false)
const steps = ref<string[]>([])
const checks = [
  { id: 'structure', en: 'Check the applicable course map and all compulsory units', zh: '核对入学年份对应的学位结构和全部必修课' },
  { id: 'credits', en: 'Confirm credit points and any remaining electives', zh: '核对总学分和剩余选修要求' },
  { id: 'transfer', en: 'Confirm overseas or transferred credit has been officially recorded', zh: '确认交换或转学学分已获批准并入账' },
  { id: 'results', en: 'Check results, hurdles and unresolved assessments', zh: '确认成绩、Hurdle要求和待处理考核' },
  { id: 'admin', en: 'Review outstanding fees and administration holds', zh: '确认欠费和行政限制是否处理完毕' },
  { id: 'conferral', en: 'Watch for the email to confirm your conferral details (graduation name, postal address, personal email) and submit it by the deadline', zh: '留意确认学位授予信息的邮件（毕业姓名、邮寄地址、个人邮箱），在截止日前提交' }
]
const findings = computed(() => report.value?.issues || [])
const labels = {
  not_in_year: { en: 'Not found in that Handbook year', zh: '指定Handbook年份未找到课程' },
  not_offered_at_campus: { en: 'Not offered at the selected campus', zh: '当前校区未开设' },
  not_offered_in_period: { en: 'Not offered in the planned period', zh: '所选学期未开设' },
  missing_prerequisite: { en: 'Prerequisite needs checking', zh: '先修要求有待核对' },
  missing_corequisite: { en: 'Corequisite needs checking', zh: '同修要求有待核对' },
  prohibited_with: { en: 'Prohibition conflict', zh: '和计划里的另一门课禁修冲突' },
  duplicate: { en: 'Duplicated unit', zh: '同一门课重复安排' },
  unverified_requisite: { en: 'Prerequisite or corequisite needs manual verification', zh: '先修或同修要求需要人工核对' }
} as const
function severityText(severity: string): string {
  if (!zh.value) return severity
  return severity === 'error' ? '需要处理' : severity === 'warning' ? '需要留意' : severity === 'info' ? '提示' : severity
}
function issueText(kind: string): string {
  const entry = labels[kind as keyof typeof labels]
  return entry ? (zh.value ? entry.zh : entry.en) : kind.replace(/_/g, ' ')
}
async function checkPlan() {
  report.value = null
  degree.value = null
  degreeUnavailable.value = false
  failed.value = false
  if (!plan.value.entries.length) return
  checking.value = true
  try {
    report.value = await apiFetch('/v1/plan/check', {
      method: 'POST',
      body: { campus: plan.value.campus, entries: plan.value.entries }
    })
    // Compare against the course Handbook of the year the student commenced,
    // never silently substitute the newest degree rules. The source may be
    // absent for older years; unknown means unknown, not "all requirements met".
    if (plan.value.courseCode && Number.isInteger(plan.value.startYear)) {
      const params = new URLSearchParams({ year: String(plan.value.startYear), campus: plan.value.campus })
      try {
        degree.value = await apiFetch<any>(`/v1/courses/${encodeURIComponent(plan.value.courseCode)}?${params}`)
      } catch {
        degreeUnavailable.value = true
      }
    }
  } catch {
    failed.value = true
  } finally {
    checking.value = false
  }
}
function toggle(id: string, checked: boolean) {
  steps.value = checked ? [...steps.value.filter(x => x !== id), id] : steps.value.filter(x => x !== id)
}
watch(() => JSON.stringify([plan.value.entries, plan.value.campus, plan.value.startYear, plan.value.courseCode]), () => { report.value = null; degree.value = null; degreeUnavailable.value = false })
useSeoMeta({
  title: () => zh.value ? '毕业准备清单 | Monash Hub' : 'Graduation preparation checklist | Monash Hub',
  description: () => zh.value ? '根据自己的课程计划和官方流程检查待确认事项，不代替学校毕业资格审核' : 'Prepare for graduation using your study plan without claiming official clearance.'
})
</script>

<template>
  <div class="container graduation-page">
    <NuxtLink to="/plan" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ $t('plan.title') }}</NuxtLink>
    <h1 class="page-h1 rise">{{ zh ? '毕业准备清单' : 'Graduation checklist' }}</h1>
    <p class="lead rise" style="--i: 1">{{ zh ? '整理可能漏掉的事，最后以学院审核为准' : 'A reminder of what to check. Only your faculty can confirm that you are cleared to graduate.' }}</p>

    <div class="g g--side">
      <section class="blk blk--plain rise" style="--i: 2">
        <h2 class="blk-title">{{ zh ? '需要自己确认的事项' : 'Things to confirm yourself' }}</h2>
        <ul class="checks">
          <li v-for="item in checks" :key="item.id">
            <label class="check">
              <input type="checkbox" :checked="steps.includes(item.id)" @change="toggle(item.id, ($event.target as HTMLInputElement).checked)">
              <span class="box"><PlanIcon name="check" :size="18" /></span>
              <span class="what">{{ zh ? item.zh : item.en }}</span>
            </label>
          </li>
        </ul>
        <p class="small muted">{{ zh ? '每个人的要求不一样，所以不会自动勾选。勾选只在当前页面有效' : 'Requirements differ by course, campus and starting year, so nothing is ticked for you. Ticks stay on this page only.' }}</p>
      </section>

      <div class="g">
        <section class="blk blk--lime done rise" style="--i: 3">
          <PlanRing :value="steps.length / checks.length" :size="180" :stroke="20">
            <span class="fig fig--md"><RollNumber :value="steps.length" /><small> / {{ checks.length }}</small></span>
          </PlanRing>
          <span class="blk-title">{{ zh ? '确认好的事' : 'Confirmed so far' }}</span>
        </section>
        <section class="blk blk--butter section rise" style="--i: 4">
          <h2 class="blk-title">{{ zh ? '检查我的排课' : 'Check my plan' }}</h2>
          <p>{{ plan.name || (zh ? '未命名计划' : 'Untitled plan') }}{{ zh ? '，' : ', ' }}{{ plan.courseCode || (zh ? '未选择学位' : 'No degree selected') }}{{ zh ? '，' : ', ' }}{{ campusName(plan.campus) }}{{ zh ? '，' : ', ' }}{{ plan.entries.length }}{{ zh ? '门课' : ' units' }}</p>
          <!-- With nothing planned there is nothing to check, so the way forward is the button. -->
          <NuxtLink v-if="!plan.entries.length" to="/plan" class="btn btn--ink">{{ zh ? '先去学位规划添加课程' : 'Add units to your plan first' }}</NuxtLink>
          <template v-else>
            <p class="small muted">{{ zh ? '点击后会将课程代码、年份、学期和校区临时发送至Monash Hub的计划检查接口，服务端不保存你的计划' : 'Clicking the check button sends unit codes, years, periods and campus to the plan-check API temporarily; the server does not save your plan.' }}</p>
            <button type="button" class="btn btn--ink" :disabled="checking" @click="checkPlan">
              {{ checking ? (zh ? '检查中…' : 'Checking…') : (zh ? '检查课程安排' : 'Check planned units') }}
            </button>
          </template>
          <p v-if="failed" role="alert">{{ zh ? '当前无法检查计划，请稍后再试' : 'Could not check the plan. Try again later.' }}</p>
          <template v-if="report">
            <p v-if="!findings.length">{{ zh ? '目前未发现开课、先修或重复安排的冲突。但不能据此判定符合全部毕业要求' : 'No scheduling or prerequisite issues were reported. This does not confirm degree completion.' }}</p>
            <template v-else>
              <p>{{ zh ? `有${findings.length}项需要核对` : `${findings.length} findings need review` }}</p>
              <ul class="findings">
                <li v-for="(issue, i) in findings" :key="i">
                  <strong>{{ issue.unit_code }}, {{ issue.year }}</strong>
                  <span>{{ issueText(issue.kind) }}</span>
                  <span class="severity">{{ severityText(issue.severity) }}</span>
                </li>
              </ul>
              <p class="small muted"><NuxtLink to="/plan">{{ zh ? '返回学位规划查看详细原因和相关课程' : 'Open your plan for detailed findings and source links' }}</NuxtLink></p>
            </template>
          </template>
        </section>
        <section v-if="report && plan.courseCode" class="blk blk--plain section">
          <h2 class="blk-title">{{ zh ? '可能遗漏的学位要求' : 'Possible course requirement gaps' }}</h2>
          <p v-if="degreeUnavailable" class="small muted">
            {{ zh ? '没有找到入学年份对应的学位Handbook，无法核对完整课程结构。请查看当年的官方Course Map' : 'The Handbook for your commencement-year degree could not be loaded. Check the applicable official course map.' }}
          </p>
          <template v-else-if="degree">
            <p v-if="potentialCreditShortfall !== null">
              {{ zh ? '计划所列学分' : 'Credits in plan' }}：{{ report.credit_points || 0 }} /
              {{ degree.credit_points }}
              <span v-if="potentialCreditShortfall > 0">{{ zh ? `（可能还差${potentialCreditShortfall}学分）` : `(possible shortfall: ${potentialCreditShortfall} points)` }}</span>
            </p>
            <p class="small muted">{{ zh ? '这里数的是课程计划，不代表这些课程已经通过或交换学分已入账' : 'These are planned, not necessarily passed or officially credited, units.' }}</p>
            <p v-if="candidateGaps.length">
              {{ zh ? '下面是结构中单独列出的课程，尚未出现在你的计划里。请逐项核对是否必修、可替代或已获减免' : 'These units appear individually in the Handbook structure but not in your plan. Check whether they are required, substituted or exempted.' }}
            </p>
            <ul v-if="candidateGaps.length" class="findings">
              <li v-for="gap in candidateGaps" :key="gap.code">
                <strong>{{ gap.code }}</strong><span>{{ gap.part }}</span>
              </li>
            </ul>
            <p v-else class="small muted">{{ zh ? '没有发现可直接列出的单门课程遗漏；这不代表选修、专业方向和全部必修要求已满足' : 'No single-unit candidates found; this does not confirm majors, electives or full degree completion.' }}</p>
            <p v-if="degree.source_url"><a :href="degree.source_url" target="_blank" rel="noopener external">{{ zh ? '查看入学年份对应的官方Handbook' : 'View the relevant official Handbook edition' }} ↗</a></p>
          </template>
        </section>
      </div>
    </div>
    <footer class="graduation-footer">
      <p>{{ zh ? '最终以Monash Handbook、学院审核、成绩单和学校毕业部门通知为准' : 'Only Monash Handbook requirements, faculty review, your transcript and graduation services can confirm eligibility.' }}</p>
      <a href="https://www.monash.edu/students/admin/graduations" target="_blank" rel="noopener external">{{ zh ? '查看Monash官方毕业信息' : 'Official Monash graduation information' }} ↗</a>
    </footer>
  </div>
</template>

<style scoped>
.graduation-page { padding-top: var(--s4); }
.back { gap: 4px; min-height: 44px; }
.back :deep(svg) { transform: rotate(180deg); }
.checks { margin: 8px 0 14px; padding: 0; list-style: none; }
.checks li + li { border-top: 1px solid var(--border); }
.check { position: relative; display: flex; align-items: center; gap: 14px; min-height: 62px; padding: 10px 0; cursor: pointer; }
.check input { position: absolute; width: 30px; height: 30px; margin: 0; opacity: 0; cursor: pointer; }
.box {
  display: grid; flex: none; place-items: center; width: 30px; height: 30px; border-radius: 10px;
  background: var(--surface-2); box-shadow: inset 0 0 0 2px var(--border-strong); color: transparent;
  transition: background-color 0.16s var(--ease-out), transform var(--t-press) var(--ease-card);
}
.check:active .box { transform: scale(0.9); }
.check input:checked + .box { background: var(--lime-deep); box-shadow: none; color: var(--on-lime-deep); }
.check input:focus-visible + .box { outline: 2px solid var(--brand); outline-offset: 3px; }
.what { font-weight: 600; line-height: 1.5; }
.done { text-align: center; }
.done :deep(.ring) { margin: 0 auto 10px; }
.done :deep(.fill), .done :deep(.fill--done) { stroke: var(--lime-ink); }
.fig small { font-size: 1.125rem; }
.section p { margin: 8px 0 12px; color: var(--on-block); font-size: var(--text-sm); }
.section p:last-child { margin-bottom: 0; }
.findings { margin: 10px 0; padding: 0; list-style: none; }
.findings li { display: flex; flex-wrap: wrap; gap: 2px 12px; padding: 9px 0; border-top: 1px solid var(--border); font-size: var(--text-sm); }
.severity { color: var(--on-block); }
.graduation-footer { margin: var(--s5) 0 0; color: var(--muted); font-size: var(--text-sm); }
.graduation-footer p { margin: 0 0 4px; }
.graduation-footer a { display: inline-flex; align-items: center; min-height: 44px; }
</style>
