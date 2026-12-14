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
    <header class="exchange-hero">
      <div class="hero-copy">
        <h1>{{ $t('exchange.title') }}</h1>
        <p class="lead">{{ c.lead }}</p>
        <nav class="hero-nav" :aria-label="$t('exchange.title')">
          <a href="#packages" class="jump-link">{{ c.packagesTitle }}</a>
          <a href="#process" class="jump-link">{{ c.processTitle }}</a>
          <a href="#other-services" class="jump-link">{{ c.otherServicesTitle }}</a>
          <a href="#contact" class="jump-link">{{ c.contactTitle }}</a>
        </nav>
        <p class="tiny muted hero-tag">{{ c.paidTag }}</p>
      </div>

      <section class="card official-panel" aria-labelledby="official-title">
        <h2 id="official-title">{{ c.officialTitle }}</h2>
        <p class="small muted">{{ c.officialLead }}</p>
        <div class="official-links">
          <NuxtLink to="/guides?category=exchange" class="official-link">
            <span>{{ c.officialGuides }}</span>
            <span class="arrow" aria-hidden="true">→</span>
          </NuxtLink>
          <NuxtLink to="/mamo" class="official-link">
            <span>{{ c.officialPosts }}</span>
            <span class="arrow" aria-hidden="true">→</span>
          </NuxtLink>
        </div>
      </section>
    </header>

    <section class="block" aria-labelledby="paid-title">
      <div class="section-head">
        <div>
          <h2 id="paid-title">{{ c.paidTitle }}</h2>
          <p class="small muted">{{ c.paidTag }}</p>
        </div>
      </div>

      <h3 class="sub-heading">{{ c.problemsTitle }}</h3>
      <div class="problems">
        <article v-for="p in c.problems" :key="p.title" class="card problem">
          <h4>{{ p.title }}</h4>
          <p class="small muted">{{ p.body }}</p>
        </article>
      </div>
    </section>

    <section id="packages" class="block" aria-labelledby="packages-title">
      <div class="section-head">
        <h2 id="packages-title">{{ c.packagesTitle }}</h2>
      </div>
      <div class="package-grid">
        <article
          v-for="row in c.packages"
          :key="row.name"
          class="card package-card"
          :class="{ 'package-card--full': row.price !== '¥500' }"
        >
          <div class="package-top">
            <h3>{{ row.name }}</h3>
            <span class="visa-line tiny muted">{{ c.packageHead.visa }}：{{ row.visa }}</span>
          </div>
          <p class="package-price mono">{{ row.price }}</p>
          <p class="small muted package-desc">{{ row.forWhom }}</p>
        </article>
      </div>
      <p class="tiny muted note-strip">{{ c.packagesNote }}</p>
    </section>

    <section class="block detail-split" aria-labelledby="included-title">
      <div class="card panel">
        <h2 id="included-title">{{ c.includedTitle }}</h2>
        <ul class="small included">
          <li v-for="item in c.included" :key="item">{{ item }}</li>
        </ul>
      </div>
      <div class="detail-side">
        <div class="card panel">
          <h2>{{ c.trackingTitle }}</h2>
          <p class="small muted">{{ c.tracking }}</p>
        </div>
        <div class="card panel">
          <h2>{{ c.prepareTitle }}</h2>
          <p class="small muted">{{ c.prepare }}</p>
        </div>
      </div>
    </section>

    <section id="process" class="block" aria-labelledby="process-title">
      <h2 id="process-title">{{ c.processTitle }}</h2>
      <ol class="process">
        <li v-for="step in c.process" :key="step.step" class="card process-step">
          <span class="process-num mono">{{ step.step }}</span>
          <h3>{{ step.title }}</h3>
          <p class="small muted">{{ step.body }}</p>
        </li>
      </ol>
    </section>

    <section class="card panel boundary-panel" aria-labelledby="boundary-title">
      <h2 id="boundary-title">{{ c.boundaryTitle }}</h2>
      <ul class="small muted boundary-list">
        <li v-for="item in c.boundary" :key="item">{{ item }}</li>
      </ul>
    </section>

    <section id="other-services" class="block" aria-labelledby="other-services-title">
      <div class="section-head">
        <div>
          <h2 id="other-services-title">{{ c.otherServicesTitle }}</h2>
          <p class="small muted">{{ c.otherServicesLead }}</p>
        </div>
      </div>
      <div class="service-grid">
        <article v-for="svc in c.otherServices" :key="svc.name" class="card service-item">
          <div class="service-head">
            <h3>{{ svc.name }}</h3>
            <span class="service-price mono">{{ svc.price }}</span>
          </div>
          <p class="small">{{ svc.summary }}</p>
          <p class="tiny muted service-deliv">{{ svc.deliverables }}</p>
        </article>
      </div>
      <p class="tiny muted note-strip">{{ c.otherServicesNote }}</p>
    </section>

    <section id="contact" class="card panel contact-panel" aria-labelledby="contact-title">
      <div class="contact-main">
        <img src="/img/mamo/qr-wechat.png" :alt="$t('mamo.groupQrAlt')" class="qr" width="116" height="116" loading="lazy">
        <div class="contact-copy">
          <h2 id="contact-title">{{ c.contactTitle }}</h2>
          <p class="small muted">{{ c.contactLead }}</p>
          <p class="id small">
            <span class="muted">{{ $t('mamo.wechatIdLabel') }}</span>
            <span class="mono">{{ MAMO_ACCOUNT.wechatId }}</span>
            <button type="button" class="copy" @click="copyWechat">{{ copied ? $t('mamo.copied') : $t('mamo.copy') }}</button>
          </p>
        </div>
      </div>
      <div class="contact-meta small">
        <div class="contact-meta-row">
          <span class="tiny muted">{{ c.emailLabel }}</span>
          <a :href="`mailto:${EXCHANGE_EMAIL}`" class="mono">{{ EXCHANGE_EMAIL }}</a>
        </div>
        <NuxtLink to="/about" class="about-card-link">
          <span>{{ c.aboutLink }}</span>
          <span aria-hidden="true">→</span>
        </NuxtLink>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
    </section>
  </div>
