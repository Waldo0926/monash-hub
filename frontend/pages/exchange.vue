<script setup lang="ts">
/**
 * Exchange: the official guides first, then the paid application and course
 * planning service (frontend/data/exchangeService.ts). The service part is
 * labelled as paid and as not Monash's, every time it is shown.
 *
 * Controlled independently by `showConsultingServices` (via
 * NUXT_PUBLIC_SHOW_CONSULTING_SERVICES) rather than CN_READONLY_MODE so the
 * mainland enterprise portal can display consulting scope and pricing while
 * keeping interactive/UGC safeguards active.
 */
import { MAMO_ACCOUNT } from '~/data/mamo'
import { EXCHANGE_EMAIL, EXCHANGE_SERVICE } from '~/data/exchangeService'

const { $t } = useNuxtApp()
const { locale } = useLocale()
const c = computed(() => EXCHANGE_SERVICE[locale.value === 'zh' ? 'zh' : 'en'])

useSeoMeta({
  title: () => $t('exchange.metaTitle'),
  description: () => c.value.lead
})

const TONES = ['lime', 'sky', 'butter', 'peach']

const copied = ref(false)
let copiedTimer: ReturnType<typeof setTimeout> | undefined
async function copyWechat() {
  try {
    await navigator.clipboard.writeText(MAMO_ACCOUNT.wechatId)
    copied.value = true
    clearTimeout(copiedTimer)
    copiedTimer = setTimeout(() => { copied.value = false }, 2000)
  } catch {
    copied.value = false
  }
}
onBeforeUnmount(() => clearTimeout(copiedTimer))
</script>

<template>
  <div class="container exchange">
    <header class="blk blk--sky blk--hero top">
      <span class="pill pill--warn tag">{{ c.paidTag }}</span>
      <h1>{{ $t('exchange.title') }}</h1>
      <p class="top-lead">{{ c.lead }}</p>
      <nav class="chips" :aria-label="$t('exchange.title')">
        <a href="#packages" class="chip-link jump">{{ c.packagesTitle }}</a>
        <a href="#process" class="chip-link jump">{{ c.processTitle }}</a>
        <a href="#other-services" class="chip-link jump">{{ c.otherServicesTitle }}</a>
        <a href="#contact" class="chip-link jump">{{ c.contactTitle }}</a>
      </nav>
      <ArtPlane class="art" />
    </header>

    <section aria-labelledby="official-title">
      <div class="sec-line"><h2 id="official-title">{{ c.officialTitle }}</h2></div>
      <p class="lead">{{ c.officialLead }}</p>
      <div class="g g--2 g--stack">
        <NuxtLink to="/guides?category=exchange" class="row-card">
          <span class="ico ico--lime"><PlanIcon name="page" :size="22" /></span>
          <b class="grow">{{ c.officialGuides }}</b>
          <PlanIcon name="chevron" :size="18" />
        </NuxtLink>
        <NuxtLink to="/mamo" class="row-card">
          <span class="ico ico--pink"><PlanIcon name="bookmark" :size="22" /></span>
          <b class="grow">{{ c.officialPosts }}</b>
          <PlanIcon name="chevron" :size="18" />
        </NuxtLink>
      </div>
    </section>

    <section id="packages" class="anchor" aria-labelledby="packages-title">
      <div class="sec-line"><h2 id="packages-title">{{ c.packagesTitle }}</h2></div>
      <div class="g g--4 packages">
        <article v-for="(row, i) in c.packages" :key="row.name" class="blk package rise" :class="`blk--${TONES[i % 4]}`" :style="{ '--i': i }">
          <h3 class="blk-title">{{ row.name }}</h3>
          <p class="price">{{ row.price }}</p>
          <p class="blk-note">{{ row.forWhom }}</p>
          <span class="pill pill--veil visa">{{ c.packageHead.visa }}{{ locale === 'zh' ? '：' : ': ' }}{{ row.visa }}</span>
        </article>
      </div>
      <p class="after">{{ c.packagesNote }}</p>
    </section>

    <section aria-labelledby="paid-title">
      <div class="sec-line"><h2 id="paid-title">{{ c.paidTitle }}</h2></div>
      <h3 class="sub">{{ c.problemsTitle }}</h3>
      <div class="g g--2 g--stack">
        <article v-for="(p, i) in c.problems" :key="p.title" class="blk problem">
          <span class="num" aria-hidden="true">{{ i + 1 }}</span>
          <div>
            <h4>{{ p.title }}</h4>
            <p>{{ p.body }}</p>
          </div>
        </article>
      </div>
    </section>

    <section class="split" aria-labelledby="included-title">
      <div class="blk blk--plain">
        <h2 id="included-title" class="h-block">{{ c.includedTitle }}</h2>
        <ul class="rows ticks">
          <li v-for="item in c.included" :key="item"><span class="row"><PlanIcon name="check" :size="20" /><span class="grow">{{ item }}</span></span></li>
        </ul>
      </div>
      <div class="g">
        <div class="blk">
          <h2 class="h-block">{{ c.trackingTitle }}</h2>
          <p>{{ c.tracking }}</p>
        </div>
        <div class="blk blk--butter">
          <h2 class="h-block">{{ c.prepareTitle }}</h2>
          <p>{{ c.prepare }}</p>
        </div>
      </div>
    </section>

    <section id="process" class="anchor" aria-labelledby="process-title">
      <div class="sec-line"><h2 id="process-title">{{ c.processTitle }}</h2></div>
      <ol class="process">
        <li v-for="step in c.process" :key="step.step" class="blk">
          <span class="step fig--md">{{ Number(step.step) }}</span>
          <h3>{{ step.title }}</h3>
          <p>{{ step.body }}</p>
        </li>
      </ol>
    </section>

    <section class="blk boundary" aria-labelledby="boundary-title">
      <h2 id="boundary-title" class="h-block">{{ c.boundaryTitle }}</h2>
      <ul>
        <li v-for="item in c.boundary" :key="item">{{ item }}</li>
      </ul>
    </section>

    <section id="other-services" class="anchor" aria-labelledby="other-services-title">
      <div class="sec-line"><h2 id="other-services-title">{{ c.otherServicesTitle }}</h2></div>
      <p class="lead">{{ c.otherServicesLead }}</p>
      <div class="g g--3 services">
        <article v-for="svc in c.otherServices" :key="svc.name" class="blk blk--plain service">
          <h3 class="blk-title">{{ svc.name }}</h3>
          <p class="fig--md service-price">{{ svc.price }}</p>
          <p>{{ svc.summary }}</p>
          <p class="blk-note deliv">{{ svc.deliverables }}</p>
        </article>
      </div>
      <p class="after">{{ c.otherServicesNote }}</p>
    </section>

    <section id="contact" class="blk blk--lime blk--hero contact anchor" aria-labelledby="contact-title">
      <img src="/img/mamo/qr-wechat.png" :alt="$t('mamo.groupQrAlt')" class="qr" width="116" height="116" loading="lazy">
      <div class="contact-copy">
        <h2 id="contact-title" class="h-block">{{ c.contactTitle }}</h2>
        <p>{{ c.contactLead }}</p>
        <p class="line">
          <span>{{ $t('mamo.wechatIdLabel') }}</span>
          <b class="id">{{ MAMO_ACCOUNT.wechatId }}</b>
          <button type="button" class="btn btn--ink btn--small" @click="copyWechat">{{ copied ? $t('mamo.copied') : $t('mamo.copy') }}</button>
        </p>
        <p class="line">
          <span>{{ c.emailLabel }}</span>
          <a :href="`mailto:${EXCHANGE_EMAIL}`" class="id">{{ EXCHANGE_EMAIL }}</a>
        </p>
        <NuxtLink to="/about" class="about-link">{{ c.aboutLink }}</NuxtLink>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
    </section>
  </div>
