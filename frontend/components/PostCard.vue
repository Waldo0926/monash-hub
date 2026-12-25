<script setup lang="ts">
defineProps<{ post: any }>()
const { $t } = useNuxtApp()
const { locale } = useLocale()
import { olderThanMonths } from '~/utils/contentAge'
</script>

<template>
  <NuxtLink :to="`/community/post/${post.id}`" class="post row-card">
    <span class="ico"><PlanIcon name="chat" :size="22" /></span>
    <span class="grow">
      <h3>{{ post.title }}</h3>
      <small>
        {{ $t('community.by') }} {{ post.author || $t('community.anonymous') }}{{ locale === 'zh' ? '，' : ', ' }}{{ post.answer_count === 1 ? $t('community.answersOne') : $t('community.answers', { count: post.answer_count }) }}<template v-if="post.unit_code">{{ locale === 'zh' ? '，' : ', ' }}{{ post.unit_code }}</template>
      </small>
      <span class="tags">
        <SourceBadge kind="community" />
        <span v-if="post.is_solved" class="pill pill--ok">{{ $t('community.solved') }}</span>
        <span v-if="olderThanMonths(post.updated_at || post.created_at, 18)" class="pill">{{ locale === 'zh' ? '较早的讨论' : 'Older discussion' }}</span>
      </span>
    </span>
    <PlanIcon name="chevron" :size="18" />
  </NuxtLink>
</template>

<style scoped>
.post { align-items: flex-start; }
.post > .icon { align-self: center; }
h3 { margin: 0 0 2px; font-size: var(--text-body); font-weight: 700; line-height: 1.45; }
.tags { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 8px; }
</style>
