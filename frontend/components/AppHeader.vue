<script setup lang="ts">
import { OPEN_ASSISTANT } from '~/utils/assistant'

const OPEN_PALETTE = 'monashhub:open-command-palette'

// A missing avatar file must not leave a broken-image icon in the header. It
// falls back to the name alone, which is what was there before pictures.
const avatarBroken = ref(false)
const { cnReadonly } = useSiteMode()
const { user, restore, signOut } = useAuth()
const { unread, start, stop } = useNotifications()
const { resolved: resolvedTheme, toggleTheme } = useTheme()
const route = useRoute()
const { $t } = useNuxtApp()
const { locale } = useLocale()

const zh = computed(() => locale.value === 'zh')
const isHome = computed(() => route.path === '/')
const scrolled = ref(false)
const showHeaderSearch = computed(() => !isHome.value || scrolled.value)
const showAsk = computed(() => !cnReadonly.value && route.path !== '/search')

function onScroll() {
  scrolled.value = window.scrollY > 180
}

onMounted(async () => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
  if (cnReadonly.value) return
  await restore()
  start()
})
onBeforeUnmount(() => {
  if (import.meta.client) window.removeEventListener('scroll', onScroll)
  stop()
})

const links = useHeaderNavigation()

// The planning tools open as a small menu. It closes on a page change, a click
// elsewhere or Escape, and it is a real button so a keyboard reaches it.
const openMenu = ref<string | null>(null)
const menuRoot = ref<HTMLElement | null>(null)
function toggleMenu(label: string) {
  openMenu.value = openMenu.value === label ? null : label
}
function closeOnOutside(event: MouseEvent) {
  if (openMenu.value && menuRoot.value && !menuRoot.value.contains(event.target as Node)) openMenu.value = null
}
watch(() => route.fullPath, () => { openMenu.value = null })
onMounted(() => document.addEventListener('click', closeOnOutside))
onBeforeUnmount(() => document.removeEventListener('click', closeOnOutside))
const groupActive = (children: { to: string }[]) =>
  children.some(c => route.path === c.to || route.path.startsWith(`${c.to}/`))

// Shown in the avatar circle when there is no picture. Array.from keeps a
// Chinese or emoji first character whole.
const initial = computed(() => (Array.from(user.value?.nickname?.trim() || '')[0] ?? '?').toUpperCase())

function openPalette() {
  if (import.meta.client) window.dispatchEvent(new Event(OPEN_PALETTE))
}

function openAssistant() {
  if (import.meta.client) window.dispatchEvent(new Event(OPEN_ASSISTANT))
}
</script>

