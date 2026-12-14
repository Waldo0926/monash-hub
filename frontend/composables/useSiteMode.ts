/**
 * Runtime feature flags for the China mainland read-only deployment and the
 * independent consulting services showcase.
 *
 * Driven by `NUXT_PUBLIC_CN_READONLY_MODE`,
 * `NUXT_PUBLIC_SHOW_CONSULTING_SERVICES`, and `NUXT_PUBLIC_SITE_OPERATOR` so
 * the exact same container image serves both the full overseas site and the
 * mainland enterprise showcase mirror while keeping interactive/UGC isolation
 * strictly enforced.
 */
import { isBooleanFlag } from '~/utils/siteModePolicy'

export function isCnReadonlyFlag(value: unknown): boolean {
  return isBooleanFlag(value, false)
}

export function useSiteMode() {
  const config = useRuntimeConfig()
  const cnReadonly = computed(() => isCnReadonlyFlag(config.public.cnReadonlyMode))
  const showConsulting = computed(() => isBooleanFlag(config.public.showConsultingServices, true))
  const siteOperator = computed(() => {
    const raw = String(config.public.siteOperator || '').trim()
    if (raw) return raw
    return cnReadonly.value ? '星创途（厦门）教育咨询有限公司' : ''
  })
  const icpNumber = computed(() => String(config.public.icpNumber || '').trim())
  return { cnReadonly, showConsulting, siteOperator, icpNumber }
}
