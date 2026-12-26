<script setup lang="ts">
/**
 * Global Cmd/Ctrl + K command palette for jumping straight to a unit, degree,
 * official guide or planning tool from any page.
 */
import { STUDY_TOOLS } from '~/data/studyTools'

const OPEN_EVENT = 'monashhub:open-command-palette'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const { cnReadonly, showConsulting } = useSiteMode()
const { withYear } = useHandbookYear()
const route = useRoute()

const open = ref(false)
const query = ref('')
const loading = ref(false)
const activeIndex = ref(0)
const inputEl = ref<HTMLInputElement | null>(null)
const remoteItems = ref<PaletteItem[]>([])

interface PaletteItem {
  id: string
  to: string
  title: string
  meta: string
  badge?: string
  icon: string
}

const zh = computed(() => locale.value === 'zh')

const quickPages = computed<PaletteItem[]>(() => {
  const list: PaletteItem[] = [
    { id: 'p-units', to: '/units', title: $t('nav.units'), meta: zh.value ? '按代码、校区和考核方式筛选' : 'Browse Handbook units', icon: 'book' },
    { id: 'p-courses', to: '/courses', title: $t('nav.courses'), meta: zh.value ? '学位结构、必修课与专业方向' : 'Degrees and course structure', icon: 'degree' },
    { id: 'p-plan', to: '/plan', title: $t('nav.plan'), meta: zh.value ? '按学期排课并检查先修条件' : 'Semester course planner', icon: 'columns' },
    { id: 'p-tree', to: '/tree', title: $t('nav.tree'), meta: zh.value ? '查看一门课的前置与后续解锁' : 'Prerequisite and unlock graph', icon: 'tree' },
    { id: 'p-electives', to: '/electives', title: $t('nav.electives'), meta: zh.value ? '按无考试或无先修挑课' : 'Find no-exam or no-prereq units', icon: 'sparkles' },
    { id: 'p-marks', to: '/marks', title: $t('nav.marks'), meta: zh.value ? '算WAM、CGPA和目标分数' : 'WAM, GPA and target score', icon: 'percent' },
    { id: 'p-guides', to: '/guides', title: $t('nav.guides'), meta: zh.value ? '官网政策与中文整理' : 'Indexed official Monash guides', icon: 'page' },
    { id: 'p-fees', to: '/fees', title: $t('nav.fees'), meta: zh.value ? '马来西亚校区各专业学费表' : 'Malaysia campus tuition table', icon: 'calendar' },
    { id: 'p-dates', to: '/dates', title: zh.value ? '重要日期' : 'Key dates', meta: zh.value ? '停课、退课、考试与放榜日期' : 'Census, exams and results dates', icon: 'calendar' },
    { id: 'p-mamo', to: '/mamo', title: $t('nav.mamo'), meta: zh.value ? '公众号往期经验与答疑' : 'Student guides and articles', icon: 'pin' },
    { id: 'p-parents', to: '/parents', title: $t('nav.parents'), meta: zh.value ? '给中国家长的马莫校区介绍' : 'Overview for parents (Chinese)', icon: 'heart' },
    { id: 'p-about', to: '/about', title: $t('nav.about'), meta: zh.value ? '星创途（厦门）教育咨询有限公司介绍、经营范围与合规声明' : 'Operator info, scope and platform notice', icon: 'building' }
  ]
  for (const tool of STUDY_TOOLS) {
    const lang = zh.value ? 'zh' : 'en'
    list.push({ id: `p-${tool.slug}`, to: `/tools/${tool.slug}`, title: tool.name[lang], meta: tool.summary[lang], icon: tool.icon })
  }
  if (!cnReadonly.value) {
    list.push({ id: 'p-community', to: '/community', title: $t('nav.community'), meta: zh.value ? '同学提问与真实选课经验' : 'Student discussions', icon: 'chat' })
  }
  if (showConsulting.value) {
    list.push({ id: 'p-exchange', to: '/exchange', title: $t('nav.exchange'), meta: zh.value ? '官方交换指南、学分减免与咨询服务' : 'Exchange guides and consulting services', icon: 'repeat' })
  }
  return list
})

