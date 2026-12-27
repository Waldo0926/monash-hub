import { describe, expect, it } from 'vitest'
import { readAuthorReply, readBotText } from '../utils/botText'
import { examShare, readWeights } from '../utils/weights'

const words = (text: string) => readBotText(text).paras.map(x => (x.label ? `${x.label}：` : '') + x.parts.map(p => p.text).join(''))

describe('bot reply to paragraphs and sources', () => {
  it('turns a named address into a source and links the Chinese version to it', () => {
    const { paras, links } = readBotText('期末前两周内申请\n证明材料要求：https://www.monash.edu/special-consideration/evidence\n📘 Monash Hub 中文全文：https://monashhub.secureview.tech/official/a')
    expect(paras).toHaveLength(1)
    expect(links).toEqual([
      { url: 'https://www.monash.edu/special-consideration/evidence', host: 'monash.edu', kind: 'official', label: '证明材料要求', of: undefined },
      { url: 'https://monashhub.secureview.tech/official/a', host: 'monashhub.secureview.tech', kind: 'hub', label: '中文全文', of: '证明材料要求' }
    ])
  })

  it('keeps an address inside a sentence and shows its site', () => {
    const { paras, links } = readBotText('· 交表：登录 SORS（https://sors.monash.edu.my）再选 Change of enrolment')
    expect(links).toHaveLength(0)
    expect(paras[0]).toMatchObject({ bullet: true, label: '交表' })
    expect(paras[0]!.parts[1]).toEqual({ text: 'sors.monash.edu.my', href: 'https://sors.monash.edu.my' })
  })

  it('reads numbered references and lists an address once', () => {
    const { links } = readBotText('可以延期 [1]\n参考：\n[1] Special consideration\nhttps://www.monash.edu/a\n🔗 https://www.monash.edu/a')
    expect(links.map(x => x.label)).toEqual(['[1] Special consideration'])
  })

  it('drops no word of the text', () => {
    expect(words('第一句\n· 条件：满 18 岁\n注意：费用每年会变')).toEqual(['第一句', '条件：满 18 岁', '注意：费用每年会变'])
  })
})

it('splits the author reply from its question, or leaves it as it is', () => {
  expect(readAuthorReply('关于你问的「健身房怎么办卡」，Waldo 的回复：\n去前台办')).toEqual({ about: '健身房怎么办卡', body: '去前台办' })
  expect(readAuthorReply('去前台办')).toEqual({ about: '', body: '去前台办' })
})

const answer = (key: string, rows: object[]) => ({ answer_type: 'handbook_assessment', blocks: [{ type: 'verdict', key }, { type: 'table', rows }] })
const rows = [{ name: 'Assignment 1', type: 'Project', weight: '45%' }, { name: 'Final', type: 'Examination', weight: '55%', hurdle: 'Threshold' }]

describe('assessment weights in the Ask panel', () => {
  it('adds up the exam share', () => {
    const found = answer('answer.assessment.hasExam', rows)
    expect(examShare(found, readWeights(found))).toBe(55)
  })

  it('never turns a missing exam into a claim, and leaves unclear tables alone', () => {
    const none = answer('answer.assessment.noExam', rows.slice(0, 1))
    expect(examShare(none, readWeights(none))).toBeNull()
    expect(readWeights(answer('answer.assessment.hasExam', [...rows, { name: 'Quiz', type: 'Quiz / Test', weight: null }]))).toBeNull()
  })
})
