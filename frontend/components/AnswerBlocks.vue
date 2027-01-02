<script setup lang="ts">
/**
 * Renders one zero-AI answer.
 *
 * The API sends typed blocks rather than prose, and this component draws them.
 * Keeping the shapes explicit is what stops a "summary" from quietly becoming
 * something the Handbook never said.
 *
 * Language: every sentence the router writes arrives with a ``key`` and
 * ``params`` as well as its English ``text``, and is drawn in the reader's
 * language from ``i18n``. The data inside - Handbook values, official text -
 * is translated only through ``$term``'s closed dictionary, or not at all.
 */
import type { TermKind } from '~/i18n/handbook-terms'

const props = withDefaults(defineProps<{
  answer: any
  /** Draw the follow-up question chips. */
  suggest?: boolean
  /** Ask a follow-up in place; without it a chip opens the search page. */
  onAsk?: (question: string) => void
  /** In the Ask panel: no card around it, the exam share as the headline, sources as cards. */
  chat?: boolean
}>(), { suggest: true, onAsk: undefined, chat: false })
const { $t, $term, $assessmentName } = useNuxtApp()
// A faculty's teach-out notice opens on the reader's campus, Malaysia by default.
const { plan } = usePlan()

/** One of our sentences in the reader's language, English if the key is unknown. */
function say(key: string | null | undefined, text: string | null | undefined, params?: any, terms?: Record<string, TermKind>) {
  if (!key) return text || ''
  const resolved: Record<string, string | number> = { ...(params || {}) }
  for (const [name, kind] of Object.entries(terms || {})) {
    if (resolved[name] != null) resolved[name] = $term(kind, String(resolved[name])) ?? resolved[name]!
  }
  const translated = $t(key, resolved)
  // translate() hands back the key itself when no locale knows it.
  return translated === key ? text || '' : translated
}

function cell(block: any, row: any, key: string) {
  const value = row[key]
  if (value == null || value === '') return '—'
  const kind = block.terms?.[key]
  if (kind === 'assessmentName') return $assessmentName(String(value)) ?? value
  if (kind) return $term(kind as TermKind, String(value)) ?? value
  return value
}

const title = computed(() =>
  say(props.answer.title_key, props.answer.title, props.answer.title_params)
)

const weights = computed(() => (props.chat ? readWeights(props.answer) : null))
const share = computed(() => examShare(props.answer, weights.value))
const sourceCards = computed(() => (props.answer.sources || []).map((source: any) => ({
  url: source.url,
  title: source.label,
  note: $t(source.kind === 'handbook' ? 'badge.handbook' : 'badge.official'),
  checked: source.last_checked
})))

/** One group of up to four units and nothing nested: the codes can be drawn large. */
function fewUnits(block: any) {
  const items = block.groups?.length === 1 && !block.groups[0].groups?.length ? block.groups[0].items || [] : []
  return props.chat && items.length > 0 && items.length <= 4 && items.every((item: any) => item.code)
}

function verdict(block: any) {
  return share.value !== null && block.key === 'answer.assessment.hasExam'
    ? $t('answer.assessment.examShare', { percent: share.value })
    : say(block.key, block.text, block.params, block.terms)
}

function ask(question: string) {
  if (props.onAsk) props.onAsk(question)
  else navigateTo({ path: '/search', query: { q: question } })
}
</script>