const filteredPages = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return quickPages.value.slice(0, 8)
  return quickPages.value.filter(item =>
    item.title.toLowerCase().includes(q) || item.meta.toLowerCase().includes(q) || item.to.includes(q)
  ).slice(0, 4)
})

const allItems = computed<PaletteItem[]>(() => {
  const q = query.value.trim()
  const items: PaletteItem[] = [...remoteItems.value, ...filteredPages.value]
  if (q) {
    items.push({
      id: 'full-search',
      to: `/search?q=${encodeURIComponent(q)}`,
      title: zh.value ? `在全站搜索「${q}」` : `Search everything for "${q}"`,
      meta: zh.value ? '查看全部课程、学位、官方指南与讨论' : 'View all units, degrees and guides',
      icon: 'search'
    })
  }
  return items
})

watch(allItems, () => {
  if (activeIndex.value >= allItems.value.length) activeIndex.value = 0
})

let timer: ReturnType<typeof setTimeout> | undefined
let seq = 0

watch(query, (val) => {
  clearTimeout(timer)
  const q = val.trim()
  if (q.length < 2) {
    remoteItems.value = []
    loading.value = false
    return
  }
  loading.value = true
  const currentSeq = ++seq
  timer = setTimeout(async () => {
    try {
      const res = await apiFetch<any>(`/v1/search?q=${encodeURIComponent(q)}&locale=${locale.value}`)
      if (currentSeq !== seq) return
      const mapped: PaletteItem[] = []
      for (const group of res?.groups || []) {
        const list = (group.results || []).slice(0, 3)
        for (const r of list) {
          if (group.kind === 'units' && r.unit_code) {
            mapped.push({
              id: `u-${r.unit_code}`,
              to: withYear(`/units/${r.unit_code}`),
              title: `${r.unit_code} · ${r.title}`,
              meta: `${r.credit_points ?? 6} ${zh.value ? '学分' : 'cp'}`,
              badge: 'handbook',
              icon: 'book'
            })
          } else if (group.kind === 'courses' && r.course_code) {
            mapped.push({
              id: `c-${r.course_code}`,
              to: withYear(`/courses/${r.course_code}`),
              title: `${r.course_code} · ${r.title}`,
              meta: zh.value ? '学位课程' : 'Degree',
              badge: 'handbook',
              icon: 'degree'
            })
          } else if (group.kind === 'guides' && r.slug) {
            mapped.push({
              id: `g-${r.slug}`,
              to: `/guides/${r.slug}`,
              title: r.title,
              meta: $t(`category.${r.category}`),
              badge: 'official',
              icon: 'page'
            })
          }
        }
      }
      remoteItems.value = mapped.slice(0, 7)
    } catch {
      if (currentSeq === seq) remoteItems.value = []
    } finally {
      if (currentSeq === seq) loading.value = false
    }
  }, 200)
})

function show() {
  open.value = true
  activeIndex.value = 0
  nextTick(() => inputEl.value?.focus())
}

function hide() {
  open.value = false
}

function pick(item: PaletteItem) {
  hide()
  navigateTo(item.to)
}

function onInputKey(event: KeyboardEvent) {
  const len = allItems.value.length
  if (!len) return
  if (event.key === 'ArrowDown') {
    event.preventDefault()
    activeIndex.value = (activeIndex.value + 1) % len
  } else if (event.key === 'ArrowUp') {
    event.preventDefault()
    activeIndex.value = (activeIndex.value - 1 + len) % len
  } else if (event.key === 'Enter' && !event.isComposing) {
    event.preventDefault()
    const target = allItems.value[activeIndex.value]
    if (target) pick(target)
  } else if (event.key === 'Escape') {
    event.preventDefault()
    hide()
  }
}

function onGlobalKey(event: KeyboardEvent) {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    if (open.value) hide()
    else show()
  }
}

