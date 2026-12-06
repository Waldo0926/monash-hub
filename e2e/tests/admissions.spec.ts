// Both desktop and phone use the disposable stack's synthetic fees.
import { expect, test } from '@playwright/test'

test('fees page focuses on tuition fees without application-status notices', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', e => errors.push(e.message))
  await page.goto('/fees')

  await expect(page.locator('.tr .name')).toHaveCount(2)
  await expect(page.locator('.tr .name').first()).toContainText('Bachelor of Psychology')
  await expect(page.locator('.tr .name').nth(1)).toContainText('Master of Professional Counselling')

  await expect(page.locator('.admissions-notice')).toHaveCount(0)
  await expect(page.locator('.source-coverage')).toHaveCount(0)
  await expect(page.locator('.intake-evidence')).toHaveCount(0)
  await expect(page.locator('.admissions-filter')).toHaveCount(0)
  await expect(page.locator('.intake-status-filter')).toHaveCount(0)

  const search = page.locator('.page input.filter[type="search"]')
  await search.fill('Counselling')
  await expect(page).toHaveURL(/q=Counselling/)
  await expect(page.locator('.tr .name')).toHaveCount(1)
  await expect(page.locator('.tr .name')).toContainText('Master of Professional Counselling')

  await page.reload()
  await expect(search).toHaveValue('Counselling')
  await expect(page.locator('.tr .name')).toHaveCount(1)
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)).toBe(true)
  expect(errors).toEqual([])
})
