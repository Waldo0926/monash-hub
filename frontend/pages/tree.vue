<script setup lang="ts">
import { CAMPUS_CHOICES } from '~/composables/useCampuses'
/**
 * The prerequisite graph.
 *
 * A unit page states its requisites truthfully and still does not answer the
 * question a student is holding: how many semesters of other units stand
 * between me and this one, and can I take them at my campus. This page walks
 * the rules transitively and draws the answer.
 *
 * The campus filter is the reason this is not just a nicer requisites list.
 * Every other prereq explorer for Monash is written from Clayton, where the
 * alternatives are all taught; at Malaysia several of them are not, and a
 * graph that does not say so draws a path the reader cannot walk. Units not
 * taught at the chosen campus stay on the graph and are marked, because
 * hiding them would make an unreachable rule look satisfiable.
 */
import { layoutTree, CARD_W, CARD_H, type TreeEdge, type TreeNode } from '~/composables/useTreeLayout'
import { chainOf } from '~/utils/treeChain'

const route = useRoute()
const router = useRouter()
const { $t } = useNuxtApp()
const config = useRuntimeConfig()
const site = config.public.siteUrl.replace(/\/$/, '')

useSeoMeta({ title: () => $t('tree.title') })
useHead({ link: [{ rel: 'canonical', href: `${site}/tree` }] })

// The graph opens on a unit in both the 2026 and 2027 Handbooks, taught at
// Malaysia, with prerequisites to walk back through and plenty it unlocks. It
// used to be FIT2004, which the 2027 Handbook dropped, so the page opened on an error.
const DEFAULT_UNIT = 'FIT2086'
const code = ref(String(route.query.unit || DEFAULT_UNIT).toUpperCase())
const direction = ref(String(route.query.direction || 'upstream'))
const campus = ref(String(route.query.campus ?? 'Malaysia'))
const depth = ref(Number(route.query.depth || 3))
const draft = ref(code.value)
// Null is the newest Handbook that lists the unit; a year reads that Handbook.
// A ref like the other controls, written to the URL by the same watcher below.
const year = ref<number | null>(Number(route.query.year) || null)
// The Handbook year the graph on screen was read from, named wherever a node is
// reported missing: "this year" is whichever year the reader has in mind.
const shownYear = computed(() => data.value?.academic_year ?? year.value ?? '')

const query = computed(() => {
  const params = new URLSearchParams({ direction: direction.value, depth: String(depth.value) })
  if (campus.value) params.set('campus', campus.value)
  if (year.value) params.set('year', String(year.value))
  return params.toString()
})

// The cache key is fixed when the composable is set up, so a URL that reads
// reactive state is not enough on its own - without this every control on the
// rail changes the address bar and nothing else. See useApiFetch.
const { data, pending, error } = await useLocalisedApiFetch<any>(
  () => `/v1/units/${code.value}/tree?${query.value}`,
  { watch: [code, direction, campus, depth, year] }
)

watch([code, direction, campus, depth, year], () => {
  router.replace({
    query: {
      unit: code.value,
      direction: direction.value,
      depth: String(depth.value),
      ...(campus.value ? { campus: campus.value } : {}),
      ...(year.value ? { year: String(year.value) } : {})
    }
  })
})

function show() {
  const next = draft.value.trim().toUpperCase()
  if (next && next !== code.value) {
    // Another unit may not be in the year picked for this one: start from its default.
    year.value = null
    code.value = next
  }
}

/**
 * The years this unit can be drawn in. Kept from the last graph that loaded,
 * so the picker stays put while the next one is fetched.
 */
const unitYears = ref<number[]>([])
watch(data, (value) => {
  if (value?.available_years) unitYears.value = value.available_years
}, { immediate: true })

function pickYear(y: number) {
  year.value = y === unitYears.value[0] ? null : y
}

const PAD = 28
/** The zoom buttons lie over the bottom of the frame, so the fitted graph stays above them. */
const TOOLS_H = 60

/** The size of the frame, zero until the browser has measured it. */
const room = reactive({ w: 0, h: 0 })

