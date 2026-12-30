// A question nothing answers goes to the author, and the reply shows up in the panel.
// The bot is not part of this run, so its two routes are answered here.
import { expect, test } from '@playwright/test'

test('a forwarded question and its reply stay in the panel', async ({ page }) => {
  let replies: { at: number; text: string }[] = []
  await page.route('**/api/v1/assistant/bot', route =>
    route.fulfill({ json: { available: true, route: 'forwarded', reply: null } }))
  await page.route('**/api/v1/assistant/replies', route =>
    route.fulfill({ json: { available: true, replies } }))

  await page.goto('/')
  await page.waitForLoadState('networkidle')
  await page.locator('.ask-fab').click()
  await page.locator('#site-assistant-input').fill('健身房怎么办卡呀')
  await page.keyboard.press('Enter')
  await expect(page.locator('.forwarded')).toContainText('MonashGuide')
  // Once in the chat, not a second time in the list of messages above it.
  await expect(page.locator('#site-assistant .bubble--me')).toHaveCount(1)

  replies = [{ at: Date.now() / 1000 + 5, text: '关于你问的「健身房怎么办卡呀」，Waldo 的回复：\n去 Sports Centre 前台办' }]
  await page.reload()
  await page.waitForLoadState('networkidle')
  await expect(page.locator('.fab-dot')).toBeVisible()
  await page.locator('.ask-fab').click()
  await expect(page.locator('.inbox-reply')).toContainText('Sports Centre')
  // The question stands above the reply, so the reply does not repeat it.
  await expect(page.locator('.inbox-reply')).not.toContainText('健身房怎么办卡呀')
  await expect(page.locator('#site-assistant .bubble--me')).toHaveCount(1)
  await page.keyboard.press('Escape')
  await expect(page.locator('.fab-dot')).toBeHidden()
})

test('asking for the author sends what is written and looks nothing up', async ({ page }) => {
  let sent: any
  await page.route('**/api/v1/assistant/bot', route => {
    sent = route.request().postDataJSON()
    return route.fulfill({ json: { available: true, route: 'forwarded', reply: null } })
  })
  await page.goto('/')
  await page.waitForLoadState('networkidle')
  await page.locator('.ask-fab').click()
  await page.getByRole('button', { name: '转人工' }).click()
  await page.locator('#site-assistant-input').fill('我的学分减免被拒了')
  await page.keyboard.press('Enter')
  await expect(page.locator('.forwarded')).toBeVisible()
  expect(sent).toMatchObject({ query: '我的学分减免被拒了', human: true })
})
