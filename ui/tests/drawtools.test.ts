// TradingView's Fibonacci, Gann, forecasting, volume, measurer, brush, arrow, shape, note and content tools: clicks and
// names, the pure maths (fib zones and fans, Gann angles, anchored VWAP with no lookahead, ghost feed, bars pattern),
// hits, Rassam's settings for the tools he has, the favourites list and image cleaning, and that every drawing in his
// TradingView export (all tool types) paints without throwing.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { registerHooks } from 'node:module'
import type { PtFn } from '../src/chart/paint.ts'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
})
const { cleanDrawing, cleanExtras, cleanFavs, DEFAULT_FAVS, factory, fromTradingView, IMAGE_MAX, isImageSrc, TV_TOOL, toggleFavIn } = await import('../src/chart/drawstyle.ts')
const { anchoredVwap, copyBars, fanPoints, gannName, gannPoint, ghostCandles, levelList, paintShape, zoneXs } = await import('../src/chart/paint.ts')
const { SHAPE_POINTS, shapeHit, toShape } = await import('../src/chart/shapes.ts')

type K = keyof typeof SHAPE_POINTS
const NEW: [K, number, string][] = [
  ['fibext', 3, 'LineToolTrendBasedFibExtension'], ['fibchannel', 3, 'LineToolFibChannel'], ['fibtimezone', 2, 'LineToolFibTimeZone'],
  ['fibfan', 2, 'LineToolFibSpeedResistanceFan'], ['fibtime', 3, 'LineToolTrendBasedFibTime'], ['fibcircles', 2, 'LineToolFibCircles'],
  ['fibspiral', 2, 'LineToolFibSpiral'], ['fibarcs', 2, 'LineToolFibSpeedResistanceArcs'], ['fibwedge', 3, 'LineToolFibWedge'], ['pitchfan', 3, 'LineToolPitchfan'],
  ['gannbox', 2, 'LineToolGannComplex'], ['gannfixed', 2, 'LineToolGannFixed'], ['gannsquare', 2, 'LineToolGannSquare'], ['gannfan', 2, 'LineToolGannFan'],
  ['forecast', 2, 'LineToolPrediction'], ['barspattern', 2, 'LineToolBarsPattern'], ['ghostfeed', 0, 'LineToolGhostFeed'], ['sector', 3, 'LineToolProjection'],
  ['avwap', 1, 'LineToolAnchoredVWAP'], ['frvp', 2, 'LineToolFixedRangeVolumeProfile'], ['avp', 1, 'LineToolAnchoredVolumeProfile'],
  ['daterange', 2, 'LineToolDateRange'], ['dprange', 2, 'LineToolDateAndPriceRange'], ['highlighter', 0, 'LineToolHighlighter'],
  ['arrowmarker', 2, 'LineToolArrowMarker'], ['arrow', 2, 'LineToolArrow'], ['arrowup', 1, 'LineToolArrowMarkUp'], ['arrowdown', 1, 'LineToolArrowMarkDown'],
  ['rotrect', 3, 'LineToolRotatedRectangle'], ['ellipse', 3, 'LineToolEllipse'], ['polyline', 0, 'LineToolPolyline'], ['triangle', 3, 'LineToolTriangle'],
  ['arc', 3, 'LineToolArc'], ['curve', 3, 'LineToolBezierQuadro'], ['doublecurve', 4, 'LineToolBezierCubic'], ['note', 1, 'LineToolNote'],
  ['pricenote', 2, 'LineToolPriceNote'], ['pin', 1, 'LineToolPin'], ['table', 1, 'LineToolTable'], ['callout', 2, 'LineToolCallout'],
  ['comment', 1, 'LineToolComment'], ['pricelabel', 1, 'LineToolPriceLabel'], ['signpost', 1, 'LineToolSignpost'], ['flagmark', 1, 'LineToolFlagMark'],
  ['image', 2, 'LineToolImage'], ['post', 1, 'LineToolTweet'], ['idea', 1, 'LineToolIdea'],
]
const T0 = 1_700_000_000, H = 3600
const zig = (n: number) => Array.from({ length: n }, (_, i) => ({ t: T0 + i * 5 * H, p: i % 2 ? 120 + i : 100 - i }))
const BARS = Array.from({ length: 60 }, (_, i) => {
  const c = 100 + 10 * Math.sin(i / 5), o = c - Math.cos(i)
  return { t: T0 + i * H, o, h: Math.max(o, c) + 1, l: Math.min(o, c) - 1, c, v: 1000 + 50 * i }
})
function stubCtx() {
  const calls: string[] = []
  const ctx = new Proxy({} as Record<string | symbol, unknown>, {
    get: (o, k) => (k in o ? o[k] : k === 'measureText' ? () => ({ width: 24 }) : (...a: unknown[]) => { calls.push(String(k)); void a }),
    set: (o, k, v) => { o[k] = v; return true },
  })
  return { ctx: ctx as unknown as CanvasRenderingContext2D, calls }
}
const pt: PtFn = (q) => (q ? { x: (q.t - T0) / 60, y: 600 - q.price * 2 } : null)

