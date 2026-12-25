<script setup lang="ts">
/** Financial scenarios only, using fee values *as printed* by Monash Malaysia. */
import { feeTitle, formatAmount, type FeeRow } from '~/utils/tuition'
import { estimateFeeScenario } from '~/utils/feeScenario'

type Source = { title: string; url: string; level: string; last_checked: string | null }
type FeeTable = {
  year: number | null
  sections: { source: string; level: string; schools: { school: string; rows: FeeRow[] }[] }[]
  sources: Record<string, Source>
}
const { locale } = useLocale()
const zh = computed(() => locale.value === 'zh')
const { data, error } = await useApiFetch<FeeTable>('/v1/fees')
const rows = computed(() => data.value?.sections.flatMap(s => s.schools.flatMap(g => g.rows)) || [])
// The same title (Doctor of Philosophy) sits under several schools, so the list is grouped by school.
const groups = computed(() => {
  let i = 0
  return (data.value?.sections || []).flatMap(s => s.schools.map(g => ({
    school: g.school,
    options: g.rows.map(row => ({ row, index: i++ }))
  })))
})
const { $t } = useNuxtApp()
function schoolName(key: string) {
  const text = $t(`fees.school.${key}`)
  return text === `fees.school.${key}` ? key : text
}
const rowIndex = ref(0)
const feeSide = ref<'domestic' | 'international'>('international')
const amountIndex = ref(0)
const remainingYears = ref(1)
const scholarshipPercent = ref(0)
const livingPerYear = ref(0)
const chosen = computed(() => rows.value[rowIndex.value] ?? null)
const options = computed(() => chosen.value?.[feeSide.value] || [])
watch([rowIndex, feeSide], () => { amountIndex.value = 0 })
// Start from the whole degree; a student part-way through lowers it.
watch(chosen, (row) => {
  const years = parseFloat(row?.duration ?? '')
  if (row?.basis === 'per_year' && years > 0 && years <= 12) remainingYears.value = years
}, { immediate: true })
const estimate = computed(() => chosen.value ? estimateFeeScenario({
  row: chosen.value, feeSide: feeSide.value, amountIndex: amountIndex.value,
  yearsRemaining: remainingYears.value, scholarshipPercent: scholarshipPercent.value,
  livingPerYear: livingPerYear.value
}) : null)
const source = computed(() => chosen.value ? data.value?.sources?.[chosen.value.source] : null)
/** What the total is made of, for the bar. Nothing is drawn for a part that is zero. */
const parts = computed(() => estimate.value
  ? [
      { key: 'fee', label: zh.value ? '学费' : 'Tuition', value: estimate.value.netTuition },
      { key: 'living', label: zh.value ? '生活费' : 'Living costs', value: estimate.value.living }
    ].filter(part => part.value > 0)
  : [])
/** The 6% service tax on what is left to pay. Shown beside the total, not in it. */
const sst = computed(() => estimate.value && feeSide.value === 'international' ? estimate.value.netTuition * 0.06 : null)
function money(value: number) {
  return 'RM' + new Intl.NumberFormat('en-MY', { maximumFractionDigits: 2 }).format(value)
}
useSeoMeta({
  title: () => zh.value ? '学费和奖学金估算 | Monash Hub' : 'Tuition and scholarship scenario | Monash Hub',
  description: () => zh.value ? '根据学校公布的学费和自己输入的减免比例，估算剩余费用' : 'Estimate costs from sourced Malaysia tuition rows and your own assumptions.'
})
</script>

