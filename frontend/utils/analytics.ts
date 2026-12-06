export interface CloudflareBeaconScript {
  src: string
  defer: true
  'data-cf-beacon': string
}

/**
 * Build the Cloudflare Web Analytics <script> descriptor for useHead().
 *
 * Returns an empty list when no token is configured or when running in the
 * China mainland read-only mode so overseas analytics scripts never load on
 * the mainland mirror or in local test runs.
 */
export function cloudflareAnalyticsScripts(
  token: string | undefined | null,
  cnReadonly: boolean
): CloudflareBeaconScript[] {
  if (cnReadonly) return []
  const trimmed = (token ?? '').trim()
  if (!trimmed) return []
  return [
    {
      src: 'https://static.cloudflareinsights.com/beacon.min.js',
      defer: true,
      'data-cf-beacon': JSON.stringify({ token: trimmed })
    }
  ]
}
