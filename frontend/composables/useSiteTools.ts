/**
 * Every section of the site, in one list.
 *
 * The header menu, the phone sheet, the footer and the home page all read from
 * here, so a page added once shows up everywhere. China read-only mode leaves
 * the community out, and the consulting page follows its own switch.
 */
import { STUDY_TOOLS } from '~/data/studyTools'

export type Tint = 'lime' | 'sky' | 'peach' | 'pink' | 'butter'

export interface NavTool {
  key: string
  to: string
  label: string
  icon: string
}

export interface ToolGroup {
  title: string
  tint: Tint
  /** Takes a whole row of the menu, with a link to the page about the group. */
  more?: { to: string; label: string }
  items: NavTool[]
}

export function useSiteTools() {
  const { $t } = useNuxtApp()
  const { locale } = useLocale()
  const { cnReadonly, showConsulting } = useSiteMode()

  const tool = (key: string, to: string, icon: string): NavTool => ({ key, to, icon, label: $t(`tools.${key}`) })

  const all = computed<Record<string, NavTool>>(() => Object.fromEntries([
    tool('units', '/units', 'book'),
    tool('courses', '/courses', 'degree'),
    tool('plan', '/plan', 'columns'),
    tool('tree', '/tree', 'tree'),
    tool('electives', '/electives', 'search'),
    tool('compare', '/units/compare', 'repeat'),
    tool('marks', '/marks', 'bars'),
    tool('graduation', '/graduation-checklist', 'check'),
    tool('dates', '/dates', 'calendar'),
    tool('fees', '/fees', 'wallet'),
    tool('parents', '/parents', 'heart'),
    tool('guides', '/guides', 'page'),
    tool('mamo', '/mamo', 'bookmark'),
    tool('about', '/about', 'building'),
    ...STUDY_TOOLS.map(item => ({ key: item.slug, to: `/tools/${item.slug}`, icon: item.icon, label: locale.value === 'zh' ? item.name.zh : item.name.en })),
    ...(showConsulting.value ? [{ ...tool('exchange', '/exchange', 'repeat'), ...(cnReadonly.value ? { label: $t('tools.consulting') } : {}) }] : []),
    ...(cnReadonly.value ? [] : [tool('school', '/school', 'user'), tool('community', '/community', 'chat')])
  ].map(item => [item.key, item])))

  /** The named tools, in that order, minus any this site does not have. */
  const pick = (...keys: string[]) => keys.flatMap(key => all.value[key] ?? [])

  const groups = computed<ToolGroup[]>(() => [
    { title: $t('tools.group.study'), tint: 'butter', items: pick('units', 'courses', 'plan', 'tree', 'electives', 'compare') },
    { title: $t('tools.group.marks'), tint: 'pink', items: pick('school', 'marks', 'graduation', 'dates') },
    { title: $t('tools.group.costs'), tint: 'peach', items: pick('fees', 'parents', 'exchange') },
    { title: $t('tools.group.reading'), tint: 'sky', items: pick('guides', 'mamo', 'about', 'community') },
    {
      title: $t('tools.group.free'),
      tint: 'lime',
      more: { to: '/tools', label: $t('tools.intro') },
      items: pick('study-kit', 'attendance', 'ed-web', 'wechat-bot')
    }
  ])

  return { all, groups, pick }
}

/** True on the page itself and on the pages under it. */
export function isUnder(path: string, to: string): boolean {
  // The year comparison lives under /units but is a tool of its own.
  if (path.startsWith('/units/compare')) return to === '/units/compare'
  if (to === '/plan' && path === '/plans') return true
  return path === to || path.startsWith(`${to}/`)
}