/** Left to right or top to bottom, whichever can be shown larger in this frame. */
const layout = computed(() => {
  const nodes = (data.value?.nodes || []) as TreeNode[]
  const edges = (data.value?.edges || []) as TreeEdge[]
  const across = layoutTree(nodes, edges)
  if (!room.w || !room.h) return across
  const down = layoutTree(nodes, edges, true)
  const scale = (l: { width: number; height: number }) =>
    Math.min(1, room.w / (l.width + PAD * 2), (room.h - TOOLS_H) / (l.height + PAD * 2))
  return scale(down) > scale(across) ? down : across
})

/**
 * The campus name as the reader would say it. The API filters on the Handbook's
 * own value ("Malaysia"), which is the right thing to send and the wrong thing
 * to drop into a Chinese sentence.
 */
const campusName = useCampusName()
const campusLabel = computed(() => campusName(campus.value))

/** Malaysia cannot teach every alternative, and the count is the headline. */
const elsewhere = computed(() =>
  campus.value ? layout.value.nodes.filter((n) => n.in_year && !n.offered_at_campus).length : 0
)


/**
 * The graph is drawn at its own size and navigated, not squeezed to fit.
 *
 * It used to fit: one viewBox around the whole graph, width and height 100%.
 * That is fine for eleven nodes and useless for two hundred - ENG1005
 * downstream fits by scaling everything to about a twentieth, and the zoom
 * button multiplied a baseline that was already unreadable, so the graph could
 * not be read at any setting.
 *
 * Now the SVG has its natural pixel size, the frame clips it, and pan and zoom
 * move the reader around it. The opening view is scaled to fit so the shape is
 * visible at a glance, but zooming in goes to full size and past it.
 */
const natural = computed(() => ({
  w: layout.value.width + PAD * 2,
  h: layout.value.height + PAD * 2
}))

const MIN_ZOOM = 0.08
const MAX_ZOOM = 2.5

const selected = ref<string | null>(null)
const zoom = ref(1)
const pan = reactive({ x: 0, y: 0 })
const dragging = ref(false)
const frame = ref<HTMLElement | null>(null)

/**
 * The scale at which the whole graph is visible, never enlarging past 1.
 *
 * A frame with no size yet is the case that has to be handled, not divided by:
 * measured during hydration the box is 0 wide, and a fit computed from that is
 * 0.002 - a graph scaled into invisibility with no way back. The observer
 * below re-fits as soon as the frame has a real size.
 */
function fitScale(): number {
  const box = frame.value?.getBoundingClientRect()
  if (!box?.width || !box?.height || !natural.value.w || !natural.value.h) return zoom.value
  return Math.min(1, box.width / natural.value.w, (box.height - TOOLS_H) / natural.value.h)
}

function fit() {
  const box = frame.value?.getBoundingClientRect()
  if (!box?.width || !box?.height) return
  const scale = fitScale()
  zoom.value = scale
  pan.x = (box.width - natural.value.w * scale) / 2
  pan.y = (box.height - TOOLS_H - natural.value.h * scale) / 2
}

/** Zoom about the middle of the frame, so the view does not jump. */
function zoomBy(factor: number) {
  const box = frame.value?.getBoundingClientRect()
  const next = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, zoom.value * factor))
  if (box) {
    const cx = box.width / 2
    const cy = box.height / 2
    pan.x = cx - ((cx - pan.x) / zoom.value) * next
    pan.y = cy - ((cy - pan.y) / zoom.value) * next
  }
  zoom.value = next
}

function onWheel(event: WheelEvent) {
  event.preventDefault()
  zoomBy(event.deltaY < 0 ? 1.12 : 1 / 1.12)
}
let origin = { x: 0, y: 0, panX: 0, panY: 0 }
let pressed: string | null = null

/**
 * The canvas captures the pointer so that a drag survives leaving the frame,
 * and a captured pointer never delivers a click to the card underneath. So the
 * canvas decides for itself: a press that ends within a few pixels of where it
 * started was a click on whatever was under it, not a pan.
 */
const CLICK_SLOP = 4

function startDrag(event: PointerEvent) {
  dragging.value = true
  origin = { x: event.clientX, y: event.clientY, panX: pan.x, panY: pan.y }
  pressed = (event.target as Element).closest('.node')?.getAttribute('data-code') || null
  ;(event.currentTarget as Element).setPointerCapture(event.pointerId)
}
function onDrag(event: PointerEvent) {
  if (!dragging.value) return
  pan.x = origin.panX + (event.clientX - origin.x)
  pan.y = origin.panY + (event.clientY - origin.y)
}
function endDrag(event: PointerEvent) {
  dragging.value = false
  ;(event.currentTarget as Element).releasePointerCapture(event.pointerId)
  const moved = Math.hypot(event.clientX - origin.x, event.clientY - origin.y)
  if (moved <= CLICK_SLOP) selected.value = pressed
  pressed = null
}
// A new graph is a new shape, so it opens fitted rather than at whatever pan
// and zoom the last one was left at.
watch(layout, () => nextTick(fit))

