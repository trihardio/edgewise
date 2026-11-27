// TradingView's patterns, Elliott waves and cycles: clicks per tool, saved drawings, the ratio and repeat maths, the
// Elliott degree labels, and that every drawing of these kinds (made here or imported from Rassam's TradingView) paints.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { registerHooks } from 'node:module'
import type { StyleKey } from '../src/chart/drawstyle.ts'
import type { PtFn } from '../src/chart/paint.ts'

// paint.ts and shapes.ts import their siblings the Vite way, without ".ts"; let Node find them the same way
registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
})
const { cleanDrawing, cleanStyle, factory, fromTradingView, TV_TOOL, waveLabel } = await import('../src/chart/drawstyle.ts')
const { cycleXs, isTop, lineMeet, paintShape, patternRatios, pitchfork, regression, sineY } = await import('../src/chart/paint.ts')
const { SHAPE_POINTS, toShape } = await import('../src/chart/shapes.ts')

const NEW: [StyleKey & keyof typeof SHAPE_POINTS, number, string][] = [
  ['xabcd', 5, 'LineTool5PointsPattern'], ['cypher', 5, 'LineToolCypherPattern'], ['hs', 7, 'LineToolHeadAndShoulders'], ['abcd', 4, 'LineToolABCD'],
  ['tripattern', 4, 'LineToolTrianglePattern'], ['threedrives', 7, 'LineToolThreeDrivers'], ['elliott5', 6, 'LineToolElliottImpulse'],
  ['elliottabc', 4, 'LineToolElliottCorrection'], ['elliotttri', 6, 'LineToolElliottTriangle'], ['elliottwxy', 4, 'LineToolElliottDoubleCombo'],
  ['elliottwxyxz', 6, 'LineToolElliottTripleCombo'], ['cyclic', 2, 'LineToolCircleLines'], ['timecycles', 2, 'LineToolTimeCycles'], ['sine', 2, 'LineToolSineLine'],
  ['trendangle', 2, 'LineToolTrendAngle'], ['vline', 1, 'LineToolVertLine'], ['crossline', 1, 'LineToolCrossLine'], ['regression', 2, 'LineToolRegressionTrend'],
  ['flatbottom', 3, 'LineToolFlatBottom'], ['disjoint', 3, 'LineToolDisjointAngle'], ['pitchfork', 3, 'LineToolPitchfork'], ['schiff', 3, 'LineToolSchiffPitchfork'],
  ['modschiff', 3, 'LineToolSchiffPitchfork2'], ['insidepf', 3, 'LineToolInsidePitchfork'],
]
const T0 = 1_700_000_000
const zig = (n: number) => Array.from({ length: n }, (_, i) => ({ t: T0 + i * 3600, p: i % 2 ? 120 + i : 100 - i }))

/** A canvas context that accepts every call and records which were made. */
function stubCtx() {
  const calls: string[] = []
  const ctx = new Proxy({} as Record<string | symbol, unknown>, {
    get: (o, k) => (k in o ? o[k] : k === 'measureText' ? () => ({ width: 24 }) : (...a: unknown[]) => { calls.push(String(k)); void a }),
    set: (o, k, v) => { o[k] = v; return true },
  })
  return { ctx: ctx as unknown as CanvasRenderingContext2D, calls }
}
const pt: PtFn = (q) => (q ? { x: (q.t - T0) / 60, y: 600 - q.price * 2 } : null)

test('each tool takes TradingView\'s number of clicks and maps to its TradingView tool name', () => {
  for (const [k, n, tv] of NEW) {
    assert.equal(SHAPE_POINTS[k], n, k)
    assert.equal(TV_TOOL[k], tv, k)
    assert.equal(toShape({ shape: k, pts: zig(n) }).tool, tv, k)
  }
})

