// The long/short box keeps its place and its length in time on every timeframe (Rassam, 2026-11-29).
import assert from 'node:assert/strict'
import { mock, test } from 'node:test'
import { boxTime, dragBox, logicalOfTime, placeBox, replayFuture, withFuture } from '../src/chart/geometry.ts'

const H = 3600, D = 24 * H
const at = (s: string) => Date.parse(`${s}Z`) / 1000
/** Bars to come depend on the clock (a bar that is overdue is not coming), so each test sets it. */
const clock = (s: string) => { mock.timers.reset(); mock.timers.enable({ apis: ['Date'], now: at(s) * 1000 }) }
/** Crypto bars of `step` seconds, ending with the one that holds `now`. */
const crypto = (step: number, now: number, n = 400) => Array.from({ length: n }, (_, i) => ({ t: Math.floor(now / step) * step - (n - 1 - i) * step }))
/** IDX bars as the app gets them (UTC): hourly 02-04 and 06-09, no 06:00 on Friday; weekdays only. */
function idx(step: number, from: number, to: number, closed: string[] = []) {
  const out: { t: number }[] = []
  for (let d = from; d < to; d += D) {
    const w = new Date(d * 1000).getUTCDay(), fri = w === 5
    if (w === 0 || w === 6 || closed.includes(new Date(d * 1000).toISOString().slice(0, 10))) continue
    if (step === D) { out.push({ t: d }); continue }
    for (let x = 2 * H; x < 10 * H; x += step) {
      const h = Math.floor(x / H)
      if (h === 5 || (fri && h === 6)) continue
      out.push({ t: d + x })
    }
  }
  return out
}

test('a drawn box keeps its start, end and length on every timeframe', () => {
  const now = at('2026-11-29T09:10:00'), h1 = crypto(H, now)
  const l = logicalOfTime(h1, at('2026-11-27T17:00:00'))
  const saved = { t: boxTime(h1, 'crypto', l), end: boxTime(h1, 'crypto', l + 12) }
  assert.deepEqual(saved, { t: at('2026-11-27T17:00:00'), end: at('2026-11-28T05:00:00') })
  for (const step of [5 * 60, 15 * 60, 30 * 60, H, 2 * H, 4 * H, D]) {
    const b = placeBox(crypto(step, now, step < H ? 1000 : 400), 'crypto', saved)
    assert.equal(b.t, saved.t)
    assert.equal(b.end, saved.end)
    assert.ok(Math.abs(b.l1 - b.l0 - (12 * H) / step) < 1e-6, `${step}: ${b.l1 - b.l0} bars`)
  }
})

test('a box reaching past the last bar keeps its end there too', () => {
  const now = at('2026-11-29T09:10:00'), h1 = crypto(H, now), l = h1.length - 1
  const saved = { t: boxTime(h1, 'crypto', l), end: boxTime(h1, 'crypto', l + 12) }
  for (const step of [15 * 60, H, 4 * H, D]) {
    const b = placeBox(crypto(step, now), 'crypto', saved)
    assert.ok(Math.abs(b.l1 - b.l0 - (12 * H) / step) < 1e-6)
  }
})

test('on IDX the 12 bars to come skip the lunch break, nights and the weekend, on every timeframe', () => {
  clock('2026-11-28T00:00:00')
  const from = at('2026-10-26T00:00:00'), sat = at('2026-11-28T00:00:00'), later = at('2026-12-05T00:00:00')
  const h1 = idx(H, from, sat), l = h1.length - 1
  const saved = { t: boxTime(h1, 'idx', l), end: boxTime(h1, 'idx', l + 12) }
  assert.equal(saved.end, at('2026-12-01T07:00:00')) // Friday's last bar, then 7 on Monday and the fifth on Tuesday
  for (const step of [15 * 60, H, D]) {
    const before = placeBox(idx(step, from, sat), 'idx', saved)
    const after = placeBox(idx(step, from, later), 'idx', saved) // the same box once those bars are real
    assert.ok(Math.abs(before.l1 - after.l1) < 1e-6, `${step}: ${before.l1} then ${after.l1}`)
    assert.ok(Math.abs(before.l0 - after.l0) < 1e-6)
  }
  assert.equal(placeBox(h1, 'idx', saved).l1 - l, 12)
})

test('a holiday, a half day and an unfinished day do not become the usual week', () => {
  clock('2026-11-26T03:20:00')
  const from = at('2026-10-26T00:00:00')
  const half = (t: number) => t >= at('2026-11-18T05:00:00') && t < at('2026-11-19T00:00:00') // Wednesday the 18th shut at lunch
  const bars = idx(H, from, at('2026-11-27T00:00:00'), ['2026-11-19']).filter((b) => b.t < at('2026-11-26T04:00:00') && !half(b.t)) // Thursday, mid-morning
  const next = withFuture(bars, 'idx').slice(bars.length)
  assert.deepEqual(next.slice(0, 6).map((b) => b.t), ['26T04', '26T06', '26T07', '26T08', '26T09', '27T02'].map((x) => at(`2026-11-${x}:00:00`)))
  assert.ok(next.some((b) => b.t === at('2026-12-03T02:00:00'))) // the next Thursday trades
  assert.ok(next.some((b) => b.t === at('2026-12-02T09:00:00'))) // and the next Wednesday trades to its usual end
})

