<script setup lang="ts">
/**
 * The notification list, on the home page and on /notifications.
 *
 * Client-only by design: it is per-account, so rendering it on the server would
 * mean a page that cannot be cached and a hydration mismatch for anyone whose
 * token the server never saw. It renders nothing at all for a signed-out
 * reader, which is also the honest thing for it to do.
 */
const props = withDefaults(defineProps<{ limit?: number; full?: boolean }>(), {
  limit: 5,
  full: false
})

const { $t } = useNuxtApp()
const { user, restore } = useAuth()
const { unread, refresh: refreshBadge } = useNotifications()

const items = ref<any[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref('')

async function load() {
  if (!user.value) return
  loading.value = true
  error.value = ''
  try {
    const result = await apiFetch<any>(`/v1/notifications?limit=${props.limit}`)
    items.value = result.results
    unread.value = result.unread
  } catch (caught) {
    error.value = apiErrorMessage(caught, $t)
  } finally {
    loading.value = false
    loaded.value = true
  }
}

async function markAllRead() {
  error.value = ''
  try {
    await apiFetch('/v1/notifications/read', { method: 'POST', body: {} })
    items.value = items.value.map(item => ({ ...item, is_read: true }))
    await refreshBadge()
  } catch (caught) {
    error.value = apiErrorMessage(caught, $t)
  }
}

async function open(item: any) {
  if (!item.is_read) {
    try {
      await apiFetch('/v1/notifications/read', { method: 'POST', body: { ids: [item.id] } })
      await refreshBadge()
    } catch {
      // Still go to the post; it will be marked read next time.
    }
  }
  navigateTo(`/community/post/${item.post_id}`)
}

onMounted(async () => {
  await restore()
  await load()
})
watch(user, load)

function messageFor(item: any) {
  const key = item.kind === 'accepted' ? 'notifications.accepted' : 'notifications.answered'
  // No name means the person wrote anonymously - say so rather than a dash.
  return $t(key, { actor: item.actor || $t('community.anonymous') })
}
</script>

<template>
  <section v-if="user && (full || items.length || loading)" class="panel blk blk--plain">
    <div class="head">
      <h2>
        {{ $t('notifications.title') }}
        <span v-if="unread > 0" class="pill pill--warn">{{ $t('notifications.unread', { count: unread }) }}</span>
      </h2>
      <button v-if="unread > 0" class="btn btn--ghost btn--small" @click="markAllRead">
        {{ $t('notifications.markAllRead') }}
      </button>
    </div>

    <Skeleton v-if="loading && !loaded" :lines="3" />

    <p v-else-if="error" class="tiny bad-text" role="alert">{{ error }}</p>

    <ul v-else-if="items.length" class="list">
      <li v-for="item in items" :key="item.id" :class="{ unread: !item.is_read }">
        <button class="item" @click="open(item)">
          <span class="dot" aria-hidden="true" />
          <span class="message">{{ messageFor(item) }}</span>
          <span class="title small">{{ item.post_title }}</span>
          <span v-if="item.excerpt" class="excerpt tiny muted">{{ item.excerpt }}</span>
        </button>
      </li>
    </ul>

    <p v-else class="small muted empty">
      {{ $t('notifications.empty') }}<br>{{ $t('notifications.emptyHint') }}
    </p>

    <NuxtLink v-if="!full && items.length" to="/notifications" class="small more">
      {{ $t('notifications.viewAll') }}
    </NuxtLink>
  </section>
</template>

<style scoped>
.head { display: flex; align-items: center; justify-content: space-between; gap: var(--s3); margin-bottom: 8px; }
.head h2 { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; font-size: var(--text-block); }
.list { margin: 0; padding: 0; list-style: none; }
.list li + li { border-top: 1px solid var(--border); }
.item { display: grid; grid-template-columns: 10px minmax(0, 1fr); gap: 2px 12px; width: 100%; min-height: 56px; padding: 14px 4px; border: 0; background: none; color: var(--text); font: inherit; text-align: left; cursor: pointer; }
.item > * { grid-column: 2; }
.item > .dot { grid-column: 1; align-self: center; width: 9px; height: 9px; border-radius: 50%; }
.item:hover .title { color: var(--brand); }
.unread .dot { background: var(--art-orange); }
.unread .message { font-weight: 700; }
.excerpt { display: block; }
.empty { margin: 0; line-height: 1.7; }
.more { display: inline-flex; align-items: center; min-height: 44px; }
.bad-text { color: var(--danger); }
</style>
