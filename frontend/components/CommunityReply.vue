<script setup lang="ts">
/**
 * One reply, and the replies to it.
 *
 * Recursive because a conversation is: someone answers a question, someone
 * else asks about the answer, and the first person comes back. A flat list can
 * hold all three and cannot say which remark is about which.
 *
 * Nesting is indented for two levels and then stops indenting. Past that the
 * thread is a conversation between two people rather than a tree, and column
 * width matters more than depth.
 */
const props = defineProps<{
  reply: any
  depth: number
  canAccept: boolean
  signedIn: boolean
  busy?: boolean
}>()
const emit = defineEmits<{
  vote: [id: number]
  accept: [id: number]
  report: [id: number]
  remove: [id: number]
  reply: [payload: { parentId: number; body: string; anonymous: boolean }]
}>()
const { $t } = useNuxtApp()

const open = ref(false)
const draft = ref('')
const anonymous = ref(false)

function send() {
  const body = draft.value.trim()
  if (!body) return
  emit('reply', { parentId: props.reply.id, body, anonymous: anonymous.value })
  draft.value = ''
  anonymous.value = false
  open.value = false
}

const who = computed(() =>
  props.reply.anonymous
    ? props.reply.is_mine
      ? $t('community.anonymousMine')
      : $t('community.anonymous')
    : props.reply.author
)
</script>

<template>
  <article class="reply" :class="{ 'reply--accepted': reply.is_accepted }">
    <p v-if="reply.deleted" class="tiny muted deleted">{{ $t('community.replyDeleted') }}</p>
    <template v-else>
    <p class="tiny muted byline">
      <span :class="{ anon: reply.anonymous }">{{ who }}</span>
      <span v-if="reply.is_accepted" class="tag"> {{ $t('community.acceptedBy') }}</span>
    </p>
    <p class="pre body">{{ reply.body }}</p>

    <div class="actions">
      <button
        class="like"
        :class="{ 'like--on': reply.viewer_voted }"
        type="button"
        :aria-pressed="reply.viewer_voted"
        @click="emit('vote', reply.id)"
      >{{ reply.viewer_voted ? '♥' : '♡' }} {{ reply.vote_count }}</button>

      <button v-if="signedIn" class="link" type="button" @click="open = !open">
        {{ $t('community.reply') }}
      </button>
      <button
        v-if="canAccept && !reply.is_accepted && depth === 0"
        class="link"
        type="button"
        @click="emit('accept', reply.id)"
      >{{ $t('community.markHelpful') }}</button>
      <button class="link" type="button" @click="emit('report', reply.id)">
        {{ $t('community.report') }}
      </button>
      <button v-if="reply.is_mine" class="link" type="button" @click="emit('remove', reply.id)">
        {{ $t('community.delete') }}
      </button>
    </div>

    <div v-if="open" class="composer">
      <textarea
        v-model="draft"
        class="field"
        rows="3"
        :placeholder="$t('community.replyPlaceholder')"
      />
      <label class="anon-check">
        <input v-model="anonymous" type="checkbox" />
        <span>{{ $t('community.postAnonymously') }}</span>
      </label>
      <div class="composer-actions">
        <button class="btn btn--small" :disabled="busy" type="button" @click="send">
          {{ $t('community.postReply') }}
        </button>
        <button class="link" type="button" @click="open = false">
          {{ $t('community.cancel') }}
        </button>
      </div>
    </div>
    </template>

    <div v-if="reply.replies?.length" class="children" :class="{ flat: depth >= 1 }">
      <CommunityReply
        v-for="child in reply.replies"
        :key="child.id"
        :reply="child"
        :depth="depth + 1"
        :can-accept="canAccept"
        :signed-in="signedIn"
        :busy="busy"
        @vote="emit('vote', $event)"
        @accept="emit('accept', $event)"
        @report="emit('report', $event)"
        @remove="emit('remove', $event)"
        @reply="emit('reply', $event)"
      />
    </div>
  </article>
</template>

<style scoped>
.reply { padding: 4px 0; }
.reply .reply { padding-top: 14px; }
.reply--accepted { margin: -8px; padding: 14px; border-radius: var(--radius); background: var(--success-bg); }
.byline { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); margin: 0 0 6px; }
.anon, .deleted { font-style: italic; }
.tag { padding: 2px 10px; border-radius: var(--radius-pill); background: var(--pill-ok-bg); color: var(--pill-ok); font-weight: 600; }
.body { margin: 0 0 6px; line-height: 1.7; overflow-wrap: anywhere; }
.deleted { margin: 0 0 var(--s2); }
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 16px; }
.like { min-height: 40px; padding: 0 14px; border: 0; border-radius: var(--radius-pill); background: var(--surface-2); color: var(--on-block); font: inherit; font-size: var(--text-sm); font-weight: 600; cursor: pointer; }
.like--on { background: var(--danger-bg); color: var(--danger); }
.link { min-height: 40px; padding: 0; border: 0; background: none; color: var(--on-block); font: inherit; font-size: var(--text-sm); cursor: pointer; }
.link:hover { color: var(--brand); text-decoration: underline; }
.composer { display: grid; gap: var(--s2); margin-top: var(--s2); }
.composer .field { resize: vertical; }
.anon-check { display: flex; align-items: center; gap: var(--s2); min-height: 44px; font-size: var(--text-sm); }
.anon-check input { width: 20px; height: 20px; accent-color: var(--blue); }
.composer-actions { display: flex; align-items: center; gap: var(--s3); }

/* Indent twice, then stop: past that it is two people talking, and the column
   is worth more than the depth. */
.children { margin: 10px 0 0 var(--s4); padding-left: var(--s4); border-left: 2px solid var(--border); }
.children.flat { margin-left: 0; padding-left: 0; border-left: 0; }
@media (max-width: 600px) { .children { margin-left: 4px; padding-left: var(--s3); } }
</style>