test('round-the-clock weekday markets with only a few hours loaded are open all day, and shut at the weekend', () => {
  clock('2026-11-26T18:00:30')
  const end = at('2026-11-26T18:00:00'), m1 = Array.from({ length: 200 }, (_, i) => ({ t: end - (199 - i) * 60 }))
  const next = withFuture(m1, 'commodity').slice(200)
  assert.equal(next[0].t, end + 60)
  assert.equal(next[499].t, end + 500 * 60)
  const fri = Array.from({ length: 200 }, (_, i) => ({ t: at('2026-11-27T23:59:00') - (199 - i) * 60 }))
  assert.equal(withFuture(fri, 'forex')[200].t, at('2026-11-30T00:00:00'))
})

test('a bar that is overdue is not waited for: after a half day the next bar is on the next session', () => {
  clock('2026-11-29T09:00:00') // Sunday; this stock's last bar is Friday 08:00, but Fridays usually end with a 09:00 bar
  const bars = idx(H, at('2026-10-26T00:00:00'), at('2026-11-28T00:00:00')).filter((b) => b.t <= at('2026-11-27T08:00:00'))
  assert.equal(withFuture(bars, 'idx')[bars.length].t, at('2026-11-30T02:00:00'))
  clock('2026-11-27T09:20:00') // on the Friday itself the 09:00 bar can still come
  assert.equal(withFuture([...bars], 'idx')[bars.length].t, at('2026-11-27T09:00:00'))
})

test('in bar replay the hidden bars are the bars to come', () => {
  clock('2026-11-29T09:00:00')
  const all = idx(H, at('2026-10-26T00:00:00'), at('2026-11-28T00:00:00')), cut = all.filter((b) => b.t <= at('2026-11-24T04:00:00'))
  replayFuture(cut, all, 'idx')
  assert.equal(boxTime(cut, 'idx', cut.length - 1 + 12), all[cut.length - 1 + 12].t)
})

test('crypto and weekly charts need no list of closed hours', () => {
  const c = crypto(H, at('2026-11-29T09:10:00')), w = crypto(7 * D, at('2026-11-29T09:10:00'))
  assert.equal(withFuture(c, 'crypto'), c)
  assert.equal(withFuture(w, 'us'), w)
})

test('levels with no saved place, and boxes saved with a width in bars, show as before until they are saved', () => {
  const c = crypto(H, at('2026-11-29T09:10:00')), last = c[c.length - 1].t
  const fresh = placeBox(c, 'crypto')
  assert.deepEqual([fresh.t, fresh.end], [last, last + 12 * H])
  const old = placeBox(c, 'crypto', { t: last - 40 * H, span: 20 })
  assert.deepEqual([old.t, old.end], [last - 40 * H, last - 20 * H])
})

test('dragging on a higher timeframe never moves or widens an edge that was not dragged', () => {
  const now = at('2026-11-29T09:10:00'), d1 = crypto(D, now)
  const box = { t: at('2026-11-20T17:00:00'), end: at('2026-11-21T05:00:00') } // half a daily bar
  const drag = (part: 'right' | 'entry' | 'body', dl: number) => dragBox(d1, 'crypto', box, part, dl)
  assert.deepEqual(drag('entry', 0.2), box) // an up or down drag of the entry
  assert.deepEqual(drag('right', -0.3), box)
  assert.deepEqual(drag('right', -5), box) // never narrower than it was
  assert.equal(drag('right', 2).t, box.t)
  assert.equal(Math.round(drag('right', 2).end), box.end + 2 * D)
  assert.equal(drag('entry', -3).end, box.end)
  const moved = drag('body', -2)
  assert.deepEqual([Math.round(moved.t), Math.round(moved.end)], [box.t - 2 * D, box.end - 2 * D])
})

test('on its own timeframe a box still snaps to whole bars and stays 2 bars wide or more', () => {
  const c = crypto(H, at('2026-11-29T09:10:00')), t = c[300].t, box = { t, end: t + 12 * H }
  assert.deepEqual(dragBox(c, 'crypto', box, 'right', 3.4), { t, end: t + 15 * H })
  assert.deepEqual(dragBox(c, 'crypto', box, 'right', -50), { t, end: t + 2 * H })
  assert.deepEqual(dragBox(c, 'crypto', box, 'entry', 50), { t: t + 10 * H, end: t + 12 * H })
})
