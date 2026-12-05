// The candle ranges of the Delta Flow and Volume Profile (several per chart, moved, resized, deleted, undone), where a
// range's bars sit, and turning a copied TradingView drawing into the trader's own (every one in Rassam's export).
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { registerHooks } from 'node:module'
import { test } from 'node:test'
import type { Candle } from '../src/api.ts'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
})
const { DFP_DEFAULTS, rangeSeat } = await import('../src/chart/deltaflow.ts')
const { cleanDrawing, fromTradingView, resolveStyle } = await import('../src/chart/drawstyle.ts')
const { dragRange } = await import('../src/chart/geometry.ts')
const { addRange, cleanDfp, cleanRanges, prefs, setRanges } = await import('../src/chart/prefs.ts')
const { paintShape } = await import('../src/chart/paint.ts')
const { fromShape, toShape } = await import('../src/chart/shapes.ts')

const bars: Candle[] = Array.from({ length: 10 }, (_, i) => ({ t: 1000 + i * 60, o: 1, h: 2, l: 0, c: 1, v: 1 }) as Candle)
const at = (i: number) => bars[i].t

test('a range saved as one object (before 2026-12-01) is kept as a list of one; bad ones are dropped', () => {
  const out = cleanRanges({ 'A|1d': { from: 1, to: 5 }, 'B|1d': [{ id: 'x', from: 2, to: 3 }, { from: 9, to: 4 }, null], 'C|1d': [] })
  assert.deepEqual(Object.keys(out), ['A|1d', 'B|1d'])
  assert.equal(out['A|1d'].length, 1)
  assert.deepEqual([out['A|1d'][0].from, out['A|1d'][0].to], [1, 5])
  assert.ok(out['A|1d'][0].id)
  assert.deepEqual(out['B|1d'], [{ id: 'x', from: 2, to: 3 }])
})

test('ranges add up on one chart, each with its own id; the same candles twice is one range', () => {
  const a = addRange('Z|1d', { from: 1, to: 5 }), b = addRange('Z|1d', { from: 6, to: 9 })
  assert.notEqual(a, b)
  assert.equal(addRange('Z|1d', { from: 1, to: 5 }), a)
  assert.equal(prefs.get().ranges['Z|1d'].length, 2)
  setRanges('Z|1d', prefs.get().ranges['Z|1d'].filter((r) => r.id !== a))
  assert.deepEqual(prefs.get().ranges['Z|1d'].map((r) => r.id), [b])
  setRanges('Z|1d', [])
  assert.equal('Z|1d' in prefs.get().ranges, false)
})

test('dragging a range: edges stop at each other and at the loaded bars, the body keeps its length', () => {
  const r = { id: 'r', from: at(3), to: at(6) }
  assert.deepEqual(dragRange(bars, r, 'from', -2.2), { ...r, from: at(1) })
  assert.deepEqual(dragRange(bars, r, 'from', 50), { ...r, from: at(6) }) // one bar left
  assert.deepEqual(dragRange(bars, r, 'to', 50), { ...r, to: at(9) })
  assert.deepEqual(dragRange(bars, r, 'to', -50), { ...r, to: at(3) })
  assert.deepEqual(dragRange(bars, r, 'body', 2), { ...r, from: at(5), to: at(8) })
  assert.deepEqual(dragRange(bars, r, 'body', 50), { ...r, from: at(6), to: at(9) })
  assert.deepEqual(dragRange(bars, r, 'body', -50), { ...r, from: at(0), to: at(3) })
  assert.equal(dragRange(bars, r, 'body', 0.3), r)
})

test('a range that starts before the loaded bars keeps its start when its end is dragged', () => {
  const r = { id: 'r', from: at(0) - 600, to: at(4) }
  assert.deepEqual(dragRange(bars, r, 'to', 1), { ...r, to: at(5) })
})

test("a range's bars start at its right edge by default, at its left edge when set", () => {
  assert.equal(DFP_DEFAULTS.rangeSide, 'right')
  assert.deepEqual(rangeSeat(100, 200, { rangeSide: 'right', rangeWidth: 60 }), { x0: 200, dir: -1, full: 60 })
  assert.deepEqual(rangeSeat(100, 200, { rangeSide: 'left', rangeWidth: 60 }), { x0: 100, dir: 1, full: 60 })
})

test('the range settings are cleaned like the rest', () => {
  const o = cleanDfp({ rangeSide: 'up', rangeWidth: 900, rangeVa: 3, rangeVaOn: 'yes' })
  assert.deepEqual([o.rangeSide, o.rangeWidth, o.rangeVa, o.rangeVaOn], ['right', 100, 10, true])
  assert.equal(cleanDfp({ rangeSide: 'left' }).rangeSide, 'left')
})

