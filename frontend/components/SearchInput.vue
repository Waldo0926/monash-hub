<script setup lang="ts">
// The main way into the product. Submitting always lands on unified search,
// so a student never has to decide which section their question belongs to.
const props = withDefaults(
  defineProps<{
    modelValue?: string
    placeholder?: string
    autofocus?: boolean
    big?: boolean
  }>(),
  { modelValue: '', placeholder: '', big: false }
)
const { $t } = useNuxtApp()
const { cnReadonly } = useSiteMode()
const { locale } = useLocale()
const resolvedPlaceholder = computed(() => {
  if (props.placeholder) return props.placeholder
  if (cnReadonly.value) {
    return locale.value === 'zh' ? '搜索课程代码、学位或官方政策…' : 'Search units, degrees or official guides…'
  }
  return $t('search.placeholder')
})
const emit = defineEmits<{ (e: 'update:modelValue', value: string): void; (e: 'submit', value: string): void }>()

// The header and the page can both render a search box, so the id has to be
// unique or the two labels point at the same input.
const inputId = useId()
const value = ref(props.modelValue)
watch(() => props.modelValue, v => { value.value = v })

function submit() {
  emit('update:modelValue', value.value)
  emit('submit', value.value.trim())
}
</script>

<template>
  <form class="search" :class="{ big }" role="search" @submit.prevent="submit">
    <label class="visually-hidden" :for="inputId">{{ $t('search.label') }}</label>
    <PlanIcon name="search" class="lead-icon" :size="big ? 22 : 19" />
    <input
      :id="inputId"
      v-model="value"
      class="field"
      type="search"
      :placeholder="resolvedPlaceholder"
      :autofocus="autofocus"
      autocomplete="off"
    >
    <button class="btn btn--ink" type="submit">{{ $t('search.button') }}</button>
  </form>
</template>

<style scoped>
/* One pill with the button sitting inside it. The ring goes round the whole
   pill when the input has focus. */
.search {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  height: 52px;
  padding: 0 5px 0 18px;
  border-radius: var(--radius-pill);
  background: var(--surface);
  box-shadow: inset 0 0 0 1.5px var(--border);
}
.search:focus-within { box-shadow: inset 0 0 0 2px var(--blue); }
.lead-icon { flex: none; color: var(--muted); }
.field { flex: 1; width: auto; min-width: 0; height: 100%; min-height: 0; padding: 0; border: 0; border-radius: 0; background: transparent; }
.field:focus, .field:focus-visible { outline: none; background: transparent; }
.field::-webkit-search-cancel-button { -webkit-appearance: none; }
.btn { flex: none; min-height: 42px; padding: 0 18px; }
.big { height: 60px; padding: 0 7px 0 22px; box-shadow: inset 0 0 0 1.5px var(--border), var(--shadow); }
.big:focus-within { box-shadow: inset 0 0 0 2px var(--blue), var(--shadow); }
.big .field { font-size: 1.0625rem; }
.big .btn { min-height: 46px; padding: 0 22px; }
@media (max-width: 700px) {
  .big { height: 54px; padding: 0 6px 0 18px; }
  .big .field { font-size: 1rem; }
  .big .btn { min-height: 42px; padding: 0 17px; }
}
</style>
