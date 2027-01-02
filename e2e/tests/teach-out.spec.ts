// A faculty notice that a unit is closing. Monash Malaysia and the Australian
// campuses publish separate lists and change units on different dates, so a
// student sees both, their own campus first, each with a link to its page.
import { expect, test } from '@playwright/test'

const MY = 'https://www.monash.edu.my/it/e2e-teach-out'
const AU = 'https://www.monash.edu/it/e2e-teach-out'

test('searching a unit that is closing shows both campuses and links both lists', async ({ page }) => {
  await page.goto('/search?q=FIT2004')
  const notice = page.locator('.teach').first()
  await expect(notice).toBeVisible()
  const regions = notice.locator('.region')
  await expect(regions).toHaveCount(2)
  await expect(regions.nth(0).getByRole('heading')).toHaveText('马来西亚校区')
  await expect(regions.nth(0)).toContainText('Final offering S2 2026')
  await expect(regions.nth(0)).toContainText('Replace with FIT3901 from 2027 (S1)')
  await expect(regions.nth(1).getByRole('heading')).toHaveText('澳大利亚校区')
  await expect(regions.nth(1)).toContainText('No longer offered')
  await expect(regions.nth(0).locator('a[rel~="external"]')).toHaveAttribute('href', MY)
  await expect(regions.nth(1).locator('a[rel~="external"]')).toHaveAttribute('href', AU)
})

test('a campus whose list leaves the unit out says so and still links its list', async ({ page }) => {
  await page.goto('/units/FIT2102')
  const regions = page.locator('.teach .region')
  await expect(regions).toHaveCount(2)
  await expect(regions.nth(0)).toContainText('这个校区的列表里没有这门课的变更说明')
  await expect(regions.nth(0)).not.toContainText('FIT3902')
  await expect(regions.nth(0).locator('a[rel~="external"]')).toHaveAttribute('href', MY)
  await expect(regions.nth(1)).toContainText('Replace with FIT3902 from 2027')
})

test('the notice links the replacement, and its page names the unit it replaces', async ({ page }) => {
  await page.goto('/units/FIT2102')
  await expect(page.locator('.teach .plan').getByRole('link', { name: 'FIT3902' })).toHaveAttribute('href', '/units/FIT3902')
  await page.goto('/units/FIT2085')
  const replaces = page.locator('.replaces')
  await expect(replaces).toContainText('Replace with FIT2085')
  await expect(replaces.getByRole('link', { name: 'FIT1018' })).toHaveAttribute('href', '/units/FIT1018')
})

test('search hides the no-results message when a teach-out notice answers a discontinued unit, and shows it when nothing matches', async ({ page }) => {
  await page.goto('/search')

  // Case 1: genuinely no results -> "没有匹配的结果" is shown.
  await page.locator('.finder input').fill('ZZZ9999')
  await page.locator('.finder button[type="submit"]').click()
  await expect(page).toHaveURL(/\/search\?q=ZZZ9999/)
  await expect(page.getByText('没有匹配的结果')).toBeVisible()

  // Case 2: discontinued unit with teach-out notice and no search results ->
  // notice stays visible and "没有匹配的结果" is hidden.
  await page.route('**/api/v1/search?*', route => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify({ query: 'FIT2004', groups: [] })
  }))
  await page.route('**/api/v1/ask*', route => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify({
      query: 'FIT2004',
      answer_type: 'unit_closed',
      title: 'FIT2004 is not offered in 2027',
      title_key: 'unitClosed.title',
      title_params: { code: 'FIT2004', year: 2027 },
      blocks: [
        {
          type: 'verdict',
          key: 'unitClosed.verdict',
          text: 'FIT2004 is in the 2026 Handbook but not in the 2027 one.',
          params: { code: 'FIT2004', year: 2027, last: 2026 }
        },
        {
          type: 'teach_out',
          entries: [{
            change: 'No longer offered',
            course: 'BCS',
            plan: 'Replace with FIT3234 (S1 and S2)',
            source: 'it-undergraduate-re-enrolment-malaysia',
            applies_to: 'malaysia'
          }],
          sources: {
            'it-undergraduate-re-enrolment-malaysia': {
              title: 'Malaysia IT course changes',
              url: MY,
              last_checked: '2026-12-22T00:00:00+00:00',
              applies_to: 'malaysia'
            }
          },
          pages: {
            'it-undergraduate-re-enrolment-malaysia': {
              title: 'Malaysia IT course changes',
              url: MY,
              last_checked: '2026-12-22T00:00:00+00:00',
              applies_to: 'malaysia'
            }
          }
        }
      ],
      sources: [],
      suggestions: []
    })
  }))

  await page.locator('.finder input').fill('FIT2004')
  await page.locator('.finder button[type="submit"]').click()
  await expect(page).toHaveURL(/\/search\?q=FIT2004/)
  await expect(page.locator('.teach')).toBeVisible()
  await expect(page.locator('.teach')).toContainText('FIT3234')
  await expect(page.getByText('没有匹配的结果')).toHaveCount(0)
})
