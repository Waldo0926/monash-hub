/**
 * Light / dark theme preference.
 *
 * Stored in the `mh_theme` cookie ("auto" | "light" | "dark") so SSR can emit
 * `data-theme` on <html> immediately with no light-to-dark flash on reload.
 */
export type ThemePreference = 'auto' | 'light' | 'dark'

const COOKIE = 'mh_theme'
const YEAR_SECONDS = 60 * 60 * 24 * 365

export function useTheme() {
  const cookie = useCookie<string | null>(COOKIE, {
    maxAge: YEAR_SECONDS,
    sameSite: 'lax',
    path: '/'
  })

  const preference = useState<ThemePreference>('theme-preference', () => {
    if (cookie.value === 'light' || cookie.value === 'dark' || cookie.value === 'auto') {
      return cookie.value
    }
    return 'auto'
  })

  const systemDark = useState<boolean>('theme-system-dark', () => false)

  const resolved = computed<'light' | 'dark'>(() => {
    if (preference.value === 'dark') return 'dark'
    if (preference.value === 'light') return 'light'
    return systemDark.value ? 'dark' : 'light'
  })

  function applyDom(pref: ThemePreference) {
    if (!import.meta.client) return
    const root = document.documentElement
    if (pref === 'light' || pref === 'dark') root.setAttribute('data-theme', pref)
    else root.removeAttribute('data-theme')
  }

  function setTheme(next: ThemePreference) {
    preference.value = next
    cookie.value = next === 'auto' ? null : next
    applyDom(next)
  }

  function toggleTheme() {
    setTheme(resolved.value === 'dark' ? 'light' : 'dark')
  }

  function syncSystem() {
    if (!import.meta.client || typeof window.matchMedia !== 'function') return
    const mq = window.matchMedia('(prefers-color-scheme: dark)')
    systemDark.value = mq.matches
    applyDom(preference.value)
    const onChange = (event: MediaQueryListEvent) => {
      systemDark.value = event.matches
    }
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }

  return { preference, resolved, setTheme, toggleTheme, syncSystem }
}