<template>
  <div class="container fee-planner">
    <NuxtLink to="/fees" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ zh ? '学费查询' : 'Published fees' }}</NuxtLink>
    <h1 class="page-h1 rise">{{ zh ? '总花费估算' : 'Total cost estimate' }}</h1>
    <p class="lead rise" style="--i: 1">{{ zh ? '用马莫公布的学费，自己填年数、减免和生活费，不会保存' : 'Published Malaysia fees with your own years, discount and living costs. Nothing is saved.' }}</p>
    <p v-if="error" role="alert">{{ zh ? '无法读取学费数据，请稍后重试' : 'Could not load published tuition fees.' }}</p>
    <p v-else-if="!rows.length">{{ zh ? '暂时没有可用的学费数据' : 'No published fee rows are available right now.' }}</p>
    <template v-else>
      <div class="g g--side">
        <section class="blk blk--peach blk--hero result rise" style="--i: 2" aria-live="polite">
          <h2 class="blk-title">{{ zh ? '大约需要' : 'About' }}</h2>
          <template v-if="estimate">
            <p class="total"><b>RM</b> <RollNumber class="fig fig--xl" :value="money(estimate.total).slice(2)" /></p>
            <div v-if="parts.length" class="bar" aria-hidden="true">
              <i v-for="part in parts" :key="part.key" class="grow-x" :class="`bar--${part.key}`" :style="{ flexGrow: part.value }" />
            </div>
            <ul class="legend">
              <li v-for="part in parts" :key="part.key"><i :class="`bar--${part.key}`" />{{ part.label }} <b>{{ money(part.value) }}</b></li>
              <li v-if="estimate.discount > 0">{{ zh ? '已减免' : 'Discount' }} <b>{{ money(estimate.discount) }}</b></li>
            </ul>
            <p v-if="sst" class="blk-note">{{ zh ? `国际生另缴6% SST，按这里的学费算约${money(sst)}，没有算进总额` : `International students also pay 6% SST, about ${money(sst)} on this tuition. It is not in the total.` }}</p>
            <p v-if="estimate.basis === 'full_course'" class="blk-note">{{ zh ? '这是整个课程的总学费，不会按剩余年数分摊。已经读了一部分的话，实际要缴多少请问学校' : 'This is the full-course fee and is not prorated by remaining years. Ask Monash for your actual balance if you have completed part of the degree.' }}</p>
          </template>
          <p v-else>{{ zh ? '这个学位的金额或收费单位读不准，没法估算，请看官网原表' : 'The amount or fee basis is missing or unreadable. No estimate can be made; check the official table.' }}</p>
        </section>

        <div class="blk blk--plain fee-controls">
          <label>{{ zh ? '专业' : 'Degree or programme' }}
            <select v-model.number="rowIndex">
              <optgroup v-for="(group, g) in groups" :key="g" :label="schoolName(group.school)">
                <option v-for="{ row, index } in group.options" :key="index" :value="index">{{ feeTitle(row, locale) }}{{ row.variant ? ', ' + row.variant : '' }}</option>
              </optgroup>
            </select>
          </label>
          <label>{{ zh ? '收费类别' : 'Fee category' }}
            <select v-model="feeSide">
              <option value="international">{{ zh ? '国际学生' : 'International' }}</option>
              <option value="domestic">{{ zh ? '本地学生' : 'Domestic' }}</option>
            </select>
          </label>
          <label>{{ zh ? '所列金额' : 'Published amount' }}
            <select v-model.number="amountIndex" :disabled="!options.length">
              <option v-for="(amount, i) in options" :key="i" :value="i">{{ amount.label ? `${amount.label}, ` : '' }}{{ formatAmount(amount) }}</option>
            </select>
          </label>
          <label>{{ zh ? '还要读几年' : 'Years in this scenario' }}
            <input v-model.number="remainingYears" type="number" inputmode="decimal" min="0.5" max="12" step="0.5">
            <input v-model.number="remainingYears" class="slider" type="range" min="0.5" max="6" step="0.5" :aria-label="zh ? '估算年数' : 'Years'">
          </label>
          <label>{{ zh ? '学费减免（%，自己填）' : 'Tuition discount (your assumption, %)' }}
            <input v-model.number="scholarshipPercent" type="number" inputmode="decimal" min="0" max="100" step="0.1">
            <input v-model.number="scholarshipPercent" class="slider" type="range" min="0" max="100" step="5" :aria-label="zh ? '减免比例' : 'Discount'">
          </label>
          <label>{{ zh ? '每年生活费（RM，自己填）' : 'Living cost assumption per year (RM)' }}
            <input v-model.number="livingPerYear" type="number" inputmode="numeric" min="0" step="100">
            <input v-model.number="livingPerYear" class="slider" type="range" min="0" max="60000" step="1000" :aria-label="zh ? '每年生活费' : 'Living costs per year'">
          </label>
        </div>
        <section v-if="estimate" class="blk blk--plain details">
          <h2 class="blk-title">{{ zh ? '怎么算出来的' : 'How it adds up' }}</h2>
          <dl>
            <div><dt>{{ zh ? '官方公布' : 'Published' }}</dt><dd>{{ money(estimate.published) }}{{ zh ? '，' : ', ' }}{{ estimate.basis === 'per_year' ? (zh ? '每年' : 'per year') : (zh ? '整个课程' : 'full course') }}</dd></div>
            <div><dt>{{ zh ? '原始学费' : 'Tuition before discount' }}</dt><dd>{{ money(estimate.grossTuition) }}</dd></div>
            <div><dt>{{ zh ? '减免' : 'Discount' }}</dt><dd>{{ estimate.discount > 0 ? '−' : '' }}{{ money(estimate.discount) }}</dd></div>
            <div><dt>{{ zh ? '减免后学费' : 'Tuition after discount' }}</dt><dd>{{ money(estimate.netTuition) }}</dd></div>
            <div><dt>{{ zh ? '生活费' : 'Living costs' }}</dt><dd>{{ money(estimate.living) }}</dd></div>
            <div class="sum"><dt>{{ zh ? '合计' : 'Total' }}</dt><dd>{{ money(estimate.total) }}</dd></div>
          </dl>
        </section>
        <section class="blk year-note">
          <p class="blk-note">{{ zh ? '学费表年份' : 'Fee table year' }} <strong>{{ data?.year ?? (zh ? '未核实' : 'unverified') }}</strong></p>
          <p class="blk-note">{{ zh ? '有学费不代表这个学位正在招生，也不代表你已经拿到奖学金' : 'A fee row does not confirm an open intake or a scholarship award.' }}</p>
        </section>
      </div>
      <footer class="fee-source">
        <p v-if="source?.url">{{ zh ? '学费来源' : 'Published source' }}：<a :href="source.url" target="_blank" rel="noopener external">{{ source.title || 'Monash Malaysia' }} ↗</a> <template v-if="source.last_checked"><LastChecked :value="source.last_checked" /></template></p>
        <p>{{ zh ? '学费年份' : 'Fee table year' }}{{ zh ? '：' : ': ' }}<b>{{ data?.year ?? (zh ? '未核实' : 'Unverified') }}</b>{{ zh ? '。有学费不代表这个学位正在招生，也不代表你已拿到奖学金' : '. A fee row does not confirm an open intake or a scholarship award.' }}</p>
        <p class="muted">{{ zh ? '这是个人计算器，不是Monash收费通知或奖学金资格评估。奖学金可能只覆盖部分学期或收费项目，汇率、额外费用和生活费也可能变化' : 'This is a scenario calculator, not an invoice or a scholarship eligibility assessment. Award terms, periods, extra charges and actual living costs may differ.' }}</p>
      </footer>
    </template>
  </div>
