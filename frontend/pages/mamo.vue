<script setup lang="ts">
import { MAMO_ACCOUNT, MAMO_POSTS, MAMO_TOPICS, type MamoPost, type MamoTopic } from '~/data/mamo'

const { $t } = useNuxtApp()
const { showConsulting } = useSiteMode()
const { locale } = useLocale()

// The logo lives in frontend/public/. The extension has to match what the file
// actually is - it arrived named .png and was a JPEG, which the server would
// have sent as image/png. Browsers sniff past that; not everything does.
// The wordmark takes over on an error, so a missing file shows a name rather
// than a broken image.
const avatar = '/mamo-avatar.jpg'
const avatarMissing = ref(false)

useSeoMeta({
  title: () => $t('mamo.title'),
  description: MAMO_ACCOUNT.about
})

// MAMO_POSTS is newest first, so the first one is the featured post and also
// the date the account was last updated.
const latest = MAMO_POSTS[0]
const lastUpdated = latest?.date ?? ''

// Only offer a topic chip if at least one post has that topic, so a filter
// never leads to an empty list.
const topics = MAMO_TOPICS.filter(t => MAMO_POSTS.some(p => p.topic === t))
const topicCount = (t: MamoTopic) => MAMO_POSTS.filter(p => p.topic === t).length

const activeTopic = ref<MamoTopic | 'all'>('all')

// With no filter, the latest post is already shown big above, so the grid
// starts from the second one. With a filter on, the grid is the whole answer
// and includes it.
const listed = computed(() =>
  activeTopic.value === 'all'
    ? MAMO_POSTS.slice(1)
    : MAMO_POSTS.filter(p => p.topic === activeTopic.value)
)

// A cover that fails to load falls back to the topic tile, same as a post that
// never had one.
const brokenCovers = ref<string[]>([])
const hasCover = (post: MamoPost) => !!post.cover && !brokenCovers.value.includes(post.cover)
function coverFailed(post: MamoPost) {
  if (post.cover) brokenCovers.value.push(post.cover)
}

// Two ways in: the author's own WeChat, which is how people get into the group
// chat, and the official account itself. Each has a QR code for someone on a
// laptop, and a name to copy for someone already on their phone, who cannot
// scan a code on their own screen.
const contacts = computed(() => [
  {
    title: $t('mamo.groupTitle'),
    hint: $t('mamo.groupHint'),
    label: $t('mamo.wechatIdLabel'),
    value: MAMO_ACCOUNT.wechatId,
    mono: true,
    qr: '/img/mamo/qr-wechat.png',
    qrAlt: $t('mamo.groupQrAlt')
  },
  {
    title: $t('mamo.accountTitle'),
    hint: $t('mamo.accountHint'),
    label: $t('mamo.accountNameLabel'),
    value: MAMO_ACCOUNT.name,
    mono: false,
    qr: '/img/mamo/qr-official-account.png',
    qrAlt: $t('mamo.accountQrAlt')
  }
])