<template>
  <header class="header" :class="{ 'header--readonly': cnReadonly, 'header--scrolled': scrolled }">
    <div class="inner">
      <NuxtLink to="/" class="brand">
        <AppLogo :size="28" tone="onLight" />
        <span class="brand-text">Monash Hub</span>
      </NuxtLink>

      <nav ref="menuRoot" class="nav" :class="{ 'nav--readonly': cnReadonly }" :aria-label="$t('nav.mainLabel')" @keydown.esc="openMenu = null">
        <template v-for="link in links" :key="link.label">
          <NuxtLink
            v-if="link.to"
            :to="link.to"
            class="nav-link"
            :class="{ 'nav-link--accent': link.accent }"
          >
            {{ link.label }}
          </NuxtLink>
          <div v-else class="nav-group">
            <button
              type="button"
              class="nav-link nav-button"
              :class="{ 'router-link-active': groupActive(link.children || []) }"
              :aria-expanded="openMenu === link.label"
              @click="toggleMenu(link.label)"
            >
              {{ link.label }}
              <PlanIcon name="chevron-down" :size="14" />
            </button>
            <div v-if="openMenu === link.label" class="nav-menu">
              <NuxtLink v-for="child in link.children" :key="child.to" :to="child.to">{{ child.label }}</NuxtLink>
            </div>
          </div>
        </template>
      </nav>

      <div class="utility">
        <button
          v-if="showHeaderSearch"
          type="button"
          class="cmd-trigger"
          :aria-label="zh ? '快捷搜索（Command+K）' : 'Quick search (Cmd+K)'"
          @click="openPalette"
        >
          <PlanIcon name="search" :size="15" />
          <span class="cmd-placeholder">{{ zh ? '搜索…' : 'Search…' }}</span>
          <kbd class="cmd-kbd">⌘K</kbd>
        </button>

        <button
          v-if="showAsk"
          type="button"
          class="ask-trigger"
          :aria-label="$t('assistant.open')"
          @click="openAssistant"
        >
          <PlanIcon name="chat" :size="16" />
          <span class="ask-label">{{ $t('assistant.fab') }}</span>
        </button>

        <!-- One compact tray for theme, language and account. -->
        <div class="account" :class="{ 'account--readonly': cnReadonly }">
          <ClientOnly>
            <button
              type="button"
              class="icon-btn theme-btn"
              :aria-label="resolvedTheme === 'dark' ? (zh ? '切换到浅色模式' : 'Switch to light mode') : (zh ? '切换到深色模式' : 'Switch to dark mode')"
              :title="resolvedTheme === 'dark' ? (zh ? '浅色模式' : 'Light mode') : (zh ? '深色模式' : 'Dark mode')"
              @click="toggleTheme"
            >
              <PlanIcon :name="resolvedTheme === 'dark' ? 'sun' : 'moon'" :size="17" />
            </button>
          </ClientOnly>
          <LanguageSwitcher />
          <template v-if="!cnReadonly">
            <template v-if="user">
              <NuxtLink to="/notifications" class="icon-btn bell" :aria-label="$t('nav.notifications')">
                <PlanIcon name="bell" :size="18" />
                <span v-if="unread > 0" class="dot">{{ unread > 99 ? '99+' : unread }}</span>
              </NuxtLink>
              <NuxtLink to="/profile" class="chip nickname" :aria-label="user.nickname">
                <img v-if="user.avatar_url && !avatarBroken" :src="user.avatar_url"
                     class="avatar" alt="" @error="avatarBroken = true">
                <span v-else class="avatar avatar--initial" aria-hidden="true">{{ initial }}</span>
                <span class="nickname-text">{{ user.nickname }}</span>
              </NuxtLink>
              <button type="button" class="icon-btn sign-out" :aria-label="$t('nav.signOut')"
                      :title="$t('nav.signOut')" @click="signOut">
                <PlanIcon name="logout" :size="18" />
              </button>
            </template>
            <NuxtLink v-else to="/login" class="chip">{{ $t('nav.signIn') }}</NuxtLink>
          </template>
        </div>
      </div>
    </div>
  </header>
</template>

<style scoped>
.header {
  position: sticky;
  top: 0;
  z-index: 20;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  color: var(--text);
  transition: box-shadow 0.18s var(--ease-out);
}
.header--scrolled {
  box-shadow: var(--shadow-sm);
}
.inner {
  display: flex;
  align-items: center;
  gap: var(--s3);
  min-height: var(--header-h);
  max-width: calc(var(--container) + 80px);
  margin: 0 auto;
  padding: 0 var(--s4);
}
.brand {
  display: flex;
  align-items: center;
  gap: var(--s2);
  color: var(--text);
  font-size: 1.05rem;
  font-weight: 700;
  flex: none;
  letter-spacing: -0.02em;
}
.brand:hover { text-decoration: none; }

.nav {
  display: flex;
  align-items: stretch;
  justify-content: flex-start;
  flex: 0 0 auto;
  min-width: 0;
  gap: clamp(10px, 1.1vw, 20px);
  margin-left: var(--s2);
}
.nav-link {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: center;
  color: var(--muted);
  font-size: var(--text-sm);
  line-height: 1.15;
  text-align: center;
  white-space: nowrap;
  padding: 7px 2px;
  border-bottom: 2px solid transparent;
  transition: color 0.15s var(--ease-out);
}
.nav-link:hover { color: var(--text); text-decoration: none; }
.nav .router-link-active { color: var(--text); font-weight: 600; border-bottom-color: var(--text); }
.nav-link--accent {
  align-self: center;
  padding: 5px 12px;
  border-bottom: 0;
  border-radius: var(--radius-pill);
  background: var(--blue-50);
  color: var(--brand-700);
  font-weight: 600;
  transition: background-color 0.15s var(--ease-out), color 0.15s var(--ease-out);
}
.nav-link--accent:hover {
  background: var(--blue-100);
  color: var(--navy);
}
.nav .nav-link--accent.router-link-active {
  background: var(--brand);
  color: var(--on-brand);
  border-bottom-color: transparent;
}
.nav-group { position: relative; display: flex; }
.nav-button {
  gap: 3px;
  border-top: 0;
  border-inline: 0;
  background: none;
  font: inherit;
  font-size: var(--text-sm);
  cursor: pointer;
}
.nav-button:hover { color: var(--text); }
.nav-menu {
  position: absolute;
  top: calc(100% + 6px);
  left: 50%;
  transform: translateX(-50%);
  display: grid;
  min-width: 10.5em;
  padding: 6px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  box-shadow: var(--shadow);
}
.nav-menu a { padding: 8px 12px; border-radius: 6px; color: var(--text); font-size: var(--text-sm); white-space: nowrap; }
.nav-menu a:hover { background: var(--surface-2); text-decoration: none; }
.nav-menu .router-link-active { color: var(--brand); font-weight: 600; }

