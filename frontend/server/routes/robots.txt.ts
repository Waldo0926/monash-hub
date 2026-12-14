/**
 * Dynamic robots.txt so each deployment points crawlers at its own Sitemap URL
 * and omits disabled routes in China read-only / consulting-hidden modes.
 */
import { getRobotsDisallowPaths, isBooleanFlag } from '~/utils/siteModePolicy'

export default defineEventHandler((event) => {
  const config = useRuntimeConfig()
  const site = config.public.siteUrl.replace(/\/$/, '')
  const cnReadonly = isBooleanFlag(config.public.cnReadonlyMode, false)
  const showConsulting = isBooleanFlag(config.public.showConsultingServices, true)

  const lines = [
    '# Public pages are meant to be indexed; account and search pages are not.',
    'User-agent: *',
    'Allow: /',
    ...getRobotsDisallowPaths({ cnReadonly, showConsulting }).map(path => `Disallow: ${path}`),
    '',
    `Sitemap: ${site}/sitemap.xml`,
    ''
  ]

  setHeader(event, 'content-type', 'text/plain; charset=utf-8')
  return lines.join('\n')
})