const settings = JSON.parse(readFileSync(new URL('../../config/tradingview/settings-snapshot-2026-11-23.json', import.meta.url), 'utf8')).settings
const base = fromTradingView(settings) // the defaults the app uses (tvpresets.ts): his fib default has log levels on
const file = JSON.parse(readFileSync(new URL('../../config/tradingview/drawings-2026-11-27.json', import.meta.url), 'utf8'))

test("every copied drawing in Rassam's export becomes one that survives a reload, except the long / short positions", () => {
  let made = 0
  const left: Record<string, number> = {}
  for (const { shapes } of Object.values(file.symbols) as { shapes?: Parameters<typeof fromShape>[0][] }[]) {
    for (const s of shapes ?? []) {
      const d = fromShape(s, base)
      if (!d) { left[s.tool] = (left[s.tool] ?? 0) + 1; continue }
      made++
      assert.equal(d.id, `tv:${s.id}`)
      const saved = JSON.parse(JSON.stringify(d))
      assert.deepEqual(JSON.parse(JSON.stringify(cleanDrawing(saved))), saved, `${s.tool} ${s.id}`)
    }
  }
  // the 7 brush strokes draw nothing: 6 have under two points, 1 was exported with no times
  assert.deepEqual(left, { LineToolRiskRewardLong: 425, LineToolRiskRewardShort: 216, LineToolBrush: 7 })
  assert.equal(made, 5485)
})

test('all 20 drawings on the composite can be edited, at the same points', () => {
  const shapes = file.symbols['IDX:COMPOSITE'].shapes as Parameters<typeof fromShape>[0][]
  assert.equal(shapes.length, 20)
  for (const s of shapes) {
    const d = fromShape(s, base)!
    const pts = d.kind === 'trend' ? [d.a, d.b] : d.kind === 'hline' ? null : d.pts
    if (pts) assert.deepEqual(pts, s.points.map((q) => ({ t: q.t, p: q.price })), s.id)
    else assert.equal(d.kind === 'hline' && d.p, s.points[0].price)
    if (d.kind === 'shape') assert.equal(toShape(d).tool, s.tool)
  }
})

/** Every line, box and curve a shape paints, rounded to 0.1 px. */
function painted(shape: Parameters<typeof paintShape>[1], pt: (q: { t: number; price: number } | undefined) => { x: number; y: number } | null): string[] {
  const ops: string[] = [], state: Record<string | symbol, unknown> = {}
  const path = ['moveTo', 'lineTo', 'rect', 'fillRect', 'strokeRect', 'arc', 'ellipse', 'bezierCurveTo', 'quadraticCurveTo']
  const ctx = new Proxy({}, {
    get: (_, k) => (k in state ? state[k] : k === 'measureText' ? () => ({ width: 10 }) : (...a: unknown[]) => {
      if (path.includes(String(k))) ops.push(`${String(k)}:${a.map((v) => (typeof v === 'number' ? Math.round(v * 10) / 10 : v)).join(',')}`)
    }),
    set: (_, k, v) => { state[k] = v; return true },
  })
  paintShape(ctx as CanvasRenderingContext2D, shape, pt, 1000, 2, 0.01, [])
  return ops
}

test('no copied drawing moves when it becomes the trader\'s own (fib and channel levels included)', () => {
  let n = 0
  for (const [sym, { shapes }] of Object.entries(file.symbols) as [string, { shapes?: Parameters<typeof fromShape>[0][] }][]) {
    for (const s of shapes ?? []) {
      const d = fromShape(s, base)
      if (d?.kind !== 'shape') continue // trend and horizontal lines are their points (checked above)
      const ps = s.points.map((q) => q.price), ts = s.points.map((q) => q.t), lo = Math.min(...ps), t0 = Math.min(...ts)
      const high = Math.max(...ps) - lo || 1, long = Math.max(...ts) - t0 || 1
      const pt = (q: { t: number; price: number } | undefined) => (q ? { x: 200 + (600 * (q.t - t0)) / long, y: 500 - (400 * (q.price - lo)) / high } : null)
      // the arrowheads of a brush or path are painted by primitive.ts once it is the trader's own
      const was = d.shape === 'brush' || d.shape === 'path' ? { ...s, props: { ...s.props, leftEnd: 0, rightEnd: 0 } } : s
      const now = painted(toShape(d, false, resolveStyle(base, d)), pt), then = painted(was, pt)
      if (d.shape === 'fib') { now.sort(); then.sort() } // 35 fibs list the same levels in another order
      assert.deepEqual(now, then, `${sym} ${s.tool} ${s.id}`)
      n++
    }
  }
  assert.ok(n > 2500, String(n))
})
