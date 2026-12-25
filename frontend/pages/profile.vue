<script setup lang="ts">
/**
 * Your own account.
 *
 * Clicking your name used to go to the community, which answered a question
 * nobody asked: what the name is for is finding your way back to what *you*
 * wrote. So this is the page it goes to now — your picture, your bio, and the
 * three lists that were previously unreachable, because a question you asked
 * last month could only be found by scrolling the category you asked it in.
 *
 * There is deliberately no public version of this page. Every endpoint behind
 * it is "the signed-in user" with no id parameter, so there is nothing to
 * enumerate: what a stranger can see of you is still only your nickname on a
 * post.
 */
const { $t } = useNuxtApp()
const { user, restore, signOut } = useAuth()

const profile = ref<any>(null)
const activity = ref<any>({ posts: [], answered: [], bookmarks: [] })
const loading = ref(true)
const saving = ref(false)
const notice = ref('')
const error = ref('')

const nickname = ref('')
const bio = ref('')
const tab = ref<'posts' | 'answered' | 'bookmarks'>('posts')
const uploading = ref(false)
const avatarInput = ref<HTMLInputElement | null>(null)

async function load() {
  loading.value = true
  error.value = ''
  try {
    profile.value = await apiFetch<any>('/v1/profile')
    nickname.value = profile.value.nickname
    bio.value = profile.value.bio || ''
    activity.value = await apiFetch<any>('/v1/profile/activity')
  } catch (caught: any) {
    // 401 is not an error worth a red box: it means "sign in", and the template
    // already says so.
    if (caught?.status !== 401 && caught?.statusCode !== 401) {
      error.value = apiErrorMessage(caught, $t)
    }
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await restore()
  await load()
})

const dirty = computed(
  () =>
    !!profile.value &&
    (nickname.value.trim() !== profile.value.nickname ||
      bio.value.trim() !== (profile.value.bio || ''))
)

async function save() {
  if (saving.value || !dirty.value) return
  saving.value = true
  notice.value = ''
  error.value = ''
  try {
    profile.value = await apiFetch<any>('/v1/profile', {
      method: 'PATCH',
      body: { nickname: nickname.value.trim(), bio: bio.value.trim() }
    })
    nickname.value = profile.value.nickname
    bio.value = profile.value.bio || ''
    notice.value = $t('profile.saved')
    // The header shows the nickname, so it has to hear about the change.
    if (user.value) user.value.nickname = profile.value.nickname
  } catch (caught: any) {
    error.value = apiErrorMessage(caught, $t)
  } finally {
    saving.value = false
  }
}

async function onAvatar(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  uploading.value = true
  notice.value = ''
  error.value = ''
  try {
    const form = new FormData()
    form.append('file', file)
    profile.value = await apiFetch<any>('/v1/profile/avatar', { method: 'POST', body: form })
    if (user.value) user.value.avatar_url = profile.value.avatar_url
    notice.value = $t('profile.avatarSaved')
  } catch (caught: any) {
    error.value = apiErrorMessage(caught, $t, 'profile.avatarFailed')
  } finally {
    uploading.value = false
  }
}

/**
 * Closing the account. Behind a disclosure and a password, because it cannot
 * be undone and a session left open on a shared computer should not be
 * enough to do it.
 */
const closing = ref(false)
const closePassword = ref('')
const closeContent = ref(false)
const closeError = ref('')
const closeBusy = ref(false)

async function closeAccount() {
  closeError.value = ''
  if (!closePassword.value) return
  if (!window.confirm($t('profile.close.confirm'))) return
  closeBusy.value = true
  try {
    await apiFetch('/v1/profile', {
      method: 'DELETE',
      body: { password: closePassword.value, delete_content: closeContent.value }
    })
    signOut()
    await navigateTo({ path: '/', query: { closed: '1' } })
  } catch (caught: any) {
    closeError.value = caught?.status === 403
      ? $t('profile.close.wrongPassword')
      : apiErrorMessage(caught, $t)
  } finally {
    closeBusy.value = false
  }
}

async function clearAvatar() {
  uploading.value = true
  try {
    profile.value = await apiFetch<any>('/v1/profile/avatar', { method: 'DELETE' })
    if (user.value) user.value.avatar_url = null
  } catch (caught: any) {
    error.value = apiErrorMessage(caught, $t)
  } finally {
    uploading.value = false
  }
}

/**
 * A picture that will not load is worse than no picture: the browser draws a
 * broken-image icon where a face should be. If the file is missing - an old
 * URL, a bad mount, a deploy that lost the volume - fall back to the letter.
 */
