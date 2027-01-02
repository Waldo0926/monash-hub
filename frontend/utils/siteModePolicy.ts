/**
 * Pure routing, sitemap, and robots.txt policy helpers for China mainland
 * read-only mode (`CN_READONLY_MODE`) and the independent consulting display
 * toggle (`NUXT_PUBLIC_SHOW_CONSULTING_SERVICES`).
 */

export const READONLY_BLOCKED_PREFIXES = [
  '/community',
  '/school',
  '/login',
  '/register',
  '/forgot-password',
  '/auth',
  '/profile',
  '/notifications',
  '/moderation'
] as const

export const CONSULTING_PREFIXES = ['/exchange'] as const

export interface SiteModePolicyOptions {
  cnReadonly: boolean
  showConsulting: boolean
}

export function isBooleanFlag(value: unknown, defaultValue = false): boolean {
  if (value === true || value === 'true' || value === '1') return true
  if (value === false || value === 'false' || value === '0') return false
  return defaultValue
}

function matchesPrefix(cleanPath: string, prefix: string): boolean {
  return cleanPath === prefix || cleanPath.startsWith(`${prefix}/`)
}

export function isRouteBlocked(path: string, opts: SiteModePolicyOptions): boolean {
  const clean = path.replace(/\/+$/, '') || '/'
  if (opts.cnReadonly && READONLY_BLOCKED_PREFIXES.some(prefix => matchesPrefix(clean, prefix))) {
    return true
  }
  if (!opts.showConsulting && CONSULTING_PREFIXES.some(prefix => matchesPrefix(clean, prefix))) {
    return true
  }
  return false
}

export function getStaticSitemapPaths(opts: SiteModePolicyOptions): string[] {
  return [
    '/',
    '/units',
    '/courses',
    '/guides',
    ...(opts.cnReadonly ? [] : ['/community', '/school']),
    ...(opts.showConsulting ? ['/exchange'] : []),
    '/plan',
    '/tree',
    '/marks',
    '/mamo',
    '/dates',
    '/fees',
    '/parents',
    '/electives',
    '/about',
    '/tools',
    '/tools/study-kit',
    '/tools/attendance',
    '/tools/ed-web',
    '/tools/wechat-bot',
    '/privacy'
  ]
}

export function getRobotsDisallowPaths(opts: SiteModePolicyOptions): string[] {
  return [
    '/login',
    '/register',
    '/forgot-password',
    '/profile',
    '/notifications',
    '/moderation',
    '/search',
    '/tree?',
    '/units/compare?',
    ...(opts.cnReadonly ? ['/community', '/school'] : ['/community?']),
    ...(opts.showConsulting ? [] : ['/exchange'])
  ]
}
