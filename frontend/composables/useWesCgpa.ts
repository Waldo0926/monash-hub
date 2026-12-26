import type { MarksReference } from '~/utils/marks'
import { type WesData, wesCgpa } from '~/utils/mySchool'

/** The CGPA behind the results read from WES. Worked out in the browser, only the scale is fetched. */
export function useWesCgpa(wes: Ref<WesData>) {
  const reference = ref<MarksReference | null>(null)
  watch(() => wes.value.units.length, async count => {
    if (!count || reference.value || import.meta.server) return
    reference.value = await apiFetch<MarksReference>('/v1/marks/reference').catch(() => null)
  }, { immediate: true })
  return computed(() => {
    const got = reference.value && wesCgpa(wes.value, reference.value)
    return got ? `${got.sure ? '' : '≈ '}${got.value.toFixed(3)}` : ''
  })
}
