import { describe, expect, it } from 'vitest'
import { cloudflareAnalyticsScripts } from '../utils/analytics'

describe('cloudflareAnalyticsScripts', () => {
  it('returns nothing when token is empty or whitespace', () => {
    expect(cloudflareAnalyticsScripts('', false)).toEqual([])
    expect(cloudflareAnalyticsScripts('   ', false)).toEqual([])
    expect(cloudflareAnalyticsScripts(undefined, false)).toEqual([])
  })

  it('never loads in China read-only mode even when token is set', () => {
    expect(cloudflareAnalyticsScripts('abc123token', true)).toEqual([])
  })

  it('returns a deferred Cloudflare beacon script descriptor on the main site', () => {
    const scripts = cloudflareAnalyticsScripts(' abc123token ', false)
    expect(scripts).toEqual([
      {
        src: 'https://static.cloudflareinsights.com/beacon.min.js',
        defer: true,
        'data-cf-beacon': JSON.stringify({ token: 'abc123token' })
      }
    ])
  })
})
