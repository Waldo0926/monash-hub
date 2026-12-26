<script setup lang="ts">
/** Everything one study tool does, written out from data/studyTools.ts. */
import { MAMO_ACCOUNT } from '~/data/mamo'
import { docsUrl, findStudyTool } from '~/data/studyTools'

const route = useRoute()
const { locale } = useLocale()
const { $t } = useNuxtApp()
const zh = computed(() => locale.value === 'zh')
const lang = computed(() => (zh.value ? 'zh' : 'en'))
const site = useRuntimeConfig().public.siteUrl.replace(/\/$/, '')

const found = findStudyTool(String(route.params.slug))
if (!found) throw createError({ statusCode: 404, statusMessage: 'Page not found', fatal: true })
const tool = found

const c = computed(() => zh.value
  ? {
      answers: '看它怎么答', sample: '例子里的课程数据是编的', asks: '能问什么', asksNote: '用自己的话问就行',
      shots: '长什么样', shotsNote: '点图看大图', features: '能做什么', steps: '三步开始用', needs: '你需要准备',
      apps: '支持的AI软件', limits: '隐私和边界', docs: '完整图文教程', docsNote: '安装、使用和常见问题',
      source: '源代码', copied: '已复制，发到电脑上贴给AI', failed: '复制不了，请长按选中下面这句', scan: '微信扫码关注'
    }
  : {
      answers: 'What an answer looks like', sample: 'The unit data here is made up', asks: 'What you can ask', asksNote: 'Use your own words',
      shots: 'What it looks like', shotsNote: 'Open a picture to see it larger', features: 'What it does', steps: 'Start in three steps', needs: 'What you need',
      apps: 'AI apps it works with', limits: 'Privacy and limits', docs: 'Full guide', docsNote: 'Install, use and fix problems',
      source: 'Source code', copied: 'Copied. Paste it to the AI on your computer', failed: 'Could not copy. Select the message below', scan: 'Scan with WeChat'
    })

const chosen = ref(0)
const answer = computed(() => tool.answers?.[chosen.value])

const copyState = ref<'' | 'copied' | 'failed'>('')
let copyTimer: ReturnType<typeof setTimeout> | undefined
async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    copyState.value = 'copied'
  } catch {
    copyState.value = 'failed'
  }
  clearTimeout(copyTimer)
  copyTimer = setTimeout(() => { copyState.value = '' }, 4000)
}
onBeforeUnmount(() => clearTimeout(copyTimer))

const toCopy = computed(() => tool.actions.find(action => action.kind === 'copy')?.value[lang.value])

const title = computed(() => `${tool.name[lang.value]}${zh.value ? '：' : ': '}${tool.tagline[lang.value]}`)
const url = `${site}/tools/${tool.slug}`
useSeoMeta({
  title: () => `${title.value} | Monash Hub`,
  description: () => tool.summary[lang.value],
  ogTitle: title,
  ogDescription: () => tool.summary[lang.value],
  ogUrl: url
})
useHead({ link: [{ rel: 'canonical', href: url }] })
</script>

