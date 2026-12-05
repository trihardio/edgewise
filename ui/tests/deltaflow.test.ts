// `npm test`: the Delta Flow Profile's arithmetic (ui/src/chart/deltaflow.ts), no browser.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { buyShare, deltaFlow, DFP_DEFAULTS, dfpSpan, flowAlpha, spanOf } from '../src/chart/deltaflow.ts'

const bar = (o: number, h: number, l: number, c: number, v: number, t = 0) => ({ t, o, h, l, c, v })
const sum = (a: Float64Array) => a.reduce((x, y) => x + y, 0)
const near = (a: number, b: number) => assert.ok(Math.abs(a - b) < 1e-6 * Math.max(1, Math.abs(b)), `${a} vs ${b}`)

test('buy share: bar polarity is all or nothing, pressure is the close inside the range', () => {
  assert.equal(buyShare(bar(10, 12, 9, 11, 1), 'bar'), 1)
  assert.equal(buyShare(bar(11, 12, 9, 10, 1), 'bar'), 0)
  near(buyShare(bar(10, 12, 8, 11, 1), 'pressure'), 0.75)
  assert.equal(buyShare(bar(10, 10, 10, 10, 1), 'pressure'), 0.5) // a flat bar: no range to read
})

test('every unit of money flow lands in a row, split by polarity', () => {
  const c = [bar(100, 110, 100, 108, 10), bar(108, 120, 104, 106, 20), bar(106, 107, 101, 107, 5)]
  const flow = c.reduce((s, b) => s + b.v * (b.h + b.l + b.c) / 3, 0)
  for (const polarity of ['bar', 'pressure'] as const) {
    const p = deltaFlow(c, 300, 10, polarity)!
    near(sum(p.buy) + sum(p.sell), flow)
    assert.equal(p.from, 0)
    near(p.lo, 100); near(p.step, 2)
  }
  const p = deltaFlow(c, 300, 10, 'bar')!
  near(sum(p.sell), 20 * (120 + 104 + 106) / 3) // only the second bar closed under its open
})

test('a bar spreads over the rows it touched in proportion to the overlap', () => {
  // range 0..10 in 5 rows of 2; the second bar covers 1..4: half of row 0, all of row 1 -> 1/3 and 2/3
  const p = deltaFlow([bar(0, 10, 0, 10, 0), bar(1, 4, 1, 4, 3)], 300, 5, 'bar')!
  const flow = 3 * (4 + 1 + 4) / 3
  near(p.buy[0], flow / 3); near(p.buy[1], flow * 2 / 3)
  assert.equal(p.buy[2] + p.buy[3] + p.buy[4], 0)
  assert.equal(p.poc, 1)
  near(p.maxTotal, flow * 2 / 3)
})

test('the developing level follows the heaviest row bar by bar, and the lookback cuts the window', () => {
  const c = [bar(0, 10, 0, 10, 0), bar(1, 2, 1, 2, 5), bar(9, 10, 9, 10, 50)]
  const p = deltaFlow(c, 300, 5, 'bar')!
  assert.ok(Number.isNaN(p.dev[0]))      // no volume yet
  near(p.dev[1], 1); near(p.dev[2], 9)   // row 0 (mid 1), then row 4 (mid 9)
  assert.equal(p.poc, 4)
  const last2 = deltaFlow(c, 2, 5, 'bar')!
  assert.equal(last2.from, 1)
  near(last2.lo, 1); assert.equal(last2.dev.length, 2)
})

test('no profile without a range or without volume', () => {
  assert.equal(deltaFlow([], 300, 10, 'bar'), null)
  assert.equal(deltaFlow([bar(5, 5, 5, 5, 100)], 300, 10, 'bar'), null)
  assert.equal(deltaFlow([bar(1, 2, 1, 2, 0), bar(2, 3, 2, 3, 0)], 300, 10, 'bar'), null)
})

test('a picked candle range: times map to bar indices, and only those bars are counted', () => {
  const c = [bar(1, 2, 1, 2, 5, 100), bar(2, 3, 2, 3, 5, 200), bar(3, 9, 3, 9, 7, 300), bar(9, 10, 8, 8, 1, 400)]
  assert.deepEqual(spanOf(c, { from: 150, to: 300 }), { from: 1, to: 2 })
  assert.deepEqual(spanOf(c, { from: 100, to: 100 }), { from: 0, to: 0 })
  assert.equal(spanOf(c, { from: 410, to: 500 }), null) // nothing loaded inside the range
  const p = deltaFlow(c, 300, 4, 'bar', { from: 1, to: 2 })!
  assert.equal(p.from, 1)
  assert.equal(p.dev.length, 2) // one developing level per bar of the range
  near(p.lo, 2) // the range's own low and high, not the whole series'
  near(p.lo + 4 * p.step, 9)
  near(sum(p.buy) + sum(p.sell), c.slice(1, 3).reduce((s, b) => s + b.v * (b.h + b.l + b.c) / 3, 0))
})

test("the place and brightness read from Rassam's TradingView: 51 bars wide, 80 past the last bar", () => {
  assert.deepEqual(dfpSpan(DFP_DEFAULTS), { bars: 51, right: 80 })
  assert.equal(dfpSpan({ ...DFP_DEFAULTS, offset: 20 }).right, 87)
  near(flowAlpha(1, DFP_DEFAULTS.flowColor), 0.97)
  near(flowAlpha(0, DFP_DEFAULTS.flowColor), 0.27)
  assert.ok(flowAlpha(0.5, 'rgba(184, 184, 184, 0.3)') < flowAlpha(0.5, DFP_DEFAULTS.flowColor)) // the picked opacity counts
})
