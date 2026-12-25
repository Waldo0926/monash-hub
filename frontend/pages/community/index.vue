<script setup lang="ts">
const route = useRoute()
const { $t } = useNuxtApp()
const { locale } = useLocale()
const zh = computed(() => locale.value === 'zh')
const { user, restore } = useAuth()
onMounted(restore)

const query = ref((route.query.q as string) || '')
const category = ref((route.query.category as string) || '')
const sort = ref('recent')
const showCompose = ref(Boolean(route.query.unit))

const draft = reactive({
  title: '',
  body: '',
  category: 'units',
  unit_code: (route.query.unit as string) || '',
  tags: '',
  anonymous: false
})
const submitting = ref(false)
const submitError = ref('')

const { data: categories } = await useApiFetch<any>('/v1/community/categories')

const path = computed(() => {
  const params = new URLSearchParams()
  if (query.value) params.set('q', query.value)
  if (category.value) params.set('category', category.value)
  params.set('sort', sort.value)
  params.set('limit', '30')
  return `/v1/community/posts?${params.toString()}`
})
const { data, pending, error, refresh } = await useApiFetch<any>(() => path.value, { watch: [path] })

async function submit() {
  submitError.value = ''
  submitting.value = true
  try {
    const post = await apiFetch<any>('/v1/community/posts', {
      method: 'POST',
      body: {
        title: draft.title,
        body: draft.body,
        category: draft.category,
        unit_code: draft.unit_code || null,
        tags: draft.tags.split(',').map(t => t.trim()).filter(Boolean).slice(0, 6),
        anonymous: draft.anonymous
      }
    })
    navigateTo(`/community/post/${post.id}`)
  } catch (e: any) {
    submitError.value = apiErrorMessage(e, $t)
  } finally {
    submitting.value = false
  }
}

useSeoMeta({
  title: () => $t('community.metaTitle'),
  description:
    'Public, searchable Monash student questions and experience. Anyone can read; posting needs an account.'
})
</script>