// Copy buttons for the two WeChat names. The text is selectable as well, so a
// browser that blocks the clipboard API still leaves a way to copy it.
const copied = ref<string | null>(null)
let copiedTimer: ReturnType<typeof setTimeout> | undefined
async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    copied.value = text
    clearTimeout(copiedTimer)
    copiedTimer = setTimeout(() => { copied.value = null }, 2000)
  } catch {
    copied.value = null
  }
}
const openSourceTools = computed(() => {
  const isZh = locale.value === 'zh'
  return {
    heading: isZh ? 'Monash免费开源工具' : 'Monash Open-Source Tools',
    sub: isZh
      ? '由@Waldo0926开源维护，文档站覆盖Windows、macOS、手机端与ChatGPT配置'
      : 'Built and maintained by @Waldo0926 with bilingual guides for Windows, macOS, mobile and ChatGPT',
    allLabel: isZh ? '打开完整文档站（docs.sxwen.com）' : 'Open full docs (docs.sxwen.com)',
    allUrl: isZh ? 'https://docs.sxwen.com/zh-cn/' : 'https://docs.sxwen.com/',
    items: [
      {
        name: 'Study Kit',
        tag: isZh ? 'AI学习助手' : 'AI Study Kit',
        desc: isZh
          ? '让AI读你自己的Moodle、Ed与OnTrack，查截止日期、作业与评语，贴一句话即可让AI自动安装'
          : 'Let Claude or ChatGPT read your Moodle, Ed and OnTrack deadlines, posts and submissions locally',
        url: isZh ? 'https://docs.sxwen.com/zh-cn/study-kit/' : 'https://docs.sxwen.com/study-kit/'
      },
      {
        name: isZh ? '签到助手' : 'Attendance Helper',
        tag: isZh ? 'Chrome扩展' : 'Chrome Extension',
        desc: isZh
          ? '自动识别课堂签到码，确认后再提交，已上架Chrome商店并提供离线zip安装包'
          : 'Finds attendance codes and submits only classes you confirm, on Chrome Web Store and offline zip',
        url: isZh ? 'https://docs.sxwen.com/zh-cn/attendance/' : 'https://docs.sxwen.com/attendance/'
      },
      {
        name: 'Ed Web',
        tag: isZh ? '论坛阅读器' : 'Ed Reader',
        desc: isZh
          ? '在浏览器中更清爽地阅读和搜索Ed课程论坛，适合复习季快速翻找老师答疑'
          : 'A cleaner browser interface for reading and searching Ed discussion threads',
        url: isZh ? 'https://docs.sxwen.com/zh-cn/ed-web/' : 'https://docs.sxwen.com/ed-web/'
      },
      {
        name: isZh ? '公众号问答机器人' : 'WeChat Q&A Bot',
        tag: isZh ? '微信内直达' : 'In WeChat',
        desc: isZh
          ? '在「马莫百科」公众号发消息即可问选课、签证与政策，附官方出处链接'
          : 'Ask policy, visa and enrolment questions directly inside the 马莫百科 WeChat account',
        url: isZh ? 'https://docs.sxwen.com/zh-cn/wechat-bot/' : 'https://docs.sxwen.com/wechat-bot/'
      }
    ]
  }
})

onBeforeUnmount(() => clearTimeout(copiedTimer))
</script>

