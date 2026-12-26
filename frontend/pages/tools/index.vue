<script setup lang="ts">
/** The free study tools side by side, and which one to pick. */
import { TOOL_PICKS, docsUrl, findStudyTool } from '~/data/studyTools'

const { locale } = useLocale()
const zh = computed(() => locale.value === 'zh')
const lang = computed(() => (zh.value ? 'zh' : 'en'))
const site = useRuntimeConfig().public.siteUrl.replace(/\/$/, '')

const picks = computed(() => TOOL_PICKS.map(pick => ({
  want: pick.want[lang.value],
  to: `/tools/${pick.slug}`,
  tool: findStudyTool(pick.slug)!
})))

const title = computed(() => (zh.value ? '免费学习工具' : 'Free study tools'))
const description = computed(() => (zh.value
  ? 'Study Kit、签到助手、Ed Web和公众号问答的完整介绍：能做什么、怎么安装、数据存在哪'
  : 'What Study Kit, Attendance Helper, Ed Web and the WeChat Q&A bot do, how to install them and where your data stays'))
useSeoMeta({
  title: () => `${title.value} | Monash Hub`,
  description,
  ogTitle: title,
  ogDescription: description,
  ogUrl: `${site}/tools`
})
useHead({ link: [{ rel: 'canonical', href: `${site}/tools` }] })
</script>

<template>
  <div class="container page">
    <h1 class="page-h1">{{ title }}</h1>
    <p class="lead">{{ zh ? '学生做的免费工具，不是Monash官方软件' : 'Made by a student and free to use. Not official Monash software' }}</p>
    <ToolCards />

    <section aria-labelledby="pick-title">
      <div class="sec-line"><h2 id="pick-title">{{ zh ? '我该用哪个' : 'Which one do I need' }}</h2></div>
      <div class="g g--2 g--stack">
        <NuxtLink v-for="(pick, i) in picks" :key="i" :to="pick.to" class="row-card">
          <span class="ico" :class="`ico--${pick.tool.tint}`"><PlanIcon :name="pick.tool.icon" :size="22" /></span>
          <span class="grow"><b>{{ pick.want }}</b><small>{{ pick.tool.name[lang] }}</small></span>
          <PlanIcon name="chevron" :size="17" />
        </NuxtLink>
      </div>
    </section>

    <section aria-labelledby="docs-title">
      <div class="sec-line"><h2 id="docs-title">{{ zh ? '图文教程' : 'Step by step guides' }}</h2></div>
      <a :href="docsUrl('', zh)" class="row-card" target="_blank" rel="noopener external">
        <span class="ico ico--butter"><PlanIcon name="page" :size="22" /></span>
        <span class="grow"><b>docs.sxwen.com</b><small>{{ zh ? '安装步骤、常见问题和更新记录' : 'Install steps, common problems and updates' }}</small></span>
        <PlanIcon name="external" :size="17" />
      </a>
    </section>
  </div>
</template>

<style scoped>
.page { padding-bottom: var(--s7); }
</style>