const avatarBroken = ref(false)
watch(() => profile.value?.avatar_url, () => { avatarBroken.value = false })
const showAvatar = computed(() => !!profile.value?.avatar_url && !avatarBroken.value)

/** The letter shown when there is no picture, and a colour that follows the name. */
const initial = computed(() => (profile.value?.nickname || '?').trim().charAt(0).toUpperCase())
const initialHue = computed(() => {
  const name = profile.value?.nickname || ''
  let hash = 0
  for (let i = 0; i < name.length; i++) hash = (hash * 31 + name.charCodeAt(i)) % 360
  return hash
})

const shown = computed(() => activity.value[tab.value] || [])
const joined = computed(() =>
  profile.value?.joined_at ? new Date(profile.value.joined_at).toLocaleDateString() : null
)

useSeoMeta({ title: () => $t('profile.metaTitle'), robots: 'noindex' })
</script>

<template>
  <div class="container narrow">
    <div v-if="loading" class="blk blk--plain blk--hero"><Skeleton :lines="4" /></div>

    <div v-else-if="!profile" class="blk blk--plain blk--hero">
      <h1>{{ $t('profile.title') }}</h1>
      <p class="small muted">{{ $t('profile.signedOut') }}</p>
      <NuxtLink to="/login" class="btn">{{ $t('nav.signIn') }}</NuxtLink>
    </div>

    <template v-else>
      <section class="blk blk--butter blk--hero head">
        <div class="identity">
          <img v-if="showAvatar" :src="profile.avatar_url" class="avatar" alt=""
               @error="avatarBroken = true">
          <span v-else class="avatar avatar--letter"
                :style="{ background: `hsl(${initialHue} 55% 88%)`, color: `hsl(${initialHue} 60% 28%)` }">
            {{ initial }}
          </span>
          <div class="who">
            <h1>{{ profile.nickname }}</h1>
            <p class="blk-note">{{ profile.email }}</p>
            <p v-if="joined" class="blk-note">{{ $t('profile.joined', { date: joined }) }}</p>
          </div>
        </div>

        <div class="avatar-actions">
          <label class="btn veil file">
            {{ uploading ? $t('profile.uploading') : $t('profile.changeAvatar') }}
            <input ref="avatarInput" type="file" accept="image/*" :disabled="uploading"
                   @change="onAvatar">
          </label>
          <button v-if="profile.avatar_url" class="btn veil" type="button"
                  :disabled="uploading" @click="clearAvatar">
            {{ $t('profile.removeAvatar') }}
          </button>
        </div>
        <p class="blk-note">{{ $t('profile.avatarHelp') }}</p>
      </section>

      <section class="stats">
        <div class="blk stat">
          <p class="fig">{{ profile.counts.posts }}</p>
          <p class="tiny muted">{{ $t('profile.statPosts') }}</p>
        </div>
        <div class="blk stat">
          <p class="fig">{{ profile.counts.answers }}</p>
          <p class="tiny muted">{{ $t('profile.statAnswers') }}</p>
        </div>
        <div class="blk stat">
          <p class="fig">{{ profile.counts.bookmarks }}</p>
          <p class="tiny muted">{{ $t('profile.statBookmarks') }}</p>
        </div>
      </section>

      <section class="blk blk--plain blk--hero">
        <h2>{{ $t('profile.details') }}</h2>
        <div class="field-row">
          <label for="nickname" class="tiny muted">{{ $t('auth.nickname') }}</label>
          <input id="nickname" v-model="nickname" class="field" autocomplete="username">
          <p class="tiny muted">{{ $t('profile.nicknameHelp') }}</p>
        </div>
        <div class="field-row">
          <label for="bio" class="tiny muted">{{ $t('profile.bio') }}</label>
          <textarea id="bio" v-model="bio" class="field" rows="3" maxlength="280"
                    :placeholder="$t('profile.bioPlaceholder')" />
          <p class="tiny muted">{{ bio.length }}/280</p>
        </div>
        <p v-if="notice" class="tiny notice">{{ notice }}</p>
        <p v-if="error" class="tiny bad-text" role="alert">{{ error }}</p>
        <button class="btn" type="button" :disabled="!dirty || saving" @click="save">
          {{ saving ? $t('auth.working') : $t('profile.save') }}
        </button>
      </section>

      <section class="blk blk--plain blk--hero">
        <h2>{{ $t('profile.activity') }}</h2>
        <div class="chips tabs">
          <button v-for="key in (['posts', 'answered', 'bookmarks'] as const)" :key="key"
                  class="chip-link" :aria-pressed="tab === key" type="button" @click="tab = key">
            {{ $t(`profile.tab.${key}`) }}
          </button>
        </div>
        <div v-if="shown.length" class="grid">
          <PostCard v-for="post in shown" :key="post.id" :post="post" />
        </div>
        <EmptyState v-else :title="$t(`profile.empty.${tab}`)" :hint="$t('profile.emptyHint')">
          <NuxtLink to="/community" class="btn">{{ $t('nav.community') }}</NuxtLink>
        </EmptyState>
      </section>

      <section class="blk blk--plain blk--hero">
        <NuxtLink v-if="profile.is_admin" to="/moderation" class="btn btn--small mod-link">
          {{ $t('moderation.link') }}
        </NuxtLink>
        <button class="btn btn--ghost btn--small" type="button" @click="signOut">
          {{ $t('nav.signOut') }}
        </button>
      </section>

      <section class="blk blk--plain danger-zone">
        <h2>{{ $t('profile.close.title') }}</h2>
        <p class="small muted">{{ $t('profile.close.explain') }}</p>
        <button v-if="!closing" class="btn btn--ghost btn--small" type="button" @click="closing = true">
          {{ $t('profile.close.start') }}
        </button>
        <form v-else class="close-form" @submit.prevent="closeAccount">
          <label class="check">
            <input v-model="closeContent" type="checkbox">
            <span>{{ $t('profile.close.deleteContent') }}</span>
          </label>
          <p class="tiny muted">
            {{ closeContent ? $t('profile.close.contentGoes') : $t('profile.close.contentStays') }}
          </p>
          <label for="close-password" class="tiny muted">{{ $t('profile.close.password') }}</label>
          <input id="close-password" v-model="closePassword" class="field" type="password"
                 autocomplete="current-password">
          <p v-if="closeError" class="tiny bad-text" role="alert">{{ closeError }}</p>
          <div class="close-actions">
            <button class="btn btn--danger" type="submit" :disabled="!closePassword || closeBusy">
              {{ closeBusy ? $t('auth.working') : $t('profile.close.submit') }}
            </button>
            <button class="link-btn" type="button" @click="closing = false">
              {{ $t('community.cancel') }}
            </button>
          </div>
        </form>
      </section>
    </template>
  </div>
