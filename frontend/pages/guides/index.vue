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

// The fullest topics as big cards, until the reader picks one or searches.
const TONES = ['pink', 'lime', 'sky', 'butter']
const topTopics = computed(() => [...(shown.value?.categories || [])]
  .sort((a: any, b: any) => b.count - a.count)
  .slice(0, 4))
const browsing = computed(() => !query.value && !category.value)

useSeoMeta({
  title: () => $t('guides.metaTitle'),
  description:
    'Indexed official Monash pages: special consideration, WAM, GPA, visas, census dates, fees and graduation.'
})
</script>

<template>
  <div class="container">
    <h1 class="page-h1">{{ $t('guides.title') }}</h1>
    <p class="lead">{{ $t('guides.lead') }}</p>

    <SearchInput
      v-model="query"
      class="find"
      :placeholder="$t('guides.searchPlaceholder')"
      @submit="v => (query = v)"
    />

    <div v-if="browsing && topTopics.length === 4" class="g g--4 topics">
      <button
        v-for="(cat, i) in topTopics"
        :key="cat.key"
        type="button"
        class="blk topic rise"
        :class="`blk--${TONES[i]}`"
        :style="{ '--i': i }"
        @click="category = cat.key"
      >
        <span class="blk-title">{{ $t(`category.${cat.key}`) }}</span>
        <span class="count"><b class="fig">{{ cat.count }}</b> {{ $t('guides.pages') }}</span>
      </button>
    </div>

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

    <div class="chips chips--slide cats" role="group" :aria-label="$t('guides.title')">
      <button type="button" class="chip-link" :aria-pressed="!category" @click="category = ''">
        {{ $t('guides.all') }}
      </button>
      <button
        v-for="cat in shown?.categories || []"
        :key="cat.key"
        type="button"
        class="chip-link"
        :aria-pressed="category === cat.key"
        @click="category = cat.key"
      >
        {{ $t(`category.${cat.key}`) }} <span class="cat-count">{{ cat.count }}</span>
      </button>
    </div>

    <ErrorState v-if="error" :error="error" :on-retry="refresh" />
    <Skeleton v-else-if="pending && !shown" :lines="8" />
    <template v-else-if="shown">
      <template v-if="shown.results.length">
        <div class="g g--2 g--stack">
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
.find { max-width: 760px; }
.topics { margin-top: 20px; }
.topic { display: flex; flex-direction: column; min-height: 148px; border: 0; font: inherit; text-align: left; cursor: pointer; }
.count { margin-top: auto; color: var(--on-block); font-size: var(--text-sm); }
.count .fig { margin-right: 4px; color: var(--text); }
.filter-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s3); margin: 22px 0 14px; }
.cats { margin-bottom: 18px; }
.cat-count { opacity: 0.7; font-size: var(--text-xs); font-variant-numeric: tabular-nums; }
.more { display: flex; justify-content: center; margin-top: var(--s5); }
@media (max-width: 700px) {
  .topics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .topic { min-height: 122px; }
}
</style>