<template>
  <div class="container mamo">
    <section class="hero">
      <div class="blk blk--sky blk--hero hero-main">
        <div class="identity">
          <img
            v-if="!avatarMissing"
            :src="avatar"
            class="avatar avatar--image"
            :alt="MAMO_ACCOUNT.name"
            width="72"
            height="72"
            @error="avatarMissing = true"
          >
          <div v-else class="avatar" aria-hidden="true">马莫</div>
          <div>
            <h1>{{ MAMO_ACCOUNT.name }}</h1>
            <p class="blk-note">{{ $t('mamo.tagline') }}</p>
          </div>
        </div>
        <p class="about">{{ MAMO_ACCOUNT.about }}</p>
        <ul class="stats">
          <li><RollNumber :value="MAMO_POSTS.length" /> {{ $t('mamo.postCount') }}</li>
          <li>{{ MAMO_ACCOUNT.region }}</li>
          <li>{{ $t('mamo.channel') }}：{{ MAMO_ACCOUNT.channel }}</li>
          <li v-if="lastUpdated">{{ $t('mamo.updated') }} <span class="mono">{{ lastUpdated }}</span></li>
        </ul>
      </div>

      <!-- The footer links here with #follow. -->
      <aside id="follow" class="follow blk blk--plain" :aria-label="$t('mamo.followHeading')">
        <h2 class="follow-heading">{{ $t('mamo.followHeading') }}</h2>
        <div v-for="c in contacts" :key="c.value" class="follow-row">
          <img :src="c.qr" :alt="c.qrAlt" class="qr" width="104" height="104" loading="lazy">
          <div class="follow-text">
            <h3 class="follow-title">{{ c.title }}</h3>
            <p class="blk-note">{{ c.hint }}</p>
            <p class="id small">
              <span class="muted">{{ c.label }}</span>
              <span class="value" :class="{ mono: c.mono }">{{ c.value }}</span>
              <button type="button" class="copy press" @click="copy(c.value)">
                {{ copied === c.value ? $t('mamo.copied') : $t('mamo.copy') }}
              </button>
            </p>
          </div>
        </div>
        <p class="tiny muted note">{{ $t('mamo.notOfficial') }}</p>
        <!-- Announces the copy result to screen readers; the button label
             changing is not read out on its own. -->
        <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
      </aside>
    </section>

    <!-- Paid consulting services; controlled independently via showConsulting. -->
    <NuxtLink v-if="showConsulting" to="/exchange" class="blk blk--butter exchange-cta">
      <div class="exchange-cta-copy">
        <span class="pill pill--veil">{{ locale === 'zh' ? '一对一付费咨询' : 'One-to-one paid consulting' }}</span>
        <strong class="blk-title">{{ locale === 'zh' ? '国际交换规划、学分减免与申诉、转专业与转澳' : 'Exchange, credit exemption & appeals, campus transfer' }}</strong>
        <span class="blk-note">{{ locale === 'zh' ? '志愿顺序、课程匹配、学分减免初评与申诉、转专业与转澳洲校区规划' : 'Preference order, course mapping, credit assessment & appeals, internal transfer' }}</span>
      </div>
      <span class="btn btn--ink">{{ locale === 'zh' ? '查看套餐与流程' : 'View packages & process' }}</span>
    </NuxtLink>

    <section v-if="latest">
      <div class="sec-line"><h2>{{ $t('mamo.latest') }}</h2></div>
      <component
        :is="latest.url ? 'a' : 'div'"
        :href="latest.url || undefined"
        :target="latest.url ? '_blank' : undefined"
        :rel="latest.url ? 'noopener noreferrer' : undefined"
        class="featured blk blk--plain" :class="{ press: latest.url }"
      >
        <div class="cover cover--featured">
          <img
            v-if="hasCover(latest)"
            :src="latest.cover"
            alt=""
            width="720"
            height="306"
            @error="coverFailed(latest)"
          >
          <div v-else class="cover-tile" aria-hidden="true">
            <span>{{ $t(`mamo.topic.${latest.topic}`) }}</span>
          </div>
        </div>
        <div class="featured-body">
          <p class="post-meta tiny">
            <span class="pill pill--warn">{{ $t('mamo.new') }}</span>
            <span class="pill">{{ $t(`mamo.topic.${latest.topic}`) }}</span>
            <span class="mono muted">{{ latest.date }}</span>
          </p>
          <h3 class="featured-title">{{ latest.title }}</h3>
          <p v-if="latest.summary" class="small muted">{{ latest.summary }}</p>
          <span v-if="latest.url" class="read small">{{ $t('mamo.openInWeChat') }} ↗</span>
          <span v-else class="tiny muted missing">{{ $t('mamo.noLink') }}</span>
        </div>
      </component>
    </section>

    <section>
      <div class="sec-line">
        <h2>{{ $t('mamo.articlesHeading') }}</h2>
      </div>
      <div class="chips chips--slide" role="group" :aria-label="$t('mamo.filterLabel')">
        <button type="button" class="chip-link" :aria-pressed="activeTopic === 'all'" @click="activeTopic = 'all'">
          {{ $t('mamo.allTopics') }} <span class="count">{{ MAMO_POSTS.length }}</span>
        </button>
        <button
          v-for="t in topics"
          :key="t"
          type="button"
          class="chip-link"
          :aria-pressed="activeTopic === t"
          @click="activeTopic = t"
        >
          {{ $t(`mamo.topic.${t}`) }} <span class="count">{{ topicCount(t) }}</span>
        </button>
      </div>

      <ul class="g g--3 posts">
        <li v-for="post in listed" :key="post.title">
          <MamoPostCard :post="post" full />
        </li>
      </ul>
    </section>

    <section aria-labelledby="os-tools-heading">
      <div class="sec-line">
        <h2 id="os-tools-heading">{{ openSourceTools.heading }}</h2>
        <a
          :href="openSourceTools.allUrl"
          target="_blank"
          rel="noopener external"
        >{{ openSourceTools.allLabel }}&#8288; ↗</a>
      </div>
      <p class="lead">{{ openSourceTools.sub }}</p>
      <ul class="g g--4 tools">
        <li v-for="tool in openSourceTools.items" :key="tool.url">
          <a :href="tool.url" target="_blank" rel="noopener external" class="blk tool">
            <div class="tool-top">
              <strong class="blk-title">{{ tool.name }}</strong>
              <span class="pill pill--veil">{{ tool.tag }}</span>
            </div>
            <p class="blk-note">{{ tool.desc }}</p>
            <span class="read">{{ locale === 'zh' ? '查看使用指南' : 'Read guide' }} ↗</span>
          </a>
        </li>
      </ul>
    </section>
  </div>