<template>
  <div class="container page">
    <NuxtLink to="/tools" class="link-btn back"><PlanIcon name="chevron" :size="15" />{{ $t('tools.group.free') }}</NuxtLink>

    <header class="blk blk--hero hero rise" :class="`blk--${tool.tint}`">
      <div class="intro">
        <h1>{{ tool.name[lang] }}</h1>
        <p class="tagline">{{ tool.tagline[lang] }}</p>
        <ul class="facts">
          <li v-for="fact in tool.facts" :key="fact.en" class="pill pill--veil">{{ fact[lang] }}</li>
        </ul>
        <div v-if="tool.actions.length" class="actions">
          <template v-for="(action, i) in tool.actions" :key="action.label.en">
            <button v-if="action.kind === 'copy'" type="button" class="btn btn--ink" @click="copy(action.value[lang])">
              <PlanIcon name="copy" :size="18" />{{ action.label[lang] }}
            </button>
            <a v-else :href="action.value[lang]" class="btn" :class="i ? 'btn--veil' : 'btn--ink'" target="_blank" rel="noopener external">
              {{ action.label[lang] }}<PlanIcon name="external" :size="16" />
            </a>
          </template>
        </div>
        <p v-if="toCopy" class="message">{{ toCopy }}</p>
        <p class="copy-state" role="status">{{ copyState ? c[copyState] : '' }}</p>
      </div>
      <figure v-if="tool.qr" class="qr">
        <img src="/img/mamo/qr-official-account.png" :alt="$t('mamo.accountQrAlt')" width="148" height="148">
        <figcaption>{{ c.scan }}<b>{{ MAMO_ACCOUNT.name }}</b></figcaption>
      </figure>
    </header>

    <section v-if="tool.answers && answer" aria-labelledby="answers">
      <div class="sec-line"><h2 id="answers">{{ c.answers }}</h2><span>{{ c.sample }}</span></div>
      <div class="chips chips--slide">
        <button
          v-for="(sample, i) in tool.answers"
          :key="sample.chip.en"
          type="button"
          class="chip-link"
          :aria-pressed="chosen === i"
          @click="chosen = i"
        >{{ sample.chip[lang] }}</button>
      </div>
      <div class="chat" aria-live="polite">
        <p class="question">{{ answer.question[lang] }}</p>
        <div :key="chosen" class="blk blk--plain reply rise">
          <p class="blk-title">{{ answer.lead[lang] }}</p>
          <ul class="rows">
            <li v-for="line in answer.rows" :key="line.text.en">
              <span class="row"><span class="grow">{{ line.text[lang] }}</span><span class="pill">{{ line.source[lang] }}</span></span>
            </li>
          </ul>
          <p class="blk-note">{{ answer.note[lang] }}</p>
        </div>
      </div>
    </section>

    <section v-if="tool.asks" aria-labelledby="asks">
      <div class="sec-line"><h2 id="asks">{{ c.asks }}</h2><span>{{ c.asksNote }}</span></div>
      <div class="g g--2 g--stack">
        <div v-for="group in tool.asks" :key="group.title.en" class="blk blk--plain">
          <h3>{{ group.title[lang] }}</h3>
          <ul class="points">
            <li v-for="item in group.items" :key="item.title.en"><b>{{ item.title[lang] }}</b><span class="blk-note">{{ item.text[lang] }}</span></li>
          </ul>
        </div>
      </div>
    </section>

    <section aria-labelledby="features">
      <div class="sec-line"><h2 id="features">{{ c.features }}</h2></div>
      <div class="g g--2 g--stack">
        <div v-for="item in tool.features" :key="item.title.en" class="blk">
          <h3>{{ item.title[lang] }}</h3>
          <p class="text">{{ item.text[lang] }}</p>
        </div>
      </div>
    </section>

    <section v-if="tool.shots" aria-labelledby="shots">
      <div class="sec-line"><h2 id="shots">{{ c.shots }}</h2><span>{{ c.shotsNote }}</span></div>
      <div class="g" :class="tool.shots.length === 3 ? 'g--3' : 'g--2 g--stack'">
        <figure v-for="shot in tool.shots" :key="shot.title.en" class="shot">
          <a :href="shot[lang]" target="_blank" class="frame press">
            <img :src="shot[lang]" :alt="shot.title[lang]" :width="shot.width" :height="shot.height" loading="lazy">
          </a>
          <figcaption><b>{{ shot.title[lang] }}</b><span class="blk-note">{{ shot.text[lang] }}</span></figcaption>
        </figure>
      </div>
    </section>

    <section aria-labelledby="steps">
      <div class="sec-line"><h2 id="steps">{{ c.steps }}</h2></div>
      <ol class="g g--3 steps">
        <li v-for="(step, i) in tool.steps" :key="step.title.en" class="blk" :class="['blk--lime', 'blk--butter', 'blk--pink'][i]">
          <span class="fig fig--md" aria-hidden="true">{{ i + 1 }}</span>
          <h3>{{ step.title[lang] }}</h3>
          <p class="blk-note">{{ step.text[lang] }}</p>
        </li>
      </ol>
    </section>

    <div class="g g--2 g--stack last">
      <section class="blk blk--plain" aria-labelledby="needs">
        <h2 id="needs">{{ c.needs }}</h2>
        <ul class="points">
          <li v-for="item in tool.needs" :key="item.title.en"><b>{{ item.title[lang] }}</b><span class="blk-note">{{ item.text[lang] }}</span></li>
        </ul>
        <template v-if="tool.apps">
          <h3 class="apps-title">{{ c.apps }}</h3>
          <ul class="facts"><li v-for="app in tool.apps" :key="app" class="pill">{{ app }}</li></ul>
        </template>
      </section>
      <section class="blk blk--plain" aria-labelledby="limits">
        <h2 id="limits">{{ c.limits }}</h2>
        <ul class="points">
          <li v-for="item in tool.limits" :key="item.title.en"><b>{{ item.title[lang] }}</b><span class="blk-note">{{ item.text[lang] }}</span></li>
        </ul>
      </section>
    </div>

    <div class="g g--2 g--stack last">
      <a :href="docsUrl(tool.slug, zh)" class="row-card" target="_blank" rel="noopener external">
        <span class="ico ico--butter"><PlanIcon name="page" :size="22" /></span>
        <span class="grow"><b>{{ c.docs }}</b><small>{{ c.docsNote }}</small></span>
        <PlanIcon name="external" :size="17" />
      </a>
      <a v-if="tool.source" :href="tool.source" class="row-card" target="_blank" rel="noopener external">
        <span class="ico"><PlanIcon name="command" :size="22" /></span>
        <span class="grow"><b>{{ c.source }}</b><small>GitHub</small></span>
        <PlanIcon name="external" :size="17" />
      </a>
    </div>
  </div>