test('each new tool takes TradingView\'s number of clicks and maps to its TradingView tool name', () => {
  assert.equal(NEW.length, 47)
  for (const [k, n, tv] of NEW) {
    assert.equal(SHAPE_POINTS[k], n, k)
    assert.equal(TV_TOOL[k], tv, k)
    assert.equal(toShape({ shape: k, pts: zig(Math.max(n, 3)) }).tool, tv, k)
  }
})

test('every new kind paints, finished and half-placed, and saved drawings of it load', () => {
  for (const [k, n] of NEW) {
    const full = Math.max(n, 4)
    for (let m = 1; m <= full; m++) {
      const { ctx, calls } = stubCtx()
      assert.doesNotThrow(() => paintShape(ctx, toShape({ shape: k, pts: zig(m), text: 'A | B\nC | D' }, m < full), pt, 800, 2, null, BARS), `${k} with ${m} points`)
      if (m === full) assert.ok(calls.some((c) => c === 'stroke' || c === 'fill' || c === 'fillText' || c === 'fillRect'), `${k} drew something`)
    }
    const d = cleanDrawing({ id: k, kind: 'shape', shape: k, pts: zig(Math.max(n, 2)), style: { rows: 30, va: 68, rowWidth: 40, upColor: '#2962FF' } })
    assert.deepEqual(d, { id: k, kind: 'shape', shape: k, pts: zig(Math.max(n, 2)), style: { rows: 30, va: 68, rowWidth: 40, upColor: '#2962FF' } }, k)
  }
})

test('fib time zones, the speed resistance fan and the Gann fan', () => {
  // time zones: 0, 1, 2, 3, 5, 8 units of (b - a) from the first point; trend-based: from the third
  assert.deepEqual(zoneXs(100, 100, 110, [0, 1, 2, 3, 5, 8]), [100, 110, 120, 130, 150, 180])
  assert.deepEqual(zoneXs(300, 100, 110, [0, 0.5, 1.618]).map((v) => +v.toFixed(2)), [300, 305, 316.18])
  assert.deepEqual(factory('fibtimezone').levels.map((l) => l.v), [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89])
  // the fan from (0,100) to (100,0): price level k on x = 100 at k of the way back from b to a; time level k at y = b.y
  const a = { x: 0, y: 100 }, b = { x: 100, y: 0 }
  assert.deepEqual(fanPoints(a, b, 0.5, false), { price: { x: 100, y: 50 }, time: { x: 50, y: 0 } })
  assert.deepEqual(fanPoints(a, b, 0, false), { price: { x: 100, y: 0 }, time: { x: 0, y: 0 } })
  assert.deepEqual(fanPoints(a, b, 0.25, true).price, { x: 100, y: 75 })
  // Gann: 1x1 through b, 2x1 twice as steep, 1x2 half
  assert.deepEqual(gannPoint(a, b, 1), b)
  assert.deepEqual(gannPoint(a, b, 2), { x: 100, y: -100 })
  assert.deepEqual(gannPoint(a, b, 0.5), { x: 100, y: 50 })
  assert.deepEqual(factory('gannfan').levels.map((l) => gannName(l.v)), ['1x8', '1x4', '1x3', '1x2', '1x1', '2x1', '3x1', '4x1', '8x1'])
  // levels as TradingView stores them: arrays on drawings, objects in settings; hidden ones left out, sorted
  assert.deepEqual(levelList({ level1: [0.5, '#fff', true], level2: [0, '#000', true], level3: [1, '#f00', false], level4: { coeff: 2, color: '#0f0', visible: true } }).map((l) => l.v), [0, 0.5, 2])
})