</template>

<style scoped>
.mamo { padding-bottom: var(--s7); }
.hero { display: grid; grid-template-columns: minmax(0, 1fr) 400px; gap: 14px; }
.hero-main { display: flex; flex-direction: column; }
.identity { display: flex; align-items: center; gap: 16px; margin-bottom: 20px; }
.identity h1 { margin: 0 0 2px; }
.avatar { display: grid; place-items: center; flex: none; width: 72px; height: 72px; border-radius: 50%; background: var(--navy); color: var(--text-inverse); font-weight: 700; }
.avatar--image { object-fit: cover; }
.about { margin: 0 0 20px; line-height: 1.75; }
.stats { display: flex; flex-wrap: wrap; gap: var(--s2); margin: auto 0 0; padding: 0; list-style: none; }
.stats li { display: inline-flex; align-items: center; gap: 5px; min-height: 36px; padding: 0 14px; border-radius: var(--radius-pill); background: var(--veil); font-size: var(--text-sm); font-weight: 600; }

.follow { scroll-margin-top: calc(var(--header-h) + var(--s4)); }
.follow-heading { font-size: var(--text-block); }
.follow-row { display: flex; align-items: center; gap: 16px; padding: 16px 0; border-bottom: 1px solid var(--border); }
.follow-row p { margin: 0; }
.qr { flex: none; width: 104px; height: 104px; padding: 5px; border-radius: 16px; background: var(--qr-bg); }
.follow-text { min-width: 0; }
.follow-title { margin: 0 0 2px; font-size: 1rem; }
.follow-text .id { display: flex; flex-wrap: wrap; align-items: center; gap: 2px var(--s2); }
.value { font-weight: 700; user-select: all; }
.copy { min-height: 44px; padding: 0 10px; border: 0; background: none; color: var(--brand); font: inherit; font-weight: 600; cursor: pointer; }
.note { margin: 14px 0 0; }

.exchange-cta { display: flex; align-items: center; justify-content: space-between; gap: 18px; margin-top: 14px; }
.exchange-cta-copy { display: grid; justify-items: start; gap: 6px; }
.exchange-cta .btn { flex: none; }

.featured { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); padding: 0; }
.cover { aspect-ratio: 2.35; }
.cover img { display: block; width: 100%; height: 100%; object-fit: cover; }
.cover-tile { display: grid; place-items: center; height: 100%; background: var(--pink); font-size: var(--text-block); font-weight: 700; }
.featured-body { display: flex; flex-direction: column; justify-content: center; padding: 22px 26px; }
.post-meta { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); margin: 0; }
.featured-title { margin: 12px 0 8px; font-size: clamp(1.125rem, 1rem + 0.5vw, 1.375rem); line-height: 1.45; }
.featured-body p { margin-bottom: var(--s2); }
.read { color: var(--brand); font-size: var(--text-sm); font-weight: 600; }
.count { opacity: 0.7; font-size: var(--text-xs); font-variant-numeric: tabular-nums; }
.posts { margin: 18px 0 0; padding: 0; gap: 26px 18px; list-style: none; }

.tools { margin: 0; padding: 0; list-style: none; }
.tool { display: flex; flex-direction: column; gap: 10px; height: 100%; }
.tool-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s1) var(--s2); }
.tool .read { margin-top: auto; }
.tools li:nth-child(1) .tool { background: var(--lime); }
.tools li:nth-child(2) .tool { background: var(--butter); }
.tools li:nth-child(3) .tool { background: var(--sky); }
.tools li:nth-child(4) .tool { background: var(--pink); }
.tool .read { color: var(--text); }

@media (max-width: 1020px) { .hero { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 1000px) { .featured { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 700px) {
  .hero { gap: 10px; }
  .avatar { width: 60px; height: 60px; }
  .exchange-cta { flex-direction: column; align-items: stretch; }
  .featured-body { padding: 16px 17px 18px; }
  .posts { gap: 24px; }
  .tools { grid-template-columns: minmax(0, 1fr); }
}
</style>
