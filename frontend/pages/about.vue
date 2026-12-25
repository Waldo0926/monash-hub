<script setup lang="ts">
import { NuxtLink } from '#components'
import { COMPANY_EMAIL_BUSINESS, COMPANY_EMAIL_TECH, COMPANY_INFO } from '~/data/company'
import { MAMO_ACCOUNT } from '~/data/mamo'

const { locale } = useLocale()
const { showConsulting } = useSiteMode()
const { $t } = useNuxtApp()

const c = computed(() => COMPANY_INFO[locale.value === 'zh' ? 'zh' : 'en'])
const visibleScopes = computed(() =>
  c.value.scopeItems.filter(item => !item.requiresConsulting || showConsulting.value)
)

// Icon and colour of each part of the site, in the order company.ts lists them.
const SCOPE_ICONS: Record<string, [string, string]> = {
  '/units': ['book', 'butter'],
  '/plan': ['columns', 'sky'],
  '/parents': ['heart', 'peach'],
  '/exchange': ['repeat', 'lime'],
  '/mamo': ['bookmark', 'pink']
}
const scopeLook = (to?: string) => SCOPE_ICONS[to || ''] ?? ['page', 'sky']

const qrs = computed(() => [
  { src: '/img/mamo/qr-wechat.png', alt: $t('mamo.groupQrAlt'), title: $t('mamo.groupTitle'), label: $t('mamo.wechatIdLabel'), value: MAMO_ACCOUNT.wechatId },
  { src: '/img/mamo/qr-official-account.png', alt: $t('mamo.accountQrAlt'), title: $t('mamo.accountTitle'), label: $t('mamo.accountNameLabel'), value: MAMO_ACCOUNT.name }
])

useSeoMeta({
  title: () => c.value.metaTitle,
  description: () => c.value.metaDescription
})

const copied = ref<string | null>(null)
let copiedTimer: ReturnType<typeof setTimeout> | undefined
async function copyText(val: string) {
  try {
    await navigator.clipboard.writeText(val)
    copied.value = val
    clearTimeout(copiedTimer)
    copiedTimer = setTimeout(() => { copied.value = null }, 2000)
  } catch {
    copied.value = null
  }
}
onBeforeUnmount(() => clearTimeout(copiedTimer))
</script>