<template>
  <div class="answer" :class="chat ? 'answer--chat' : 'blk blk--plain'">
    <div class="head">
      <h2>{{ title }}</h2>
      <div class="head-badges">
        <CampusNotice v-if="answer.applies_to" :applies-to="answer.applies_to" compact />
        <SourceBadge v-if="answer.sources?.length" :kind="answer.sources[0].kind" />
      </div>
    </div>

    <TranslationNotice
      v-if="answer.translation"
      :translation="answer.translation"
      :source-url="answer.sources?.[0]?.url"
      class="block"
    />

    <template v-for="(block, index) in answer.blocks || []" :key="index">
      <p v-if="block.type === 'verdict'" class="verdict" :class="{ 'verdict--note': block.key === 'answer.requisite.intro', 'verdict--long': verdict(block).length > 22 }">
        {{ verdict(block) }}
      </p>

      <div v-else-if="block.type === 'text'" class="block">
        <h3 v-if="block.title">{{ say(block.title_key, block.title) }}</h3>
        <p class="pre">{{ block.text }}</p>
      </div>

      <div v-else-if="block.type === 'table' && weights" class="block">
        <div class="weight-bar" aria-hidden="true">
          <i v-for="(item, n) in weights" :key="n" :class="{ exam: item.exam }" :style="{ flexGrow: item.value, '--n': n }" />
        </div>
        <dl class="weights">
          <div v-for="(item, n) in weights" :key="n" :class="{ exam: item.exam }">
            <dt>
              {{ $assessmentName(item.name) ?? item.name }}
              <span class="tiny muted">{{ [$term('assessmentType', item.type), $term('hurdle', item.hurdle)].filter(Boolean).join(' · ') }}</span>
            </dt>
            <dd>{{ item.value }}%</dd>
          </div>
        </dl>
        <p v-if="block.caption" class="tiny muted caption">
          {{ say(block.caption_key, block.caption, block.caption_params) }}
        </p>
      </div>

      <div v-else-if="block.type === 'table'" class="block">
        <div class="scroll-x">
          <table>
            <thead>
              <tr>
                <th v-for="(column, columnIndex) in block.columns" :key="column" scope="col">
                  {{ say(block.column_keys?.[columnIndex], column) }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, rowIndex) in block.rows" :key="rowIndex">
                <td v-for="key in block.keys" :key="key">{{ cell(block, row, key) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-if="block.caption" class="tiny muted caption">
          {{ say(block.caption_key, block.caption, block.caption_params) }}
        </p>
      </div>

      <div v-else-if="block.type === 'requisite_group'" class="block">
        <h3 class="req-type">{{ $term('requisiteType', block.requisite_type) }}</h3>
        <div v-for="(group, groupIndex) in block.groups" :key="groupIndex" class="req-group">
          <p v-if="group.description" class="small">{{ group.description }}</p>
          <div v-if="fewUnits(block)" class="unit-tiles">
            <NuxtLink v-for="item in group.items" :key="item.code" :to="`/units/${item.code}`" class="press">
              <strong>{{ item.code }}</strong>
              <span v-if="item.name" class="tiny">{{ item.name }}</span>
            </NuxtLink>
          </div>
          <ul v-else class="req-items">
            <li v-for="item in group.items" :key="item.code">
              <NuxtLink :to="`/units/${item.code}`" class="mono">{{ item.code }}</NuxtLink>
              <span v-if="item.name" class="muted"> — {{ item.name }}</span>
            </li>
          </ul>
          <p v-if="group.connector && group.items.length > 1" class="tiny muted">
            {{ $t(group.connector === 'AND' ? 'answer.connector.and' : 'answer.connector.or', { connector: $term('connector', group.connector) || group.connector }) }}
          </p>
        </div>
      </div>

      <ul v-else-if="block.type === 'match_list'" class="block req-items">
        <li v-for="item in block.items" :key="item.to">
          <NuxtLink :to="item.to" class="mono">{{ item.code }}</NuxtLink>
          <span v-if="item.title" class="muted"> — {{ item.title }}</span>
        </li>
      </ul>

      <div v-else-if="block.type === 'list'" class="block">
        <h3 v-if="block.title">{{ say(block.title_key, block.title) }}</h3>
        <ul class="outcomes">
          <li v-for="item in block.items" :key="item.code">
            <strong class="mono">{{ item.code }}</strong> {{ item.text }}
          </li>
        </ul>
      </div>

      <TeachOutNotice
        v-else-if="block.type === 'teach_out'"
        :entries="block.entries"
        :sources="block.sources"
        :pages="block.pages"
        :campus="plan.campus || 'Malaysia'"
        class="block"
      />

      <NuxtLink
        v-else-if="block.type === 'link'"
        :to="block.to"
        class="btn btn--small block-link"
      >{{ block.label_key ? say(block.label_key, block.label) : $t('answer.openUnit', { code: block.label }) }}</NuxtLink>

      <ul v-else-if="block.type === 'page_list'" class="block pages">
        <li v-for="page in block.items" :key="page.slug">
          <NuxtLink :to="`/guides/${page.slug}`">{{ page.title }}</NuxtLink>
          <CampusNotice v-if="page.applies_to" :applies-to="page.applies_to" compact />
          <p v-if="page.summary" class="tiny muted">{{ page.summary }}</p>
          <LastChecked :value="page.last_checked" />
        </li>
      </ul>
    </template>

    <p v-if="answer.caveat" class="caveat small">{{ say(answer.caveat_key, answer.caveat) }}</p>

    <AskSources v-if="chat" :items="sourceCards" class="block" />
    <div v-else-if="answer.sources?.length" class="sources tiny">
      <span v-for="source in answer.sources" :key="source.url">
        {{ $t('answer.source') }}<a :href="source.url" rel="noopener external" target="_blank">{{ source.label }} ↗</a>
        <template v-if="source.last_checked"> · <LastChecked :value="source.last_checked" /></template>
      </span>
    </div>

    <div v-if="suggest && answer.suggestions?.length" class="related">
      <p class="tiny muted">
        {{ answer.answer_type?.startsWith('handbook') || answer.answer_type === 'subjective'
          ? $t('answer.alsoAsk') : $t('answer.related') }}
      </p>
      <div class="chips">
        <button
          v-for="suggestion in chat ? answer.suggestions.filter((item: string) => item !== answer.query).slice(0, 3) : answer.suggestions"
          :key="suggestion"
          type="button"
          class="chip-btn"
          @click="ask(suggestion)"
        >{{ suggestion }}<PlanIcon v-if="chat" name="chevron" :size="15" /></button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.block-link { display: inline-flex; margin: var(--s2) 0 var(--s4); }

.head { display: flex; align-items: flex-start; justify-content: space-between; gap: var(--s3); }
.head h2 { margin-bottom: var(--s4); overflow-wrap: anywhere; }
.head-badges { display: flex; flex-wrap: wrap; gap: var(--s2); justify-content: flex-end; }
.verdict {
  padding: 14px 18px;
  border-radius: 16px;
  background: var(--lime);
  font-weight: 600;
}
.block { margin-bottom: var(--s4); }
.pre { white-space: pre-line; margin: 0; }
.caption { margin: var(--s2) 0 0; }
.req-group + .req-group { margin-top: var(--s4); }
.req-items { margin: 0; padding-left: var(--s5); }
.outcomes { padding-left: var(--s5); }
.outcomes li + li { margin-top: var(--s2); }
.pages { list-style: none; padding: 0; }
.pages li + li { margin-top: var(--s4); }
.pages p { margin: var(--s1) 0; }
.caveat {
  padding: var(--s3) var(--s4);
  border-radius: var(--radius-sm);
  background: var(--surface-2);
  color: var(--on-block);
}
.sources { display: grid; gap: var(--s1); color: var(--muted); }
.related { margin-top: var(--s4); }
.related p { margin: 0 0 var(--s2); }
.chips { display: flex; flex-wrap: wrap; gap: var(--s2); }
.chip-btn {
  min-height: 40px;
  padding: 6px 15px;
  border: 0;
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  color: var(--on-block);
  font: inherit;
  font-size: var(--text-sm);
  font-weight: 600;
  text-align: left;
  cursor: pointer;
}
.chip-btn:hover { background: var(--surface-3); color: var(--text); }

/* In the Ask panel */
.answer--chat { display: flex; flex-direction: column; }
.answer--chat .head { align-items: center; margin-bottom: var(--s1); }
.answer--chat .head h2 { margin: 0; color: var(--muted); font: 500 var(--text-xs)/1.45 var(--font); }
.answer--chat .head-badges { flex: none; }
.answer--chat .verdict { margin: 0 0 var(--s4); padding: 0; background: none; font-size: 1.5rem; font-weight: 800; line-height: 1.32; letter-spacing: -0.015em; }
.answer--chat .verdict--long { font-size: 1.15rem; font-weight: 700; line-height: 1.45; }
.answer--chat .verdict--note { order: 1; color: var(--muted); font-size: var(--text-xs); font-weight: 400; line-height: 1.5; letter-spacing: 0; }
.answer--chat .verdict--note ~ .caveat, .answer--chat .verdict--note ~ .ask-sources, .answer--chat .verdict--note ~ .related { order: 2; }
.answer--chat h3 { margin: 0 0 var(--s2); font: 700 1rem/1.4 var(--font); }
.answer--chat .req-type { font-size: 1.5rem; font-weight: 800; }
.answer--chat .req-type::first-letter { text-transform: capitalize; }
.answer--chat .pre { color: var(--on-block); line-height: 1.65; overflow-wrap: anywhere; }
.answer--chat .caveat { margin: 0 0 var(--s4); padding: 0; background: none; color: var(--muted); font-size: var(--text-xs); line-height: 1.55; }
.answer--chat .pages li { padding-top: var(--s3); border-top: 1px solid var(--border); }
.answer--chat .pages li + li { margin-top: var(--s3); }
.answer--chat .pages a { color: var(--text); font-weight: 600; }
.answer--chat table { font-size: var(--text-xs); }
.answer--chat .related { margin-top: 0; }
.answer--chat .chips { display: block; }
.answer--chat .chip-btn { display: flex; align-items: center; justify-content: space-between; gap: var(--s3); width: 100%; min-height: 46px; padding: 8px 0; border-top: 1px solid var(--border); border-radius: 0; background: none; color: var(--text); font-weight: 500; }
.answer--chat .chip-btn :deep(.icon) { flex: none; color: var(--muted); }
.weight-bar { display: flex; gap: 3px; height: 34px; margin-bottom: var(--s3); }
.weight-bar i { flex-basis: 0; border-radius: 5px; background: var(--ask-bar); transform-origin: 0 50%; }
.weight-bar i:first-child { border-radius: 11px 5px 5px 11px; }
.weight-bar i:last-child { border-radius: 5px 11px 11px 5px; }
.weight-bar i:only-child { border-radius: 11px; }
.weight-bar .exam { background: var(--ask-exam); }
.weights { margin: 0; }
.weights > div { display: flex; align-items: baseline; justify-content: space-between; gap: var(--s4); padding: 6px 0; color: var(--on-block); font-size: var(--text-sm); }
.weights dt { min-width: 0; overflow-wrap: anywhere; }
.weights dt span { display: block; font-weight: 400; }
.weights dd { margin: 0; font-variant-numeric: tabular-nums; }
.weights .exam { color: var(--text); font-weight: 700; }
.unit-tiles { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-bottom: var(--s2); }
.unit-tiles a { display: grid; align-content: start; gap: 2px; padding: 14px; border-radius: 18px; background: var(--surface-2); color: var(--text); }
.unit-tiles a:hover { background: var(--surface-3); text-decoration: none; }
.unit-tiles strong { font-size: 1.3rem; font-weight: 800; line-height: 1.3; }
.unit-tiles span { color: var(--on-block); line-height: 1.4; }
@media (prefers-reduced-motion: no-preference) {
  .weight-bar i { animation: weight-in 0.6s var(--ease-card) calc(0.15s + var(--n) * 0.07s) backwards; }
  @keyframes weight-in { from { transform: scaleX(0); } }
}
</style>
