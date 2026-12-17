import posts from './mamo-posts.json'

/**
 * 马莫百科 — the WeChat account, and the posts on it.
 *
 * The post list lives in mamo-posts.json so that one file feeds every place
 * that shows it: this site, /api/v1/public/mamo (the mainland site and the
 * mini program) and the wechat-bot. The bot adds a post there itself when the
 * author sends it an article link, so keep the file plain JSON, newest first.
 *
 * Titles are the account's own, and the article links are not searchable
 * (WeChat's mp.weixin.qq.com pages are not indexed), so they come from the
 * author or the account's own pages. A post with an empty `url` renders as
 * plain text rather than a dead link. `mainland` holds the wording the mainland
 * site and mini program use, when it differs.
 *
 * Covers are the account's own cover images, resized and kept in
 * frontend/public/img/mamo/. WeChat's image CDN refuses hotlinks from other
 * sites, so linking to it directly would show a placeholder instead. Not
 * public/mamo/: a folder named like the page makes /mamo redirect to /mamo/.
 * A post without a cover gets a plain tile with its topic on it.
 */
export type MamoTopic = 'arrival' | 'visa' | 'exchange' | 'policy' | 'tools'

/** The order the filter chips appear in. */
export const MAMO_TOPICS: MamoTopic[] = ['policy', 'arrival', 'visa', 'exchange', 'tools']

export interface MamoPost {
  url: string
  date: string
  title: string
  topic: MamoTopic
  summary?: string
  /** Path under public/, e.g. /img/mamo/foo.jpg. */
  cover?: string
  mainland?: { title?: string; summary?: string }
}

export const MAMO_ACCOUNT = {
  name: '马莫百科',
  region: '马来西亚',
  channel: '马莫百科Waldo学长',
  /** Personal WeChat ID the author gave for readers who want to ask something. */
  wechatId: 'MonashGuide',
  /** The account's own description, as written on its profile page. */
  about:
    '由马莫（Monash University Malaysia）在读学生运营，专注分享新生申请、学分减免、' +
    '选课学习、校园生活、国际交换及校园资讯等，内容结合个人真实经历与官方政策整理，' +
    '希望帮你少走弯路、更快适应马莫生活，欢迎关注、交流与咨询～'
}

/** Newest first, the way the account itself lists them. */
export const MAMO_POSTS: MamoPost[] = posts as MamoPost[]
