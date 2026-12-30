<script setup lang="ts">
/**
 * The phone tab bar: four places people go most, and a sheet with every tool.
 * From 701px up the header shows the tools itself and this is not drawn.
 */
const { $t } = useNuxtApp()
const { pick } = useSiteTools()
const { cnReadonly } = useSiteMode()
const route = useRoute()

const menuOpen = ref(false)
const menuButton = ref<HTMLButtonElement | null>(null)
const closeButton = ref<HTMLButtonElement | null>(null)
let previousBodyOverflow = ''

const tabs = computed(() => [
  { to: '/', label: $t('nav.home'), icon: 'home' },
  { to: '/search', label: $t('nav.search'), icon: 'search' },
  ...pick('mamo'),
  { ...pick('parents')[0]!, label: $t('nav.tab.parents') }
])
const active = computed(() => {
  const at = tabs.value.findIndex(tab => (tab.to === '/' ? route.path === '/' : isUnder(route.path, tab.to)))
  // Every other page was reached through a tool, so the tools tab is lit.
  return at < 0 ? tabs.value.length : at
})

function closeMenu(restoreFocus = true) {
  if (!menuOpen.value) return
  menuOpen.value = false
  if (restoreFocus) nextTick(() => menuButton.value?.focus())
}

watch(menuOpen, async open => {
  if (!import.meta.client) return
  if (open) {
    previousBodyOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    await nextTick()
    closeButton.value?.focus()
  } else {
    document.body.style.overflow = previousBodyOverflow
  }
})
watch(() => route.fullPath, () => closeMenu(false))

const OPEN_TOOLS = 'monashhub:open-tools'
const openMenu = () => { menuOpen.value = true }
onMounted(() => window.addEventListener(OPEN_TOOLS, openMenu))
onBeforeUnmount(() => {
  if (!import.meta.client) return
  window.removeEventListener(OPEN_TOOLS, openMenu)
  document.body.style.overflow = previousBodyOverflow
})
</script>

<template>
  <nav class="mobile-nav" :class="{ 'mobile-nav--ask': !cnReadonly }" :aria-label="$t('nav.mainLabel')">
    <span class="lit" aria-hidden="true" :style="{ transform: `translateX(${active * 100}%)` }" />
    <NuxtLink
      v-for="(tab, i) in tabs"
      :key="tab.to"
      :to="tab.to"
      class="tab press"
      :class="{ on: active === i }"
    >
      <PlanIcon :name="tab.icon" :size="21" />
      <span>{{ tab.label }}</span>
    </NuxtLink>
    <button
      ref="menuButton"
      type="button"
      class="tab press"
      :class="{ on: active === tabs.length }"
      :aria-expanded="menuOpen"
      aria-controls="tools-sheet"
      @click="menuOpen = true"
    >
      <PlanIcon name="grid" :size="21" />
      <span>{{ $t('nav.tab.tools') }}</span>
    </button>
  </nav>

  <Teleport to="body">
    <div v-if="menuOpen" class="layer" role="presentation" @click.self="closeMenu()" @keydown.esc.prevent="closeMenu()">
      <section id="tools-sheet" class="sheet" role="dialog" aria-modal="true" aria-labelledby="tools-sheet-title">
        <header>
          <h2 id="tools-sheet-title">{{ $t('tools.all') }}</h2>
          <button ref="closeButton" type="button" class="close press" :aria-label="$t('nav.closeMenu')" @click="closeMenu()">
            <PlanIcon name="close" :size="20" />
          </button>
        </header>
        <ToolGroups />
      </section>
    </div>
  </Teleport>
</template>

<style scoped>
.mobile-nav { display: none; }

@media (max-width: 700px) {
  .mobile-nav {
    position: fixed;
    right: 0;
    bottom: calc(14px + env(safe-area-inset-bottom));
    left: 0;
    z-index: 30;
    display: flex;
    width: min(calc(100% - 28px), 420px);
    height: 66px;
    margin-inline: auto;
    padding: 6px;
    border-radius: var(--radius-pill);
    background: var(--glass);
    box-shadow: var(--glass-shadow), inset 0 0 0 1px var(--glass-edge);
    -webkit-backdrop-filter: blur(14px);
    backdrop-filter: blur(14px);
  }
  /* Room for the round 提问 button (SiteAssistant.vue) at the end of the row. */
  .mobile-nav--ask { right: 86px; left: 12px; width: auto; max-width: 420px; }
  .lit {
    position: absolute;
    top: 6px;
    bottom: 6px;
    left: 6px;
    width: calc((100% - 12px) / 5);
    border-radius: var(--radius-pill);
    background: var(--lime-solid);
    transition: transform 0.28s var(--ease-card);
  }
  .tab {
    position: relative;
    display: grid;
    flex: 1 1 0;
    place-content: center;
    justify-items: center;
    gap: 2px;
    min-width: 0;
    padding: 0;
    border: 0;
    border-radius: var(--radius-pill);
    background: none;
    color: var(--on-block);
    font: inherit;
    font-size: 0.75rem;
    font-weight: 600;
    line-height: 1.3;
    white-space: nowrap;
    cursor: pointer;
  }
  .tab:hover { text-decoration: none; }
  .tab.on { color: var(--on-lime-solid); }
}
/* "MUM Guide" is wider than its tab on a small phone. */
@media (max-width: 420px) {
  .mobile-nav:not(:lang(zh)) .tab { font-size: 0.625rem; }
}

.layer {
  position: fixed;
  inset: 0;
  z-index: 40;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  background: var(--scrim);
}
.sheet {
  width: min(100%, 760px);
  max-height: 86dvh;
  padding: 20px 20px calc(28px + env(safe-area-inset-bottom));
  overflow-y: auto;
  border-radius: 28px 28px 0 0;
  background: var(--surface);
}
.sheet header { display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--s3); }
.sheet h2 { margin: 0; }
.close {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 50%;
  background: var(--surface-2);
  color: var(--text);
  cursor: pointer;
}
@media (min-width: 701px) {
  .layer { align-items: center; }
  .sheet { padding-bottom: 24px; border-radius: 28px; }
}
@media (prefers-reduced-motion: no-preference) {
  .sheet { animation: rise 0.28s var(--ease-card); }
}
</style>
