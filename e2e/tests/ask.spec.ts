// The floating 提问 button: on every page, in place while scrolling, and out of
// the way of what else sits at the bottom of the screen.
import { expect, test, type Page } from '@playwright/test'

const button = (page: Page) => page.locator('.ask-fab')

test('the ask button stays in view while the page scrolls and opens the panel', async ({ page }) => {
  await page.goto('/')
  await page.waitForLoadState('networkidle')
  await expect(button(page)).toBeInViewport()
  const before = await button(page).boundingBox()
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight))
  await expect(button(page)).toBeInViewport()
  expect((await button(page).boundingBox())!.y).toBeCloseTo(before!.y, 0)

  await button(page).click()
  await expect(page.locator('#site-assistant')).toBeVisible()
  await expect(button(page)).toBeHidden()
  await page.keyboard.press('Escape')
  await expect(page.locator('#site-assistant')).toBeHidden()
  await expect(button(page)).toBeFocused()
})

test('the ask button does not cover the phone tab bar', async ({ page }) => {
  await page.goto('/units')
  await page.waitForLoadState('networkidle')
  const bar = page.locator('.mobile-nav')
  test.skip(!(await bar.isVisible()), 'only phones have the tab bar')
  const fab = (await button(page).boundingBox())!
  // They share one row: the bar ends before the button starts.
  const row = (await bar.boundingBox())!
  expect(row.x + row.width).toBeLessThanOrEqual(fab.x)
  expect(fab.x + fab.width).toBeLessThanOrEqual(page.viewportSize()!.width)
})