let watcher: ResizeObserver | undefined
onMounted(() => {
  nextTick(fit)
  if (typeof ResizeObserver === 'undefined' || !frame.value) return
  // Fires once when the frame first has a size, and again whenever the window
  // changes - the second is what keeps a fitted graph fitted.
  watcher = new ResizeObserver(() => {
    const box = frame.value?.getBoundingClientRect()
    room.w = box?.width ?? 0
    room.h = box?.height ?? 0
    nextTick(fit)
  })
  watcher.observe(frame.value)
})
onBeforeUnmount(() => watcher?.disconnect())

/** What the side card is about: the unit picked on the graph, or the one the graph was drawn for. */
const seed = computed(() => layout.value.nodes.find((n) => n.depth === 0) || null)
const detail = computed(() => layout.value.nodes.find((n) => n.unit_code === selected.value) || null)
const shown = computed(() => detail.value ?? seed.value)

/**
 * Selecting a unit dims everything that is not on its own chain: the units it
 * needs, all the way back, and the units that need it. On a graph of forty
 * boxes the edges touching one node said what it connects to; the chain says
 * which boxes are on the way to it, which is what the reader clicked to find
 * out. The box in the side panel turns it off for the reader who wants the
 * whole graph back while a unit stays selected.
 */
const focus = ref(true)
const chain = computed(() => (selected.value ? chainOf(selected.value, layout.value.edges) : null))
function dimmed(code: string): boolean {
  return focus.value && chain.value !== null && !chain.value.has(code)
}
function onChain(edge: TreeEdge): boolean {
  return chain.value !== null && chain.value.has(edge.source) && chain.value.has(edge.target)
}

/** A cut title needs to look cut - without the ellipsis it reads as a typo. */
const TITLE_CHARS = 22
function clip(title: string): string {
  return title.length > TITLE_CHARS ? `${title.slice(0, TITLE_CHARS - 1)}…` : title
}
</script>

