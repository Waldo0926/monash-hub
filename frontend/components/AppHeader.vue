<script setup lang="ts">
import { OPEN_ASSISTANT } from '~/utils/assistant'

const OPEN_PALETTE = 'monashhub:open-command-palette'

// A missing avatar file must not leave a broken-image icon in the header. It
// falls back to the initial.
const avatarBroken = ref(false)
const { cnReadonly } = useSiteMode()
const { user, restore, signOut } = useAuth()
const { unread, start, stop } = useNotifications()
const { resolved: resolvedTheme, toggleTheme } = useTheme()
const route = useRoute()
const { $t } = useNuxtApp()
const { locale } = useLocale()
const { groups, pick } = useSiteTools()

const zh = computed(() => locale.value === 'zh')

// People come here to look something up, so the tools they use most are one
// click from every page and the rest are in the menu beside them.
const links = computed(() => pick('units', 'courses', 'plan', 'marks', 'school', 'dates', 'guides', 'parents'))
const inMenuOnly = computed(() => {
  const shown = new Set(links.value.map(link => link.to))
  return groups.value.some(group => group.items.some(item => !shown.has(item.to) && isUnder(route.path, item.to)))
})

onMounted(async () => {
  if (cnReadonly.value) return
  await restore()
  start()
})
onBeforeUnmount(stop)

const menuOpen = ref(false)
const menuRoot = ref<HTMLElement | null>(null)
const menuButton = ref<HTMLButtonElement | null>(null)
function closeOnOutside(event: MouseEvent) {
  if (menuOpen.value && !menuRoot.value?.contains(event.target as Node)) menuOpen.value = false
}
function closeMenu() {
  if (!menuOpen.value) return
  menuOpen.value = false
  menuButton.value?.focus()
}
watch(() => route.fullPath, () => { menuOpen.value = false })
onMounted(() => document.addEventListener('click', closeOnOutside))
onBeforeUnmount(() => document.removeEventListener('click', closeOnOutside))

// Shown in the avatar circle when there is no picture. Array.from keeps a
// Chinese or emoji first character whole.
const initial = computed(() => (Array.from(user.value?.nickname?.trim() || '')[0] ?? '?').toUpperCase())

const openPalette = () => window.dispatchEvent(new Event(OPEN_PALETTE))
const openAssistant = () => window.dispatchEvent(new Event(OPEN_ASSISTANT))
const themeLabel = computed(() => resolvedTheme.value === 'dark'
  ? (zh.value ? '切换到浅色模式' : 'Switch to light mode')
  : (zh.value ? '切换到深色模式' : 'Switch to dark mode'))
</script>

<template>
  <header class="header">
    <div class="inner" :class="{ 'inner--user': user }">
      <NuxtLink to="/" class="brand" aria-label="Monash Hub">
        <AppLogo :size="30" tone="onLight" />
        <span>Monash Hub</span>
      </NuxtLink>

      <nav class="nav" :aria-label="$t('nav.mainLabel')">
        <NuxtLink
          v-for="link in links"
          :key="link.to"
          :to="link.to"
          class="nav-link press"
          :class="{ on: isUnder(route.path, link.to), 'nav-link--parents': link.key === 'parents' }"
          :aria-current="route.path === link.to ? 'page' : undefined"
        >
          {{ link.label }}
        </NuxtLink>
        <div ref="menuRoot" class="menu" @keydown.esc="closeMenu">
          <button
            ref="menuButton"
            type="button"
            class="nav-link nav-link--all press"
            :class="{ on: inMenuOnly }"
            :aria-expanded="menuOpen"
            aria-controls="all-tools"
            @click="menuOpen = !menuOpen"
          >
            <PlanIcon name="grid" :size="16" />
            {{ $t('tools.all') }}
            <PlanIcon name="chevron-down" :size="15" />
          </button>
          <!-- Always in the page, so the links are there for search engines too. -->
          <div v-show="menuOpen" id="all-tools" class="menu-panel"><ToolGroups /></div>
        </div>
      </nav>

      <div class="utility">
        <button type="button" class="util press" :aria-label="zh ? '快捷搜索（Command+K）' : 'Quick search (Cmd+K)'" @click="openPalette">
          <PlanIcon name="search" :size="18" />
          <span class="util-text">{{ $t('nav.search') }}</span>
        </button>
        <button v-if="!cnReadonly" type="button" class="util press" :aria-label="$t('assistant.open')" @click="openAssistant">
          <PlanIcon name="chat" :size="18" />
          <span class="util-text">{{ $t('assistant.fab') }}</span>
        </button>
        <ClientOnly>
          <button type="button" class="util press" :aria-label="themeLabel" :title="themeLabel" @click="toggleTheme">
            <PlanIcon :name="resolvedTheme === 'dark' ? 'sun' : 'moon'" :size="18" />
          </button>
          <template #fallback><span class="util" aria-hidden="true" /></template>
        </ClientOnly>
        <LanguageSwitcher />
        <template v-if="!cnReadonly">
          <template v-if="user">
            <NuxtLink to="/notifications" class="util press bell" :aria-label="$t('nav.notifications')">
              <PlanIcon name="bell" :size="18" />
              <span v-if="unread > 0" class="dot">{{ unread > 99 ? '99+' : unread }}</span>
            </NuxtLink>
            <NuxtLink to="/profile" class="me press" :aria-label="user.nickname" :title="user.nickname">
              <img v-if="user.avatar_url && !avatarBroken" :src="user.avatar_url" alt="" @error="avatarBroken = true">
              <span v-else aria-hidden="true">{{ initial }}</span>
            </NuxtLink>
            <button type="button" class="util press sign-out" :aria-label="$t('nav.signOut')" :title="$t('nav.signOut')" @click="signOut">
              <PlanIcon name="logout" :size="18" />
            </button>
          </template>
          <NuxtLink v-else to="/login" class="util util--strong press">{{ $t('nav.signIn') }}</NuxtLink>
        </template>
      </div>
    </div>
  </header>