</template>

<style scoped>
.fee-planner { padding-block: var(--s4) var(--s8); }
.back { gap: 4px; min-height: 44px; }
.back :deep(svg) { transform: rotate(180deg); }
.g--side { grid-template-columns: minmax(0, 1fr) 360px; grid-template-areas: 'result details' 'controls note'; grid-template-rows: auto 1fr; gap: 14px 22px; }
.result { grid-area: result; }
.fee-controls { grid-area: controls; }
.details { grid-area: details; }
.year-note { grid-area: note; }
.total { margin: 10px 0 0; }
.total b { font-size: 1.5rem; }
.bar { display: flex; gap: 3px; height: 26px; margin: 18px 0 12px; overflow: hidden; border-radius: 10px; }
.bar i { flex: 1 1 0; }
.bar--fee { background: var(--peach-ink); }
.bar--living { background: var(--track); }
.legend { display: flex; flex-wrap: wrap; gap: 4px 20px; margin: 0; padding: 0; color: var(--on-block); font-size: var(--text-sm); list-style: none; }
.legend i { display: inline-block; width: 12px; height: 12px; margin-right: 7px; border-radius: 4px; }
.legend b { color: var(--text); font-variant-numeric: tabular-nums; }
.result .blk-note { margin-top: 12px; }

.fee-controls { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px 18px; align-items: start; }
.fee-controls label { display: grid; gap: 7px; font-size: var(--text-sm); font-weight: 700; }
.fee-controls label:first-child { grid-column: 1 / -1; }
.fee-controls select, .fee-controls input[type='number'] { width: 100%; min-width: 0; height: 48px; padding: 0 14px; border: 0; border-radius: 14px; background-color: var(--surface-2); color: var(--text); font: inherit; font-size: 1rem; font-weight: 600; }
.slider { width: 100%; height: 32px; margin: 0; accent-color: var(--brand); cursor: pointer; }

dl { margin: 6px 0 0; }
dl > div { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 2px var(--s3); padding: 10px 0; border-top: 1px solid var(--border); font-size: var(--text-sm); }
dl > div:first-child { border-top: 0; }
dt { color: var(--on-block); }
dd { margin: 0; font-weight: 600; font-variant-numeric: tabular-nums; }
.sum { font-size: 1.0625rem; }
.sum dt, .sum dd { color: var(--text); font-weight: 700; }
.year-note p + p { margin-top: 4px; }
.fee-source { margin-top: var(--s5); font-size: var(--text-sm); }
.fee-source p { margin: 0 0 6px; }
@media (max-width: 960px) {
  .g--side { grid-template-columns: minmax(0, 1fr); grid-template-areas: 'result' 'controls' 'details' 'note'; grid-template-rows: none; }
}
@media (max-width: 700px) { .fee-controls { grid-template-columns: minmax(0, 1fr); } }
</style>
