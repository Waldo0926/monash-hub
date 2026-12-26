// The free study tools: reached from the home page and the menu, one page each.
import { expect, test } from '@playwright/test'
import { words } from './words'

test('the home page lists the free tools before the other ones', async ({ page }) => {
  await page.goto('/')
  const headings = await page.locator('h2').allTextContents()
  const plain = headings.map(text => text.replace(/\u200b/g, '').trim())
  expect(plain.indexOf('免费学习工具')).toBeGreaterThan(-1)
  expect(plain.indexOf('免费学习工具')).toBeLessThan(plain.indexOf('更多工具'))
  await page.locator('a.free-tool', { hasText: 'Study Kit' }).click()
  await expect(page).toHaveURL(/\/tools\/study-kit$/)
  await expect(page.locator('h1')).toHaveText('Study Kit')
})

test('the all tools menu links every free tool', async ({ page }) => {
  await page.goto('/units')
  const phone = page.locator('.mobile-nav button')
  const desktop = page.locator('[aria-controls="all-tools"]')
  await page.waitForLoadState('networkidle')
  await (await phone.isVisible() ? phone : desktop).click()
  const menu = page.locator('.groups:visible')
  for (const slug of ['study-kit', 'attendance', 'ed-web', 'wechat-bot']) {
    await expect(menu.locator(`a[href="/tools/${slug}"]`)).toBeVisible()
  }
})

test('a sample answer changes with its button', async ({ page }) => {
  await page.goto('/tools/study-kit')
  await page.waitForLoadState('networkidle')
  await page.getByRole('button', { name: words('找知识点') }).click()
  await expect(page.locator('.question')).toHaveText(words('回归分析是哪周讲的？在讲义第几页？'))
})

test('a tool that does not exist is a 404', async ({ page }) => {
  const response = await page.goto('/tools/nope')
  expect(response?.status()).toBe(404)
})
