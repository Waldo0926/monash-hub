/**
 * Shared campus preference ("malaysia" or "australia") persisted in a cookie.
 *
 * Defaults to Malaysia, matching the primary audience of Monash Hub, and lets
 * the home page, unit directory, guides, and key dates stay aligned.
 */
export type PreferredCampus = 'malaysia' | 'australia'

export function useCampusPreference() {
  const campus = useCookie<PreferredCampus>('mh_home_campus', {
    default: () => 'malaysia',
    maxAge: 60 * 60 * 24 * 365,
    sameSite: 'lax',
    path: '/'
  })

  if (campus.value !== 'malaysia' && campus.value !== 'australia') {
    campus.value = 'malaysia'
  }

  return { campus }
}