<template>
  <div class="container">
    <div class="head">
      <h1 class="page-h1">{{ $t('community.title') }}</h1>
      <button class="btn" @click="showCompose = !showCompose">{{ $t('community.ask') }}</button>
    </div>
    <p class="lead">{{ $t('community.lead') }}</p>

    <section v-if="showCompose" class="blk blk--plain blk--hero compose">
      <h2>{{ $t('community.ask') }}</h2>
      <template v-if="user">
        <p class="tiny muted">
          {{ $t('community.privacyNote') }} {{ $t('community.postingAs', { nickname: user.nickname }) }}
        </p>
        <label class="field-row">
          <span class="label">{{ $t('community.askTitle') }}</span>
          <input v-model="draft.title" class="field" :placeholder="$t('community.askTitlePlaceholder')">
        </label>
        <label class="field-row">
          <span class="label">{{ $t('community.askBody') }}</span>
          <textarea
            v-model="draft.body"
            class="field body"
            rows="5"
            :placeholder="$t('community.askBodyPlaceholder')"
          />
        </label>
        <div class="row">
          <label class="field-row">
            <span class="label">{{ $t('community.category') }}</span>
            <select v-model="draft.category" class="field">
              <option v-for="cat in categories?.categories || []" :key="cat.key" :value="cat.key">
                {{ $t(`communityCategory.${cat.key}`) }}
              </option>
            </select>
          </label>
          <label class="field-row">
            <span class="label">{{ $t('community.unitCode') }}</span>
            <input v-model="draft.unit_code" class="field" placeholder="FIT2102">
          </label>
          <label class="field-row">
            <span class="label">{{ $t('community.tags') }}</span>
            <input v-model="draft.tags" class="field" placeholder="workload, exchange">
          </label>
        </div>
        <label class="anon-check">
          <input v-model="draft.anonymous" type="checkbox" />
          <span>{{ $t('community.postAnonymously') }}</span>
        </label>
        <p v-if="draft.anonymous" class="tiny muted">{{ $t('community.anonymousNote') }}</p>
        <p v-if="submitError" class="small err">{{ submitError }}</p>
        <button class="btn" :disabled="submitting" @click="submit">
          {{ submitting ? $t('community.posting') : $t('community.post') }}
        </button>
      </template>
      <template v-else>
        <p class="small">{{ $t('community.signInToPost') }}</p>
        <NuxtLink to="/login" class="btn">{{ $t('community.signInCta') }}</NuxtLink>
      </template>
    </section>

    <SearchInput
      v-model="query"
      :placeholder="$t('community.searchPlaceholder')"
      @submit="v => (query = v)"
    />

    <div class="filters">
      <div class="chips chips--slide" role="group" :aria-label="$t('community.title')">
        <button type="button" class="chip-link" :aria-pressed="!category" @click="category = ''">
          {{ $t('guides.all') }}
        </button>
        <button
          v-for="cat in categories?.categories || []"
          :key="cat.key"
          type="button"
          class="chip-link"
          :aria-pressed="category === cat.key"
          @click="category = cat.key"
        >
          {{ $t(`communityCategory.${cat.key}`) }}
        </button>
      </div>
      <select v-model="sort" class="field sort" :aria-label="zh ? '排序方式' : 'Sort by'">
        <option value="recent">{{ $t('community.sortRecent') }}</option>
        <option value="top">{{ $t('community.sortTop') }}</option>
        <option value="unanswered">{{ $t('community.sortUnanswered') }}</option>
      </select>
    </div>

    <ErrorState v-if="error" :error="error" :on-retry="refresh" />
    <Skeleton v-else-if="pending" :lines="6" />
    <template v-else>
      <div class="community-layout" :class="{ 'community-layout--guided': (data?.results?.length || 0) < 5 }">
        <div class="community-main">
          <div v-if="data.results.length" class="grid">
            <PostCard v-for="post in data.results" :key="post.id" :post="post" />
          </div>
          <EmptyState v-else :title="$t('community.empty')" :hint="$t('community.emptyHint')">
            <button class="btn" @click="showCompose = true">{{ $t('community.ask') }}</button>
          </EmptyState>
        </div>

        <aside v-if="(data?.results?.length || 0) < 5" class="blk blk--lime guide-aside" :aria-label="zh ? '常见问题与快捷入口' : 'Quick help'">
          <h2>{{ zh ? '先查官方资料，或直接发帖问同学' : 'Check official info or start a topic' }}</h2>
          <p class="blk-note">
            {{ zh ? '帖子还不多，选课政策、选修课和办事流程可以先在这里查' : 'Community discussions are growing. For official rules, electives or step-by-step student notes, try these shortcuts first.' }}
          </p>
          <ul class="rows aside-links">
            <li>
              <NuxtLink to="/guides">
                <span class="grow"><b>{{ $t('nav.guides') }}</b><small>{{ zh ? '选课、特殊考虑、签证与毕业官方规定' : 'Enrolment, special consideration, visas and graduation' }}</small></span>
                <PlanIcon name="chevron" :size="18" />
              </NuxtLink>
            </li>
            <li>
              <NuxtLink to="/electives">
                <span class="grow"><b>{{ $t('nav.electives') }}</b><small>{{ zh ? '按无考试、无先修快速筛出可选课程' : 'Filter units with no final exam or no prerequisites' }}</small></span>
                <PlanIcon name="chevron" :size="18" />
              </NuxtLink>
            </li>
            <li>
              <NuxtLink to="/mamo">
                <span class="grow"><b>{{ $t('nav.mamo') }}</b><small>{{ zh ? '在读同学整理的入境、续签与交换攻略' : 'Student articles on arrival, visa renewal and exchange' }}</small></span>
                <PlanIcon name="chevron" :size="18" />
              </NuxtLink>
            </li>
          </ul>
          <button type="button" class="btn btn--ink aside-cta" @click="showCompose = true">
            {{ zh ? '发第一条选课或生活提问' : 'Ask the first question' }}
          </button>
        </aside>
      </div>
    </template>
  </div>
</template>

<style scoped>
/* The ask button sits beside the title at every width, not alone above the search box. */
.head { display: flex; align-items: center; justify-content: space-between; gap: var(--s4); margin-bottom: var(--s2); }
.head h1 { margin: 0; }
.compose { display: grid; gap: 14px; margin-bottom: 22px; }
.compose p { margin: 0; }
.compose .btn { justify-self: start; }
.field-row { display: grid; gap: 6px; min-width: 0; }
.label { font-size: var(--text-sm); font-weight: 600; }
.body { min-height: 130px; padding: var(--s3); font-family: inherit; }
.row { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.anon-check { display: flex; align-items: center; gap: var(--s2); min-height: 44px; font-size: var(--text-sm); }
.anon-check input { width: 20px; height: 20px; accent-color: var(--blue); }
.err { color: var(--danger); }
.filters { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: 18px 0 20px; }
.filters > .chips { min-width: 0; }
.sort { flex: none; width: auto; font-size: var(--text-sm); font-weight: 600; }
.community-layout--guided { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 14px; align-items: start; }
.community-layout--guided .grid { grid-template-columns: minmax(0, 1fr); }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.guide-aside h2 { margin: 0 0 6px; font-size: var(--text-block); }
.aside-links { margin: 8px 0 14px; }
.aside-links > li { border-color: var(--track); }
.aside-links small { display: block; color: var(--on-block); font-size: var(--text-sm); line-height: 1.45; }
.aside-links > li > a:hover { color: var(--text); }
.aside-cta { width: 100%; }
@media (max-width: 960px) { .community-layout--guided { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 700px) {
  .row, .grid { grid-template-columns: minmax(0, 1fr); }
  .filters { align-items: stretch; flex-direction: column; }
  .sort { align-self: flex-start; font-size: 1rem; }
}
</style>
