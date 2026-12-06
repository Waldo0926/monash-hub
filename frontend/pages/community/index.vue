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
      <h1>{{ $t('community.title') }}</h1>
      <button class="btn" @click="showCompose = !showCompose">{{ $t('community.ask') }}</button>
    </div>
    <p class="muted lead">{{ $t('community.lead') }}</p>

    <section v-if="showCompose" class="card compose">
      <h2>{{ $t('community.ask') }}</h2>
      <template v-if="user">
        <p class="tiny muted">
          {{ $t('community.privacyNote') }} {{ $t('community.postingAs', { nickname: user.nickname }) }}
        </p>
        <label class="field-row">
          <span class="tiny muted">{{ $t('community.askTitle') }}</span>
          <input v-model="draft.title" class="field" :placeholder="$t('community.askTitlePlaceholder')">
        </label>
        <label class="field-row">
          <span class="tiny muted">{{ $t('community.askBody') }}</span>
          <textarea
            v-model="draft.body"
            class="field body"
            rows="5"
            :placeholder="$t('community.askBodyPlaceholder')"
          />
        </label>
        <div class="row">
          <label class="field-row">
            <span class="tiny muted">{{ $t('community.category') }}</span>
            <select v-model="draft.category" class="field">
              <option v-for="cat in categories?.categories || []" :key="cat.key" :value="cat.key">
                {{ $t(`communityCategory.${cat.key}`) }}
              </option>
            </select>
          </label>
          <label class="field-row">
            <span class="tiny muted">{{ $t('community.unitCode') }}</span>
            <input v-model="draft.unit_code" class="field" placeholder="FIT2102">
          </label>
          <label class="field-row">
            <span class="tiny muted">{{ $t('community.tags') }}</span>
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

    <div class="cats" role="tablist" :aria-label="$t('community.title')">
      <button type="button" role="tab" :aria-selected="!category" class="cat" :class="{ active: !category }" @click="category = ''">
        {{ $t('guides.all') }}
      </button>
      <button
        v-for="cat in categories?.categories || []"
        :key="cat.key"
        type="button"
        role="tab"
        :aria-selected="category === cat.key"
        class="cat"
        :class="{ active: category === cat.key }"
        @click="category = cat.key"
      >
        {{ $t(`communityCategory.${cat.key}`) }}
      </button>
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

        <aside v-if="(data?.results?.length || 0) < 5" class="card guide-aside" :aria-label="zh ? '常见问题与快捷入口' : 'Quick help'">
          <h2>{{ zh ? '先查官方资料，或直接发帖问同学' : 'Check official info or start a topic' }}</h2>
          <p class="small muted">
            {{ zh ? '社区目前处于冷启动阶段。涉及选课政策、无考试选修课或常见办理流程，也可以直接用下面的入口快速查找' : 'Community discussions are growing. For official rules, electives or step-by-step student notes, try these shortcuts first.' }}
          </p>
          <ul class="aside-links">
            <li>
              <NuxtLink to="/guides">
                <b>{{ $t('nav.guides') }}</b>
                <span class="tiny muted">{{ zh ? '选课、特殊考虑、签证与毕业官方规定' : 'Enrolment, special consideration, visas and graduation' }}</span>
              </NuxtLink>
            </li>
            <li>
              <NuxtLink to="/electives">
                <b>{{ $t('nav.electives') }}</b>
                <span class="tiny muted">{{ zh ? '按无考试、无先修快速筛出可选课程' : 'Filter units with no final exam or no prerequisites' }}</span>
              </NuxtLink>
            </li>
            <li>
              <NuxtLink to="/mamo">
                <b>{{ $t('nav.mamo') }}</b>
                <span class="tiny muted">{{ zh ? '在读同学整理的入境、续签与交换攻略' : 'Student articles on arrival, visa renewal and exchange' }}</span>
              </NuxtLink>
            </li>
          </ul>
          <button type="button" class="btn btn--ghost btn--small aside-cta" @click="showCompose = true">
            {{ zh ? '发第一条选课或生活提问' : 'Ask the first question' }}
          </button>
        </aside>
      </div>
    </template>
  </div>
</template>

<style scoped>
.anon-check {
  display: flex; gap: var(--s2); align-items: center;
  font-size: 0.85rem; color: var(--muted); margin: var(--s3) 0 var(--s1);
}

/* The ask button sits beside the title at every width, not alone above the search box. */
.head { display: flex; align-items: center; justify-content: space-between; gap: var(--s4); margin-bottom: var(--s2); }
.head h1 { margin: 0; }
.lead { margin: 0 0 var(--s4); }
.compose { padding: var(--s5); margin-bottom: var(--s5); display: grid; gap: var(--s3); }
.field-row { display: grid; gap: var(--s1); }
.body { min-height: 120px; padding: var(--s3); font-family: inherit; }
.row { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--s3); }
.err { color: var(--danger); }
.cats {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--s1) var(--s4);
  margin: var(--s4) 0 var(--s5);
  border-bottom: 1px solid var(--border);
}
.cat {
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
.sort { width: auto; min-height: 34px; margin: 0 0 6px auto; font-size: var(--text-sm); }
.community-layout--guided {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.9fr);
  gap: var(--s5);
  align-items: start;
}
.community-layout--guided .grid { grid-template-columns: 1fr; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: var(--s3); }
.guide-aside { padding: var(--s5); }
.guide-aside h2 { margin: 0 0 var(--s2); font-size: var(--text-body); font-family: var(--font); }
.aside-links {
  margin: var(--s4) 0;
  padding: 0;
  list-style: none;
  border-top: 1px solid var(--border);
}
.aside-links li { border-bottom: 1px solid var(--border); }
.aside-links a {
  display: grid;
  gap: 2px;
  padding: var(--s3) 0;
  color: inherit;
}
.aside-links a:hover { text-decoration: none; }
.aside-links a:hover b { color: var(--brand); }
.aside-links b { font-size: var(--text-sm); font-weight: 600; }
.aside-cta { width: 100%; }
@media (max-width: 860px) {
  .community-layout--guided { grid-template-columns: 1fr; }
}
@media (max-width: 700px) {
  .row { grid-template-columns: 1fr; }
  .sort { margin-left: 0; }
}
</style>