<template>
  <div class="container tree-page">
    <h1 class="page-h1 rise">{{ $t('tree.title') }}</h1>
    <p class="lead rise" style="--i: 1">{{ $t('tree.lede') }}</p>

    <div class="bar">
      <form class="finder" @submit.prevent="show">
        <label class="visually-hidden" for="tree-unit">{{ $t('tree.unit') }}</label>
        <input
          id="tree-unit"
          v-model="draft"
          class="input"
          :placeholder="$t('tree.unitPlaceholder')"
          autocomplete="off"
        />
        <button class="btn btn--ink" type="submit">{{ $t('tree.show') }}</button>
      </form>
      <div class="segmented" role="group" :aria-label="$t('tree.direction')">
        <button
          v-for="option in ['upstream', 'downstream', 'both']"
          :key="option"
          class="seg"
          type="button"
          :aria-pressed="direction === option"
          @click="direction = option"
        >
          {{ $t(`tree.dir.${option}`) }}
        </button>
      </div>
      <select v-model="campus" class="input input--fit" :aria-label="$t('tree.campus')">
        <option v-for="choice in CAMPUS_CHOICES" :key="choice" :value="choice">{{ campusName(choice) }}</option>
        <option value="">{{ $t('tree.campusAny') }}</option>
      </select>
      <label class="depth" for="tree-depth">
        <span>{{ $t('tree.depthValue', { n: depth }) }}</span>
        <input id="tree-depth" v-model.number="depth" type="range" min="1" max="4" :aria-label="$t('tree.depth')" />
      </label>
      <YearPicker
        v-if="unitYears.length > 1"
        inline
        :model-value="data?.academic_year ?? year"
        :years="unitYears"
        @update:model-value="pickYear"
      />
    </div>

    <div class="g g--side">
      <section class="canvas-wrap">
        <ErrorState v-if="error" :error="error" />
        <Skeleton v-else-if="pending" :lines="6" />
        <template v-else>
          <YearNotice v-if="data?.not_in_year" :code="data.seed" :year="data.academic_year" :missing="data.not_in_year" />
          <IntakeYearNotice v-if="data" :year="data.academic_year" :closed="layout.nodes.some((n: any) => !n.in_year)" />
          <p v-if="data?.truncated" class="truncated">{{ $t('tree.truncated') }}</p>

          <div class="stage">
            <div class="canvas-tools">
              <button class="tool" type="button" :aria-label="$t('tree.zoomIn')" @click="zoomBy(1.25)">+</button>
              <button class="tool" type="button" :aria-label="$t('tree.zoomOut')" @click="zoomBy(1 / 1.25)">−</button>
              <button class="tool" type="button" :aria-label="$t('tree.fit')" @click="fit">⤢</button>
              <span class="tool tool--read">{{ Math.round(zoom * 100) }}%</span>
            </div>
            <div
              ref="frame"
              class="canvas"
              :class="{ 'canvas--dragging': dragging }"
              @pointerdown="startDrag"
              @pointermove="onDrag"
              @pointerup="endDrag"
              @pointercancel="endDrag"
              @wheel="onWheel"
            >
              <svg
                :width="natural.w"
                :height="natural.h"
                :viewBox="`${-PAD} ${-PAD} ${natural.w} ${natural.h}`"
                class="graph"
                :style="{ transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})` }"
                role="img"
                :aria-label="$t('tree.figureLabel', { code })"
              >
                <defs>
                  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6"
                          markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--border-strong)" />
                  </marker>
                </defs>

                <path
                  v-for="(edge, index) in layout.edges"
                  :key="index"
                  :d="edge.path"
                  class="edge"
                  :class="{
                    'edge--coreq': edge.type === 'corequisite',
                    'edge--lit': selected === edge.source || selected === edge.target,
                    'edge--chain': focus && onChain(edge),
                    'edge--dim': focus && chain && !onChain(edge)
                  }"
                  marker-end="url(#arrow)"
                />

                <g
                  v-for="node in layout.nodes"
                  :key="node.unit_code"
                  class="node"
                  :class="{
                    'node--seed': node.depth === 0,
                    'node--before': node.depth < 0,
                    'node--after': node.depth > 0,
                    'node--away': campus && node.in_year && !node.offered_at_campus,
                    'node--gone': !node.in_year,
                    'node--on': selected === node.unit_code,
                    'node--dim': dimmed(node.unit_code)
                  }"
                  :transform="`translate(${node.x}, ${node.y})`"
                  :data-code="node.unit_code"
                  tabindex="0"
                  role="button"
                  @keydown.enter="selected = node.unit_code"
                >
                  <rect class="card-bg" :width="CARD_W" :height="CARD_H" rx="16" />
                  <text class="code" x="16" y="22">{{ node.unit_code }}</text>
                  <text class="period" :x="CARD_W - 12" y="22">{{ node.periods.join(' ') }}</text>
                  <text class="name" x="16" y="40">
                    {{ clip(node.title || $t('tree.notPublished', { year: shownYear })) }}
                  </text>
                  <text
                    v-if="campus && node.in_year && !node.offered_at_campus"
                    class="away-mark"
                    :x="CARD_W - 12"
                    :y="CARD_H - 10"
                  >✕</text>
                </g>
              </svg>
            </div>

          </div>

          <ul class="legend" :aria-label="$t('tree.legend')">
            <li><span class="swatch swatch--seed" />{{ $t('tree.keySeed') }}</li>
            <li><span class="swatch swatch--before" />{{ $t('tree.keyBefore') }}</li>
            <li><span class="swatch swatch--after" />{{ $t('tree.keyAfter') }}</li>
            <li><svg class="line" viewBox="0 0 40 8"><path d="M0 4 H40" /></svg>{{ $t('tree.keyPrereq') }}</li>
            <li><svg class="line line--dash" viewBox="0 0 40 8"><path d="M0 4 H40" /></svg>{{ $t('tree.keyCoreq') }}</li>
            <li v-if="campus"><span class="swatch swatch--away" />{{ $t('tree.keyAway', { campus: campusLabel }) }}</li>
            <li><span class="swatch swatch--gone" />{{ $t('tree.keyGone', { year: shownYear }) }}</li>
          </ul>

          <!-- The graph shows the shape; this is the names, for when the graph
               is too wide to read and all the reader wanted was the next step. -->
          <section v-if="data?.seed" class="blk blk--plain after">
            <h2 class="blk-title">{{ $t('unlocks.after', { code: data.seed }) }}</h2>
            <UnitUnlocks
              :code="data.seed"
              :year="data.academic_year"
              :campus="campus || null"
              :graph-link="false"
            />
          </section>
        </template>
      </section>

      <aside class="side">
        <section v-if="shown" class="blk blk--butter panel">
          <p class="blk-note">{{ detail ? $t('tree.picked') : $t('tree.keySeed') }}</p>
          <button v-if="detail" class="close" type="button" :aria-label="$t('tree.close')" @click="selected = null"><PlanIcon name="close" :size="18" /></button>
          <h2 class="fig">{{ shown.unit_code }}</h2>
          <p class="blk-title">{{ shown.title || $t('tree.notPublished', { year: shownYear }) }}</p>
          <p v-if="shown.periods.length" class="blk-note">{{ $t('tree.periods') }} {{ shown.periods.join(', ') }}</p>
          <p v-if="!shown.in_year" class="warn">{{ $t('tree.goneBody', { year: shownYear }) }}</p>
          <p v-else-if="campus && !shown.offered_at_campus" class="warn">
            {{ $t('tree.awayBody', { campus: campusLabel, year: shownYear }) }}
          </p>
          <template v-if="detail">
            <label class="focus-toggle">
              <input v-model="focus" type="checkbox" />
              {{ $t('tree.focusChain') }}
            </label>
            <p v-if="focus && chain" class="blk-note">{{ $t('tree.chainCount', { n: chain.size - 1 }) }}</p>
          </template>
          <div class="acts">
            <NuxtLink v-if="shown.in_year" class="btn btn--ink" :to="`/units/${shown.unit_code}${year ? `?year=${year}` : ''}`">
              {{ $t('tree.openUnit') }}
            </NuxtLink>
            <button
              v-if="shown.in_year && shown.unit_code !== code"
              class="act"
              type="button"
              @click="draft = shown.unit_code; show()"
            >
              {{ $t('tree.centre') }}
            </button>
          </div>
          <p v-if="!detail" class="blk-note hint">{{ $t('tree.pickHint') }}</p>
        </section>

        <section v-if="campus && elsewhere" class="blk blk--peach">
          <strong class="blk-title">{{ $t('tree.notHereTitle', { n: elsewhere }) }}</strong>
          <p class="blk-note">{{ $t('tree.notHereBody', { campus: campusLabel }) }}</p>
        </section>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.tree-page { padding-block: var(--s6) var(--s8); }

