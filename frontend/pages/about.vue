<script setup lang="ts">
import { COMPANY_INFO } from '~/data/company'
import { MAMO_ACCOUNT } from '~/data/mamo'

const { locale } = useLocale()
const { showConsulting } = useSiteMode()
const { $t } = useNuxtApp()

const c = computed(() => COMPANY_INFO[locale.value === 'zh' ? 'zh' : 'en'])
const visibleScopes = computed(() =>
  c.value.scopeItems.filter(item => !item.requiresConsulting || showConsulting.value)
)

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
    <header class="about-hero">
      <div class="hero-copy">
        <h1>{{ c.title }}</h1>
        <p class="lead">{{ c.lead }}</p>
        <div class="intro-box">
          <h2>{{ c.introTitle }}</h2>
          <p v-for="para in c.introParagraphs" :key="para" class="small muted para">{{ para }}</p>
        </div>
      </div>

      <section class="card entity-card" aria-labelledby="entity-title">
        <h2 id="entity-title">{{ c.entityTitle }}</h2>
        <dl class="entity-list">
          <div v-for="row in c.entityRows" :key="row.label" class="entity-row">
            <dt class="tiny muted">{{ row.label }}</dt>
            <dd class="small">{{ row.value }}</dd>
          </div>
        </dl>
      </section>
    </header>

    <section class="block" aria-labelledby="scope-title">
      <h2 id="scope-title" class="section-heading">{{ c.scopeTitle }}</h2>
      <div class="scope-grid" :class="{ 'scope-grid--even': visibleScopes.length === 4 }">
        <article v-for="item in visibleScopes" :key="item.name" class="card scope-item">
          <h3>{{ item.name }}</h3>
          <p class="small muted">{{ item.desc }}</p>
          <NuxtLink v-if="item.to" :to="item.to" class="scope-link small">
            {{ item.linkText }} →
          </NuxtLink>
        </article>
      </div>
    </section>

    <div class="block compliance-grid">
      <section class="card panel" aria-labelledby="disclaimer-title">
        <h2 id="disclaimer-title">{{ c.disclaimerTitle }}</h2>
        <ul class="small disclaimer-list">
          <li v-for="item in c.disclaimerItems" :key="item">{{ item }}</li>
        </ul>
      </section>

      <section class="card panel" aria-labelledby="isolation-title">
        <h2 id="isolation-title">{{ c.isolationTitle }}</h2>
        <p class="small muted">{{ c.isolationLead }}</p>
        <ul class="small isolation-grid">
          <li v-for="item in c.isolationItems" :key="item">{{ item }}</li>
        </ul>
      </section>
    </div>

    <section class="card panel contact-section" aria-labelledby="about-contact-title">
      <div class="contact-head">
        <h2 id="about-contact-title">{{ c.contactTitle }}</h2>
        <p class="small muted">{{ c.contactLead }}</p>
      </div>
      <div class="contact-grid">
        <div class="qr-card">
          <img src="/img/mamo/qr-wechat.png" :alt="$t('mamo.groupQrAlt')" class="qr" width="112" height="112" loading="lazy">
          <div class="small">
            <p class="qr-label">{{ $t('mamo.groupTitle') }}</p>
            <p class="id">
              <span class="muted">{{ $t('mamo.wechatIdLabel') }}</span>
              <span class="mono">{{ MAMO_ACCOUNT.wechatId }}</span>
              <button type="button" class="copy" @click="copyText(MAMO_ACCOUNT.wechatId)">
                {{ copied === MAMO_ACCOUNT.wechatId ? $t('mamo.copied') : $t('mamo.copy') }}
              </button>
            </p>
          </div>
        </div>

        <div class="qr-card">
          <img src="/img/mamo/qr-official-account.png" :alt="$t('mamo.accountQrAlt')" class="qr" width="112" height="112" loading="lazy">
          <div class="small">
            <p class="qr-label">{{ $t('mamo.accountTitle') }}</p>
            <p class="id">
              <span class="muted">{{ $t('mamo.accountNameLabel') }}</span>
              <span>{{ MAMO_ACCOUNT.name }}</span>
              <button type="button" class="copy" @click="copyText(MAMO_ACCOUNT.name)">
                {{ copied === MAMO_ACCOUNT.name ? $t('mamo.copied') : $t('mamo.copy') }}
              </button>
            </p>
          </div>
        </div>

        <div class="email-card small">
          <div class="email-item">
            <span class="tiny muted">{{ c.emailBusinessLabel }}</span>
            <a href="mailto:XCTadmissions@outlook.com" class="mono">XCTadmissions@outlook.com</a>
          </div>
          <div class="email-item">
            <span class="tiny muted">{{ c.emailTechLabel }}</span>
            <a href="mailto:wensx0926@gmail.com" class="mono">wensx0926@gmail.com</a>
          </div>
          <div class="email-links">
            <NuxtLink v-if="showConsulting" to="/exchange">{{ $t('nav.exchange') }} →</NuxtLink>
            <NuxtLink to="/privacy">{{ $t('footer.privacy') }} →</NuxtLink>
          </div>
        </div>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
    </section>
  </div>