test('trend-based fib extension levels sit at point 3 plus k x (point 2 - point 1)', () => {
  const pts = [{ t: T0, p: 100 }, { t: T0 + 5 * H, p: 120 }, { t: T0 + 10 * H, p: 110 }]
  const st = { ...factory('fibext'), levels: [{ v: 0, on: true, color: '#fff' }, { v: 0.618, on: true, color: '#fff' }, { v: 1, on: true, color: '#fff' }, { v: 1.618, on: false, color: '#fff' }] }
  const ys: number[] = []
  const { ctx } = stubCtx()
  const rec = new Proxy(ctx as unknown as Record<string, unknown>, { get: (o, k) => (k === 'moveTo' ? (_x: number, y: number) => ys.push(y) : (o as Record<string | symbol, unknown>)[k]) })
  paintShape(rec as unknown as CanvasRenderingContext2D, toShape({ shape: 'fibext', pts }, false, st), pt, 800, 2, null, BARS)
  const prices = [...new Set(ys.map((y) => +((600 - y) / 2).toFixed(3)))]
  for (const want of [110, 122.36, 130]) assert.ok(prices.includes(want), `level at ${want}: ${prices}`)
  assert.ok(!prices.includes(142.36), 'a hidden level is not drawn')
})

test('anchored VWAP: from the anchor bar on, hlc3 weighted by volume, no lookahead', () => {
  const vw = anchoredVwap(BARS, BARS[10].t)
  assert.equal(vw.length, 50)
  assert.equal(vw[0].t, BARS[10].t)
  const hlc3 = (b: (typeof BARS)[number]) => (b.h + b.l + b.c) / 3
  assert.ok(Math.abs(vw[0].vwap - hlc3(BARS[10])) < 1e-9) // one bar: its own typical price
  assert.equal(vw[0].sd, 0)
  const two = (hlc3(BARS[10]) * BARS[10].v + hlc3(BARS[11]) * BARS[11].v) / (BARS[10].v + BARS[11].v)
  assert.ok(Math.abs(vw[1].vwap - two) < 1e-9)
  // a later bar changing does not move any earlier value
  const changed = BARS.map((b, i) => (i === 40 ? { ...b, c: 500, h: 600, v: 1e9 } : b))
  const vw2 = anchoredVwap(changed, BARS[10].t)
  assert.deepEqual(vw2.slice(0, 30), vw.slice(0, 30))
  assert.notDeepEqual(vw2[30], vw[30])
  // an anchor between bars starts at the next bar; zero-volume bars give no value until volume arrives
  assert.equal(anchoredVwap(BARS, BARS[10].t + 1)[0].t, BARS[11].t)
  assert.equal(anchoredVwap(BARS.map((b, i) => (i < 12 ? { ...b, v: 0 } : b)), BARS[10].t)[0].t, BARS[12].t)
})

