// Rassam's asks of 2026-12-20 (D-205): instant paper levels, the two paper books as one, the numbers on an auto-made
// position, drawings that go anywhere, and ⌘Z back to the previous chart.
import assert from 'node:assert/strict'
import { registerHooks } from 'node:module'
import { test } from 'node:test'
import type { PaperBook, PaperPosition, PaperTrade } from '../src/api.ts'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  // tvpresets.ts lists its config files with Vite's import.meta.glob, which Node does not have: none here
  load: (url, ctx, next) => {
    const m = next(url, ctx)
    return url.endsWith('/tvpresets.ts') ? { ...m, source: String(m.source).replaceAll('import.meta.glob<Json>', '((..._: unknown[]): Record<string, Json> => ({}))') } : m
  },
})
const kept = new Map<string, string>()
Object.assign(globalThis, { location: { hash: '' }, localStorage: { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => { kept.set(k, v) } } })
const { instantLevels, joinBooks } = await import('../src/chart/paperbook.ts')
const { tradeBox, tradeStats } = await import('../src/chart/paperlayer.ts')
const { statTops } = await import('../src/chart/posbox.ts')
const { freePrice, planDecimals } = await import('../src/chart/geometry.ts')
const { addDrawing, draw, redo, undo } = await import('../src/chart/drawings.ts')
const { getState, setState } = await import('../src/lib/store.ts')

test('an instant order always has a stop and a target on the right sides', () => {
  assert.deepEqual(instantLevels('long', 100, 5, null, null, false), { stop: 95, target: 110 })
  assert.deepEqual(instantLevels('short', 100, 5, null, null, false), { stop: 105, target: 90 })
  assert.deepEqual(instantLevels('long', 100, 5, 97, 120, false), { stop: 97, target: 120 }) // the plan's, when they fit
  assert.deepEqual(instantLevels('short', 100, 5, 97, 120, false), { stop: 105, target: 90 }) // a long plan never blocks a short
  assert.deepEqual(instantLevels('long', 50, 0.2, null, null, true), { stop: 49, target: 52 }) // IDX: at least one tick
  for (const atr of [null, 0.4, 5]) for (const side of ['long', 'short'] as const) {
    const { stop, target } = instantLevels(side, 1, atr, null, null, false)
    assert.ok(stop > 0 && target > 0 && (side === 'long' ? stop < 1 && target > 1 : stop > 1 && target < 1), `${side} ${atr}`)
  }
})

const pos = (over = {}): PaperPosition => ({ id: 'a', symbol: 'BINANCE:XUSDT.P', market: 'crypto', side: 'short', type: 'market', qty: 10, lots: null,
  entry: 100, entry_fee: 1, opened: 60, stop: 110, target: 80, risk: 100, currency: 'USDT', init: { stop: 110, target: 80 },
  closing: null, last: 95, upnl: 49, r: 0.49, ...over })
const book = (p: PaperPosition[], realized: number): PaperBook => ({ as_of: 1, positions: p, orders: [], trades: [], errors: {},
  accounts: { crypto: { start: 1000, realized, peak: 1000, open_pnl: 5, equity: 1005 + realized, trades: 1, wins: 1, currency: 'USDT' } } })

test('his own trades come first and show before the bots\' book has loaded', () => {
  const mine = book([pos()], 20), bots = book([pos({ id: 'b' })], -50)
  assert.equal(joinBooks(undefined, undefined), undefined)
  assert.deepEqual(joinBooks(undefined, mine)!.positions.map((p) => [p.id, p.hand]), [['a', true]])
  assert.deepEqual(joinBooks(undefined, mine)!.accounts, {}) // never half a balance as the whole
  const both = joinBooks(bots, mine)!
  assert.deepEqual(both.positions.map((p) => [p.id, !!p.hand]), [['a', true], ['b', false]])
  assert.equal(both.accounts.crypto.equity, 1000 + 20 - 50 + 5 + 5) // one balance, both results
  const closed = (id: string, at: number) => ({ ...pos({ id }), closed: at }) as unknown as PaperBook['trades'][number]
  const done = joinBooks({ ...bots, trades: [closed('d', 9), closed('e', 7)] }, { ...mine, trades: [closed('c', 8)] })!
  assert.deepEqual(done.trades.map((t) => [t.id, !!t.hand]), [['d', false], ['c', true], ['e', false]]) // his stays marked among the bots'
})

