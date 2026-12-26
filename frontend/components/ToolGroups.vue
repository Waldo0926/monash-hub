<script setup lang="ts">
/** The whole site by topic, for the header menu and the phone sheet. */
const { groups } = useSiteTools()
const route = useRoute()
</script>

<template>
  <div class="groups">
    <section v-for="group in groups" :key="group.title" :class="{ wide: group.more }">
      <h3>
        {{ group.title }}
        <NuxtLink v-if="group.more" :to="group.more.to">{{ group.more.label }}</NuxtLink>
      </h3>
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
.groups { display: grid; grid-template-columns: repeat(4, auto); gap: 6px 14px; }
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
/* Lines up with the four columns above it. */
.wide { display: grid; grid-column: 1 / -1; grid-template-columns: subgrid; margin-top: 4px; padding-top: 10px; border-top: 1px solid var(--border); }
.wide h3 { display: flex; grid-column: 1 / -1; align-items: center; gap: var(--s3); }
.wide h3 a { display: inline-flex; align-items: center; min-height: 32px; font-weight: 600; }
@media (max-width: 760px) {
  .groups { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s4) var(--s2); }
}
</style>
