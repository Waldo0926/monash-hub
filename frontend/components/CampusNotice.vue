<script setup lang="ts">
/**
 * Says which campus a guide page was written for.
 *
 * Monash publishes a student site per location and on the things that matter
 * most they do not agree. A student pass in Malaysia is issued by the
 * Immigration Department through EMGS and has nothing to do with the Australian
 * subclass 500 visa; health cover there is not OSHC; and the work rights the
 * Australian pages describe do not carry over. Showing a Monash Malaysia
 * student an Australian page without saying so is not a translation problem -
 * it is telling them the wrong country's rules.
 *
 * So the notice states where the page came from, which is a fact, rather than
 * where it applies, which would be a judgement this platform is not entitled to
 * make on the university's behalf.
 */
const props = defineProps<{ appliesTo?: string | null; compact?: boolean }>()
const { $t } = useNuxtApp()

const known = ['australia', 'malaysia', 'all']
const scope = computed(() =>
  known.includes(props.appliesTo || '') ? (props.appliesTo as string) : null
)
</script>

<template>
  <span v-if="scope && compact" class="chip" :class="`chip--${scope}`">
    {{ $t(`campus.${scope}.label`) }}
  </span>
  <aside
    v-else-if="scope"
    class="notice"
    :class="`notice--${scope}`"
    role="note"
  >
    <p class="label">{{ $t(`campus.${scope}.label`) }}</p>
    <p class="small">{{ $t(`campus.${scope}.body`) }}</p>
  </aside>
</template>

<style scoped>
.chip {
  display: inline-block;
  padding: 2px var(--s2);
  border-radius: var(--radius-pill);
  font-size: var(--text-xs);
  font-weight: 600;
  white-space: nowrap;
}
.chip--australia { background: var(--campus-au-bg); color: var(--campus-au); }
.chip--malaysia { background: var(--campus-my-bg); color: var(--campus-my); }
.chip--all { background: var(--campus-all-bg); color: var(--campus-all); }

.notice {
  border: 1px solid var(--border);
  border-left-width: 4px;
  border-radius: var(--radius-sm);
  padding: var(--s3) var(--s4);
  margin-bottom: var(--s4);
}
.notice--australia { border-left-color: var(--campus-au-accent); background: var(--campus-au-surface); }
.notice--malaysia { border-left-color: var(--campus-my-accent); background: var(--campus-my-surface); }
.notice--all { border-left-color: var(--blue); background: var(--campus-all-surface); }
.label { margin: 0 0 var(--s1); font-weight: 700; font-size: var(--text-sm); }
.small { margin: 0; }
</style>
