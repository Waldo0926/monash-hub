import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { COMPANY_INFO } from '../data/company'
import { EXCHANGE_EMAIL, EXCHANGE_SERVICE } from '../data/exchangeService'
import {
  getRobotsDisallowPaths,
  getStaticSitemapPaths,
  isBooleanFlag,
  isRouteBlocked
} from '../utils/siteModePolicy'

describe('CN readonly & consulting visibility policy', () => {
  it('parses runtime boolean flags deterministically', () => {
    expect(isBooleanFlag(true, false)).toBe(true)
    expect(isBooleanFlag('true', false)).toBe(true)
    expect(isBooleanFlag('1', false)).toBe(true)
    expect(isBooleanFlag(false, true)).toBe(false)
    expect(isBooleanFlag('false', true)).toBe(false)
    expect(isBooleanFlag('0', true)).toBe(false)
    expect(isBooleanFlag(undefined, true)).toBe(true)
    expect(isBooleanFlag('', false)).toBe(false)
  })

  it('keeps UGC/auth blocked in CN readonly mode while allowing /exchange when showConsulting=true', () => {
    const cnWithConsulting = { cnReadonly: true, showConsulting: true }
    expect(isRouteBlocked('/community', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/community/post/12', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/login', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/register', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/forgot-password', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/auth/google', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/profile', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/notifications', cnWithConsulting)).toBe(true)
    expect(isRouteBlocked('/moderation', cnWithConsulting)).toBe(true)

    expect(isRouteBlocked('/exchange', cnWithConsulting)).toBe(false)
    expect(isRouteBlocked('/about', cnWithConsulting)).toBe(false)
    expect(isRouteBlocked('/parents', cnWithConsulting)).toBe(false)
    expect(isRouteBlocked('/mamo', cnWithConsulting)).toBe(false)
  })

  it('blocks /exchange independently when showConsulting=false without changing CN readonly rules', () => {
    const cnWithoutConsulting = { cnReadonly: true, showConsulting: false }
    expect(isRouteBlocked('/exchange', cnWithoutConsulting)).toBe(true)
    expect(isRouteBlocked('/exchange/', cnWithoutConsulting)).toBe(true)
    expect(isRouteBlocked('/about', cnWithoutConsulting)).toBe(false)
    expect(isRouteBlocked('/community', cnWithoutConsulting)).toBe(true)

    const overseasWithoutConsulting = { cnReadonly: false, showConsulting: false }
    expect(isRouteBlocked('/exchange', overseasWithoutConsulting)).toBe(true)
    expect(isRouteBlocked('/community', overseasWithoutConsulting)).toBe(false)
  })

  it('keeps sitemap.xml and robots.txt aligned with site mode flags', () => {
    const cnSitemap = getStaticSitemapPaths({ cnReadonly: true, showConsulting: true })
    expect(cnSitemap).toContain('/exchange')
    expect(cnSitemap).toContain('/about')
    expect(cnSitemap).not.toContain('/community')

    const cnRobots = getRobotsDisallowPaths({ cnReadonly: true, showConsulting: true })
    expect(cnRobots).toContain('/community')
    expect(cnRobots).toContain('/tree?')
    expect(cnRobots).toContain('/units/compare?')
    expect(cnRobots).not.toContain('/tree')
    expect(cnRobots).not.toContain('/units/compare')
    expect(cnRobots).not.toContain('/exchange')

    const overseasRobots = getRobotsDisallowPaths({ cnReadonly: false, showConsulting: true })
    expect(overseasRobots).toContain('/tree?')
    expect(overseasRobots).toContain('/units/compare?')
    expect(overseasRobots).toContain('/community?')
    expect(overseasRobots).not.toContain('/community')
    expect(overseasRobots).not.toContain('/tree')
    expect(overseasRobots).not.toContain('/units/compare')

    const overseasSitemap = getStaticSitemapPaths({ cnReadonly: false, showConsulting: true })
    expect(overseasSitemap).toContain('/tree')
    expect(overseasSitemap).toContain('/community')

    const hiddenConsultingSitemap = getStaticSitemapPaths({ cnReadonly: true, showConsulting: false })
    expect(hiddenConsultingSitemap).not.toContain('/exchange')
    expect(getRobotsDisallowPaths({ cnReadonly: true, showConsulting: false })).toContain('/exchange')
  })

  it('sets a clean canonical URL on /tree without query parameters', () => {
    const treeSource = readFileSync(resolve(__dirname, '../pages/tree.vue'), 'utf8')
    expect(treeSource).toContain("rel: 'canonical'")
    expect(treeSource).toContain('/tree`')
  })
})

describe('Mainland enterprise portal & compliance wording', () => {
  it('exposes verified operator details and full consulting package list', () => {
    expect(COMPANY_INFO.zh.entityRows[0]?.value).toBe('星创途（厦门）教育咨询有限公司')
    expect(COMPANY_INFO.zh.isolationItems.length).toBeGreaterThanOrEqual(6)
    expect(EXCHANGE_EMAIL).toBe('wensx0926@gmail.com')

    const pkgPrices = Object.fromEntries(EXCHANGE_SERVICE.zh.packages.map(p => [p.name, p.price]))
    expect(pkgPrices).toEqual({
      '交换项目咨询': '¥500',
      'GIP 澳洲交换': '¥3,990',
      '国际学期交换': '¥3,990',
      '国际学期交换（含签证）': '¥4,990'
    })
    expect(EXCHANGE_SERVICE.zh.process).toHaveLength(5)
    expect(EXCHANGE_SERVICE.zh.otherServices).toHaveLength(3)
    expect(EXCHANGE_SERVICE.zh.boundary.join(' ')).toContain('营业执照')
  })

  it('retains overseas parents contact copy alongside operator portal links', () => {
    const parentsSource = readFileSync(resolve(__dirname, '../pages/parents.vue'), 'utf8')
    expect(parentsSource).toContain('也是莫纳什大学马来西亚校区的授权招生代理')
    expect(parentsSource).toContain('通过作者以学校授权代理渠道办理申请')
    expect(parentsSource).toContain('星创途（厦门）教育咨询有限公司')
  })
})
