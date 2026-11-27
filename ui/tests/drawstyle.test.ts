// Drawing styles: old saves load with defaults, bad values are dropped, Rassam's TradingView presets and templates map
// onto our fields, the geometry helpers, and the timeframe visibility filter.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import {
  arrowHead, cleanDrawing, cleanStyle, cleanVis, extendSeg, factory, fibPrice, fromTradingView, hlineOptions, mapTv, parseColor, resolveStyle,
  shownOn, STYLE_KEYS, templatesFrom, tfUnit, TV_TOOL, withAlpha, type Style,
} from '../src/chart/drawstyle.ts'

const root = new URL('../../config/tradingview/', import.meta.url)
const snapshot = JSON.parse(readFileSync(new URL('settings-snapshot-2026-11-23.json', root), 'utf8'))
const templateFile = JSON.parse(readFileSync(new URL('drawing-templates-2026-11-27.json', root), 'utf8'))
const DEFAULTS = fromTradingView(snapshot.settings)
const A = { t: 1_700_000_000, p: 100 }, B = { t: 1_700_003_600, p: 110 }

test('an old saved drawing (no style, text or visibility) loads and paints with the tool default', () => {
  const d = cleanDrawing({ id: 'x1', kind: 'trend', a: A, b: B })
  assert.deepEqual(d, { id: 'x1', kind: 'trend', a: A, b: B })
  assert.deepEqual(resolveStyle(DEFAULTS, d!), DEFAULTS.trend)
  const s = cleanDrawing({ id: 's1', kind: 'shape', shape: 'text', pts: [A], text: 'hello' })
  assert.equal(s?.text, 'hello')
  assert.deepEqual(resolveStyle(DEFAULTS, s!), DEFAULTS.text)
  assert.deepEqual(cleanDrawing({ id: 'h', kind: 'hline', p: 5 }), { id: 'h', kind: 'hline', p: 5 })
})

test('bad saved values are cleaned, the good ones kept', () => {
  const st = cleanStyle({ color: 'red', width: 9, dash: 'wavy', fontSize: 13, fill: true, extend: 'left', textColor: 'rgba(1, 2, 3, 0.5)', levels: [{ v: 'x' }], bgAlpha: 2, risk: -1 })
  assert.deepEqual(st, { extend: 'left', textColor: 'rgba(1, 2, 3, 0.5)', fill: true })
  assert.equal(cleanStyle({ width: 2.5 }), null)
  assert.equal(cleanStyle('nope'), null)
  const d = cleanDrawing({ id: 'y', kind: 'trend', a: A, b: B, style: { width: 3, dash: 'dotted' }, text: 42, locked: 'yes', hidden: true, name: '  BOS  ', vis: { minutes: { on: false } } })
  assert.deepEqual(d, { id: 'y', kind: 'trend', a: A, b: B, style: { width: 3, dash: 'dotted' }, hidden: true, name: 'BOS', vis: { minutes: { on: false, min: 1, max: 59 } } })
  assert.equal(cleanDrawing({ id: 'z', kind: 'shape', shape: 'spiral', pts: [A] }), null)
  assert.equal(cleanDrawing({ id: 'z', kind: 'shape', shape: 'rect', pts: [A, { t: NaN, p: 1 }] }), null)
  assert.equal(cleanDrawing({ kind: 'hline', p: 1 }), null)
})

test('Rassam\'s TradingView settings become each tool\'s default', () => {
  const t = DEFAULTS.trend
  assert.equal(t.color, 'rgba(255, 255, 255, 1)')
  assert.equal(t.width, 1)
  assert.equal(t.fontSize, 11)
  assert.equal(t.textColor, 'rgba(129, 199, 132, 1)')
  assert.equal(t.vAlign, 'middle')
  assert.equal(DEFAULTS.hline.color, 'rgba(144, 191, 249, 1)')
  assert.equal(DEFAULTS.hline.prices, true)
  assert.equal(DEFAULTS.rect.color, 'rgba(250, 161, 164, 0)')
  assert.equal(DEFAULTS.rect.fillColor, 'rgba(252, 203, 205, 0.12)')
  assert.equal(DEFAULTS.rect.fill, true)
  assert.equal(DEFAULTS.rect.fontSize, 12)
  assert.equal(DEFAULTS.text.textColor, 'rgba(255, 255, 255, 1)')
  assert.equal(DEFAULTS.brush.rightEnd, 'arrow')
  assert.equal(DEFAULTS.circle.color, '#FF9800')
  assert.equal(DEFAULTS.elliottabc.color, 'rgba(144, 191, 249, 1)')
  assert.equal(DEFAULTS.short.account, 1000)
  assert.equal(DEFAULTS.short.risk, 25)
  assert.equal(DEFAULTS.short.riskMode, 'percent')
  assert.equal(DEFAULTS.short.stopColor, 'rgba(242, 54, 69, 0.12)')
  const fib = DEFAULTS.fib
  assert.equal(fib.levels.length, 24)
  assert.deepEqual(fib.levels.filter((l) => l.on).map((l) => l.v).sort((a, b) => a - b), [0, 0.25, 0.382, 0.5, 0.618, 0.75, 1]) // his set
  assert.equal(fib.levels[1].v, 1.618)
  assert.equal(fib.levels[2].color, 'rgba(49, 121, 245, 1)')
  assert.equal(fib.log, true)
  assert.equal(fib.dash, 'dotted')
  for (const k of STYLE_KEYS) assert.ok(cleanStyle(DEFAULTS[k]), k) // every default survives the loader's cleaning
})