</template>

<style scoped>
.header {
  position: sticky;
  top: 0;
  z-index: 20;
  padding-inline: env(safe-area-inset-left) env(safe-area-inset-right);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.inner {
  display: flex;
  align-items: center;
  gap: var(--s1);
  min-height: var(--header-h);
  max-width: calc(var(--container) + 80px);
  margin: 0 auto;
  padding: 0 clamp(14px, 2.2vw, 28px);
}
.brand {
  display: flex;
  align-items: center;
  flex: none;
  gap: 9px;
  margin-right: 10px;
  color: var(--text);
  font-size: 1.0625rem;
  font-weight: 700;
  white-space: nowrap;
}
.brand:hover { text-decoration: none; }

.nav { display: flex; align-items: center; }
.nav-link {
  display: inline-flex;
  align-items: center;
  gap: var(--s1);
  min-height: 44px;
  padding: 0 10px;
  border: 0;
  border-radius: var(--radius-pill);
  background: none;
  color: var(--on-block);
  font: inherit;
  font-size: 0.90625rem;
  font-weight: 500;
  white-space: nowrap;
  cursor: pointer;
}
.nav-link:hover { color: var(--text); text-decoration: none; }
.nav-link.on { background: var(--surface-2); color: var(--text); font-weight: 700; }
.nav-link--parents, .nav-link--parents.on { background: var(--lime); color: var(--text); font-weight: 600; }
.nav-link--all, .nav-link--all.on, .nav-link--all:hover { margin-left: 6px; background: var(--ink); color: var(--text-inverse); }
.menu { position: relative; }
.menu-panel {
  position: absolute;
  top: 52px;
  right: 0;
  width: max-content;
  max-width: calc(100vw - 32px);
  padding: var(--s4);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow-lg);
}

.utility { display: flex; align-items: center; flex: none; gap: 6px; margin-left: auto; }
.util {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  min-width: 44px;
  min-height: 44px;
  padding: 0 13px;
  border: 0;
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  color: var(--on-block);
  font: inherit;
  font-size: var(--text-sm);
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;
}
.util:hover { background: var(--surface-3); color: var(--text); text-decoration: none; }
.util--strong, .util--strong:hover { background: var(--ink); color: var(--text-inverse); }
.dot {
  position: absolute;
  top: 4px;
  right: 2px;
  min-width: 16px;
  padding: 0 4px;
  border-radius: var(--radius-pill);
  background: var(--danger);
  color: var(--surface);
  font-size: 0.6875rem;
  font-weight: 700;
  line-height: 16px;
  text-align: center;
}
.me {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  overflow: hidden;
  border-radius: 50%;
  background: var(--sky);
  color: var(--text);
  font-weight: 700;
}
.me:hover { text-decoration: none; }
.me img { width: 100%; height: 100%; object-fit: cover; }

@media (max-width: 1500px) { .util { padding: 0 11px; } .nav-link { padding: 0 8px; } }
/* Two rows from here: the tools keep a row of their own rather than hiding.
   Signed in there is also the bell and the account, in English that needs about 1380px. */
@media (max-width: 1400px) {
  .inner { flex-wrap: wrap; padding-top: 8px; }
  .nav { order: 3; justify-content: space-between; width: calc(100% + 10px); margin-left: -10px; padding: 3px 0 6px; }
  .nav-link { padding: 0 10px; }
}
@media (max-width: 840px) {
  .nav-link { padding: 0 7px; font-size: var(--text-sm); }
}
@media (max-width: 700px) {
  .inner { flex-wrap: nowrap; padding-top: 0; }
  .nav, .util-text { display: none; }
  .utility { gap: 5px; }
  .sign-out { display: none; }
}
/* A narrow phone has no room for the name, and less once the bell and account are there. */
@media (max-width: 460px) { .inner--user .brand > span:last-child { display: none; } }
@media (max-width: 375px) { .brand > span:last-child { display: none; } }
@media (max-width: 400px) {
  .brand { gap: 7px; margin-right: 0; font-size: 0.9375rem; }
  .util { min-width: 40px; padding: 0 10px; }
}
</style>
