<script setup lang="ts">
/** One 马莫百科 article: cover, title, topic and date. Opens the post in WeChat. `full` adds the summary. */
import type { MamoPost } from '~/data/mamo'
import { MONTHS_EN, parts } from '~/utils/keyDates'

const props = defineProps<{ post: MamoPost; full?: boolean }>()
const { locale } = useLocale()

// Every title starts with the account name, which the page has already said.
const title = computed(() => props.post.title.replace(/^马莫百科[｜|]\s*/, ''))
const date = computed(() => {
  const { y, m, d } = parts(props.post.date)
  return locale.value === 'zh' ? `${m}月${d}日` : `${d} ${MONTHS_EN[m - 1]} ${y}`
})
const broken = ref(false)
</script>

<template>
  <component
    :is="post.url ? 'a' : 'div'"
    class="post"
    :class="{ press: post.url }"
    v-bind="post.url ? { href: post.url, target: '_blank', rel: 'noopener noreferrer' } : {}"
  >
    <img v-if="post.cover && !broken" class="cover" :src="post.cover" alt="" width="900" height="383" loading="lazy" @error="broken = true">
    <span v-else class="cover cover--none" aria-hidden="true">{{ $t(`mamo.topic.${post.topic}`) }}</span>
    <b lang="zh-CN">{{ title }}</b>
    <span class="meta">{{ $t(`mamo.topic.${post.topic}`) }}{{ locale === 'zh' ? '，' : ', ' }}{{ date }}</span>
    <template v-if="full">
      <span v-if="post.summary" class="summary" lang="zh-CN">{{ post.summary }}</span>
      <span v-if="post.url" class="read">{{ $t('mamo.openInWeChat') }} ↗</span>
      <span v-else class="meta">{{ $t('mamo.noLink') }}</span>
    </template>
  </component>
</template>

<style scoped>
.post { display: block; border-radius: var(--radius); color: var(--text); }
.post:hover { text-decoration: none; }
a.post:hover b { color: var(--brand); }
.cover { display: block; width: 100%; height: auto; aspect-ratio: 2.35; border-radius: var(--radius); object-fit: cover; background: var(--surface-2); }
.cover--none { display: grid; place-items: center; background: var(--pink); color: var(--text); font-weight: 700; }
b { display: block; margin: 12px 0 4px; line-height: 1.45; transition: color 0.16s var(--ease-out); }
.meta { color: var(--muted); font-size: var(--text-sm); }
.summary { display: -webkit-box; margin-top: 6px; overflow: hidden; color: var(--on-block); font-size: var(--text-sm); line-height: 1.6; -webkit-box-orient: vertical; -webkit-line-clamp: 2; line-clamp: 2; }
.read { display: block; margin-top: 6px; color: var(--brand); font-size: var(--text-sm); font-weight: 600; }
</style>
