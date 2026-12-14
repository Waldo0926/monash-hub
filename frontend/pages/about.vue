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
  <div class="container narrow about-page">
    <h1>{{ c.title }}</h1>
    <p class="lead">{{ c.lead }}</p>

    <section class="card section" aria-labelledby="entity-title">
      <h2 id="entity-title">{{ c.entityTitle }}</h2>
      <dl class="entity-list">
        <div v-for="row in c.entityRows" :key="row.label" class="entity-row">
          <dt class="small muted">{{ row.label }}</dt>
          <dd class="small">{{ row.value }}</dd>
        </div>
      </dl>
    </section>

    <section class="card section" aria-labelledby="intro-title">
      <h2 id="intro-title">{{ c.introTitle }}</h2>
      <p v-for="para in c.introParagraphs" :key="para" class="small para">{{ para }}</p>
    </section>

    <section class="card section" aria-labelledby="scope-title">
      <h2 id="scope-title">{{ c.scopeTitle }}</h2>
      <div class="scope-grid">
        <div v-for="item in visibleScopes" :key="item.name" class="scope-item">
          <h3>{{ item.name }}</h3>
          <p class="small muted">{{ item.desc }}</p>
          <NuxtLink v-if="item.to" :to="item.to" class="scope-link small">
            {{ item.linkText }} →
          </NuxtLink>
        </div>
      </div>
    </section>

    <section class="card section" aria-labelledby="disclaimer-title">
      <h2 id="disclaimer-title">{{ c.disclaimerTitle }}</h2>
      <ul class="small list">
        <li v-for="item in c.disclaimerItems" :key="item">{{ item }}</li>
      </ul>
    </section>

    <section class="card section" aria-labelledby="isolation-title">
      <h2 id="isolation-title">{{ c.isolationTitle }}</h2>
      <p class="small muted">{{ c.isolationLead }}</p>
      <ul class="small list">
        <li v-for="item in c.isolationItems" :key="item">{{ item }}</li>
      </ul>
    </section>

    <section class="card section" aria-labelledby="about-contact-title">
      <h2 id="about-contact-title">{{ c.contactTitle }}</h2>
      <p class="small">{{ c.contactLead }}</p>
      <div class="qr-grid">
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
      </div>
      <div class="email-rows small">
        <p>
          <span class="muted">{{ c.emailBusinessLabel }}：</span>
          <a href="mailto:XCTadmissions@outlook.com" class="mono">XCTadmissions@outlook.com</a>
        </p>
        <p>
          <span class="muted">{{ c.emailTechLabel }}：</span>
          <a href="mailto:wensx0926@gmail.com" class="mono">wensx0926@gmail.com</a>
        </p>
      </div>
      <span class="visually-hidden" aria-live="polite">{{ copied ? $t('mamo.copied') : '' }}</span>
    </section>
  </div>
</template>

<style scoped>
.narrow { max-width: 860px; }
.lead { color: var(--muted); margin-bottom: var(--s5); line-height: 1.7; }
.section { padding: var(--s5); margin-bottom: var(--s5); }
.section h2 { margin-top: 0; margin-bottom: var(--s3); }
.para { margin: 0 0 var(--s3); line-height: 1.75; }
.para:last-child { margin-bottom: 0; }
.entity-list { margin: 0; display: grid; gap: var(--s2); }
.entity-row {
  display: grid;
  grid-template-columns: 11em minmax(0, 1fr);
  gap: var(--s3);
  padding: var(--s2) 0;
  border-bottom: 1px solid var(--border);
}
.entity-row:last-child { border-bottom: 0; }
.entity-row dt { margin: 0; font-weight: 600; }
.entity-row dd { margin: 0; line-height: 1.65; }
.scope-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--s4);
}
.scope-item {
  display: flex;
  flex-direction: column;
  gap: var(--s2);
  padding: var(--s4);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
}
.scope-item h3 { margin: 0; font-size: var(--text-body); }
.scope-item p { margin: 0; line-height: 1.6; }
.scope-link { margin-top: auto; color: var(--brand); font-weight: 600; }
.list { margin: var(--s2) 0 0; padding-left: 1.25em; display: grid; gap: var(--s2); line-height: 1.7; }
.qr-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--s4);
  margin-top: var(--s3);
}
.qr-card {
  display: flex;
  gap: var(--s3);
  align-items: center;
  padding: var(--s3);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
}
.qr { border-radius: 8px; padding: 4px; background: var(--qr-bg); flex: none; }
.qr-label { margin: 0 0 var(--s1); font-weight: 600; }
.id { display: flex; flex-wrap: wrap; gap: var(--s2); align-items: center; margin: 0; }
.copy {
  min-height: 30px;
  padding: 0 10px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--surface);
  cursor: pointer;
}
.email-rows { margin-top: var(--s4); display: grid; gap: var(--s1); }
.email-rows p { margin: 0; }
@media (max-width: 700px) {
  .entity-row { grid-template-columns: 1fr; gap: 4px; }
  .scope-grid, .qr-grid { grid-template-columns: 1fr; }
}
</style>