test('ghost feed and bars pattern candles', () => {
  const g = ghostCandles([{ t: T0, price: 100 }, { t: T0 + 4 * H, price: 120 }, { t: T0 + 6 * H, price: 110 }], H)
  assert.equal(g.length, 6)
  assert.equal(g[0].o, 100); assert.equal(g[3].c, 120); assert.equal(g[5].c, 110)
  assert.ok(g.every((k) => k.h >= Math.max(k.o, k.c) && k.l <= Math.min(k.o, k.c)))
  assert.deepEqual(ghostCandles([{ t: T0, price: 1 }], H), [])
  const copy = copyBars(BARS, BARS[5].t, BARS[2].t, { t: T0 + 100 * H, price: BARS[2].o * 2 }, H)
  assert.equal(copy.length, 4)
  assert.equal(copy[0].t, T0 + 100 * H); assert.equal(copy[3].t, T0 + 103 * H)
  assert.ok(Math.abs(copy[0].o - BARS[2].o * 2) < 1e-9 && Math.abs(copy[3].c - BARS[5].c * 2) < 1e-9) // moves kept as ratios
})

test('hits: fan rays, time zones, note markers, a picture anywhere on it', () => {
  const like = (k: K, n: number) => toShape({ shape: k, pts: zig(n), text: 'hello' })
  const proj: PtFn = pt
  const P = (k: K, n: number) => zig(n).map((a) => pt({ t: a.t, price: a.p })!)
  // gann fan from p0 through p1: the 1x1 ray continues past p1
  const [a, b] = P('gannfan', 2)
  const far = { x: a.x + (b.x - a.x) * 1.5, y: a.y + (b.y - a.y) * 1.5 }
  assert.equal(shapeHit('gannfan', like('gannfan', 2), P('gannfan', 2), proj, far.x, far.y, 2000), 'body')
  // a fib time zone at 2 units
  const z = P('fibtimezone', 2)
  assert.equal(shapeHit('fibtimezone', like('fibtimezone', 2), z, proj, z[0].x + 2 * (z[1].x - z[0].x), 10, 2000), 'body')
  assert.equal(shapeHit('fibtimezone', like('fibtimezone', 2), z, proj, z[0].x + 4 * (z[1].x - z[0].x), 10, 2000), null) // 4 is not a fib number
  const n = P('note', 1)
  assert.equal(shapeHit('note', like('note', 1), n, proj, n[0].x, n[0].y - 12, 2000), 'body')
  const im = P('image', 2)
  assert.equal(shapeHit('image', like('image', 2), im, proj, (im[0].x + im[1].x) / 2, (im[0].y + im[1].y) / 2, 2000), 'body')
  // the VWAP line is hit where it is drawn
  const vw = anchoredVwap(BARS, BARS[5].t)[10], q = pt({ t: vw.t, price: vw.vwap })!
  assert.equal(shapeHit('avwap', toShape({ shape: 'avwap', pts: [{ t: BARS[5].t, p: 100 }] }), [pt({ t: BARS[5].t, price: 100 })!], proj, q.x, q.y, 2000, BARS), 'body')
})

test('Rassam\'s settings for the fan, pitchfan and trend-based fib extension become their defaults', () => {
  const snap = JSON.parse(readFileSync(new URL('../../config/tradingview/settings-snapshot-2026-11-23.json', import.meta.url), 'utf8')).settings
  const tv = fromTradingView(snap)
  assert.deepEqual(tv.fibfan.levels.map((l) => l.v), [0, 0.25, 0.382, 0.5, 0.618, 0.75, 1])
  assert.equal(tv.fibfan.midColor, 'rgba(21, 56, 153, 0.8)')
  assert.ok(tv.fibfan.bgAlpha > 0.01 && tv.fibfan.bgAlpha < 0.03) // transparency 98.06
  assert.deepEqual(tv.pitchfan.levels.filter((l) => l.on).map((l) => l.v), [0.5, 1])
  assert.equal(tv.pitchfan.midColor, '#F23645')
  assert.deepEqual(tv.fibext.levels.slice(0, 3).map((l) => l.v), [0, 1.382, 0.382])
  assert.equal(tv.fibext.trendDash, 'dotted') // his linestyle 1
  assert.equal(tv.triangle.color, 'rgba(219, 219, 219, 0.7593)')
  assert.equal(tv.arc.width, 2)
})

