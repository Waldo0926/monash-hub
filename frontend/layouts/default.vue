<script setup lang="ts">
const { cnReadonly } = useSiteMode()
</script>

<template>
  <div class="shell">
    <a href="#main" class="skip">{{ $t('nav.skipToContent') }}</a>
    <AppHeader />
    <main id="main" class="main">
      <ClientOnly>
        <OfflineNotice />
        <InstallHint />
      </ClientOnly>
      <slot />
    </main>
    <AppFooter />
    <MobileNav />
    <ClientOnly><CommandPalette /></ClientOnly>
    <ClientOnly v-if="!cnReadonly"><SiteAssistant /></ClientOnly>
  </div>
</template>

<style scoped>
.shell { min-height: 100vh; display: flex; flex-direction: column; }
.main { flex: 1; padding: clamp(22px, 2.6vw, 36px) 0 clamp(44px, 5vw, 64px); }
.skip {
  position: absolute;
  left: -9999px;
  z-index: 40;
  padding: var(--s3) var(--s4);
  background: var(--surface);
}
.skip:focus { left: var(--s4); top: var(--s2); }
</style>