<template>
  <div class="container about-page">
    <h1 class="page-h1">{{ c.title }}</h1>
    <p class="lead">{{ c.lead }}</p>

    <div class="pair">
      <section class="blk blk--sky blk--hero" aria-labelledby="intro-title">
        <h2 id="intro-title" class="h-block">{{ c.introTitle }}</h2>
        <p v-for="para in c.introParagraphs" :key="para">{{ para }}</p>
      </section>
      <section class="blk blk--plain blk--hero" aria-labelledby="entity-title">
        <h2 id="entity-title" class="h-block">{{ c.entityTitle }}</h2>
        <dl>
          <div v-for="row in c.entityRows" :key="row.label" class="entity-row">
            <dt>{{ row.label }}</dt>
            <dd>{{ row.value }}</dd>
          </div>
        </dl>
      </section>
    </div>

    <section aria-labelledby="scope-title">
      <div class="sec-line"><h2 id="scope-title">{{ c.scopeTitle }}</h2></div>
      <div class="scopes">
        <component
          :is="item.to ? NuxtLink : 'div'"
          v-for="item in visibleScopes"
          :key="item.name"
          :to="item.to"
          class="row-card scope"
        >
          <span class="ico" :class="`ico--${scopeLook(item.to)[1]}`"><PlanIcon :name="scopeLook(item.to)[0]!" :size="22" /></span>
          <span class="grow">
            <b>{{ item.name }}</b>
            <small>{{ item.desc }}</small>
            <span v-if="item.to" class="go">{{ item.linkText }}</span>
          </span>
          <PlanIcon v-if="item.to" name="chevron" :size="18" />
        </component>
      </div>
    </section>

    <div class="pair low">
      <section class="blk blk--butter blk--hero" aria-labelledby="disclaimer-title">
        <h2 id="disclaimer-title" class="h-block">{{ c.disclaimerTitle }}</h2>
        <p v-for="item in c.disclaimerItems" :key="item">{{ item }}</p>
      </section>
      <section class="blk blk--lime blk--hero" aria-labelledby="isolation-title">
        <h2 id="isolation-title" class="h-block">{{ c.isolationTitle }}</h2>
        <p>{{ c.isolationLead }}</p>
        <ul class="off">
          <li v-for="item in c.isolationItems" :key="item">{{ item }}</li>
        </ul>
      </section>
    </div>

    <section aria-labelledby="about-contact-title">
      <div class="sec-line"><h2 id="about-contact-title">{{ c.contactTitle }}</h2></div>
      <p class="lead">{{ c.contactLead }}</p>
      <div class="contacts">
        <div v-for="q in qrs" :key="q.value" class="blk blk--plain qr-card">
          <img :src="q.src" :alt="q.alt" class="qr" width="104" height="104" loading="lazy">
          <div>
            <b>{{ q.title }}</b>
            <p class="blk-note">{{ q.label }}</p>
            <p class="value">{{ q.value }}</p>
            <button type="button" class="btn btn--ghost btn--small" @click="copyText(q.value)">
              {{ copied === q.value ? $t('mamo.copied') : $t('mamo.copy') }}
            </button>
          </div>
        </div>
        <div class="blk blk--plain mails">
          <p><span class="blk-note">{{ c.emailBusinessLabel }}</span><a :href="`mailto:${COMPANY_EMAIL_BUSINESS}`">{{ COMPANY_EMAIL_BUSINESS }}</a></p>
          <p><span class="blk-note">{{ c.emailTechLabel }}</span><a :href="`mailto:${COMPANY_EMAIL_TECH}`">{{ COMPANY_EMAIL_TECH }}</a></p>
          <div class="chips">
            <NuxtLink v-if="showConsulting" to="/exchange" class="chip-link">{{ $t('nav.exchange') }}</NuxtLink>
            <NuxtLink to="/privacy" class="chip-link">{{ $t('footer.privacy') }}</NuxtLink>
          </div>
        </div>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
    </section>
  </div>
</template>

<style scoped>
.about-page { padding-bottom: var(--s7); }
.about-page p { line-height: 1.75; }
.pair { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.low { margin-top: 14px; }
.h-block { margin: 0 0 12px; font-size: var(--text-block); }
.pair p { margin: 0 0 12px; }
.pair p:last-child { margin-bottom: 0; }
dl { margin: 0; }
.entity-row { display: grid; grid-template-columns: 9em minmax(0, 1fr); gap: var(--s3); padding: 11px 0; border-bottom: 1px solid var(--border); }
.entity-row:last-child { padding-bottom: 0; border-bottom: 0; }
dt { color: var(--on-block); font-size: var(--text-sm); line-height: 1.7; }
dd { margin: 0; line-height: 1.6; overflow-wrap: anywhere; }

.scopes { display: grid; gap: 10px; }
.scope { padding: 16px 18px; }
.scope small { margin-top: 2px; line-height: 1.6; }
.go { display: block; margin-top: 4px; color: var(--brand); font-size: var(--text-sm); font-weight: 600; }

.off { display: grid; gap: 8px; margin: 0; padding-left: 1.2em; line-height: 1.65; }

.contacts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.qr-card { display: flex; align-items: center; gap: 16px; }
.qr { flex: none; padding: 5px; border-radius: 16px; background: var(--qr-bg); }
.qr-card p { margin: 0; }
.qr-card .value { margin-bottom: 8px; font-weight: 700; user-select: all; }
.mails { display: grid; align-content: center; gap: 12px; }
.mails p { display: grid; margin: 0; }
.mails a:not(.chip-link) { font-weight: 600; overflow-wrap: anywhere; }

@media (max-width: 1020px) { .contacts { grid-template-columns: repeat(2, minmax(0, 1fr)); } .mails { grid-column: 1 / -1; } }
@media (max-width: 860px) { .pair { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 700px) {
  .contacts { grid-template-columns: minmax(0, 1fr); }
  .entity-row { grid-template-columns: minmax(0, 1fr); gap: 2px; }
}
</style>
