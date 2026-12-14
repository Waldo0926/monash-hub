<script setup lang="ts">
const route = useRoute()
const router = useRouter()
const { $t } = useNuxtApp()
const { cnReadonly } = useSiteMode()
const query = ref((route.query.q as string) || '')
const category = ref((route.query.category as string) || '')
// Monash Australia and Monash Malaysia publish different rules for the same
// things - fees, visas and student passes, exams - so a reader can keep to the
// pages for their own campus. "all" pages appear under both.
const CAMPUSES = ['malaysia', 'australia'] as const
const { campus: prefCampus } = useCampusPreference()
const initialCampus = route.query.campus as string
const campus = ref(CAMPUSES.includes(initialCampus as any) ? initialCampus : '')
function selectCampus(next: string) {
  campus.value = next
  if (next === 'malaysia' || next === 'australia') prefCampus.value = next
}
const PAGE = 60
const limit = ref(PAGE)

const path = computed(() => {
  const params = new URLSearchParams()
  if (query.value) params.set('q', query.value)
  if (category.value) params.set('category', category.value)
  if (campus.value) params.set('campus', campus.value)
  params.set('limit', String(limit.value))
  return `/v1/guides?${params.toString()}`
})
const { data, pending, error, refresh } = await useLocalisedApiFetch<any>(
  () => path.value,
  { watch: [path] }
)
// A list that failed to load answers 503, so the installed app keeps its last
// good copy instead of saving an error card over it.
useErrorStatus(error)

watch([query, category, campus], () => {
  limit.value = PAGE
  const q: Record<string, string> = {}
  if (query.value) q.q = query.value
  if (category.value) q.category = category.value
  if (campus.value) q.campus = campus.value
  router.replace({ query: q })
})
// Keep what is on screen while the longer list loads, so "show more" does not
// flash the skeleton over the cards the reader was looking at.
const shown = ref<any>(null)
watch(data, v => { if (v) shown.value = v }, { immediate: true })

useSeoMeta({
  title: () => $t('guides.metaTitle'),
  description:
    'Indexed official Monash pages: special consideration, WAM, GPA, visas, census dates, fees and graduation.'
})
</script>

<template>
  <div class="container">
    <h1>{{ $t('guides.title') }}</h1>
    <p class="muted">{{ $t('guides.lead') }}</p>

    <SearchInput
      v-model="query"
      :placeholder="$t('guides.searchPlaceholder')"
      @submit="v => (query = v)"
    />

    <div class="filter-bar">
      <div class="segmented-bar" role="group" :aria-label="$t('campus.filter')">
        <button type="button" :aria-pressed="!campus" @click="selectCampus('')">
          {{ $t('campus.any') }}
        </button>
        <button
          v-for="c in CAMPUSES"
          :key="c"
          type="button"
          :aria-pressed="campus === c"
          @click="selectCampus(c)"
        >
          {{ $t(`campus.${c}.label`) }}
        </button>
      </div>
      <SourceBadge kind="official" />
    </div>

    <div class="cats" role="tablist" :aria-label="$t('guides.title')">
      <button type="button" role="tab" :aria-selected="!category" class="cat" :class="{ active: !category }" @click="category = ''">
        {{ $t('guides.all') }}
      </button>
      <button
        v-for="cat in shown?.categories || []"
        :key="cat.key"
        type="button"
        role="tab"
        :aria-selected="category === cat.key"
        class="cat"
        :class="{ active: category === cat.key }"
        @click="category = cat.key"
      >
        {{ $t(`category.${cat.key}`) }} <span class="cat-count">{{ cat.count }}</span>
      </button>
    </div>

    <ErrorState v-if="error" :error="error" :on-retry="refresh" />
    <Skeleton v-else-if="pending && !shown" :lines="8" />
    <template v-else-if="shown">
      <template v-if="shown.results.length">
        <div class="grid">
          <GuideCard v-for="page in shown.results" :key="page.slug" :page="page" :show-source-badge="false" />
        </div>
        <div v-if="shown.results.length < shown.total" class="more">
          <button class="btn" :disabled="pending" @click="limit = Math.min(limit + PAGE, 500)">
            {{ $t('guides.more', { shown: shown.results.length, total: shown.total }) }}
          </button>
        </div>
      </template>
      <EmptyState v-else :title="$t('guides.empty')" :hint="$t('guides.emptyHint')">
        <template v-if="cnReadonly">
          <button
            v-if="query || category || campus"
            type="button"
            class="btn btn--ghost"
            @click="query = ''; category = ''; campus = ''"
          >
            {{ $t('units.clearFilters') }}
          </button>
          <NuxtLink :to="query ? `/search?q=${encodeURIComponent(query)}` : '/search'" class="btn">
            {{ $t('units.searchEverything') }}
          </NuxtLink>
        </template>
        <NuxtLink v-else to="/community" class="btn">{{ $t('units.askCommunity') }}</NuxtLink>
      </EmptyState>
    </template>
  </div>
</template>

<style scoped>
h1 { margin-bottom: var(--s2); }
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--s3);
  margin: var(--s4) 0 var(--s3);
}
.cats {
  display: flex;
  flex-wrap: wrap;
  gap: var(--s1) var(--s3);
  margin: 0 0 var(--s5);
  border-bottom: 1px solid var(--border);
}
.cat {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 38px;
  padding: 6px 2px;
  border: 0;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: var(--muted);
  font: inherit;
  font-size: var(--text-sm);
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.15s var(--ease-out), border-color 0.15s var(--ease-out);
}
.cat:hover { color: var(--text); }
.cat.active { color: var(--brand-700); font-weight: 600; border-bottom-color: var(--brand); }
.cat-count { font-size: var(--text-xs); color: var(--muted-2); font-variant-numeric: tabular-nums; }
.cat.active .cat-count { color: var(--brand-700); }
.more { display: flex; justify-content: center; margin-top: var(--s5); }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: var(--s3); }
@media (max-width: 720px) {
  .cats {
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    gap: var(--s4);
  }
  .cats::-webkit-scrollbar { display: none; }
}
</style>