</template>

<style scoped>
.about-page { padding-bottom: var(--s7); }

.about-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
  gap: var(--s6);
  align-items: start;
  padding: var(--s6);
  border: 1px solid var(--border);
  border-radius: 16px;
  background: linear-gradient(135deg, var(--blue-50), var(--surface) 74%);
  margin-bottom: var(--s6);
}
.hero-copy h1 { margin: 0 0 var(--s3); }
.lead { margin: 0 0 var(--s5); color: var(--muted); line-height: 1.7; }
.intro-box { padding-top: var(--s4); border-top: 1px solid var(--border); }
.intro-box h2 { margin: 0 0 var(--s2); font-size: 1.08rem; }
.para { margin: 0 0 var(--s3); line-height: 1.7; }
.para:last-child { margin-bottom: 0; }

.entity-card { padding: var(--s5); }
.entity-card h2 { margin: 0 0 var(--s3); font-size: 1.15rem; }
.entity-list { margin: 0; display: grid; }
.entity-row {
  display: grid;
  grid-template-columns: 9.5em minmax(0, 1fr);
  gap: var(--s3);
  padding: 10px 0;
  border-bottom: 1px solid var(--border);
  align-items: baseline;
}
.entity-row:last-child { border-bottom: 0; padding-bottom: 0; }
.entity-row dt { margin: 0; font-weight: 600; }
.entity-row dd { margin: 0; line-height: 1.6; overflow-wrap: anywhere; }

.block { margin-bottom: var(--s6); }
.section-heading { margin: 0 0 var(--s4); }

.scope-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: var(--s4);
}
.scope-item {
  grid-column: span 2;
  display: flex;
  flex-direction: column;
  gap: var(--s2);
  padding: var(--s5);
  transition: border-color 0.16s var(--ease-out), box-shadow 0.16s var(--ease-out), transform 0.16s var(--ease-out);
}
.scope-grid:not(.scope-grid--even) .scope-item:nth-child(4),
.scope-grid:not(.scope-grid--even) .scope-item:nth-child(5),
.scope-grid--even .scope-item {
  grid-column: span 3;
}
.scope-item:hover {
  border-color: var(--brand);
  box-shadow: var(--shadow);
  transform: translateY(-2px);
}
.scope-item h3 { margin: 0; font-size: 1.02rem; }
.scope-item p { margin: 0; line-height: 1.65; }
.scope-link { margin-top: auto; padding-top: var(--s2); color: var(--brand-700); font-weight: 600; }

.compliance-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--s4);
}
.panel { padding: var(--s5); }
.panel h2 { margin: 0 0 var(--s3); font-size: 1.15rem; }

.disclaimer-list {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: var(--s3);
}
.disclaimer-list li {
  padding-bottom: var(--s3);
  border-bottom: 1px solid var(--border);
  line-height: 1.7;
}
.disclaimer-list li:last-child { padding-bottom: 0; border-bottom: 0; }

.isolation-grid {
  margin: var(--s3) 0 0;
  padding: 0;
  list-style: none;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--s2);
}
.isolation-grid li {
  padding: var(--s3);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface-2);
  line-height: 1.55;
}

.contact-section { margin-bottom: 0; }
.contact-head { margin-bottom: var(--s4); }
.contact-head p { margin: 0; }
.contact-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--s4);
}
.qr-card, .email-card {
  padding: var(--s4);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
}
.qr-card { display: flex; gap: var(--s3); align-items: center; }
.qr { border-radius: 8px; padding: 4px; background: var(--qr-bg); flex: none; }
.qr-label { margin: 0 0 var(--s1); font-weight: 600; }
.id { display: flex; flex-wrap: wrap; gap: var(--s2); align-items: center; margin: 0; }
.copy {
  min-height: 30px;
  padding: 0 10px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--text);
  font-size: var(--text-xs);
  cursor: pointer;
}
.email-card { display: flex; flex-direction: column; justify-content: center; gap: var(--s3); }
.email-item { display: grid; gap: 2px; }
.email-item a { font-weight: 600; overflow-wrap: anywhere; }
.email-links { display: flex; flex-wrap: wrap; gap: var(--s4); padding-top: var(--s2); border-top: 1px solid var(--border); font-weight: 600; }

@media (max-width: 1020px) {
  .about-hero, .compliance-grid, .contact-grid { grid-template-columns: 1fr; }
  .scope-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .scope-item,
  .scope-grid:not(.scope-grid--even) .scope-item:nth-child(4),
  .scope-grid:not(.scope-grid--even) .scope-item:nth-child(5),
  .scope-grid--even .scope-item {
    grid-column: span 1;
  }
  .scope-grid:not(.scope-grid--even) .scope-item:last-child { grid-column: 1 / -1; }
}
@media (max-width: 640px) {
  .about-hero { padding: var(--s4); }
  .entity-row { grid-template-columns: 1fr; gap: 4px; }
  .scope-grid, .isolation-grid { grid-template-columns: 1fr; }
  .scope-grid:not(.scope-grid--even) .scope-item:last-child { grid-column: auto; }
}
</style>
