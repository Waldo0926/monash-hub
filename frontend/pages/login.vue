<script setup lang="ts">
const { $t } = useNuxtApp()
const { user, restore, signIn } = useAuth()
const { refresh: refreshNotifications } = useNotifications()
const route = useRoute()

// Back to the page that sent the reader here, such as a unit's ratings. Only
// a path on this site: "//evil.example" would be a link to someone else's.
const next = computed(() => {
  const raw = String(route.query.next || '')
  return raw.startsWith('/') && !raw.startsWith('//') && !raw.startsWith('/\\') ? raw : '/community'
})

onMounted(restore)

// The Google callback sends people back here with a reason when it could not
// finish, because they arrived by clicking a button and a JSON error would be
// no use to them.
const googleProblem = computed(() => {
  const code = route.query.google as string | undefined
  if (!code) return ''
  const known = ['cancelled', 'unverified', 'suspended', 'unavailable']
  return $t(`auth.google.error.${known.includes(code) ? code : 'failed'}`)
})

const form = reactive({ email: '', password: '' })
const submitting = ref(false)
const message = ref('')

async function submit() {
  if (submitting.value) return
  message.value = ''
  submitting.value = true
  try {
    await signIn(form.email.trim(), form.password)
    await refreshNotifications()
    navigateTo(next.value)
  } catch (caught: any) {
    message.value = apiErrorMessage(caught, $t)
  } finally {
    submitting.value = false
  }
}

useSeoMeta({ title: () => $t('auth.metaSignIn'), robots: 'noindex' })
</script>

<template>
  <AuthCard>
    <div v-if="user" class="inner">
      <h1>{{ $t('auth.signedInAs', { nickname: user.nickname }) }}</h1>
      <NuxtLink to="/community" class="btn">{{ $t('auth.goToCommunity') }}</NuxtLink>
    </div>

    <div v-else class="inner">
      <h1>{{ $t('auth.signInTitle') }}</h1>
      <p class="small muted">{{ $t('auth.lead') }}</p>

      <!-- Only rendered when the server has credentials; see GoogleSignIn.vue. -->
      <GoogleSignIn class="google-row" :next="next" />

      <p v-if="googleProblem" class="small bad-text" role="alert">{{ googleProblem }}</p>

      <form class="form" novalidate @submit.prevent="submit">
        <div class="field-row">
          <label for="email" class="tiny muted">{{ $t('auth.email') }}</label>
          <input id="email" v-model="form.email" class="field" type="email" autocomplete="email" required>
        </div>
        <PasswordField
          v-model="form.password"
          :label="$t('auth.password')"
          autocomplete="current-password"
        />
        <p v-if="message" class="small bad-text" role="alert">{{ message }}</p>
        <button class="btn" type="submit" :disabled="submitting">
          {{ submitting ? $t('auth.working') : $t('auth.signInTitle') }}
        </button>
      </form>

      <p class="small links">
        <NuxtLink to="/register">{{ $t('auth.needAccount') }}</NuxtLink>
        <NuxtLink to="/forgot-password">{{ $t('auth.forgot') }}</NuxtLink>
      </p>
    </div>
  </AuthCard>
</template>

<style scoped>
.inner h1 { margin: 0 0 8px; font-size: 1.875rem; }
.google-row { margin-top: 18px; }
.form { display: grid; gap: 16px; margin: 20px 0 14px; }
.form > .btn { width: 100%; }
.field-row { display: grid; gap: 6px; }
.field-row label { color: var(--text); font-size: var(--text-sm); font-weight: 600; }
.field-row p { margin: 0; }
.bad-text { color: var(--danger); }
.links { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 var(--s4); margin: 0; }
.links a { display: inline-flex; align-items: center; min-height: 44px; }
</style>
