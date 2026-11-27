// `npm test`: the Volume Profile / Fixed Range arithmetic (ui/src/chart/volprofile.ts), no browser.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { resolveSpan, valueArea, volumeProfile } from '../src/chart/volprofile.ts'

const bar = (o: number, h: number, l: number, c: number, v: number, t = 0) => ({ t, o, h, l, c, v })
const sum = (a: ArrayLike<number>) => Array.from(a).reduce((x, y) => x + y, 0)
const near = (a: number, b: number) => assert.ok(Math.abs(a - b) < 1e-6 * Math.max(1, Math.abs(b)), `${a} vs ${b}`)

test('every unit of volume in the span lands in a row; bars outside the span are ignored', () => {
  const c = [bar(100, 110, 100, 108, 10), bar(108, 120, 104, 106, 20), bar(106, 107, 101, 107, 5), bar(1, 500, 1, 2, 999)]
  const p = volumeProfile(c, { from: 0, to: 2 }, 10, 70)!
  near(sum(p.up) + sum(p.down), 35)
  near(p.totalVolume, 35)
  near(p.lo, 100); near(p.step, 2)
})

test('a bar inside one row lands in that row; a flat bar too', () => {
  const c = [bar(100, 120, 100, 110, 1), bar(105.2, 105.8, 105.2, 105.5, 7), bar(110, 110, 110, 110, 3)]
  const p = volumeProfile(c, { from: 0, to: 2 }, 4, 70)! // rows of 5: [100,105) [105,110) [110,115) [115,120]
  near(p.up[1], 0.25 + 7)
  near(p.up[2], 0.25 + 3) // the flat bar at 110 opens row 2
})

test('up when close >= open, down otherwise; a doji counts as up', () => {
  const c = [bar(100, 110, 100, 105, 4), bar(110, 120, 100, 101, 6), bar(100, 110, 100, 100, 2)]
  const p = volumeProfile(c, { from: 0, to: 2 }, 2, 70)!
  near(sum(p.up), 6); near(sum(p.down), 6)
})

test('POC is the heaviest row, the lowest on a tie', () => {
  const c = [bar(100, 101, 100, 101, 5), bar(105, 106, 105, 106, 9), bar(109, 110, 109, 110, 9)]
  const p = volumeProfile(c, { from: 0, to: 2 }, 10, 70)!
  assert.equal(p.poc, 5)
  near(p.maxTotal, 9)
})

test('value area grows one row at a time towards the larger side', () => {
  const t = [1, 2, 10, 4, 3, 1, 1, 1, 1, 1] // sum 25, 70% = 17.5, POC row 2 (10) leaves 7.5
  // above 4 vs below 2: take 4 (remaining 3.5); above 3 vs below 2: take 3 (0.5); above 1 vs below 2: the larger, 2, is > 0.5: stop
  assert.deepEqual(valueArea(t, 2, 70), { lo: 2, hi: 4 })
  assert.deepEqual(valueArea(t, 2, 100), { lo: 0, hi: 9 })
  assert.deepEqual(valueArea(t, 2, 10), { lo: 2, hi: 2 }) // the POC alone already covers it
})

test('value area tie: the row closer to the POC, then the row above', () => {
  // sum 30, target 21, POC 10 leaves 11. Rows 1 and 3 tie at 5 and are equally far: above wins (rem 6).
  // Then row 4 (5, two away) vs row 1 (5, one away): the closer, below, wins (rem 1). Then 5 > 1 ends it.
  assert.deepEqual(valueArea([5, 5, 10, 5, 5], 2, 70), { lo: 1, hi: 3 })
  // sum 28, target 25.2, rem 15.2. Row 1 (6) beats row 3 (4): rem 9.2. Row 3 (4, one away) vs row 0 (4, two away): above.
  // Then row 4 (4, two away) vs row 0 (4, two away): equal distance, above wins (rem 1.2). Then 4 > 1.2 ends it.
  assert.deepEqual(valueArea([4, 6, 10, 4, 4], 2, 90), { lo: 1, hi: 4 })
  // a row too big for what is left ends the walk, even when smaller rows lie beyond it
  assert.deepEqual(valueArea([5, 9, 10, 1, 9, 5], 2, 90), { lo: 0, hi: 4 })
})

test('span resolves from unix seconds: first bar >= from, last bar <= to', () => {
  const c = [10, 20, 30, 40, 50].map((t) => bar(1, 2, 1, 2, 1, t))
  assert.deepEqual(resolveSpan(c, 20, 40), { from: 1, to: 3 })
  assert.deepEqual(resolveSpan(c, 15, 45), { from: 1, to: 3 })
  assert.deepEqual(resolveSpan(c, 0, 1000), { from: 0, to: 4 })
  assert.equal(resolveSpan(c, 41, 49), null)
  assert.equal(resolveSpan(c, 60, 70), null)
})

test('nothing to profile: no range, no volume', () => {
  assert.equal(volumeProfile([bar(5, 5, 5, 5, 10)], { from: 0, to: 0 }, 10, 70), null)
  assert.equal(volumeProfile([bar(5, 6, 4, 5, 0)], { from: 0, to: 0 }, 10, 70), null)
})
