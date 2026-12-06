export function useSectionNavigation() {
  const { $t } = useNuxtApp()
  const { cnReadonly } = useSiteMode()

  return computed(() => {
    const items = [
      { to: '/guides', label: $t('nav.guides'), icon: 'page' },
      { to: '/units', label: $t('nav.units'), icon: 'book' },
      { to: '/courses', label: $t('nav.courses'), icon: 'degree' },
      { to: '/plan', label: $t('nav.plan'), icon: 'columns' },
      { to: '/tree', label: $t('nav.tree'), icon: 'tree' },
      { to: '/electives', label: $t('nav.electives'), icon: 'sparkles' },
      { to: '/marks', label: $t('nav.marks'), icon: 'percent' },
      { to: '/fees', label: $t('nav.fees'), icon: 'calendar' },
      { to: '/mamo', label: $t('nav.mamo'), icon: 'pin' }
    ]
    if (!cnReadonly.value) {
      items.push({ to: '/community', label: $t('nav.community'), icon: 'chat' })
      items.push({ to: '/exchange', label: $t('nav.exchange'), icon: 'repeat' })
    }
    return items
  })
}

export interface HeaderNavItem {
  to?: string
  label: string
  accent?: boolean
  children?: { to: string; label: string }[]
}

/**
 * Desktop header navigation: guides, units and courses come first, planning and
 * fee tools share one compact menu to keep the top bar airy on a single line,
 * high-frequency WAM/GPA sits at the top level, and the parents entry stands out
 * cleanly for families.
 */
export function useHeaderNavigation() {
  const { $t } = useNuxtApp()
  const { cnReadonly } = useSiteMode()
  const { locale } = useLocale()

  return computed<HeaderNavItem[]>(() => {
    const zh = locale.value === 'zh'
    const items: HeaderNavItem[] = [
      { to: '/guides', label: $t('nav.guides') },
      { to: '/units', label: $t('nav.units') },
      { to: '/courses', label: $t('nav.courses') },
      {
        label: $t('nav.tools'),
        children: [
          { to: '/plan', label: $t('nav.plan') },
          { to: '/tree', label: $t('nav.tree') },
          { to: '/electives', label: $t('nav.electives') },
          { to: '/fees', label: zh ? $t('nav.fees') : 'Fees' },
          { to: '/dates', label: zh ? '重要日期' : 'Key dates' }
        ]
      },
      { to: '/marks', label: 'WAM/GPA' },
      { to: '/mamo', label: $t('nav.mamo') }
    ]
    if (!cnReadonly.value) {
      items.push({ to: '/community', label: $t('nav.community') })
    }
    items.push({ to: '/parents', label: zh ? $t('nav.parents') : 'Parents', accent: true })
    return items
  })
}