test('saved drawings of the new kinds load; bad degrees and points are dropped', () => {
  for (const [k, n] of NEW) {
    const d = cleanDrawing({ id: k, kind: 'shape', shape: k, pts: zig(n), style: { degree: 9, wave: false, fill: true } })
    assert.deepEqual(d, { id: k, kind: 'shape', shape: k, pts: zig(n), style: { degree: 9, wave: false, fill: true } })
  }
  assert.deepEqual(cleanStyle({ degree: 15, wave: 'yes' }), null)
  assert.deepEqual(cleanStyle({ degree: 2.5, color: '#2962FF' }), { color: '#2962FF' })
  assert.equal(cleanDrawing({ id: 'x', kind: 'shape', shape: 'xabcd', pts: [{ t: T0, p: 'a' }] }), null)
})

test('Rassam\'s Elliott settings (degree 13, show wave off) become the waves\' defaults; factory is TradingView\'s', () => {
  const snap = JSON.parse(readFileSync(new URL('../../config/tradingview/settings-snapshot-2026-11-23.json', import.meta.url), 'utf8')).settings
  const D = fromTradingView(snap)
  assert.equal(D.elliott5.degree, 13)
  assert.equal(D.elliott5.wave, false)
  assert.equal(D.elliottabc.width, 1)
  assert.deepEqual([factory('elliotttri').degree, factory('elliotttri').wave, factory('elliotttri').color], [7, true, '#3D85C6'])
  const like = toShape({ shape: 'elliott5', pts: zig(6) }, false, D.elliott5)
  assert.equal(like.props.degree, 13)
  assert.equal(like.props.showWave, false)
})

test('XABCD, cypher, ABCD and three drives ratios', () => {
  const r = (tool: string, p: number[]) => Object.fromEntries(patternRatios(tool, p).map((x) => [`${x.from}${x.to}`, +x.v.toFixed(3)]))
  // X 100, A 200, B 138.2 (0.618 of XA), C 176.4 (0.618 of AB), D 121.4 (0.786 of XA from A)
  assert.deepEqual(r('LineTool5PointsPattern', [100, 200, 138.2, 176.4, 121.4]), { '02': 0.618, '13': 0.618, '24': 1.44, '04': 0.786 })
  // cypher: AB/XA, XC/XA, CD/XC
  assert.deepEqual(r('LineToolCypherPattern', [100, 200, 150, 230, 130]), { '02': 0.5, '13': 1.3, '24': 0.769 })
  assert.deepEqual(r('LineToolABCD', [100, 200, 138.2, 238.2]), { '02': 0.618, '13': 1.618 })
  assert.deepEqual(r('LineToolThreeDrivers', [100, 90, 106, 96, 112, 100, 118]), { '02': 1.6, '13': 0.625, '24': 1.6, '35': 0.75, '46': 1.5 })
  assert.deepEqual(patternRatios('LineToolABCD', [100, 200]), []) // a half-placed pattern has no ratio yet
  assert.ok(Number.isNaN(patternRatios('LineToolABCD', [100, 100, 120])[0].v)) // a flat leg: no ratio, not Infinity
})

test('Elliott degree labels', () => {
  assert.deepEqual(waveLabel('1', 7), { text: '(1)', circle: false }) // Intermediate, TradingView's default
  assert.deepEqual(waveLabel('3', 8), { text: '3', circle: false }) // Minor
  assert.deepEqual(waveLabel('4', 9), { text: 'iv', circle: true }) // Minute
  assert.deepEqual(waveLabel('5', 6), { text: '5', circle: true }) // Primary
  assert.deepEqual(waveLabel('2', 10), { text: '(ii)', circle: false }) // Minuette
  assert.deepEqual(waveLabel('B', 11), { text: 'b', circle: false }) // Subminuette
  assert.deepEqual(waveLabel('W', 7), { text: '(W)', circle: false })
  assert.deepEqual(waveLabel('5', 3), { text: '((V))', circle: false }) // Grand Supercycle
  assert.deepEqual(waveLabel('C', 99), waveLabel('C', 14)) // out of range: clamped
})

