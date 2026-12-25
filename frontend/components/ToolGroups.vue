<script setup lang="ts">
/** The whole site by topic, for the header menu and the phone sheet. */
const { groups } = useSiteTools()
const route = useRoute()
</script>

<template>
  <div class="groups">
    <section v-for="group in groups" :key="group.title">
      <h3>{{ group.title }}</h3>
      <NuxtLink
        v-for="tool in group.items"
        :key="tool.to"
        :to="tool.to"
        class="tool press"
        :class="{ on: isUnder(route.path, tool.to) }"
      >
        <span class="ico ico--sm" :class="`ico--${group.tint}`"><PlanIcon :name="tool.icon" :size="19" /></span>
        {{ tool.label }}
      </NuxtLink>
    </section>
  </div>
</template>

<style scoped>
.groups { display: grid; grid-template-columns: repeat(4, minmax(max-content, 1fr)); gap: 6px 14px; }
h3 { margin: 0; padding: 4px 6px; color: var(--muted); font-size: var(--text-sm); font-weight: 600; }
.tool {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 48px;
  padding: 0 10px 0 6px;
  border-radius: 14px;
  color: var(--text);
  font-size: 0.9375rem;
  font-weight: 600;
  white-space: nowrap;
}
.tool:hover, .tool.on { background: var(--surface-2); text-decoration: none; }
@media (max-width: 760px) {
  .groups { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s4) var(--s2); }
}
</style>
