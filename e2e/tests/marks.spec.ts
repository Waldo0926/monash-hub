import { expect, test } from '@playwright/test'

test('import retains each retake and appends attempts for an existing code', async ({ page }) => {
  await page.goto('/marks')
  await page.getByRole('button', { name: '导入', exact: true }).click()
  await page.locator('.paste-box').fill('FIT1008 6 40 N\nFIT1008 6 80 HD')
  await page.getByRole('button', { name: '加入这些课程', exact: true }).click()
  const rows = page.locator('li.row')
  await expect(rows).toHaveCount(2)
  await expect(rows.nth(0).locator('input[type=number]').nth(0)).toHaveValue('40')
  await expect(rows.nth(1).locator('input[type=number]').nth(0)).toHaveValue('80')

  await page.getByRole('button', { name: '导入', exact: true }).click()
  await page.locator('.paste-box').fill('FIT1008 6 70 D')
  await page.getByRole('button', { name: '加入这些课程', exact: true }).click()
  await expect(rows).toHaveCount(3)
  await page.reload()
  await expect(rows).toHaveCount(3)
})

test('the final exam target works from a level alone and survives a reload', async ({ page }) => {
  await page.goto('/marks')
  await page.waitForLoadState('networkidle')
  const cards = page.locator('#final .card')
  await expect(cards).toHaveCount(4)
  await cards.first().locator('.level').selectOption('2')
  const rows = cards.first().locator('.items li')
  await expect(rows).toHaveCount(2)
  await rows.nth(0).locator('input').nth(1).fill('60')
  await rows.nth(0).locator('input').nth(2).fill('15/20')
  await rows.nth(1).locator('input').nth(1).fill('40')
  // 45 of the 60 are in, so a pass needs 5 more out of 40
  await expect(cards.first().locator('.goal').first()).toContainText('12.5')
  await page.reload()
  await expect(cards.first().locator('.goal').first()).toContainText('12.5')
})
