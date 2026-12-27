<script setup lang="ts">
/**
 * A reply from the 马莫百科 bot or the author, drawn as paragraphs, bullets and
 * source cards. The words are the reply's own, only the layout is ours.
 */
const props = withDefaults(defineProps<{ text: string; headline?: boolean }>(), { headline: false })
const { $t } = useNuxtApp()

const read = computed(() => readBotText(props.text))

// A short opening line reads as the title of what follows.
const title = computed(() => {
  const [first, ...rest] = read.value.paras
  if (!props.headline || !first || first.bullet || !rest.length || first.parts.length !== 1 || first.parts[0]!.href) return ''
  const line = first.parts[0]!.text.replace(/[：:。.]$/, '')
  return line.length <= 24 ? line : ''
})
const paras = computed(() => (title.value ? read.value.paras.slice(1) : read.value.paras))

const NOTE: Record<LinkKind, string> = {
  handbook: 'badge.handbook', official: 'badge.official', post: 'assistant.mamo', hub: '', other: ''
}
const sources = computed(() => read.value.links.map((link) => {
  const note = link.kind === 'hub' ? 'Monash Hub' : NOTE[link.kind] ? $t(NOTE[link.kind]) : ''
  const label = link.of && link.of !== link.label ? `${link.of} ${link.label}` : link.label
  return { url: link.url, title: label || note || link.host, note: label ? note : '' }
}))
</script>

<template>
  <div class="ask-text">
    <h3 v-if="title">{{ title }}</h3>
    <p v-for="(para, index) in paras" :key="index" :class="{ bullet: para.bullet, lead: !index }">
      <strong v-if="para.label">{{ para.label }}{{ '：' }}</strong>
      <template v-for="(part, n) in para.parts" :key="n">
        <a v-if="part.href" :href="part.href" rel="noopener external" target="_blank">{{ part.text }}</a>
        <template v-else>{{ part.text }}</template>
      </template>
    </p>
    <AskSources :items="sources" class="from" />
  </div>
</template>

<style scoped>
h3 { margin: 0 0 var(--s2); font: 800 1.5rem/1.3 var(--font); letter-spacing: -0.015em; }
p { margin: 0; color: var(--on-block); line-height: 1.65; overflow-wrap: anywhere; }
p + p { margin-top: var(--s2); }
.lead { color: var(--text); }
p strong { color: var(--text); }
p a { color: var(--brand); font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }
.bullet { position: relative; padding-left: 16px; }
.bullet::before { content: ''; position: absolute; left: 0; top: 0.7em; width: 6px; height: 6px; border-radius: 50%; background: var(--ask-bar); }
.from { margin-top: var(--s4); }
</style>