test('an auto-made position has the numbers a hand-drawn one shows', () => {
  const candles = [1, 2, 3].map((i) => ({ t: i * 60, o: 100, h: 101, l: 94, c: 95, v: 1 }))
  const open = pos(), s = tradeStats(open, tradeBox(open, candles)!, 2)
  assert.equal(s.tText, 'Target: 20.00 (20.000%) 2,000, Amount: +199.00 USDT')
  assert.equal(s.sText, 'Stop: 10.00 (10.000%) 1,000, Amount: −101.00 USDT')
  assert.match(s.pnl[0], /^Open PnL: \+49\.00 USDT \(.*0\.49.*\), Qty: 10$/)
  assert.equal(s.pnl[1], 'Risk/reward ratio: 2.00')
  const { closing: _c, last: _l, upnl: _u, ...rest } = pos({ target: null, init: { stop: 110, target: null } })
  const done = { ...rest, exit: 90, exit_fee: 1, funding: 0, closed: 180, reason: 'manual', pnl: 98 } as PaperTrade
  const t = tradeStats(done, tradeBox(done, candles)!, 2)
  assert.equal(t.tText, null)
  assert.match(t.pnl[0], /^Closed PnL: \+98\.00 USDT/)
  assert.equal(t.pnl[1], 'Risk/reward ratio: —')
})

test('a drawing keeps the price under the pointer; a plan price moves in fine steps', () => {
  for (const v of [1.0537291, 0.012345678, 52.37, 98765.4321]) assert.ok(Math.abs(freePrice(v) / v - 1) < 1e-9, String(v))
  assert.equal(planDecimals(1.05, 2), 4) // was 2: steps of 1%
  assert.equal(planDecimals(0.0123, 4), 6)
  assert.equal(planDecimals(65000, 1), 1)
})

test('⌘Z goes back to the previous chart, then to the drawing before it, and redo forward again', () => {
  setState({ symbol: 'BINANCE:AUSDT', tf: '4h' })
  addDrawing('BINANCE:AUSDT', { kind: 'hline', p: 1.2345 })
  setState({ symbol: 'BINANCE:BUSDT' })
  setState({ symbol: 'BINANCE:CUSDT', tf: '1h' }) // at once after the last: still its own step
  const at = () => [getState().symbol, getState().tf]
  assert.ok(undo()); assert.deepEqual(at(), ['BINANCE:BUSDT', '4h'])
  assert.ok(undo()); assert.deepEqual(at(), ['BINANCE:AUSDT', '4h'])
  assert.equal(draw.get().drawings['BINANCE:AUSDT'].length, 1)
  assert.ok(redo()); assert.deepEqual(at(), ['BINANCE:BUSDT', '4h'])
  assert.ok(redo()); assert.deepEqual(at(), ['BINANCE:CUSDT', '1h'])
  undo(); undo()
  assert.ok(undo()); assert.equal((draw.get().drawings['BINANCE:AUSDT'] ?? []).length, 0)
  setState({ tf: '15m' }) // an interval change alone is not a step
  setState({ symbol: 'BINANCE:DUSDT' })
  assert.ok(undo()); assert.deepEqual(at(), ['BINANCE:AUSDT', '15m'])
})

test('the labels of a flat box never cover each other, and a tall one keeps TradingView\'s places', () => {
  const s = { long: false, tText: 't', sText: 's', pnl: ['a', 'b'] }
  for (const [yE, yS, yT] of [[300, 290, 320], [300, 310, 280], [300, 200, 500], [300, 400, 100]]) {
    const top = statTops({ yE, yS, yT }, s, 800, 18)
    const rects = [[top.pnl, 42], [top.target!, 26], [top.stop!, 26]].sort((a, b) => a[0] - b[0])
    for (let i = 1; i < rects.length; i++) assert.ok(rects[i][0] >= rects[i - 1][0] + rects[i - 1][1], JSON.stringify({ yE, yS, yT, rects }))
  }
  assert.deepEqual(statTops({ yE: 300, yS: 200, yT: 500 }, s, 800, 8), { pnl: 326, target: 508, stop: 166 })
})