test('a missing snapshot falls back to TradingView\'s factory defaults', () => {
  const d = fromTradingView(null)
  assert.equal(d.rect.width, factory('rect').width)
  assert.equal(d.fib.levels.length, 24)
})

test('every exported TradingView template maps to a valid style', () => {
  const tpl = templatesFrom(templateFile)
  let n = 0
  for (const [k, list] of Object.entries(tpl)) {
    for (const [name, props] of Object.entries(list!)) {
      const m = mapTv(k as keyof typeof DEFAULTS, props, DEFAULTS[k as keyof typeof DEFAULTS])
      const kept = cleanStyle(m.style)!
      for (const [field, v] of Object.entries(m.style)) if (!(Array.isArray(v) && !v.length)) assert.deepEqual(kept[field as keyof Style], v, `${k} "${name}" ${field}`) // an empty levels list is dropped
      n++
    }
  }
  const all = Object.values(templateFile.templates as Record<string, object>).reduce((s, l) => s + Object.keys(l).length, 0)
  assert.equal(n, all - Object.keys(templateFile.templates.LineToolTrendBasedFibExtension ?? {}).length) // no trend-based fib tool here
  assert.equal(mapTv('trend', tpl.trend!.BOS).text, 'BOS')
  const fvg = mapTv('rect', tpl.rect!.FVG)
  assert.equal(fvg.text, 'FVG')
  assert.equal(fvg.style.middle, true)
  assert.equal(fvg.style.midColor, 'rgba(187, 217, 251, 0.6855)')
  assert.equal(fvg.style.vAlign, 'middle')
})

test('transparency only counts when the background colour is opaque', () => {
  assert.equal(mapTv('rect', { backgroundColor: '#FF0000', transparency: 75 }).style.fillColor, 'rgba(255, 0, 0, 0.25)')
  assert.equal(mapTv('rect', { backgroundColor: 'rgba(255, 0, 0, 0.1)', transparency: 75 }).style.fillColor, 'rgba(255, 0, 0, 0.1)')
  assert.equal(mapTv('trend', { linestyle: 1 }).style.dash, 'dotted')
  assert.equal(mapTv('trend', { linestyle: 2 }).style.dash, 'dashed')
  assert.equal(mapTv('trend', { extendRight: true }).style.extend, 'right')
})

test('colours parse and take an opacity', () => {
  assert.deepEqual(parseColor('#2962ff'), { r: 41, g: 98, b: 255, a: 1 })
  assert.deepEqual(parseColor('rgba(1, 2, 3, 0.5)'), { r: 1, g: 2, b: 3, a: 0.5 })
  assert.equal(parseColor('rgb(300, 0, 0)'), null)
  assert.equal(parseColor('oklch(0.5 0.1 20)'), null)
  assert.equal(withAlpha('#2962FF', 0.25), 'rgba(41, 98, 255, 0.25)')
  assert.equal(withAlpha('rgba(41, 98, 255, 0.25)', 1), '#2962FF')
})

test('extended lines run past the pane edges; arrowheads sit behind the tip', () => {
  const a = { x: 0, y: 0 }, b = { x: 10, y: 10 }
  assert.deepEqual(extendSeg(a, b, 'none', 100), [a, b])
  assert.deepEqual(extendSeg(a, b, 'right', 100), [a, { x: 150, y: 150 }])
  assert.deepEqual(extendSeg(b, a, 'left', 100), [{ x: -50, y: -50 }, b]) // left is the smaller x, whichever point came first
  assert.deepEqual(extendSeg(a, { x: 0, y: 20 }, 'both', 100), [a, { x: 0, y: 20 }]) // vertical: unchanged
  const [l, r] = arrowHead({ x: 0, y: 0 }, { x: 10, y: 0 }, 8)
  assert.ok(l.x < 10 && r.x < 10)
  assert.ok(Math.abs(l.y + r.y) < 1e-9) // symmetric about the line
})