</template>

<style scoped>
.exchange { padding-bottom: var(--s7); }
.exchange p { line-height: 1.7; }
.top h1 { margin: 14px 0 10px; }
.top-lead { max-width: 46em; margin: 0 0 20px; }
.tag { max-width: 100%; white-space: normal; }
.jump, .jump:hover { background: var(--veil); color: var(--text); }
.art { position: absolute; top: 26px; right: 30px; width: 170px; }
.h-block { margin: 0 0 10px; font-size: var(--text-block); }
.sub { margin: 0 0 12px; color: var(--on-block); font-size: 1rem; font-weight: 600; }
.anchor { scroll-margin-top: calc(var(--header-h) + 20px); }

.package { display: flex; flex-direction: column; min-height: 226px; }
.price { margin: 12px 0 8px; font-size: clamp(1.625rem, 1.2rem + 1.4vw, 2.25rem); font-weight: 700; line-height: 1.2; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; white-space: nowrap; }
.visa { align-self: flex-start; margin-top: auto; }
.package .blk-note { margin-bottom: 16px; }
.after { margin: 14px 0 0; color: var(--on-block); font-size: var(--text-sm); }

.problem { display: flex; gap: 16px; }
.problem h4 { margin: 0 0 6px; font-size: 1rem; }
.problem p { margin: 0; color: var(--on-block); }
.num { display: grid; place-items: center; flex: none; width: 34px; height: 34px; border-radius: 12px; background: var(--ink); color: var(--text-inverse); font-weight: 700; }

.split { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-top: 14px; }
.split p { margin: 0; }
.ticks .row { align-items: flex-start; }
.ticks :deep(.icon) { margin-top: 3px; color: var(--success); }

.process { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px; margin: 0 0 14px; padding: 0; list-style: none; }
.process .step { display: block; font-weight: 700; line-height: 1.1; }
.process h3 { margin: 12px 0 6px; font-size: 1rem; line-height: 1.45; }
.process p { margin: 0; color: var(--on-block); font-size: var(--text-sm); }

.boundary ul { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 32px; margin: 0; padding-left: 1.2em; color: var(--on-block); font-size: var(--text-sm); line-height: 1.7; }

.service { display: flex; flex-direction: column; }
.service p { margin: 0; }
.service .service-price { margin: 8px 0 10px; font-weight: 700; line-height: 1.2; }
.service .deliv { margin-top: auto; padding-top: 14px; }

.contact { display: flex; align-items: center; gap: 24px; margin-top: 28px; }
.qr { flex: none; padding: 6px; border-radius: 16px; background: var(--qr-bg); }
.contact-copy { min-width: 0; }
.contact-copy p { margin: 0 0 8px; }
.line { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; }
.id { color: var(--text); font-weight: 700; overflow-wrap: anywhere; }
.about-link { display: inline-flex; align-items: center; min-height: 44px; color: var(--text); text-decoration: underline; text-underline-offset: 3px; }

@media (max-width: 1100px) {
  .process { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .process li:last-child { grid-column: 1 / -1; }
  .top-lead { max-width: none; }
  .art { display: none; }
}
@media (max-width: 960px) {
  .services { grid-template-columns: minmax(0, 1fr); }
  .split { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 700px) {
  .process, .boundary ul { grid-template-columns: minmax(0, 1fr); }
  .packages { grid-template-columns: minmax(0, 1fr); }
  .package { min-height: 0; }
  .contact { align-items: flex-start; flex-direction: column; gap: 16px; }
}
</style>
