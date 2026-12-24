// chart/input.ts: a press on a drawn line belongs to the line, except while bar replay waits for its start bar (D-250).
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { test } from 'node:test'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  load: (url, ctx, next) => url.endsWith('/tvpresets.ts') // it reads his TradingView files with Vite's glob
    ? { format: 'module', shortCircuit: true, source: "import { fromTradingView } from './drawstyle.ts'\nexport const TV_DEFAULTS = fromTradingView(null), TV_TEMPLATES = []" }
    : url.includes('/src/') // some of it is TypeScript that Node cannot only strip
      ? { format: 'module', shortCircuit: true, source: stripTypeScriptTypes(readFileSync(new URL(url), 'utf8'), { mode: 'transform' }) }
      : next(url, ctx),
})
const none = () => {}
Object.assign(globalThis, {
  location: { hash: '' }, localStorage: { getItem: () => null, setItem: none }, addEventListener: none, removeEventListener: none,
})
Object.assign(globalThis, { window: globalThis })
const { attachInput } = await import('../src/chart/input.ts')
const { addDrawing, draw } = await import('../src/chart/drawings.ts')

test('while replay waits for its start bar, a press on a line or with a tool in hand reaches the chart', () => {
  const sym = 'BINANCE:BTCUSDT', id = addDrawing(sym, { kind: 'hline', p: 100 })!
  let picking = false
  const on: Record<string, (e: unknown) => void> = {}
  attachInput({
    el: { dataset: {}, getBoundingClientRect: () => ({ left: 0, top: 0 }), addEventListener: (n: string, f: (e: unknown) => void) => { if (n === 'mousedown') on.down = f }, removeEventListener: none },
    chart: { timeScale: () => ({ coordinateToLogical: () => 0 }), paneSize: () => ({ width: 500, height: 500 }) },
    series: () => ({ coordinateToPrice: () => 100, priceToCoordinate: () => 50 }), prim: { hit: () => ({ id, part: 'hline' }), rangeAt: () => null },
    candles: () => [{ t: 0, o: 1, h: 1, l: 1, c: 1, v: 1 }], symbol: () => sym, copies: () => [], positions: () => [], picking: () => picking,
  } as unknown as Parameters<typeof attachInput>[0])
  /** Whether the chart under the drawings gets this press too. */
  const press = () => { let through = true; on.down({ button: 0, clientX: 50, clientY: 50, preventDefault: none, stopPropagation: () => { through = false } }); return through }

  picking = true
  draw.set({ selected: null, tool: 'cursor' })
  assert.deepEqual([press(), draw.get().selected], [true, null])
  draw.set({ tool: 'trend' })
  assert.equal(press(), true)
  draw.set({ tool: 'cursor' })
  picking = false
  assert.deepEqual([press(), draw.get().selected], [false, id])
})
