// The reader's own classes, assignments and marks. The school's pages here are
// made up, and so is every name, room and mark on them.
import { cpSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { type BrowserContext, chromium, expect, test } from '@playwright/test'
import { words } from './words'

const HUB = 'https://monashhub.secureview.tech'
const two = (n: number) => String(n).padStart(2, '0')
const inDays = (n: number) => new Date(Date.now() + n * 86_400_000)
const today = inDays(0)
/** Yesterday, the way the attendance site writes it */
const codeDay = inDays(-1).toLocaleDateString('en-GB', { timeZone: 'Asia/Kuala_Lumpur', day: 'numeric', month: 'short', year: '2-digit' }).replace(/ /g, '_')

const ICS = [
  'BEGIN:VCALENDAR', 'PRODID:-//Moodle Pty Ltd//NONSGML Moodle Version 2024//EN',
  'BEGIN:VEVENT', 'UID:1@example', 'SUMMARY:Report 1 is due', 'CATEGORIES:FIT1008_S1',
  `DTSTART:${inDays(3).toISOString().slice(0, 10).replace(/-/g, '')}T120000Z`, 'END:VEVENT', 'END:VCALENDAR'
].join('\r\n')

test('a calendar file adds assignments, and clearing removes them', async ({ page }) => {
  await page.goto('/school')
  await page.waitForLoadState('networkidle')
  await page.setInputFiles('input[type=file]', { name: 'a.ics', mimeType: 'text/calendar', buffer: Buffer.from(ICS) })
  await expect(page.locator('.side')).toContainText('FIT1008 Report 1')
  await page.reload()
  await expect(page.locator('.side')).toContainText('FIT1008 Report 1')
  await page.goto('/')
  await expect(page.locator('a[href="/school"]', { hasText: 'Report 1' })).toBeVisible()
  await page.goto('/school')
  await page.getByRole('button', { name: words('清空这个浏览器里的资料') }).click()
  await expect(page.locator('.side')).toHaveCount(0)
})

test.describe('with the extension', () => {
  test.skip(({ isMobile }) => isMobile, 'phones cannot install it')
  let context: BrowserContext
  let signedIn = false
  const asked: string[] = []

  test.beforeAll(async ({}, info) => {
    // The browser's own question about the two optional sites can't be answered
    // from a test, so this copy has the permission from the start
    const extension = mkdtempSync(join(tmpdir(), 'mh-ext-'))
    cpSync(resolve(import.meta.dirname, '../../extension'), extension, { recursive: true })
    const { optional_host_permissions: sites, ...manifest } = JSON.parse(readFileSync(join(extension, 'manifest.json'), 'utf8'))
    writeFileSync(join(extension, 'manifest.json'), JSON.stringify({ ...manifest, host_permissions: sites }))
    context = await chromium.launchPersistentContext(mkdtempSync(join(tmpdir(), 'mh-')), {
      channel: 'chromium',
      executablePath: process.env.CHROMIUM || undefined,
      locale: 'zh-CN',
      // The extension's own page follows the browser's language
      env: { ...process.env, LANGUAGE: 'zh_CN' },
      args: [`--disable-extensions-except=${extension}`, `--load-extension=${extension}`]
    })
    const local = info.project.use.baseURL!
    await context.route('**/*', async route => {
      const url = new URL(route.request().url())
      if (url.origin === HUB) return route.fulfill({ response: await route.fetch({ url: local + url.pathname + url.search }) })
      if (!/\.monash\.edu(\.my)?$/.test(url.hostname)) return route.continue()
      asked.push(`${url.hostname}${url.pathname}`)
      const html = (body: string) => route.fulfill({ contentType: 'text/html; charset=utf-8', body })
      const json = (data: unknown) => route.fulfill({ json: data })
      if (!signedIn) return html('<title>Login</title><input type="password">')
      if (url.pathname === '/student/Units.aspx') return html(`<select id="daySel"><option value="${codeDay}"></select><div id="dayPanel_${codeDay}"><ul>
        <li><a href="Entry.aspx?id=1">FIT1008 Applied Class 02<br>2:00PM</a><li>FIT1008 Workshop 01 9:00AM <span class="glyphicon glyphicon-ok"></span></ul></div>`)
      if (url.pathname === '/student/AttendanceInfo.aspx') return html(`<select id="semesterSel"><option value="0" selected>Semester 1, 2027</select>
        <span id="c_attendanceRate">86%</span><div id="c_attendanceInfoBox"><div>91%</div><div>FIT1008 Intro</div></div>`)
      if (url.pathname === '/api/auth/access-token') return json({ user: { username: 'u' }, auth_token: 'made-up' })
      if (url.pathname === '/api/projects') return json([{ id: 5, unit: { id: 9 } }])
      if (url.pathname === '/api/projects/5') return json({ target_grade: 0, tasks: [{ task_definition_id: 1, status: 'discuss' }] })
      if (url.pathname === '/api/units/9') return json({ code: 'FIT2099', name: 'OO', task_definitions: [
        { id: 1, abbreviation: 'T1', name: 'Hello', target_grade: 0, target_date: '2100-01-01' }, { id: 2, abbreviation: 'T2', name: 'Inheritance', target_grade: 0, target_date: '2100-01-08' }] })
      if (url.pathname.endsWith('/enrolments')) return json({ data: { data: [{ unitCode: 'FIT1008', semester: 'S1' }] } })
      if (url.pathname.endsWith('/dashboard')) {
        const part = {
          id: 'p1', unitCode: 'FIT1008', activityType: 'Applied', dates: [today, inDays(7)].map(d => `${two(d.getDate())}/${two(d.getMonth() + 1)}/${d.getFullYear()}`),
          startTime: '23:00', duration: 60, timezone: 'Asia/Kuala_Lumpur',
          locations: [{ description: 'Room_1', dates: [] }], staffs: [{ displayName: 'Teacher A', dates: [] }]
        }
        return json({ data: [{ unitCode: 'FIT1008', semester: 'S1', description: 'INTRO', actGroups: [
          { activityGroupCode: 'Applied', status: 'ON', activities: [{ allocated: true, parts: [part] }, { allocated: false, parts: [{ ...part, id: 'p2', unitCode: 'HIDDEN' }] }] },
          { activityGroupCode: 'Seminar', status: 'OFF', activities: [{ allocated: false, parts: [] }] }
        ] }] })
      }
      // The site for 2026 is the old version, with everything in a variable of the page
      if (url.pathname === '/even/student') return html(`<script>var data = ${JSON.stringify({ student: {
        student_enrolment: { FIT1045_MA_NOV12: { callista_code: 'FIT1045', description: 'ALGORITHMS', groups: {} } },
        allocated: { a: { subject_code: 'FIT1045_MA_NOV12', activity_group_code: 'Laboratory', activity_code: '01', activityType: 'Laboratory',
          activitiesDays: [`${inDays(1).getDate()}/${inDays(1).getMonth() + 1}/${inDays(1).getFullYear()}`], start_time: '22:00', duration: '60', location: 'Room_9', staff: 'Teacher B' } }
      } })}</script>`)
      if (url.hostname === 'my-timetable.monash.edu') return html(url.pathname.includes('/rest/') ? '{}' : '<script>fetch(location.pathname + "rest/student/0/details")</script>')
      if (url.pathname.endsWith('/service.php')) return json([{ data: { courses: [{ id: 7, fullname: 'FIT1008 Intro' }, { id: 8, fullname: 'FIT1047 Hidden marks' }] } }])
      if (url.pathname.startsWith('/mod/assign') && url.searchParams.get('id') === '8') return html('')
      if (url.pathname.startsWith('/mod/assign')) return html('<table class="generaltable"><tbody><tr><td>1<td><a href="?id=9">Essay</a><td>Friday, 1 January 2100, 11:55 PM<td>No submission<td>-</tr></table>')
      if (url.pathname.startsWith('/grade') && url.searchParams.get('id') === '8') return route.fulfill({ status: 404, contentType: 'text/html', body: '<div class="errorbox">No marks</div>' })
      if (url.pathname.startsWith('/grade')) return html('<table class="user-grade"><tr><th class="column-itemname">Quiz<td class="column-grade">8.00</table>')
      if (url.hostname === 'learning.monash.edu') return html('<script>var M = {"sesskey":"abc"}</script>')
      return html(`<title>Web Enrolment System</title>
        <table><tr><th>Year<th>Unit code<th>Unit title<th>Period<th>CP<th>Mark<th>Grade
        <tr><td>2026<td>FIT1045<td>ALGORITHMS<td>1<td>6<td>70<td>D<tr><td>2027<td>FIT1008<td>INTRO<td>1<td>6<td colspan="2">INCOMPLETE</table>
        <table><tr><th>Course<th>GPA<th>WAM<tr><td>BACHELOR<td>3.000<td>70.000</table>`)
    })
  })
  test.afterAll(async () => {
    // Pictures on the home page may still be loading when the test ends
    await context?.unrouteAll({ behavior: 'ignoreErrors' })
    await context?.close()
  })

  test('reads after sign-in, and only then', async () => {
    const page = await context.newPage()
    await page.goto(`${HUB}/school`)
    const cards = page.locator('.page > .sources > .source, .state')
    await expect(cards).toHaveCount(3)
    const card = (system: string) => cards.filter({ hasText: system }).getByRole('button')
    await expect(page.locator('.progress')).toContainText(words('三个都要登录一次'))

    // Opening a school page without having asked for it reads nothing
    const own = await context.newPage()
    signedIn = true
    await own.goto('https://my.monash.edu/wes/exam/results/')
    await own.waitForTimeout(800)
    await own.close()
    await expect(page.locator('.results')).toHaveCount(0)

    // On the sign-in page the reader waits
    signedIn = false
    const opened = context.waitForEvent('page')
    await card('WES').click()
    const wes = await opened
    // The first time, it says what it will read and opens nothing of the school's
    asked.length = 0
    await expect(wes.locator('h1')).toHaveText('读取之前，请先看一下')
    expect(asked).toEqual([])
    await wes.getByRole('button', { name: '同意，去登录' }).click()
    await wes.waitForURL('**/wes/**')
    await wes.waitForTimeout(800)
    await expect(page.locator('.results')).toHaveCount(0)
    signedIn = true
    await wes.reload().catch(() => {})
    await expect(page.locator('.results').nth(1)).toContainText('FIT1045')
    await expect(page.locator('.average')).toContainText('70.000')
    // WES has no CGPA, a D is 3.67 on the Malaysian scale
    await expect(page.locator('.average')).toContainText('3.670')
    await expect.poll(() => wes.isClosed()).toBe(true)

    // One down, and the page keeps asking for the other two
    await expect(page.locator('.progress')).toContainText(/1/)
    await card('Allocate+').click()
    await expect(page.locator('.class', { hasText: 'FIT1008 Applied' })).toContainText('Room 1 · Teacher A')
    // Until March 2027 the site for 2026 is read as well, in the same tab
    if (today < new Date(2027, 3, 1)) await expect(page.locator('.class', { hasText: 'FIT1045 Laboratory' })).toContainText('Room 9 · Teacher B')
    await expect(page.locator('.waiting')).toContainText('Seminar')
    await expect(page.locator('body')).not.toContainText('HIDDEN')
    await card('Moodle').click()
    await expect(page.locator('.side')).toContainText('FIT1008 Essay')
    // A unit that hides its marks is not an unread one
    await expect(page.locator('.progress')).toHaveCount(0)

    // The home page then shows it in place of the usual hints
    await page.goto(`${HUB}/`)
    await expect(page.locator('a.row-card', { hasText: 'WES' })).toContainText('WAM 70.000')
    await expect(page.locator('a.row-card', { hasText: 'Moodle' })).toContainText('1')
    expect(asked.some(path => path.includes('enrolment_form'))).toBe(false)
  })

  test('attendance and OnTrack are optional and asked for one by one', async () => {
    const page = await context.newPage()
    await page.goto(`${HUB}/school`)
    const cards = page.locator('.extras .source')
    await expect(cards).toHaveCount(2)
    signedIn = true
    for (const [name, line, other] of [['考勤', '出勤率', 'OnTrack：'], ['OnTrack', 'OnTrack：', '出勤率']] as const) {
      const opened = context.waitForEvent('page')
      await cards.filter({ hasText: words(name) }).getByRole('button').click()
      const ask = await opened
      await expect(ask.locator('ul')).toContainText(line)
      await expect(ask.locator('li', { hasText: other })).toBeHidden()
      await ask.getByRole('button', { name: '同意，去登录' }).click()
      await expect.poll(() => ask.isClosed()).toBe(true)
    }
    await expect(cards).toHaveCount(0)
    await expect(page.locator('.attend .rate')).toContainText('86%')
    await expect(page.locator('.attend .rows li')).toHaveCount(1)
    await expect(page.locator('.attend .rows')).toContainText('FIT1008 Applied 2')
    await expect(page.locator('.side .rows')).toContainText('FIT2099 T2 Inheritance')
    await expect(page.locator('.side .waiting')).toContainText('FIT2099 T1 Hello')
    expect(asked.some(path => /Entry|comments/i.test(path))).toBe(false)
  })

  test('asks again after everything was cleared, and no means no', async () => {
    const page = await context.newPage()
    await page.goto(`${HUB}/school`)
    await page.getByRole('button', { name: words('清空这个浏览器里的资料') }).click()
    asked.length = 0
    const opened = context.waitForEvent('page')
    await page.locator('.source, .state').first().getByRole('button').click()
    const ask = await opened
    await ask.getByRole('button', { name: '先不用' }).click()
    await expect.poll(() => ask.isClosed()).toBe(true)
    expect(asked).toEqual([])
    await expect(page.locator('.class')).toHaveCount(0)
  })
})

test('an exam typed in by hand shows up with its room and can be removed', async ({ page }) => {
  await page.goto('/school')
  await page.waitForLoadState('networkidle')
  await page.locator('.exams .head button').click()
  const form = page.locator('.exams .form')
  await form.locator('input').nth(0).fill('fit1008')
  await form.locator('input[type=date]').fill(inDays(20).toISOString().slice(0, 10))
  await form.locator('input[type=time]').fill('09:00')
  await form.locator('input').nth(3).fill('Hall 1')
  await form.locator('input').nth(4).fill('A1')
  await form.locator('button[type=submit]').click()
  await expect(page.locator('.exam')).toContainText('Hall 1')
  await page.reload()
  await expect(page.locator('.exam')).toContainText('FIT1008')
  await page.locator('.exam .do button').last().click()
  await page.locator('.exams .remove').click()
  await expect(page.locator('.exam')).toHaveCount(0)
})