.bar { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2) var(--s3); margin-bottom: 18px; }
.finder { display: flex; gap: var(--s2); }
.input { width: 150px; min-width: 0; height: 46px; padding: 0 14px; border: 0; border-radius: 14px; background-color: var(--surface-2); color: var(--text); font: inherit; font-size: 1rem; }
.input--fit { width: auto; }
.finder .input { font-weight: 700; }
.segmented { display: inline-flex; padding: 4px; border-radius: var(--radius-pill); background: var(--surface-3); }
.seg { min-height: 40px; padding: 0 15px; border: 0; border-radius: var(--radius-pill); background: none; color: var(--on-block); font: inherit; font-size: var(--text-sm); font-weight: 600; white-space: nowrap; cursor: pointer; }
.seg:hover { color: var(--text); }
.seg[aria-pressed='true'] { background: var(--surface); color: var(--text); }
.depth { display: inline-flex; align-items: center; gap: var(--s2); min-height: 44px; color: var(--on-block); font-size: var(--text-sm); white-space: nowrap; }
.depth input { width: 96px; height: 32px; accent-color: var(--brand); }

.canvas-wrap { min-width: 0; min-height: 420px; }
/* The zoom tools sit on the canvas, not on the section, so the list below
   the graph does not push them out of place. */
.stage { position: relative; }
.canvas { height: 560px; overflow: hidden; border-radius: var(--radius-block); background: var(--surface-2); touch-action: none; cursor: grab; }
.canvas--dragging { cursor: grabbing; }
.graph { display: block; transform-origin: 0 0; will-change: transform; }
.canvas-tools { position: absolute; bottom: 14px; left: 14px; z-index: 2; display: flex; gap: 6px; }
.tool { display: grid; place-items: center; min-width: 44px; height: 44px; padding: 0 10px; border: 0; border-radius: 50%; background: var(--surface); box-shadow: var(--shadow-sm); color: var(--text); font: inherit; font-size: 1.125rem; line-height: 1; cursor: pointer; }
.tool:active { transform: scale(0.95); }
.tool--read { border-radius: var(--radius-pill); color: var(--muted); font-size: var(--text-xs); cursor: default; }
.truncated { margin: 0 0 var(--s3); padding: 10px 14px; border-radius: 14px; background: var(--warning-bg); color: var(--warning); font-size: var(--text-sm); }