</template>

<style scoped>
.exchange { padding-bottom: var(--s7); }

.exchange-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.85fr);
  gap: var(--s6);
  align-items: center;
  padding: var(--s6);
  border: 1px solid var(--border);
  border-radius: 16px;
  background: linear-gradient(135deg, var(--blue-50), var(--surface) 72%);
  margin-bottom: var(--s6);
}
.hero-copy h1 { margin: 0 0 var(--s3); }
.lead { margin: 0 0 var(--s4); max-width: 62ch; color: var(--muted); line-height: 1.7; }
.hero-nav {
  display: flex;
  flex-wrap: wrap;
  gap: var(--s2);
  margin-bottom: var(--s3);
}
.jump-link {
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 0 var(--s3);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  background: var(--surface);
  color: var(--text);
  font-size: var(--text-xs);
  font-weight: 500;
  transition: border-color 0.16s var(--ease-out), color 0.16s var(--ease-out), background-color 0.16s var(--ease-out);
}
.jump-link:hover {
  border-color: var(--brand);
  background: var(--blue-50);
  color: var(--brand-700);
  text-decoration: none;
}
.hero-tag { margin: 0; }

.official-panel { padding: var(--s5); }
.official-panel h2 { margin: 0 0 var(--s2); font-size: 1.15rem; }
.official-panel p { margin: 0 0 var(--s4); line-height: 1.6; }
.official-links { display: grid; gap: var(--s2); }
.official-link {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--s3);
  padding: var(--s3) var(--s4);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface-2);
  color: var(--text);
  font-size: var(--text-sm);
  font-weight: 600;
  transition: border-color 0.16s var(--ease-out), background-color 0.16s var(--ease-out), color 0.16s var(--ease-out);
}
.official-link:hover {
  border-color: var(--brand);
  background: var(--blue-50);
  color: var(--brand-700);
  text-decoration: none;
}

.block { margin-bottom: var(--s6); scroll-margin-top: calc(var(--header-h) + 20px); }
.section-head { margin-bottom: var(--s4); }
.section-head h2 { margin: 0 0 var(--s1); }
.section-head p { margin: 0; }
.sub-heading { margin: 0 0 var(--s3); font-size: 1rem; color: var(--muted); font-weight: 600; }

.problems {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--s4);
}
.problem {
  padding: var(--s5);
  border-top: 3px solid var(--brand);
}
.problem h4 { margin: 0 0 var(--s2); font-size: var(--text-body); }
.problem p { margin: 0; line-height: 1.65; }

