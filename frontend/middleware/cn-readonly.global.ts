/**
 * Block interactive / UGC / account routes when running in China read-only mode,
 * and block consulting showcase routes when `showConsultingServices` is false.
 *
 * Returning a 404 error in global middleware stops direct URL hits during both
 * SSR and client-side navigation, matching the backend's 403/404 API guard.
 */
import { isRouteBlocked } from '~/utils/siteModePolicy'

export default defineNuxtRouteMiddleware((to) => {
  const { cnReadonly, showConsulting } = useSiteMode()
  if (isRouteBlocked(to.path, { cnReadonly: cnReadonly.value, showConsulting: showConsulting.value })) {
    return abortNavigation(createError({ statusCode: 404, statusMessage: 'Page not found' }))
  }
})