</template>

<style scoped>
.narrow { display: grid; gap: 14px; max-width: 900px; padding-block: 8px 40px; }
.narrow > * { min-width: 0; }
.head { display: grid; gap: 14px; }
.identity { display: flex; align-items: center; gap: 18px; }
.avatar { flex: none; width: 84px; height: 84px; border-radius: 50%; object-fit: cover; }
.avatar--letter { display: grid; place-items: center; font-size: 2.25rem; font-weight: 700; }
.who { min-width: 0; }
.who h1 { font-size: 1.75rem; overflow-wrap: anywhere; }
.who p { overflow-wrap: anywhere; }
.avatar-actions { display: flex; flex-wrap: wrap; gap: var(--s2); }
.veil, .veil:hover { background: var(--veil); color: var(--text); }
/* The real file input is unusable and styled differently by every browser. */
.file { position: relative; overflow: hidden; cursor: pointer; }
.file input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }

.stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.stat p { margin: 0; }
.stat:nth-child(1) { background: var(--sky); }
.stat:nth-child(2) { background: var(--lime); }
.stat:nth-child(3) { background: var(--pink); }
.stat .muted { color: var(--on-block); }

h2 { font-size: var(--text-block); }
.field-row { display: grid; gap: 6px; margin: 14px 0; }
.field-row label, .close-form label { color: var(--text); font-size: var(--text-sm); font-weight: 600; }
.field-row p { margin: 0; }
textarea.field { resize: vertical; }
.notice { color: var(--success); }
.mod-link { margin-right: var(--s2); }
.danger-zone { box-shadow: inset 0 0 0 1px var(--danger); }
.danger-zone h2 { margin-bottom: 6px; color: var(--danger); }
.close-form { display: grid; gap: var(--s2); max-width: 420px; }
.check { display: flex; align-items: center; gap: var(--s2); min-height: 44px; }
.check input { flex: none; width: 20px; height: 20px; accent-color: var(--danger); }
.close-actions { display: flex; align-items: center; gap: var(--s4); margin-top: var(--s2); }
.btn--danger { background: var(--danger); color: var(--on-brand); }
.close-actions .link-btn { min-height: 44px; }
.bad-text { color: var(--danger); }
.tabs { margin: 12px 0 16px; }
.grid { display: grid; gap: 10px; }
</style>
