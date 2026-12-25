<script setup lang="ts">
const { $t } = useNuxtApp()
const { user, restore } = useAuth()
onMounted(restore)

useSeoMeta({ title: () => $t('notifications.title'), robots: 'noindex' })
</script>

<template>
  <div class="container narrow">
    <h1 class="page-h1">{{ $t('notifications.title') }}</h1>
    <NotificationPanel v-if="user" :limit="50" full />
    <div v-else class="blk blk--sky blk--hero signed-out">
      <p>{{ $t('community.signInToPost') }}</p>
      <NuxtLink to="/login" class="btn btn--ink">{{ $t('community.signInCta') }}</NuxtLink>
    </div>
  </div>
</template>

<style scoped>
.narrow { max-width: 760px; }
.signed-out { display: grid; gap: 14px; justify-items: start; }
.signed-out p { margin: 0; }
</style>
