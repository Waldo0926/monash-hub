<script setup lang="ts">
import { MONASH_SYSTEMS } from '~/data/systems'

const { pick } = useSiteTools()
const { siteOperator, icpNumber } = useSiteMode()
const { locale } = useLocale()
const { $t } = useNuxtApp()
const zh = computed(() => locale.value === 'zh')

const everyday = computed(() => pick('units', 'plan', 'marks', 'dates'))
const more = computed(() => [
  ...pick('mamo'),
  { to: '/mamo#follow', label: $t('mamo.accountTitle') },
  { to: '/tools', label: $t('tools.group.free') },
  ...pick('exchange', 'about'),
  { to: '/privacy', label: $t('footer.privacy') }
])
const official = computed(() => [
  { to: 'https://handbook.monash.edu', label: $t('footer.handbookLink') },
  { to: 'https://www.monash.edu.my/student-services', label: $t('footer.monashMalaysia') },
  { to: 'https://www.monash.edu/students', label: $t('footer.monashStudents') }
])

const standalone = ref(true)
onMounted(() => { standalone.value = isStandalone() })
</script>

<template>
  <footer class="footer">
    <div class="container">
      <div class="cols">
        <div class="about">
          <NuxtLink to="/" class="brand">
            <AppLogo :size="30" tone="onLight" />
            Monash Hub
          </NuxtLink>
          <p>{{ $t('footer.disclaimer') }}</p>
          <p v-if="siteOperator">
            {{ zh ? '运营主体：' : 'Operator: ' }}<NuxtLink to="/about">{{ siteOperator }}</NuxtLink><br>
            {{ zh ? '业务咨询：' : 'Enquiries: ' }}<a href="mailto:XCTadmissions@outlook.com">XCTadmissions@outlook.com</a>
          </p>
          <!-- Always here, for anyone who closed the hint at the top of the page.
               Not shown inside the installed app, where it has nothing to do. -->
          <ClientOnly>
            <details v-if="!standalone" class="install">
              <summary>{{ $t('pwa.footerTitle') }}</summary>
              <InstallSteps />
            </details>
          </ClientOnly>
        </div>

        <nav class="col" aria-labelledby="footer-everyday">
          <h2 id="footer-everyday">{{ $t('footer.everyday') }}</h2>
          <NuxtLink v-for="link in everyday" :key="link.to" :to="link.to">{{ link.label }}</NuxtLink>
        </nav>
        <nav class="col" aria-labelledby="footer-more">
          <h2 id="footer-more">{{ $t('footer.more') }}</h2>
          <NuxtLink v-for="link in more" :key="link.to" :to="link.to">{{ link.label }}</NuxtLink>
        </nav>
        <nav class="col" aria-labelledby="footer-official">
          <h2 id="footer-official">{{ $t('footer.official') }}</h2>
          <a v-for="link in official" :key="link.to" :href="link.to" rel="noopener external" target="_blank">{{ link.label }}</a>
        </nav>
      </div>

      <!-- On every page, so nobody has to go back to the home page to find Moodle. -->
      <nav class="systems" :aria-label="$t('home.systems')">
        <b>{{ $t('home.systems') }}</b>
        <a v-for="system in MONASH_SYSTEMS" :key="system.url" :href="system.url" rel="noopener external" target="_blank">{{ system.label ? (zh ? system.label.zh : system.label.en) : system.name }}</a>
      </nav>

      <div class="bottom">
        <span>{{ $t('footer.copyright') }}</span>
        <a v-if="icpNumber" href="https://beian.miit.gov.cn/" rel="noopener external" target="_blank">{{ icpNumber }}</a>
        <span>{{ $t('footer.conceptBy') }} <a href="https://github.com/Laceyxinx" rel="noopener external" target="_blank">@Laceyxinx</a></span>
        <span>{{ $t('footer.builtMaintainedBy') }} <a href="https://github.com/Waldo0926" rel="noopener external" target="_blank">@Waldo0926</a></span>
        <a :href="zh ? 'https://docs.sxwen.com/zh-cn/' : 'https://docs.sxwen.com/'" rel="noopener external" target="_blank">
          {{ zh ? 'Monash免费开源工具' : 'Monash open-source tools' }}
        </a>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  padding: 34px 0 calc(28px + var(--tabbar-h));
  background: var(--footer-bg);
  color: var(--on-block);
  font-size: var(--text-sm);
}
.cols { display: grid; grid-template-columns: minmax(0, 1.8fr) repeat(2, minmax(0, 1fr)) minmax(max-content, 1fr); gap: var(--s5) var(--s6); }
.brand { display: inline-flex; align-items: center; gap: 9px; color: var(--text); font-size: 1.0625rem; font-weight: 700; }
.brand:hover { text-decoration: none; }
.about p { max-width: 27em; margin: var(--s3) 0 0; line-height: 1.7; }
.about p a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
.install { margin-top: var(--s2); }
.install summary { display: inline-flex; align-items: center; min-height: 44px; color: var(--text); font-weight: 600; cursor: pointer; }
.col { display: flex; flex-direction: column; align-items: flex-start; }
.col h2 { margin: 0 0 var(--s1); font-size: var(--text-sm); letter-spacing: 0; }
.col a { display: flex; align-items: center; min-height: 34px; color: var(--on-block); }
.col a:hover, .bottom a:hover { color: var(--brand); }
.systems { display: flex; flex-wrap: wrap; align-items: center; gap: 0 var(--s5); margin-top: var(--s4); }
.systems b { color: var(--text); }
.systems a { display: inline-flex; align-items: center; min-height: 34px; color: var(--on-block); }
.systems a:hover { color: var(--brand); }
.bottom {
  display: flex;
  flex-wrap: wrap;
  gap: var(--s1) var(--s5);
  margin-top: var(--s4);
  padding-top: var(--s4);
  border-top: 1px solid var(--border-strong);
  color: var(--muted);
}
.bottom a { color: inherit; }

@media (max-width: 760px) {
  .cols { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .col:last-child { grid-column: 1 / -1; }
  .about { grid-column: 1 / -1; }
  .systems b { width: 100%; }
}
@media (pointer: coarse) {
  .col a, .systems a { min-height: 44px; }
  .bottom { row-gap: var(--s2); }
}
</style>