watch(() => route.fullPath, hide)
onMounted(() => {
  window.addEventListener('keydown', onGlobalKey)
  window.addEventListener(OPEN_EVENT, show)
})
onBeforeUnmount(() => {
  clearTimeout(timer)
  window.removeEventListener('keydown', onGlobalKey)
  window.removeEventListener(OPEN_EVENT, show)
})
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="palette-layer" role="presentation" @click.self="hide">
      <section
        class="palette"
        role="dialog"
        aria-modal="true"
        :aria-label="zh ? '快捷搜索' : 'Quick search'"
      >
        <div class="palette-head">
          <PlanIcon name="search" :size="18" class="lead-icon" />
          <input
            ref="inputEl"
            v-model="query"
            type="search"
            class="palette-input"
            :placeholder="zh ? '输入课程代码（如FIT2004）、学位、政策或工具名…' : 'Type a unit code (FIT2004), guide or tool…'"
            autocomplete="off"
            @keydown="onInputKey"
          >
          <button type="button" class="esc-btn" @click="hide">Esc</button>
        </div>

        <div class="palette-body">
          <p v-if="loading" class="palette-status">{{ zh ? '正在搜索…' : 'Searching…' }}</p>
          <ul v-if="allItems.length" class="palette-list" role="listbox">
            <li v-for="(item, idx) in allItems" :key="item.id" role="option" :aria-selected="idx === activeIndex">
              <button
                type="button"
                class="palette-item"
                :class="{ active: idx === activeIndex }"
                @mouseenter="activeIndex = idx"
                @click="pick(item)"
              >
                <span class="item-icon"><PlanIcon :name="item.icon" :size="16" /></span>
                <span class="item-main">
                  <span class="item-title">{{ item.title }}</span>
                  <span class="item-meta">{{ item.meta }}</span>
                </span>
                <SourceBadge v-if="item.badge" :kind="item.badge" />
              </button>
            </li>
          </ul>
          <p v-else-if="!loading" class="palette-status">{{ zh ? '没有找到匹配项，按回车进行全站搜索' : 'No quick matches. Press Enter to search all.' }}</p>
        </div>

        <footer class="palette-foot">
          <span>{{ zh ? '↑↓ 选择 · Enter 打开 · Esc 关闭' : '↑↓ Move · Enter Open · Esc Close' }}</span>
        </footer>
      </section>
    </div>
  </Teleport>
</template>

<style scoped>
.palette-layer {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: min(12vh, 96px) var(--s4) var(--s4);
  background: var(--scrim);
}
.palette {
  width: min(620px, 100%);
  max-height: min(74vh, 560px);
  display: flex;
  flex-direction: column;
  border: 1px solid var(--border-strong);
  border-radius: 14px;
  background: var(--surface);
  box-shadow: var(--shadow);
  overflow: hidden;
}
.palette-head {
  display: flex;
  align-items: center;
  gap: var(--s3);
  padding: var(--s3) var(--s4);
  border-bottom: 1px solid var(--border);
}
.lead-icon { color: var(--muted); }
.palette-input {
  flex: 1;
  min-width: 0;
  border: 0;
  background: transparent;
  color: var(--text);
  font: inherit;
  font-size: var(--text-body);
}
.palette-input:focus { outline: none; }
.palette-input::-webkit-search-cancel-button { -webkit-appearance: none; }
.esc-btn {
  padding: 4px 8px;
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  background: var(--surface-2);
  color: var(--muted);
  font: inherit;
  font-size: var(--text-xs);
  cursor: pointer;
}
.palette-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--s2);
}
.palette-status {
  margin: 0;
  padding: var(--s3) var(--s4);
  color: var(--muted);
  font-size: var(--text-sm);
}
.palette-list {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 2px;
}
.palette-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--s3);
  padding: 10px var(--s3);
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text);
  font: inherit;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.14s var(--ease-out);
}
.palette-item.active,
.palette-item:hover {
  background: var(--blue-50);
}
.item-icon {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: var(--radius-sm);
  background: var(--surface-2);
  color: var(--brand);
  flex: none;
}
.item-main {
  flex: 1;
  min-width: 0;
  display: grid;
  gap: 1px;
}
.item-title {
  font-size: var(--text-sm);
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.item-meta {
  font-size: var(--text-xs);
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.palette-foot {
  padding: var(--s2) var(--s4);
  border-top: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--muted);
  font-size: var(--text-xs);
}
</style>
