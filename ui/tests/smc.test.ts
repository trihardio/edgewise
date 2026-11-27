// `npm test`: the Smart Money Concepts rules (ui/src/chart/smc.ts), no browser.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { SMC_DEFAULTS, smc, visibleOrderBlocks, type SmcOpts, type SmcResult } from '../src/chart/smc.ts'

type C = { t: number; o: number; h: number; l: number; c: number; v: number }
// one bar per price: open = close = p, a 0.5 wick each side, so every turn of the path is a strict extreme
const bars = (path: number[]): C[] => path.map((p, i) => ({ t: i, o: p, h: p + 0.5, l: p - 0.5, c: p, v: 1 }))
const walk = (from: number, to: number) => { const out: number[] = []; const d = Math.sign(to - from); for (let p = from + d; d > 0 ? p <= to : p >= to; p += d) out.push(p); return out }
const opts = (x: Partial<SmcOpts> = {}): SmcOpts => ({ ...SMC_DEFAULTS, on: true, swingLength: 10, swingPoints: true, obSwing: true, zones: true, ...x })

// 100 -> 80 (i 20) -> 100 (i 40, swing high) -> 85 (i 55, swing low) -> 110 (i 80) -> 84 (i 106)
const path = [100, ...walk(100, 80), ...walk(80, 100), ...walk(100, 85), ...walk(85, 110), ...walk(110, 84)]
const swingOf = (r: SmcResult) => r.structures.filter((s) => s.scope === 'swing')

test('a swing high that is closed above gives one bullish BOS at the break bar', () => {
  assert.equal(path[40], 100); assert.equal(path[55], 85); assert.equal(path[71], 101); assert.equal(path[80], 110)
  const r = smc(bars(path), opts())
  const bos = swingOf(r).filter((s) => s.dir === 'bull')
  assert.equal(bos.length, 1)
  assert.deepEqual(bos[0], { kind: 'BOS', scope: 'swing', dir: 'bull', fromIndex: 40, toIndex: 71, price: 100.5, confirmIndex: 71 })
  assert.deepEqual(r.swingPoints.slice(0, 3).map((p) => [p.kind, p.index, p.confirmIndex]), [['HL', 20, 30], ['HH', 40, 50], ['HL', 55, 65]])
})

test('breaking the last swing low against an up-trend is a CHoCH', () => {
  const r = smc(bars(path), opts())
  const bear = swingOf(r).filter((s) => s.dir === 'bear')
  assert.equal(bear.length, 1)
  assert.deepEqual(bear[0], { kind: 'CHoCH', scope: 'swing', dir: 'bear', fromIndex: 55, toIndex: 106, price: 84.5, confirmIndex: 106 })
  assert.equal(r.strongWeak!.low.strong, false) // trend now bearish: the low is weak, the high strong
  assert.equal(r.strongWeak!.high.strong, true)
  assert.equal(r.strongWeak!.high.price, 110.5)
})

test('the order block of a bullish break is the lowest bar between the pivot and the break', () => {
  const r = smc(bars(path), opts())
  const ob = r.orderBlocks.find((b) => b.scope === 'swing' && b.dir === 'bull')!
  assert.deepEqual({ ...ob, mitigatedIndex: null }, { scope: 'swing', dir: 'bull', fromIndex: 55, top: 85.5, bottom: 84.5, confirmIndex: 71, mitigatedIndex: null })
})

test('mitigation: High/Low takes the first wick through the block, Close waits for a close', () => {
  const c = bars(path)
  c[105] = { ...c[105], l: 84 } // a wick under the block's 84.5 bottom; the close (85) stays above it
  const hl = smc(c, opts()).orderBlocks.find((b) => b.scope === 'swing' && b.dir === 'bull')!
  const cl = smc(c, opts({ obMitigation: 'Close' })).orderBlocks.find((b) => b.scope === 'swing' && b.dir === 'bull')!
  assert.equal(hl.mitigatedIndex, 105)
  assert.equal(cl.mitigatedIndex, 106)
  const r = smc(c, opts())
  assert.ok(!visibleOrderBlocks(r, opts()).includes(hl))               // LuxAlgo hides broken blocks
  assert.ok(visibleOrderBlocks(r, opts({ obMitigated: true })).some((b) => b.fromIndex === 55 && b.scope === 'swing'))
})

test('two pivot highs within 0.1 x ATR(200) are an EQH', () => {
  const flat = Array.from({ length: 200 }, (_, i) => 100 + (i % 2)) // ties everywhere: no pivots, ATR 1.5
  const tail = [102, 103, 104, 105, 104, 103, 102, 103, 104, 105.1, 104, 103, 102, 101, 100]
  const r = smc(bars([...flat, ...tail]), opts({ swing: false, internal: false }))
  const eqh = r.equal.filter((e) => e.kind === 'EQH')
  assert.equal(eqh.length, 1)
  assert.deepEqual(eqh[0], { kind: 'EQH', fromIndex: 203, fromPrice: 105.5, toIndex: 209, price: 105.6, confirmIndex: 212 })
  const wide = smc(bars([...flat, ...tail.map((p) => (p === 105.1 ? 106 : p))]), opts())
  assert.equal(wide.equal.filter((e) => e.kind === 'EQH').length, 0) // 1.0 apart > 0.15
})