test('fib level prices: linear, reversed and on a log scale', () => {
  assert.equal(fibPrice(100, 200, 0, false, false), 200)
  assert.equal(fibPrice(100, 200, 1, false, false), 100)
  assert.equal(fibPrice(100, 200, 0.5, false, true), 150)
  assert.equal(fibPrice(100, 200, 0, false, true), 100)
  assert.ok(Math.abs(fibPrice(100, 400, 0.5, true, false) - 200) < 1e-9)
})

test('timeframe visibility', () => {
  assert.deepEqual(tfUnit('15m'), { unit: 'minutes', n: 15 })
  assert.deepEqual(tfUnit('4h'), { unit: 'hours', n: 4 })
  assert.deepEqual(tfUnit('1w'), { unit: 'weeks', n: 1 })
  assert.equal(tfUnit('weird'), null)
  assert.equal(shownOn(undefined, '1m'), true)
  const vis = cleanVis({ minutes: { on: true, min: 1, max: 15 }, hours: { on: false, min: 1, max: 24 } })!
  assert.equal(shownOn(vis, '15m'), true)
  assert.equal(shownOn(vis, '30m'), false)
  assert.equal(shownOn(vis, '4h'), false)
  assert.equal(shownOn(vis, '1d'), true) // days not set: shown
  assert.equal(shownOn(vis, '1Y'), true) // a timeframe we can't read is never filtered
  assert.deepEqual(cleanVis({ days: { on: true, min: 500, max: 0 } }), { days: { on: true, min: 1, max: 366 } }) // clamped, in order
  assert.equal(cleanVis({ minutes: { min: 1 } }), null)
})

test('a horizontal line\'s price-line options follow its style', () => {
  const st = { ...DEFAULTS.hline, dash: 'dashed' as const, width: 2 }
  const o = hlineOptions(10, st, true, '#000', '#fff')
  assert.equal(o.lineStyle, 2)
  assert.equal(o.lineWidth, 3)
  assert.equal(o.axisLabelVisible, true)
  assert.equal(o.axisLabelTextColor, '#000') // light blue line: dark ink
  assert.equal(hlineOptions(10, { ...st, dash: 'dotted', width: 4 }, true, '#000', '#fff').lineWidth, 4)
})

test("factory values match TradingView's, read off Rassam's 450 exported drawings", () => {
  const ex = JSON.parse(readFileSync(new URL('../../config/tradingview/drawings-2026-11-24.json', import.meta.url), 'utf8'))
  const snap = JSON.parse(readFileSync(new URL('../../config/tradingview/settings-snapshot-2026-11-23.json', import.meta.url), 'utf8')).settings
  const byTool: Record<string, Record<string, unknown>[]> = {}
  for (const s of Object.values(ex.symbols) as { shapes: { tool: string; props: Record<string, unknown> }[] }[]) for (const d of s.shapes) (byTool[d.tool] ??= []).push(d.props)
  const modal = (list: Record<string, unknown>[]) => { // each property's most common value
    const out: Record<string, unknown> = {}
    for (const k of new Set(list.flatMap((p) => Object.keys(p)))) {
      const n = new Map<string, number>()
      for (const p of list) if (k in p) { const j = JSON.stringify(p[k]); n.set(j, (n.get(j) ?? 0) + 1) }
      out[k] = JSON.parse([...n.entries()].sort((a, b) => b[1] - a[1])[0][0])
    }
    return out
  }
  const same = (a: unknown, b: unknown) => (typeof a === 'number' && typeof b === 'number' ? Math.abs(a - b) < 1e-9 : JSON.stringify(a) === JSON.stringify(b))
  for (const k of STYLE_KEYS) {
    const tv = TV_TOOL[k]
    if (!tv || !byTool[tv]) continue
    const ours = factory(k), seen = mapTv(k, modal(byTool[tv])).style, snapOnly = mapTv(k, snap[tv.toLowerCase()] ?? {}, ours).style
    // only fields his settings leave at the factory value can show the factory value on his drawings
    const off = (Object.keys(ours) as (keyof typeof ours)[]).filter((f) => same(snapOnly[f], ours[f]) && !same(ours[f], seen[f]))
    assert.deepEqual(off, [], `${k}: ${off.join(', ')}`)
  }
})