test('cyclic lines, time cycles and the sine line repeat every (point 2 - point 1) bars', () => {
  const xs = cycleXs(100, 20, 200)
  assert.ok(xs.includes(100) && xs.includes(120) && xs.includes(80) && xs.includes(240))
  assert.ok(xs.every((x, i) => i === 0 || Math.abs(x - xs[i - 1] - 20) < 1e-9))
  assert.ok(xs[0] >= -70 && xs[xs.length - 1] <= 250)
  assert.deepEqual(cycleXs(100, -20, 200), xs) // the second point left of the first: the same repeats
  assert.deepEqual(cycleXs(100, 0.4, 200), [100]) // under a pixel apart: only the start
  assert.ok(cycleXs(0, 1, 1e6).length <= 5000)
  const a = { x: 10, y: 50 }, b = { x: 30, y: 90 }
  assert.equal(sineY(10, a, b), 50)
  assert.ok(Math.abs(sineY(30, a, b) - 90) < 1e-9)
  assert.ok(Math.abs(sineY(50, a, b) - 50) < 1e-9) // a full period on: back on the first point's price
  assert.ok(Math.abs(sineY(20, a, b) - 70) < 1e-9) // between them: the middle
})

test('geometry: turns, the triangle\'s apex, regression and pitchfork starts', () => {
  const z = [{ x: 0, y: 50 }, { x: 10, y: 10 }, { x: 20, y: 40 }]
  assert.equal(isTop(z, 1), true)
  assert.equal(isTop(z, 2), false)
  assert.deepEqual(lineMeet({ x: 0, y: 0 }, { x: 10, y: 5 }, { x: 0, y: 20 }, { x: 10, y: 15 }, false), { x: 20, y: 10 })
  assert.equal(lineMeet({ x: 0, y: 0 }, { x: 10, y: 5 }, { x: 0, y: 20 }, { x: 10, y: 15 }, true), null)
  const bars = [1, 2, 3, 4, 5, 6].map((i) => ({ t: T0 + i, c: 10 + 2 * i }))
  const reg = regression(bars, T0 + 4, T0 + 1)!
  assert.deepEqual([reg.t0, reg.t1, reg.start, reg.end, reg.sd, reg.r], [T0 + 1, T0 + 4, 12, 18, 0, 1]) // bars after the later point are left out
  assert.equal(regression(bars, T0 + 9, T0 + 9), null)
  const A = { x: 0, y: 0 }, B = { x: 10, y: 20 }, C = { x: 10, y: 40 }
  assert.deepEqual(pitchfork(0, A, B, C).start, A)
  assert.deepEqual(pitchfork(1, A, B, C).start, { x: 0, y: 10 })
  assert.deepEqual(pitchfork(2, A, B, C).start, { x: 5, y: 10 })
  assert.deepEqual(pitchfork(0, A, B, C).right(1), C)
})

test('every new kind paints, finished and half-placed, without throwing', () => {
  for (const [k, n] of NEW) {
    for (let m = 1; m <= n; m++) {
      const { ctx, calls } = stubCtx()
      const bars = Array.from({ length: 20 }, (_, i) => ({ t: T0 + i * 3600, c: 100 + i }))
      assert.doesNotThrow(() => paintShape(ctx, toShape({ shape: k, pts: zig(m) }, m < n), pt, 800, 2, null, bars), `${k} with ${m} points`)
      if (m === n) assert.ok(calls.includes('stroke') || calls.includes('fillText'), `${k} drew something`)
    }
  }
})

