import { describe, expect, it } from 'vitest'
import { ZWSP, makeSegmenter, needsWrap, wrapWords } from '../utils/zhWrap'

const segmenter = makeSegmenter()!
const parts = (text: string, heading = false) => wrapWords(text, segmenter, heading).split(ZWSP)

describe('zhWrap', () => {
  it('only adds zero-width spaces, never changes the words', () => {
    const text = '退课记 Withdrawn 的最后一天，之后记 Withdrawn Fail（12:30 前）'
    expect(wrapWords(text, segmenter).replaceAll(ZWSP, '')).toBe(text)
  })

  it('keeps words whole and punctuation with the word before it', () => {
    const got = parts('马来西亚和澳大利亚校区都能查，资料附官网原页')
    expect(got.some(part => part.startsWith('，'))).toBe(false)
    expect(got.join('|')).toContain('马来西亚')
  })

  it('does not split times and decimals', () => {
    expect(parts('截止时间是23:55之前').join('|')).toContain('23:55')
    expect(parts('平均分是76.5左右').join('|')).toContain('76.5')
  })

  it('keeps 等 with the list it ends', () => {
    expect(parts('修完可以选FIT3080、FIT3143\u00a0等').at(-1)).toBe('FIT3143\u00a0等')
  })

  it('breaks a heading of short phrases at its punctuation only', () => {
    expect(parts('查课程、查政策、排选课', true)).toEqual(['查课程、', '查政策、', '排选课'])
  })

  it('leaves English, Japanese, short and already treated text alone', () => {
    expect(needsWrap('Special consideration')).toBe(false)
    expect(needsWrap('すべての日程を見る')).toBe(false)
    expect(needsWrap('全部日期')).toBe(false)
    expect(needsWrap(`课程${ZWSP}查询工具`)).toBe(false)
  })
})