</template>

<style scoped>
.page { padding-bottom: var(--s7); }
.back { margin-bottom: 10px; }
.back :deep(svg) { margin-right: 2px; transform: rotate(180deg); }

.hero { display: flex; align-items: center; justify-content: space-between; gap: var(--s5); }
.intro { min-width: 0; }
.tagline { margin: 8px 0 16px; font-size: var(--text-block); font-weight: 600; line-height: 1.45; }
.facts { display: flex; flex-wrap: wrap; gap: 6px; margin: 0; padding: 0; list-style: none; }
.actions { display: flex; flex-wrap: wrap; gap: var(--s2); margin-top: 20px; }
.actions .btn { gap: 8px; }
.btn--veil { background: var(--veil); color: var(--text); }
.btn--veil:hover { background: var(--surface); }
.message { margin: 12px 0 0; font-size: var(--text-sm); overflow-wrap: anywhere; user-select: all; }
.copy-state { margin: 6px 0 0; font-size: var(--text-sm); font-weight: 600; }
.copy-state:empty { display: none; }
.qr { flex: none; margin: 0; padding: 12px; border-radius: var(--radius); background: var(--qr-bg); text-align: center; }
.qr img { display: block; }
.qr figcaption { margin-top: 6px; color: var(--qr-text); font-size: var(--text-xs); }
.qr b { display: block; font-size: var(--text-sm); }

.chat { display: grid; justify-items: start; gap: 10px; max-width: 760px; margin-top: 14px; }
.question { justify-self: end; margin: 0; padding: 11px 18px; border-radius: 22px 22px 6px 22px; background: var(--ink); color: var(--text-inverse); font-weight: 600; }
.reply { width: 100%; }
.reply .blk-title { margin: 0 0 4px; }
.reply .rows { margin-bottom: 10px; }
.reply .row { min-height: 48px; padding: 9px 0; }

.points { margin: 8px 0 0; padding: 0; list-style: none; }
.points li { padding: 10px 0; border-bottom: 1px solid var(--border); }
.points li:last-child { padding-bottom: 0; border-bottom: 0; }
.points b { display: block; }
.text { margin: 6px 0 0; color: var(--on-block); font-size: 0.9375rem; line-height: 1.65; }

.shot { margin: 0; }
.frame { display: block; aspect-ratio: 5 / 3; overflow: hidden; border-radius: var(--radius); background: var(--surface-2); box-shadow: inset 0 0 0 1px var(--border); }
.frame img { display: block; width: 100%; height: 100%; object-fit: cover; object-position: top; }
.shot figcaption { margin-top: 10px; }
.shot b { display: block; }

.steps { margin: 0; padding: 0; list-style: none; }
.steps h3 { margin: 8px 0 4px; }
.last { margin-top: clamp(24px, 3vw, 36px); }
.last + .last { margin-top: 14px; }
.last h2 { font-size: var(--text-block); }
.apps-title { margin: 20px 0 10px; font-size: 1rem; }

@media (max-width: 700px) {
  .hero { flex-direction: column; align-items: stretch; }
  .qr { align-self: center; }
  .actions .btn { width: 100%; }
}
</style>
