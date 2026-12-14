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
  <div class="container narrow exchange">
    <h1>{{ $t('exchange.title') }}</h1>
    <p class="lead">{{ c.lead }}</p>

    <section class="card section" aria-labelledby="official-title">
      <h2 id="official-title">{{ c.officialTitle }}</h2>
      <p class="small muted">{{ c.officialLead }}</p>
      <ul class="links">
        <li><NuxtLink to="/guides?category=exchange">{{ c.officialGuides }}</NuxtLink></li>
        <li><NuxtLink to="/mamo">{{ c.officialPosts }}</NuxtLink></li>
      </ul>
    </section>

    <section class="card section paid" aria-labelledby="paid-title">
      <h2 id="paid-title">{{ c.paidTitle }}</h2>
      <p class="small muted paid-note">{{ c.paidTag }}</p>

      <h3>{{ c.problemsTitle }}</h3>
      <div class="problems">
        <div v-for="p in c.problems" :key="p.title" class="problem">
          <h4>{{ p.title }}</h4>
          <p class="small">{{ p.body }}</p>
        </div>
      </div>

      <h3>{{ c.packagesTitle }}</h3>
      <div class="scroll-x">
        <table class="packages">
          <thead>
            <tr>
              <th scope="col">{{ c.packageHead.name }}</th>
              <th scope="col">{{ c.packageHead.price }}</th>
              <th scope="col">{{ c.packageHead.visa }}</th>
              <th scope="col">{{ c.packageHead.forWhom }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in c.packages" :key="row.name">
              <th scope="row">{{ row.name }}</th>
              <td class="mono">{{ row.price }}</td>
              <td>{{ row.visa }}</td>
              <td>{{ row.forWhom }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p class="tiny muted">{{ c.packagesNote }}</p>

      <h3>{{ c.includedTitle }}</h3>
      <ul class="small included">
        <li v-for="item in c.included" :key="item">{{ item }}</li>
      </ul>

      <h3>{{ c.processTitle }}</h3>
      <ol class="process">
        <li v-for="step in c.process" :key="step.step" class="process-step">
          <span class="process-num mono">{{ step.step }}</span>
          <div>
            <h4>{{ step.title }}</h4>
            <p class="small muted">{{ step.body }}</p>
          </div>
        </li>
      </ol>

      <h3>{{ c.trackingTitle }}</h3>
      <p class="small">{{ c.tracking }}</p>

      <h3>{{ c.prepareTitle }}</h3>
      <p class="small">{{ c.prepare }}</p>

      <h3>{{ c.boundaryTitle }}</h3>
      <ul class="small muted">
        <li v-for="item in c.boundary" :key="item">{{ item }}</li>
      </ul>
    </section>

    <section class="card section paid" aria-labelledby="other-services-title">
      <h2 id="other-services-title">{{ c.otherServicesTitle }}</h2>
      <p class="small muted paid-note">{{ c.otherServicesLead }}</p>
      <div class="service-grid">
        <div v-for="svc in c.otherServices" :key="svc.name" class="service-item">
          <div class="service-head">
            <h3>{{ svc.name }}</h3>
            <span class="service-price mono">{{ svc.price }}</span>
          </div>
          <p class="small">{{ svc.summary }}</p>
          <p class="tiny muted service-deliv">{{ svc.deliverables }}</p>
        </div>
      </div>
      <p class="tiny muted other-note">{{ c.otherServicesNote }}</p>
    </section>

    <section id="contact" class="card section contact" aria-labelledby="contact-title">
      <h2 id="contact-title">{{ c.contactTitle }}</h2>
      <p class="small">{{ c.contactLead }}</p>
      <div class="contact-row">
        <img src="/img/mamo/qr-wechat.png" :alt="$t('mamo.groupQrAlt')" class="qr" width="112" height="112" loading="lazy">
        <div class="small">
          <p class="id">
            <span class="muted">{{ $t('mamo.wechatIdLabel') }}</span>
            <span class="mono">{{ MAMO_ACCOUNT.wechatId }}</span>
            <button type="button" class="copy" @click="copyWechat">{{ copied ? $t('mamo.copied') : $t('mamo.copy') }}</button>
          </p>
          <p class="id">
            <span class="muted">{{ c.emailLabel }}</span>
            <a :href="`mailto:${EXCHANGE_EMAIL}`" class="mono">{{ EXCHANGE_EMAIL }}</a>
          </p>
          <p class="about-link">
            <NuxtLink to="/about">{{ c.aboutLink }}</NuxtLink>
          </p>
        </div>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
    </section>
  </div>
</template>

<style scoped>
.narrow { max-width: 820px; }
.lead { color: var(--muted); margin-bottom: var(--s5); }
.section { padding: var(--s5); margin-bottom: var(--s5); }
.section h2 { margin-top: 0; }
.section h3 { margin: var(--s5) 0 var(--s2); font-size: 1rem; }
.links { margin: var(--s3) 0 0; padding-left: 1.2em; }
.paid-note { margin: calc(-1 * var(--s2)) 0 var(--s4); }
.problems {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--s4);
}
.problem {
  padding: var(--s4);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
}
.problem h4 { margin: 0 0 var(--s2); font-size: var(--text-body); }
.problem p { margin: 0; line-height: 1.6; }
.packages { width: 100%; border-collapse: collapse; font-size: var(--text-sm); }
.packages th, .packages td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }
.packages thead th { color: var(--muted); font-weight: 600; }
.included { padding-left: 1.2em; }
.process {
  margin: var(--s3) 0 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: var(--s3);
}
.process-step {
  display: grid;
  grid-template-columns: 2.5em minmax(0, 1fr);
  gap: var(--s3);
  align-items: start;
  padding: var(--s3);
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface-2);
}
.process-num {
  display: grid;
  place-items: center;
  width: 2.2em;
  height: 2.2em;
  border-radius: 999px;
  background: var(--blue-50);
  color: var(--brand-700);
  font-size: var(--text-xs);
  font-weight: 700;
}
.process-step h4 { margin: 0 0 4px; font-size: var(--text-body); }
.process-step p { margin: 0; line-height: 1.6; }
.about-link { margin: var(--s2) 0 0; }
.service-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--s4);
}
.service-item {
  padding: var(--s4);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
  display: flex;
  flex-direction: column;
  gap: var(--s2);
}
.service-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--s2);
}
.service-head h3 {
  margin: 0;
  font-size: var(--text-body);
}
.service-price {
  font-weight: 700;
  color: var(--brand-700);
  white-space: nowrap;
}
.service-item p { margin: 0; }
.service-deliv { margin-top: auto !important; padding-top: var(--s1); border-top: 1px solid var(--border); }
.other-note { margin: var(--s4) 0 0; }
.contact-row { display: flex; gap: var(--s4); align-items: center; flex-wrap: wrap; margin-top: var(--s3); }
.qr { border-radius: 8px; padding: 4px; background: var(--qr-bg); }
.id { display: flex; gap: var(--s2); align-items: center; flex-wrap: wrap; margin: 0 0 var(--s2); }
.copy {
  min-height: 32px;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  cursor: pointer;
}
.copy:focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }
@media (max-width: 720px) {
  .service-grid { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .problems { grid-template-columns: 1fr; }
}
</style>
