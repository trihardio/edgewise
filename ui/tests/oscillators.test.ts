// `npm test`: TradingView-matching RSI / MACD / Volume maths (ui/src/chart/oscillators.ts), no browser.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { emaSeries, histColor, macd, rma, rsi, smaSeries, volumeMa } from '../src/chart/oscillators.ts'

const near = (a: number | null, b: number, tol = 1e-9) => assert.ok(a != null && Math.abs(a - b) < tol, `${a} vs ${b}`)
const firstIdx = (a: (number | null)[]) => a.findIndex((v) => v != null)

test('sma, ema and rma seed with the SMA of the first n values, nothing before', () => {
  const x = [1, 2, 3, 4, 5, 6]
  assert.deepEqual(smaSeries(x, 3), [null, null, 2, 3, 4, 5])
  assert.deepEqual(emaSeries(x, 3), [null, null, 2, 3, 4, 5]) // alpha 0.5: 2 + .5*(4-2) = 3, ...
  assert.equal(firstIdx(rma(x, 3)), 2)
  near(rma(x, 3)[2], 2)
  near(rma(x, 3)[3], 2 + (4 - 2) / 3) // alpha 1/3
  near(rma(x, 3)[4], 2 + 2 / 3 + (5 - (2 + 2 / 3)) / 3)
  near(emaSeries([1, 2, 3, 10], 3)[3], 2 + 0.5 * (10 - 2))
})

test('a leading run of nulls delays the seed to the first n non-null values', () => {
  const x = [null, null, 1, 2, 3, 4]
  assert.deepEqual(smaSeries(x, 2), [null, null, null, 1.5, 2.5, 3.5])
  assert.equal(firstIdx(emaSeries(x, 3)), 4)
  near(emaSeries(x, 3)[4], 2)
})

test('rsi edge cases: all up is 100, all down is 0, flat is 100 (Pine tests down == 0 first)', () => {
  const up = Array.from({ length: 20 }, (_, i) => 10 + i)
  const dn = up.slice().reverse()
  const flat = Array(20).fill(5)
  assert.equal(firstIdx(rsi(up)), 14)
  assert.ok(rsi(up).slice(14).every((v) => v === 100))
  assert.ok(rsi(dn).slice(14).every((v) => v === 0))
  assert.ok(rsi(flat).slice(14).every((v) => v === 100))
  assert.equal(rsi([1, 2, 3], 14).every((v) => v == null), true)
})

test('rsi: first value is the plain average-gain / average-loss ratio of the first 14 changes', () => {
  const c = [44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.1, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28, 46.28]
  let g = 0
  let l = 0
  for (let i = 1; i <= 14; i++) { const d = c[i] - c[i - 1]; if (d > 0) g += d; else l -= d }
  near(rsi(c)[14], 100 - 100 / (1 + g / l))
})

// Classic Wilder / StockCharts ChartSchool RSI example (cs-RSI spreadsheet). The page's table is not machine readable here, so the
// expected values are the widely reproduced 2-decimal ones; the sheet uses unrounded closes, hence the 0.1 tolerance.
test('rsi follows the classic StockCharts example within rounding', () => {
  const c = [44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.1, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28, 46.28, 46.0, 46.03, 46.41, 46.22, 45.64, 46.21, 46.25, 45.71, 46.45, 45.78, 45.35, 44.03, 44.18, 44.22, 44.57, 43.42, 42.66, 43.13]
  const want = [70.53, 66.32, 66.55, 69.41, 66.36, 57.97, 62.93, 63.26, 56.06, 62.38, 54.71, 50.42, 39.99, 41.46, 41.87, 45.46, 37.3, 33.08, 37.77]
  const got = rsi(c).slice(14)
  assert.equal(got.length, want.length)
  want.forEach((w, i) => near(got[i], w, 0.1))
})

test('macd: first values at slow-1, then signal and hist at slow+signal-2', () => {
  const c = Array.from({ length: 60 }, (_, i) => 100 + Math.sin(i / 3) * 5 + i * 0.1)
  const m = macd(c)
  assert.equal(firstIdx(m.macd), 25)
  assert.equal(firstIdx(m.signal), 33)
  assert.equal(firstIdx(m.hist), 33)
  near(m.hist[40], (m.macd[40] as number) - (m.signal[40] as number))
  // signal seed is the plain mean of the first 9 macd values
  near(m.signal[33], (m.macd.slice(25, 34) as number[]).reduce((a, b) => a + b, 0) / 9)
})

test('histogram colour: above/below zero, then rising (hist[1] < hist) or falling', () => {
  const h = [null, 1, 2, 1, -1, -2, -1, 0, 0]
  assert.equal(histColor(h, 0), null)
  assert.equal(histColor(h, 1), 'upFalling') // no previous bar: not rising
  assert.equal(histColor(h, 2), 'upRising')
  assert.equal(histColor(h, 3), 'upFalling')
  assert.equal(histColor(h, 4), 'downFalling')
  assert.equal(histColor(h, 5), 'downFalling')
  assert.equal(histColor(h, 6), 'downRising')
  assert.equal(histColor(h, 7), 'upRising') // 0 counts as above zero
  assert.equal(histColor(h, 8), 'upFalling') // equal to previous is not rising
})

test('volume MA is a 20-bar SMA', () => {
  const v = Array.from({ length: 25 }, (_, i) => i + 1)
  const m = volumeMa(v)
  assert.equal(firstIdx(m), 19)
  near(m[19], 10.5)
  near(m[24], 15.5)
})

test("RSI-based MA: TradingView's default SMA 14 of the RSI, first value once 14 RSI values exist", () => {
  const closes = Array.from({ length: 60 }, (_, i) => 100 + Math.sin(i / 3) * 5 + i * 0.1)
  const r = rsi(closes, 14), m = smaSeries(r, 14)
  assert.equal(m.findIndex((v) => v !== null), 14 + 13)
  const want = (r.slice(14, 28) as number[]).reduce((a, b) => a + b, 0) / 14
  assert.ok(Math.abs((m[27] as number) - want) < 1e-9)
})