.edge { fill: none; stroke: var(--border-strong); stroke-width: 2.4; }
.edge--coreq { stroke-dasharray: 6 5; }
.edge--lit, .edge--chain { stroke: var(--brand); }
.edge--dim { opacity: 0.18; }

.node { cursor: pointer; transition: opacity 0.2s ease; }
.node--dim { opacity: 0.25; }
.card-bg { fill: var(--surface); stroke: transparent; stroke-width: 2; }
.node--before .card-bg { fill: var(--lime); }
.node--after .card-bg { fill: var(--pink); }
.node--seed .card-bg { fill: var(--butter); }
.node--away .card-bg { fill: var(--surface); stroke: var(--warning); stroke-dasharray: 5 4; }
.node--gone .card-bg { fill: var(--surface-2); stroke: var(--border-strong); stroke-dasharray: 3 4; }
.node--on .card-bg, .node:focus-visible .card-bg { stroke: var(--brand); stroke-width: 3; stroke-dasharray: none; }
.node:focus { outline: none; }
.away-mark { fill: var(--warning); font: 700 13px var(--font); text-anchor: end; }
.code { fill: var(--text); font: 700 14px var(--font); }
.period { fill: var(--on-block); font: 600 11px var(--font); text-anchor: end; }
.name { fill: var(--on-block); font: 400 12px var(--font); }

.legend { display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 14px 4px 22px; padding: 0; color: var(--on-block); font-size: var(--text-sm); list-style: none; }
.legend li { display: inline-flex; align-items: center; gap: 7px; }
.swatch { flex: none; width: 18px; height: 18px; border-radius: 6px; }
.swatch--seed { background: var(--butter); }
.swatch--before { background: var(--lime); }
.swatch--after { background: var(--pink); }
.swatch--away { border: 2px dashed var(--warning); }
.swatch--gone { border: 2px dashed var(--border-strong); }
.line { flex: none; width: 34px; height: 8px; }
.line path { fill: none; stroke: var(--muted); stroke-width: 2.4; }
.line--dash path { stroke-dasharray: 6 5; }
.after .blk-title { margin-bottom: var(--s3); }

.side { display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; }
.panel .fig { margin: 2px 0; }
.panel .blk-title { margin: 0 0 4px; }
.warn { margin: 8px 0 0; padding: 9px 12px; border-radius: 12px; background: var(--veil); font-size: var(--text-sm); font-weight: 600; }
.focus-toggle { display: flex; align-items: center; gap: var(--s2); min-height: 44px; font-size: var(--text-sm); font-weight: 600; cursor: pointer; }
.focus-toggle input { width: 20px; height: 20px; accent-color: var(--butter-ink); }
.acts { display: flex; flex-wrap: wrap; gap: var(--s2); margin-top: 14px; }
.act { min-height: 46px; padding: 0 16px; border: 0; border-radius: var(--radius-pill); background: var(--veil); color: var(--text); font: inherit; font-weight: 600; cursor: pointer; }
.hint { margin-top: 12px; }
.close { position: absolute; top: 10px; right: 10px; display: grid; place-items: center; width: 44px; height: 44px; border: 0; border-radius: 50%; background: none; color: var(--on-block); cursor: pointer; }
.close:hover { background: var(--veil); }

@media (max-width: 700px) {
  .tree-page { padding-block: var(--s5) var(--s7); }
  .finder { width: 100%; }
  .finder .input { flex: 1; }
  .segmented { width: 100%; }
  .seg { flex: 1; padding: 0 6px; }
  .canvas { height: 460px; }
  .depth input { width: 70px; }
}
</style>
