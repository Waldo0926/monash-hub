import { existsSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { STUDY_TOOLS, TOOL_PICKS, docsUrl, findStudyTool } from '../data/studyTools'
import { getStaticSitemapPaths, isRouteBlocked } from '../utils/siteModePolicy'

describe('study tools', () => {
  it('has a page for each tool on both sites and in both sitemaps', () => {
    for (const cnReadonly of [true, false]) {
      const paths = getStaticSitemapPaths({ cnReadonly, showConsulting: true })
      for (const path of ['/tools', ...STUDY_TOOLS.map(tool => `/tools/${tool.slug}`)]) {
        expect(paths).toContain(path)
        expect(isRouteBlocked(path, { cnReadonly, showConsulting: true })).toBe(false)
      }
    }
  })

  it('only shows pictures that are in the repo', () => {
    for (const shot of STUDY_TOOLS.flatMap(tool => tool.shots ?? [])) {
      for (const file of [shot.zh, shot.en]) {
        expect(existsSync(resolve(__dirname, '../public', file.slice(1))), file).toBe(true)
      }
    }
  })

  it('points every suggestion at a real tool', () => {
    for (const pick of TOOL_PICKS) expect(findStudyTool(pick.slug)).toBeTruthy()
    expect(findStudyTool('nope')).toBeUndefined()
  })

  it('links the guide in the reader\'s language', () => {
    expect(docsUrl('study-kit', true)).toBe('https://docs.sxwen.com/zh-cn/study-kit/')
    expect(docsUrl('', false)).toBe('https://docs.sxwen.com/')
  })
})
