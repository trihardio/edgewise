// Finds a bubble or a help tip that is cut off: points at every person on the Desk in three window sizes, opens the help tips
// of the other screens, and measures what appears against the frame around it. Run it on the app after UI work:
//   playwright-cli -s=cut open http://localhost:8000/ && playwright-cli -s=cut run-code --filename=ui/tests/look/cut-off.js
// An empty `cut` is a pass. It presses only the menu, the tour's Skip and the help tips.
async page => {
  const cut = [], shown = {}
  await page.locator('nav button, nav a').filter({ hasText: 'Desk' }).first().waitFor({ timeout: 20000 }) // a press before the menu is there does nothing
  await page.waitForTimeout(1500)
  await page.evaluate(() => [...document.querySelectorAll('button')].find((b) => b.innerText.trim() === 'Skip the tour')?.click())
  const open = (view) => page.evaluate((v) => [...document.querySelectorAll('nav button, nav a')].find((b) => b.innerText.trim().endsWith(v))?.click(), view)
  const measure = async (what, where) => {
    const bad = await page.evaluate((sel) => [...document.querySelectorAll(sel)].map((e) => {
      const r = e.getBoundingClientRect(), box = { l: 0, t: 0, r: innerWidth, b: innerHeight }
      if (!e.matches(':popover-open')) for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).overflow !== 'visible') { const q = p.getBoundingClientRect(); box.l = Math.max(box.l, q.left); box.t = Math.max(box.t, q.top); box.r = Math.min(box.r, q.right); box.b = Math.min(box.b, q.bottom) }
      const inner = [...e.querySelectorAll('*'), e].some((c) => c.clientHeight > 0 && c.scrollHeight > c.clientHeight + 2 && getComputedStyle(c).overflow === 'hidden')
      return { text: e.innerText.trim().replace(/\s+/g, ' ').slice(0, 60), out: inner || r.left < box.l - 1 || r.top < box.t - 1 || r.right > box.r + 1 || r.bottom > box.b + 1 }
    }), what)
    for (const b of bad) { shown[where] = (shown[where] ?? 0) + 1; if (b.out) cut.push(`${where}: ${b.text}`) }
  }
  await open('Desk'); await page.waitForSelector('.rm li', { timeout: 20000 })
  for (const [width, height] of [[1440, 900], [1200, 700], [1000, 640]]) {
    await page.setViewportSize({ width, height }); await page.waitForTimeout(500)
    for (const li of await page.locator('.rm li').all()) {
      const b = await li.boundingBox()
      await page.mouse.move(b.x + b.width / 2, b.y + 60); await page.waitForTimeout(150)
      await measure('.rm-say', `Desk ${width}x${height}`)
    }
  }
  const people = await page.locator('.rm li').count()
  for (const at of ['Desk 1440x900', 'Desk 1200x700', 'Desk 1000x640']) if (shown[at] !== people || !people) cut.push(`${at}: only ${shown[at] ?? 0} of ${people} bubbles were seen`)
  await page.setViewportSize({ width: 1200, height: 700 })
  for (const view of ['Today', 'Brief', 'Screener', 'Tester', 'Plan', 'Insider', 'News', 'Quant', 'World']) {
    await open(view); await page.waitForTimeout(1500)
    const tips = page.locator('main .info-btn:visible, main .term:visible')
    for (let i = 0; i < Math.min(6, await tips.count()); i++) {
      if (!await tips.nth(i).click({ timeout: 1000 }).then(() => true, () => false)) continue
      await page.waitForTimeout(200); await measure(':popover-open', view); await page.keyboard.press('Escape')
    }
  }
  return { shown, cut }
}
