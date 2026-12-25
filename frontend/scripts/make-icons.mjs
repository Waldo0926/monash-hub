/**
 * Draws every icon the site ships from assets/logo.svg.
 *
 * Run it by hand after the logo changes: `node scripts/make-icons.mjs`. It uses
 * the Playwright from e2e/ (npm ci there first), so the site itself needs no
 * image library. CHROMIUM can point at a browser that is already installed.
 */
import { createRequire } from 'node:module'
import { copyFileSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const { chromium } = createRequire(new URL('../../e2e/package.json', import.meta.url))('@playwright/test')
const path = file => fileURLToPath(new URL(`../${file}`, import.meta.url))
const logo = readFileSync(path('assets/logo.svg'), 'utf8')
const tile = logo.match(/<rect[^>]*fill="([^"]+)"/)[1]
// iOS and Android cut their own corners, so those files get a square tile.
const square = logo.replace(/ rx="[^"]+"/, '')

const browser = await chromium.launch({ executablePath: process.env.CHROMIUM })
const page = await browser.newPage()

async function draw(file, width, height, html) {
  await page.setViewportSize({ width, height })
  await page.setContent(`<style>*{margin:0;box-sizing:border-box}svg{display:block;width:100%}</style>${html}`)
  await page.screenshot({ path: path(file), omitBackground: true })
}
const icon = (size, svg, scale = 1) =>
  `<div style="width:${size}px;height:${size}px;display:grid;place-items:center;${scale < 1 ? `background:${tile}` : ''}"><div style="width:${scale * 100}%">${svg}</div></div>`

copyFileSync(path('assets/logo.svg'), path('public/favicon.svg'))
await draw('public/apple-touch-icon.png', 180, 180, icon(180, square))
for (const size of [192, 512]) {
  await draw(`public/icons/icon-${size}.png`, size, size, icon(size, logo))
  // Android may crop to a circle, so the mark stays inside the middle 80%.
  await draw(`public/icons/maskable-${size}.png`, size, size, icon(size, square, 0.78))
}
await draw('public/og-image.png', 1200, 630, `
  <div style="width:1200px;height:630px;padding:84px 88px;background:#0c1b2a;color:#fff;font-family:'IBM Plex Sans','Noto Sans CJK SC','PingFang SC',sans-serif;position:relative">
    <div style="display:flex;align-items:center;gap:32px"><div style="width:128px">${logo}</div><b style="font-size:76px;letter-spacing:-2px">Monash Hub</b></div>
    <p style="margin-top:62px;font-size:52px;font-weight:700">查课程、查政策、排选课</p>
    <p style="margin-top:18px;font-size:32px;color:#c9d6e2">Units, degrees, WAM/GPA, key dates and official guides</p>
    <p style="position:absolute;left:88px;bottom:76px;font-size:25px;color:#9eb2c7">Student-run, not affiliated with Monash University</p>
  </div>`)
await browser.close()