test('favourites: Rassam\'s TradingView set by default, only known tools, each once, in order', () => {
  assert.deepEqual(cleanFavs(null), DEFAULT_FAVS)
  assert.deepEqual(cleanFavs('rect'), DEFAULT_FAVS)
  assert.deepEqual(cleanFavs([]), [])
  assert.deepEqual(cleanFavs(['fibext', 'nope', 'rect', 'fibext', 7, 'long', 'emoji', 'gannfan']), ['fibext', 'rect', 'long', 'gannfan'])
  assert.deepEqual(toggleFavIn(['rect', 'fib'], 'avwap'), ['rect', 'fib', 'avwap'])
  assert.deepEqual(toggleFavIn(['rect', 'fib'], 'rect'), ['fib'])
  assert.equal(DEFAULT_FAVS.length, 16)
})

test('an image is kept only as a small raster data URL', () => {
  const ok = 'data:image/webp;base64,UklGRhIAAABXRUJQVlA4TAYAAAAvAAAAAAfQ//73v/+BiOh/AAA='
  assert.ok(isImageSrc(ok))
  assert.deepEqual(cleanExtras({ src: ok }), { src: ok })
  assert.deepEqual(cleanExtras({ src: 'data:image/svg+xml;base64,PHN2Zz4=' }), {}) // no SVG: it can carry script
  assert.deepEqual(cleanExtras({ src: 'https://example.com/a.png' }), {})
  assert.deepEqual(cleanExtras({ src: `data:image/png;base64,${'A'.repeat(IMAGE_MAX)}` }), {})
})

test('every drawing in Rassam\'s 2026-11-27 TradingView export, of every tool type, paints without throwing', () => {
  const file = JSON.parse(readFileSync(new URL('../../config/tradingview/drawings-2026-11-27.json', import.meta.url), 'utf8'))
  const seen: Record<string, number> = {}
  let total = 0
  for (const sym of Object.values(file.symbols) as { shapes: { tool: string; points: { t: number; price: number }[]; props: Record<string, unknown> }[] }[]) {
    for (const s of sym.shapes) {
      total++
      if (!s.points.length) continue
      const t0 = s.points[0].t, p0 = s.points[0].price
      const near: PtFn = (q) => (q ? { x: (q.t - t0) / 60 + 100, y: 300 - (q.price - p0) * 10 } : null)
      const bars = Array.from({ length: 300 }, (_, i) => { const c = p0 * (1 + Math.sin(i) / 50); return { t: t0 - 100 * 60 + i * 60, o: c, h: c * 1.01, l: c * 0.99, c, v: 10 } })
      const { ctx, calls } = stubCtx()
      assert.doesNotThrow(() => paintShape(ctx, s, near, 800, 4, 0.0001, bars), s.tool)
      assert.ok(calls.length > 0 || s.points.length < 2, `${s.tool} painted nothing`)
      seen[s.tool] = (seen[s.tool] ?? 0) + 1
    }
  }
  assert.equal(total, 6133)
  assert.equal(Object.keys(seen).length, 26) // every tool type in the export
})

test('a channel shows its third handle at the end of the second rail, under the second point', async () => {
  const { handlePoints, shapeHit } = await import('../src/chart/shapes.ts')
  const a = { x: 100, y: 300 }, b = { x: 300, y: 200 }, c = { x: 180, y: 290 } // c is on the lower rail, which runs 30px under the first one (the first is at y=260 at x=180)
  const h = handlePoints('channel', [a, b, c])
  assert.deepEqual(h.slice(0, 2), [a, b])
  assert.deepEqual(h[2], { x: 300, y: 230 }) // the first rail's end (y=200) plus the 30px gap
  const project = (p: { t: number; p: number }) => ({ x: p.t, y: p.p })
  assert.equal(shapeHit('channel', { props: {} } as never, [a, b, c], project as never, 300, 230, 900), 'p2')
  assert.deepEqual(handlePoints('rect', [a, b]), [a, b])
  assert.deepEqual(handlePoints('brush', [a, b]), [])
})
