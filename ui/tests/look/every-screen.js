// Opens every screen and every tab in it, as a person would, and returns what is wrong: a page error, a failed request, a
// screen that never finishes loading, an error message, "NaN" and the like, or a page wider than the window. Run by
// `make app-check` at both window sizes. It only reads: everything but GET is stopped, so it can place or start nothing.
async page => {
  const wrong = [], seen = []
  let here = 'start'
  const add = (what) => { const s = `${here}: ${what}`; if (!wrong.includes(s)) wrong.push(s) }
  page.on('pageerror', (e) => add('page error ' + String(e).slice(0, 160)))
  page.on('response', (r) => { if (r.status() >= 400) add(`HTTP ${r.status()} ${new URL(r.url()).pathname}`) })
  await page.route('**/*', (r) => r.request().method() === 'GET' ? r.continue()
    : r.request().url().includes('/api/brief/week/thesis') ? r.fulfill({ json: { week: '', thesis: null, key: null, problem: null } }) // World week asks for its thesis by itself; here nobody writes one
    : r.abort())
  const strip = page.locator('nav.fn-strip button')
  await page.reload()
  await strip.first().waitFor({ timeout: 40000 })
  await page.waitForTimeout(1500)
  await page.evaluate(() => [...document.querySelectorAll('button')].find((b) => b.innerText.trim() === 'Skip the tour')?.click())
  const look = async () => {
    const from = Date.now()
    let busy = true
    while (busy && Date.now() - from < 60000) { // the first look of a day computes for a while; a minute is the longest it may take
      await page.waitForTimeout(300)
      busy = await page.evaluate(() => { const v = document.querySelector('main.view'); return !v || (!v.innerText.trim() && !v.querySelector('canvas')) || !!v.querySelector('.view-wait, .skeleton, .bw') })
    }
    if (busy) add('still loading after 60 s')
    const found = await page.evaluate(() => {
      const v = document.querySelector('main.view'), text = v?.innerText ?? ''
      return [...(text.match(/\b(NaN|undefined|Infinity|\[object Object\]|Invalid Date)\b/g) ?? []),
        ...(text.match(/This screen could not open|Did not load|The backend is not answering|Request failed[^\n]*/g) ?? []),
        ...(document.documentElement.scrollWidth > innerWidth + 1 ? ['the page is wider than the window'] : [])]
    })
    found.forEach(add)
    seen.push(here)
  }
  const views = await strip.evaluateAll((b) => b.map((x) => x.querySelector('span').innerText.trim()))
  for (const v of views) {
    if (!(await strip.count())) { // the chart has its own toolbar: the menu leads back
      await page.evaluate(() => { const m = document.getElementById('app-menu'); m.showPopover(); m.querySelector('[role=menuitem]').click() })
      await strip.first().waitFor({ timeout: 15000 })
    }
    here = v
    await strip.filter({ has: page.getByText(v, { exact: true }) }).first().click()
    await look()
    const tabs = page.locator('main.view [role=tab]')
    for (const t of [...new Set(await tabs.allInnerTexts())]) {
      const tab = tabs.filter({ hasText: t }).first()
      if (!(await tab.count()) || !(await tab.isVisible())) continue
      here = `${v} > ${t.replace(/\s+/g, ' ')}`
      await tab.click({ timeout: 5000 }).then(look, () => {}) // a tab that left with the screen before it is no fault
    }
  }
  return JSON.stringify({ seen: seen.length, wrong })
}
