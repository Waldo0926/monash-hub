<script setup lang="ts">
/**
 * Guide detail. Shows the heading outline and the extracted page, and puts the
 * link to the original in front of the reader rather than at the bottom - for
 * anything that matters, the official page is still the authority.
 *
 * The body used to be one long string in a scrolling box. It is now the block
 * list from the crawler, rendered as real headings, lists and tables by
 * PageBlocks - a scroll box inside a page is a place text goes to be ignored,
 * and the string in it had lost every table on the way here anyway.
 */
const route = useRoute()
const config = useRuntimeConfig()
const { $t } = useNuxtApp()
const { cnReadonly } = useSiteMode()
const slug = computed(() => String(route.params.slug))

const { data: guide, error } = await useLocalisedApiFetch<any>(() => `/v1/guides/${slug.value}`)
useErrorStatus(error)

const hasOutline = computed(() => !!(guide.value?.headings?.length && !guide.value?.requires_sign_in))
const hasSidebar = computed(() => !cnReadonly.value || hasOutline.value || !!guide.value?.related_faq?.length)

useSeoMeta({
  title: () => (guide.value ? guide.value.title : 'Guide'),
  // A guide with no summary still gets a sentence of its own: an empty
  // description would override the site's default and leave a preview blank.
  description: () =>
    guide.value?.summary ||
    (guide.value ? `${guide.value.title}: the official Monash guide, with its source link and when it was last checked.` : undefined)
})
useHead(() => ({
  link: guide.value ? [{ rel: 'canonical', href: `${config.public.siteUrl}/guides/${slug.value}` }] : []
}))
</script>

<template>
  <div class="container">
    <ErrorState v-if="error" :error="error" />

    <NuxtLink v-if="guide && !error" to="/guides" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ $t('guides.title') }}</NuxtLink>
    <div v-if="guide && !error" class="layout" :class="{ 'layout--single': !hasSidebar }">
      <article class="content">
        <header class="blk blk--pink blk--hero head">
          <div class="pills">
            <SourceBadge kind="official" />
            <span class="pill pill--veil">{{ $t(`category.${guide.category}`) }}</span>
          </div>
          <h1>{{ guide.title }}</h1>
          <p class="blk-note">{{ guide.source_name }}</p>
          <LastChecked :value="guide.last_checked" />
          <p class="go">
            <a :href="guide.url" rel="noopener external" target="_blank" class="btn btn--ink">
              {{ $t('guides.viewOfficial') }}
            </a>
          </p>
        </header>
        <CampusNotice :applies-to="guide.applies_to" class="campus" />

        <!-- A page behind Monash sign-in is listed, never copied: the words
             here are ours, and the page itself needs a Monash login. -->
        <section v-if="guide.requires_sign_in" class="card section signin" role="note">
          <h2>{{ $t('guides.signIn.title') }}</h2>
          <p class="small muted">{{ $t('guides.signIn.body') }}</p>
          <TranslationNotice
            v-if="guide.translation"
            :translation="guide.translation"
            :source-url="guide.url"
            class="mb"
          />
          <p>{{ guide.summary }}</p>
        </section>

        <section v-else class="card section">
          <h2>{{ $t('guides.pageText') }}</h2>
          <p class="tiny muted">{{ $t('guides.pageTextNote') }}</p>
          <TranslationNotice
            v-if="guide.translation"
            :translation="guide.translation"
            :source-url="guide.url"
            class="mb"
          />
          <PageBlocks :blocks="guide.blocks" :fallback="guide.clean_text" />
        </section>
      </article>

      <aside v-if="hasSidebar" class="side stack">
        <nav v-if="hasOutline" class="card section toc-card" :aria-label="$t('guides.covers')">
          <h2 class="side-title">{{ $t('guides.covers') }}</h2>
          <ul class="outline outline--toc">
            <li v-for="(heading, i) in guide.headings" :key="i" :class="`lvl-${heading.level}`">
              <a v-if="heading.id" :href="`#${heading.id}`">{{ heading.text }}</a>
              <template v-else>{{ heading.text }}</template>
            </li>
          </ul>
        </nav>

        <div v-if="guide.related_faq?.length" class="card section">
          <h2 class="side-title">{{ $t('guides.relatedQuestions') }}</h2>
          <div v-for="faq in guide.related_faq" :key="faq.slug" class="faq">
            <h3>{{ faq.question }}</h3>
            <CampusNotice
              v-if="faq.applies_to && faq.applies_to !== guide.applies_to"
              :applies-to="faq.applies_to"
              compact
            />
            <p class="small">{{ faq.answer }}</p>
          </div>
        </div>

        <div v-if="!cnReadonly" class="card section">
          <div class="section-head">
            <h2 class="side-title">{{ $t('nav.community') }}</h2>
            <SourceBadge kind="community" />
          </div>
          <ul v-if="guide.related_community?.length" class="links">
            <li v-for="post in guide.related_community" :key="post.id">
              <NuxtLink :to="`/community/post/${post.id}`">{{ post.title }}</NuxtLink>
              <span class="tiny muted"> · {{ post.answer_count }} answers</span>
            </li>
          </ul>
          <p v-else class="small muted">{{ $t('guides.communityEmpty') }}</p>
          <NuxtLink to="/community" class="btn btn--ghost btn--small">
            {{ $t('units.askCommunity') }}
          </NuxtLink>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.back { margin-bottom: 10px; }
.back :deep(svg) { margin-right: 2px; transform: rotate(180deg); }
.layout { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 22px; align-items: start; }
.layout--single { grid-template-columns: minmax(0, 1fr); max-width: 860px; margin: 0 auto; }
/* See units/[code].vue: without this a wide table widens its own grid column
   and the page scrolls sideways instead of the table. */
.layout > * { min-width: 0; }
/* The cards inside it need this as much as the column does: a grid item is
   min-width: auto by default, so one wide child pushes the card past its own
   column and the page scrolls sideways instead of the child. */
.content { display: grid; gap: 14px; min-width: 0; }
.content > * { min-width: 0; }
.pills { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); }
.head h1 { margin: 14px 0 8px; font-size: clamp(1.625rem, 1.3rem + 1.4vw, 2.25rem); }
.head :deep(.last-checked) { color: var(--on-block); }
.go { margin: 18px 0 0; }
.campus { margin: 0; }
.section { padding: clamp(18px, 2.2vw, 26px); }
.mb { margin-bottom: var(--s5); }
.outline { margin: 0; padding: 0; list-style: none; }
.outline li + li { border-top: 1px solid var(--border); }
.outline a { display: flex; align-items: center; min-height: 44px; padding: 8px 0; color: var(--text); font-size: var(--text-sm); line-height: 1.45; }
.outline a:hover { color: var(--brand); text-decoration: none; }
.outline .lvl-3 a { padding-left: var(--s3); color: var(--on-block); }
.side-title { margin: 0 0 var(--s2); font-size: var(--text-body); }
.side {
  position: sticky; top: calc(var(--header-h) + var(--s4));
  max-height: calc(100vh - var(--header-h) - var(--s6)); overflow-y: auto; overscroll-behavior: contain;
}
.stack > * + * { margin-top: 14px; }
.faq + .faq { margin-top: var(--s4); }
.faq h3 { font-size: 0.95rem; }
.links { margin: 0 0 var(--s4); padding-left: var(--s5); }
.section-head { display: flex; align-items: center; justify-content: space-between; gap: var(--s3); }
@media (max-width: 960px) {
  .layout { grid-template-columns: minmax(0, 1fr); }
  .side { position: static; max-height: none; overflow: visible; }
}
</style>