test('a bullish fair value gap and the bar that fills it', () => {
  const c: C[] = [
    { t: 0, o: 9.5, h: 10, l: 9, c: 9.8, v: 1 },
    { t: 1, o: 10, h: 12.5, l: 9.8, c: 12, v: 1 },
    { t: 2, o: 12, h: 13, l: 11, c: 12.5, v: 1 },
    { t: 3, o: 12.5, h: 12.6, l: 10.5, c: 11, v: 1 },
    { t: 4, o: 11, h: 11.2, l: 9.9, c: 10.2, v: 1 },
  ]
  const r = smc(c, opts({ fvg: true, fvgAuto: false }))
  assert.deepEqual(r.fvgs, [{ dir: 'bull', fromIndex: 1, toIndex: 3, top: 11, bottom: 10, confirmIndex: 2, filledIndex: 4 }])
  assert.equal(smc(c, opts({ fvg: false })).fvgs.length, 0)
})

test('Present mode keeps only the latest drawing of each kind', () => {
  const r = smc(bars(path), opts({ mode: 'Present' }))
  const keys = r.structures.map((s) => `${s.scope}${s.dir}`)
  assert.equal(new Set(keys).size, keys.length)
  assert.equal(r.swingPoints.length, 2)
})

test('no lookahead: the first k bars give the same items, confirmed by bar k, as the full series', () => {
  let seed = 7
  const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2 ** 31) / 2 ** 31)
  const c: C[] = []
  let p = 100
  for (let i = 0; i < 700; i++) {
    const o = p; p = Math.max(5, p + (rnd() - 0.5) * 4)
    c.push({ t: i, o, h: Math.max(o, p) + rnd() * 1.5, l: Math.min(o, p) - rnd() * 1.5, c: p, v: 1 })
  }
  const o = opts({ fvg: true, swingLength: 20 })
  const full = smc(c, o)
  assert.ok(full.structures.length > 10 && full.orderBlocks.length > 5 && full.fvgs.length > 5 && full.equal.length > 0)
  for (const k of [150, 260, 333, 480, 699]) {
    const part = smc(c.slice(0, k + 1), o)
    const upTo = <T extends { confirmIndex: number }>(xs: T[], cut: (x: T) => T = (x) => x) => JSON.stringify(xs.filter((x) => x.confirmIndex <= k).map(cut))
    assert.equal(JSON.stringify(part.structures), upTo(full.structures))
    assert.equal(JSON.stringify(part.swingPoints), upTo(full.swingPoints))
    assert.equal(JSON.stringify(part.equal), upTo(full.equal))
    assert.equal(JSON.stringify(part.orderBlocks), upTo(full.orderBlocks, (b) => ({ ...b, mitigatedIndex: b.mitigatedIndex !== null && b.mitigatedIndex <= k ? b.mitigatedIndex : null })))
    assert.equal(JSON.stringify(part.fvgs), upTo(full.fvgs, (g) => ({ ...g, filledIndex: g.filledIndex !== null && g.filledIndex <= k ? g.filledIndex : null })))
  }
})

test('2,000 bars compute fast', () => {
  const c = bars(Array.from({ length: 2000 }, (_, i) => 100 + 20 * Math.sin(i / 15) + 5 * Math.sin(i / 3)))
  const t0 = performance.now()
  smc(c, opts({ fvg: true, swingLength: 50 }))
  assert.ok(performance.now() - t0 < 200)
})

test("matches LuxAlgo's own labels on real bars (BYBIT:ETHUSDT.P 1D, Rassam's inputs)", () => {
  const fx = JSON.parse(readFileSync(new URL('./fixtures/smc-ethusdt-1d.json', import.meta.url), 'utf8')) as { candles: number[][]; labels: [string, number][] }
  const candles = fx.candles.map(([t, o, h, l, c, v]) => ({ t, o, h, l, c, v }))
  const r = smc(candles, { ...SMC_DEFAULTS, on: true })
  const key = (k: string, p: number) => `${k}@${p.toFixed(2)}`
  const ours = new Set([...r.structures.map((s) => key(s.kind, s.price)), ...r.equal.map((e) => key(e.kind, e.price))])
  const theirs = new Set(fx.labels.map(([k, p]) => key(k, p)))
  const hit = [...theirs].filter((k) => ours.has(k)).length
  assert.ok(hit >= 139, `${hit} of ${theirs.size} LuxAlgo labels reproduced`) // the 2 misses sit in the data's first months (trend warm-up)
  const late = [...r.structures.filter((s) => candles[s.confirmIndex].t >= Date.UTC(2021, 6, 1) / 1000).map((s) => key(s.kind, s.price)),
    ...r.equal.filter((e) => candles[e.confirmIndex].t >= Date.UTC(2021, 6, 1) / 1000).map((e) => key(e.kind, e.price))]
  assert.deepEqual(late.filter((k) => !theirs.has(k)), []) // after the warm-up, nothing LuxAlgo did not draw
})
