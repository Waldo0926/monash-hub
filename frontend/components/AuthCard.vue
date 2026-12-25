<script setup lang="ts">
/**
 * The frame around the sign-in, sign-up and password pages: what an account is
 * for on the left, the form on the right. A phone shows the form only.
 */
const { $t } = useNuxtApp()
</script>

<template>
  <div class="container auth">
    <aside class="blk blk--sky blk--hero why">
      <h2>{{ $t('auth.why.title') }}</h2>
      <ul>
        <li v-for="key in ['post', 'rate', 'notify']" :key="key"><PlanIcon name="check" :size="20" />{{ $t(`auth.why.${key}`) }}</li>
      </ul>
      <ArtBooks class="art" />
      <p class="blk-note">{{ $t('auth.why.without') }}</p>
    </aside>
    <div class="blk blk--plain blk--hero form-side"><slot /></div>
  </div>
</template>

<style scoped>
.auth { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; max-width: 980px; padding-block: 8px 24px; }
.why { display: flex; flex-direction: column; }
.why h2 { font-size: 1.5rem; }
ul { display: grid; gap: 12px; margin: 18px 0; padding: 0; list-style: none; }
li { display: flex; align-items: center; gap: 10px; font-weight: 600; }
.art { width: 150px; margin: auto auto 22px 0; }
@media (max-width: 760px) {
  .auth { grid-template-columns: minmax(0, 1fr); max-width: 520px; }
  .why { display: none; }
}
</style>