.utility {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: var(--s2);
  flex: none;
}

.cmd-trigger {
  display: inline-flex;
  align-items: center;
  gap: var(--s2);
  height: 36px;
  min-width: 152px;
  padding: 0 10px 0 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  color: var(--muted);
  font: inherit;
  font-size: var(--text-xs);
  cursor: pointer;
  transition: border-color 0.15s var(--ease-out), background-color 0.15s var(--ease-out), color 0.15s var(--ease-out);
}
.cmd-trigger:hover {
  border-color: var(--border-strong);
  background: var(--surface);
  color: var(--text);
}
.cmd-placeholder { flex: 1; text-align: left; }
.cmd-kbd {
  padding: 1px 6px;
  border: 1px solid var(--border-strong);
  border-radius: 5px;
  background: var(--surface);
  color: var(--muted);
  font-family: var(--font);
  font-size: var(--text-xs);
  line-height: 1.3;
}

.ask-trigger {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 36px;
  padding: 0 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  background: var(--surface);
  color: var(--text);
  font: inherit;
  font-size: var(--text-xs);
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;
  transition: border-color 0.15s var(--ease-out), background-color 0.15s var(--ease-out), color 0.15s var(--ease-out);
}
.ask-trigger:hover {
  border-color: var(--brand);
  background: var(--blue-50);
  color: var(--brand-700);
}

.account {
  display: flex;
  align-items: center;
  gap: 2px;
  flex: none;
  padding: 3px;
  border-radius: var(--radius-pill);
  background: var(--surface-2);
}
.account--readonly {
  padding: 2px;
  border: 1px solid var(--border);
  background: var(--surface);
}

.chip {
  display: inline-flex;
  align-items: center;
  gap: var(--s2);
  height: 32px;
  padding: 0 var(--s3);
  border-radius: var(--radius-pill);
  background: var(--surface);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border);
  color: var(--text);
  font-size: var(--text-xs);
  font-weight: 600;
  white-space: nowrap;
  transition: border-color 0.15s var(--ease-out), color 0.15s var(--ease-out);
}
.chip:hover {
  color: var(--brand);
  border-color: var(--border-strong);
  text-decoration: none;
}
.nickname { padding-left: 4px; }
.avatar {
  width: 24px; height: 24px; border-radius: 50%; object-fit: cover; flex: none;
}
.avatar--initial {
  display: grid;
  place-items: center;
  background: var(--blue-50);
  color: var(--brand);
  font-size: var(--text-xs);
  font-weight: 700;
}

.icon-btn {
  position: relative;
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
  transition: background-color 0.15s var(--ease-out), color 0.15s var(--ease-out);
}
.icon-btn:hover { background: var(--hover-tint); color: var(--text); text-decoration: none; }
.dot {
  position: absolute;
  top: 1px;
  right: 0;
  min-width: 8px;
  padding: 0 3px;
  border: 2px solid var(--surface-2);
  border-radius: var(--radius-pill);
  background: var(--danger);
  color: var(--on-brand);
  font-size: 0.65rem;
  font-weight: 700;
  line-height: 12px;
  text-align: center;
  box-sizing: content-box;
}

@media (max-width: 1180px) {
  .nav, .cmd-trigger, .nickname-text { display: none; }
  .nickname { padding: 0 4px; }
  .inner { gap: var(--s2); padding: 0 var(--s3); }
}
@media (max-width: 560px) {
  .sign-out { display: none; }
  .brand { gap: 6px; font-size: 0.95rem; }
  .brand :deep(svg) { width: 24px; height: 24px; }
  .utility { gap: 6px; }
  .ask-trigger { width: 34px; height: 34px; padding: 0; justify-content: center; }
  .ask-label { display: none; }
  .account { padding: 2px; gap: 0; }
  .icon-btn { width: 30px; height: 30px; }
  .chip { height: 30px; padding: 0 10px; }
}
</style>
