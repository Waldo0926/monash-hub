// The unit page: what a student lands on from a search result or a shared link.
import { expect, test } from '@playwright/test'

test('the server renders the Handbook facts, so a shared link has them before any script runs', async ({ request }) => {
  const response = await request.get('/units/FIT2004')
  expect(response.status()).toBe(200)
  const html = await response.text()
  expect(html).toContain('Synthetic algorithms and data structures')
  expect(html).toContain('https://handbook.monash.edu/2026/units/FIT2004')
})

test('a unit page shows where it runs and leads to its prerequisite', async ({ page }) => {
  const problems: string[] = []
  page.on('pageerror', (error) => problems.push(error.message))
  page.on('console', (message) => {
    if (message.type() === 'error' || /hydration/i.test(message.text())) problems.push(message.text())
  })

  await page.goto('/units/FIT2004')
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(
    'FIT2004 · Synthetic algorithms and data structures'
  )
  const offerings = page.locator('#offerings')
  await expect(offerings.getByRole('row')).toHaveCount(3)
  await expect(offerings).toContainText('第一学期')
  await expect(offerings).toContainText('第二学期')
  await expect(page.locator('#assessment')).toContainText('60%')

  await page.locator('#requisites').getByRole('link', { name: /FIT1008/ }).first().click()
  await expect(page).toHaveURL(/\/units\/FIT1008$/)
  await expect(page.getByRole('heading', { level: 1 })).toContainText('FIT1008')
  // The other direction: FIT1008's page names FIT2004 as what it opens up.
  await expect(page.locator('#requisites')).toContainText('FIT2004')

  expect(problems).toEqual([])
})

test('a unit whose semesters are assessed apart shows one set at a time', async ({ page }) => {
  await page.goto('/units/FIT1099')
  const section = page.locator('#assessment')
  const choices = section.locator('.set')
  await expect(choices).toHaveCount(2)
  await expect(choices.first()).toHaveAttribute('aria-pressed', 'true')
  await expect(choices.first()).toContainText('第一学期')
  await expect(section.locator('.assess')).toHaveCount(2)
  await expect(section.locator('.assess-list')).not.toContainText('100%')
  await choices.nth(1).click()
  await expect(section.locator('.assess')).toHaveCount(1)
  await expect(section.locator('.assess-list')).toContainText('100%')
})

test('a code the Handbook does not have says so instead of showing an empty page', async ({ page }) => {
  const response = await page.goto('/units/FIT9999')
  expect(response?.status()).toBe(404)
  await expect(page.getByRole('main').getByRole('alert')).toContainText('没有找到这个内容')
})


test('unit search always links to the Handbook year comparison, without requiring a matching unit', async ({ page }) => {
  await page.goto('/units')
  const link = page.getByRole('link', { name: /比较年份|Compare years/ }).first()
  await expect(link).toBeVisible()
  await link.click()
  await expect(page).toHaveURL(/\/units\/compare$/)
  await expect(page.getByRole('heading', { name: /Handbook年份比较|Compare Handbook years/ })).toBeVisible()
  await expect(page.getByPlaceholder('FIT2102')).toBeVisible()
})

test('a single-year unit still gives a route to the comparison page', async ({ page }) => {
  await page.goto('/units/FIT2004')
  const link = page.getByRole('link', { name: /比较年份|Compare years/ }).first()
  await expect(link).toBeVisible()
  await link.click()
  await expect(page).toHaveURL(/\/units\/compare\?/)
  await expect(page.getByPlaceholder('FIT2102')).toHaveValue('FIT2004')
})

test('the electives page opens the unit list with its filters set', async ({ page }) => {
  await page.goto('/electives')
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('找选修课')
  const statuses = page.locator('.statuses button')
  await expect(statuses).toHaveCount(4)
  // Quiz or test, with no prerequisite listed: both go into the address and
  // on to the full unit list.
  await statuses.nth(1).click()
  await expect(statuses.nth(1)).toHaveAttribute('aria-pressed', 'true')
  await expect(page).toHaveURL(/status=quiz/)
  await page.locator('.switches button').first().click()
  await expect(page).toHaveURL(/prereq=1/)
  await page.locator('.more a').click()
  await expect(page).toHaveURL(/\/units\?/)
  await expect(page).toHaveURL(/exam_status=quiz/)
  await expect(page).toHaveURL(/no_prereq=true/)
  await expect(page).toHaveURL(/campus=Malaysia/)
})

test('the unit list picks a faculty from a dropdown, not from a wall of buttons', async ({ page }) => {
  await page.goto('/units')
  const faculty = page.locator('.picks select').first()
  await expect(faculty).toHaveValue('')
  await faculty.selectOption('Faculty of Information Technology')
  await expect(page).toHaveURL(/school=Faculty(\+|%20)of(\+|%20)Information(\+|%20)Technology/)
  await expect(page.locator('.results .chip')).toHaveCount(1)
  await faculty.selectOption('')
  await expect(page).not.toHaveURL(/school=/)
})