.package-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--s4);
}
.package-card {
  display: flex;
  flex-direction: column;
  gap: var(--s3);
  padding: var(--s5);
  transition: border-color 0.16s var(--ease-out), box-shadow 0.16s var(--ease-out), transform 0.16s var(--ease-out);
}
.package-card--full { border-color: var(--blue-100); }
.package-card:hover {
  border-color: var(--brand);
  box-shadow: var(--shadow);
  transform: translateY(-2px);
}
.package-top { display: grid; gap: var(--s1); }
.package-top h3 { margin: 0; font-size: 1.05rem; }
.package-price {
  margin: 0;
  font-size: 1.65rem;
  font-weight: 700;
  line-height: 1.15;
  color: var(--navy);
}
.package-desc { margin: 0; line-height: 1.6; }

.note-strip {
  margin: var(--s4) 0 0;
  padding: var(--s3) var(--s4);
  border-left: 3px solid var(--brand);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  background: var(--surface-2);
  line-height: 1.65;
}

.detail-split {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: var(--s4);
  align-items: stretch;
}
.detail-side { display: grid; gap: var(--s4); }
.panel { padding: var(--s5); }
.panel h2 { margin: 0 0 var(--s3); font-size: 1.15rem; }
.panel p:last-child { margin-bottom: 0; }
.included {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: var(--s3);
}
.included li {
  padding-bottom: var(--s3);
  border-bottom: 1px solid var(--border);
  line-height: 1.65;
}
.included li:last-child { padding-bottom: 0; border-bottom: 0; }

.process {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: var(--s3);
}
.process-step {
  display: flex;
  flex-direction: column;
  gap: var(--s2);
  padding: var(--s4);
  background: var(--surface);
}
.process-num {
  display: inline-grid;
  place-items: center;
  width: 2.2em;
  height: 2.2em;
  border-radius: var(--radius-pill);
  background: var(--blue-50);
  color: var(--brand-700);
  font-size: var(--text-xs);
  font-weight: 700;
}
.process-step h3 { margin: 0; font-size: var(--text-body); }
.process-step p { margin: 0; line-height: 1.6; }

.boundary-panel {
  background: var(--surface-2);
  margin-bottom: var(--s6);
}
.boundary-list {
  margin: 0;
  padding-left: 1.25em;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--s3) var(--s5);
  line-height: 1.65;
}

.service-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--s4);
}
.service-item {
  padding: var(--s5);
  display: flex;
  flex-direction: column;
  gap: var(--s3);
  transition: border-color 0.16s var(--ease-out), box-shadow 0.16s var(--ease-out);
}
.service-item:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow);
}
.service-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--s3);
}
.service-head h3 { margin: 0; font-size: 1.02rem; }
.service-price {
  font-size: 1.15rem;
  font-weight: 700;
  color: var(--brand-700);
  white-space: nowrap;
}
.service-item p { margin: 0; line-height: 1.65; }
.service-deliv { margin-top: auto !important; padding-top: var(--s3); border-top: 1px solid var(--border); }

.contact-panel {
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(260px, 0.7fr);
  gap: var(--s5);
  align-items: center;
  background: linear-gradient(135deg, var(--surface), var(--blue-50));
}
.contact-main { display: flex; gap: var(--s4); align-items: center; }
.contact-copy h2 { margin: 0 0 var(--s1); font-size: 1.2rem; }
.contact-copy p { margin: 0 0 var(--s2); line-height: 1.6; }
.contact-copy p:last-child { margin-bottom: 0; }
.qr {
  flex: none;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 5px;
  background: var(--qr-bg);
}
.id { display: flex; gap: var(--s2); align-items: center; flex-wrap: wrap; }
.copy {
  min-height: 32px;
  padding: 0 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--text);
  font-size: var(--text-xs);
  cursor: pointer;
}
.copy:focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }
.contact-meta {
  display: grid;
  gap: var(--s3);
  padding-left: var(--s5);
  border-left: 1px solid var(--border);
}
.contact-meta-row { display: grid; gap: 4px; }
.about-card-link {
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--s2);
  padding: var(--s3) var(--s4);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--brand-700);
  font-weight: 600;
}
.about-card-link:hover { border-color: var(--brand); text-decoration: none; }

@media (max-width: 1080px) {
  .problems, .package-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .process { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 900px) {
  .exchange-hero, .detail-split, .contact-panel { grid-template-columns: 1fr; }
  .contact-meta { padding-left: 0; padding-top: var(--s4); border-left: 0; border-top: 1px solid var(--border); }
  .service-grid, .boundary-list { grid-template-columns: 1fr; }
}
@media (max-width: 600px) {
  .exchange-hero { padding: var(--s4); }
  .problems, .package-grid, .process { grid-template-columns: 1fr; }
  .contact-main { flex-direction: column; align-items: flex-start; }
}
</style>