test('every imported TradingView drawing of the pattern, wave and read-only tools paints without throwing', () => {
  const file = JSON.parse(readFileSync(new URL('../../config/tradingview/drawings-2026-11-27.json', import.meta.url), 'utf8'))
  const tools = new Set([...NEW.map(([, , tv]) => tv), 'LineToolArc', 'LineToolTrendBasedFibExtension', 'LineToolArrowMarkUp', 'LineToolTriangle',
    'LineToolArrow', 'LineToolTrendAngle', 'LineToolBezierQuadro', 'LineToolRegressionTrend', 'LineToolFlatBottom', 'LineToolPitchfork'])
  const seen: Record<string, number> = {}
  for (const sym of Object.values(file.symbols) as { shapes: { tool: string; points: { t: number; price: number }[]; props: Record<string, unknown> }[] }[]) {
    for (const s of sym.shapes) {
      if (!tools.has(s.tool)) continue
      const t0 = s.points[0].t
      const near: PtFn = (q) => (q ? { x: (q.t - t0) / 60 + 100, y: 300 - q.price } : null)
      const bars = Array.from({ length: 400 }, (_, i) => ({ t: t0 - 100 * 60 + i * 60, c: s.points[0].price * (1 + Math.sin(i) / 50) }))
      const { ctx, calls } = stubCtx()
      assert.doesNotThrow(() => paintShape(ctx, s, near, 800, 4, 0.0001, bars), s.tool)
      assert.ok(calls.length > 0, `${s.tool} painted nothing`)
      seen[s.tool] = (seen[s.tool] ?? 0) + 1
    }
  }
  // the counts in the 2026-11-27 export
  assert.deepEqual(seen, {
    LineToolElliottImpulse: 25, LineToolElliottCorrection: 7, LineToolArc: 16, LineToolTrendBasedFibExtension: 12, LineToolArrowMarkUp: 8,
    LineToolTriangle: 6, LineToolArrow: 6, LineToolTrendAngle: 5, LineToolBezierQuadro: 2, LineToolRegressionTrend: 1, LineToolFlatBottom: 1, LineToolPitchfork: 1,
  })
})

test('the lines flyout: info and extended lines, imported line tools, pitchfork and regression settings', async () => {
  const { mapTv } = await import('../src/chart/drawstyle.ts')
  const file = JSON.parse(readFileSync(new URL('../../config/tradingview/drawings-2026-11-27.json', import.meta.url), 'utf8'))
  const all = (Object.values(file.symbols) as { shapes: { tool: string; props: Record<string, unknown> }[] }[]).flatMap((x) => x.shapes)
  const pf = mapTv('pitchfork', all.find((x) => x.tool === 'LineToolPitchfork')!.props).style
  assert.deepEqual(pf.levels.filter((l) => l.on).map((l) => l.v), [0.5, 1])
  assert.equal(pf.midColor, '#F23645')
  assert.equal(pf.bgAlpha, 0.2)
  const rg = mapTv('regression', all.find((x) => x.tool === 'LineToolRegressionTrend')!.props).style
  assert.deepEqual([rg.devUp, rg.devLow, rg.useUp, rg.pearson, rg.color, rg.midDash], [2, -2, true, true, 'rgba(41, 98, 255, 0.3)', 'dashed'])
  // a pitchfork made here paints its own settings back in TradingView's record
  const like = toShape({ shape: 'pitchfork', pts: zig(3) }, false, pf)
  assert.deepEqual(like.props.level2, [0.5, '#089981', true, 0, 1])
  for (const tool of ['LineToolInfoLine', 'LineToolExtended', 'LineToolVertLine', 'LineToolCrossLine', 'LineToolDisjointAngle', 'LineToolSchiffPitchfork', 'LineToolInsidePitchfork']) {
    const { ctx, calls } = stubCtx()
    paintShape(ctx, { tool, points: zig(3).map((a) => ({ t: a.t, price: a.p })), props: { linecolor: '#2962FF', linewidth: 1 } }, pt, 800, 2, null, [{ t: T0 }, { t: T0 + 3600 }].map((b) => ({ ...b, c: 1 })))
    assert.ok(calls.includes('stroke'), tool)
  }
})
