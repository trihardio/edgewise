// `npm test`: the chart top bar's pure parts: alert conditions (ui/src/chart/alerts.ts), saved layouts and indicator
// templates (layouts.ts), and bar replay stepping (replay.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { checkAlert, cleanAlerts, meets, type Alert } from '../src/chart/alerts.ts'
import { barClose } from '../src/chart/geometry.ts'
import { cleanLayouts, cleanSet, cleanTemplates, uniqueName, upsert, type Known } from '../src/chart/layouts.ts'
import { cutAt, delayMs, nextTime } from '../src/chart/replay.ts'

const base: Alert = {
  id: 'a', symbol: 'IDX:MINA', cond: 'cross', price: 100, lineId: null, message: '', once: true, expires: null,
  status: 'active', created: 0, last: null, fired: [], seen: true,
}
const run = (a: Alert, prices: number[], now = 1000) => {
  let cur = a, n = 0
  for (const p of prices) { const r = checkAlert(cur, p, now); cur = r.alert; if (r.fired) n++ }
  return { alert: cur, n }
}

test('crossings need a previous price and fire on touching the level', () => {
  assert.equal(meets('cross', null, 101, 100), false)
  assert.equal(meets('up', 99, 100, 100), true)
  assert.equal(meets('up', 101, 99, 100), false)
  assert.equal(meets('down', 101, 100, 100), true)
  assert.equal(meets('cross', 101, 99, 100), true)
  assert.equal(meets('cross', 99, 99.5, 100), false)
  assert.equal(meets('gt', null, 100.01, 100), true)
  assert.equal(meets('lt', null, 100, 100), false)
})

test('once fires a single time, then the alert is triggered', () => {
  const r = run(base, [98, 99, 101, 99, 102])
  assert.equal(r.n, 1)
  assert.equal(r.alert.status, 'triggered')
  assert.equal(r.alert.seen, false)
  assert.deepEqual(r.alert.fired, [1000])
})

test('every time re-arms: each crossing fires, greater than fires on entering the zone only', () => {
  assert.equal(run({ ...base, once: false }, [98, 101, 99, 102]).n, 3)
  const gt = run({ ...base, cond: 'gt', once: false }, [99, 101, 102, 103, 99, 104])
  assert.equal(gt.n, 2)
  assert.equal(gt.alert.status, 'active')
})

test('an expired alert never fires', () => {
  const r = checkAlert({ ...base, cond: 'gt', expires: 500 }, 200, 1000)
  assert.equal(r.fired, false)
  assert.equal(r.alert.status, 'expired')
})

test('a line alert follows the line level it is given', () => {
  const a = { ...base, cond: 'up' as const, lineId: 'l1', last: 104 }
  const r = checkAlert(a, 106, 1000, 105)
  assert.equal(r.fired, true)
  assert.equal(r.alert.price, 105)
})

test('saved alerts: malformed rows dropped, defaults filled', () => {
  const list = cleanAlerts([{ ...base }, { id: 'x', symbol: 'A', cond: 'nope', price: 1 }, { id: 'y', symbol: '', cond: 'gt', price: 1 }, null, { id: 'z', symbol: 'B', cond: 'lt', price: 5, fired: [1, 'x', 2], status: 'weird' }])
  assert.deepEqual(list.map((a) => a.id), ['a', 'z'])
  assert.deepEqual(list[1].fired, [1, 2])
  assert.equal(list[1].status, 'active')
  assert.equal(list[1].once, true)
  assert.deepEqual(cleanAlerts('junk'), [])
})

const known: Known = {
  types: ['candles', 'bars', 'line'], indicators: ['ema20', 'sma50'], panes: ['rsi', 'macd'],
  defaults: { rsi: { length: 14, maType: 'SMA' }, ema20: { n: 20 } },
  dfp: (v) => ({ on: !!(v as { on?: boolean } | null)?.on }) as never,
  vp: () => ({ on: false }) as never,
  smc: () => ({ on: false }) as never,
}

test('a saved indicator set keeps only known ids and typed settings', () => {
  const s = cleanSet({ volume: true, indicators: ['ema20', 'bogus', 'ema20'], panes: ['rsi', 'stoch'], dfp: { on: true },
    indCfg: { rsi: { length: 21, maType: 3, extra: 1 }, unknown: { a: 1 }, ema20: { n: Infinity } }, indOff: { rsi: ['1m', 4] }, hidden: ['volume', 7] }, known)
  assert.equal(s.volume, true)
  assert.deepEqual(s.indicators, ['ema20'])
  assert.deepEqual(s.panes, ['rsi'])
  assert.deepEqual(s.dfp, { on: true })
  assert.deepEqual(s.indCfg, { rsi: { length: 21 }, ema20: {} })
  assert.deepEqual(s.indOff, { rsi: ['1m'] })
  assert.deepEqual(s.hidden, ['volume'])
  assert.equal(cleanSet(null, known).volume, false)
})

test('saved layouts: names trimmed, duplicates and broken rows dropped, unknown chart type falls back', () => {
  const list = cleanLayouts([
    { name: '  Swing   IDX ', symbol: 'IDX:MINA', tf: '1d', type: 'renko', set: {}, compare: ['IDX:MINA', 'IDX:BBCA', 'IDX:BBCA'], saved: 5 },
    { name: 'Swing IDX', symbol: 'IDX:BBRI', tf: '4h', type: 'bars' },
    { name: '', symbol: 'X', tf: '1h' },
    { name: 'No symbol', tf: '1h' },
  ], known)
  assert.equal(list.length, 1)
  assert.equal(list[0].name, 'Swing IDX')
  assert.equal(list[0].type, 'candles')
  assert.deepEqual(list[0].compare, ['IDX:BBCA'])
  assert.deepEqual(cleanLayouts({}, known), [])
  const t = cleanTemplates([{ name: 'EMAs', set: { indicators: ['sma50'] } }, { name: 'EMAs', set: {} }, { set: {} }], known)
  assert.deepEqual(t.map((x) => [x.name, x.set.indicators]), [['EMAs', ['sma50']]])
})

test('upsert replaces by name; uniqueName counts up', () => {
  const l = [{ name: 'A', v: 1 }, { name: 'B', v: 2 }]
  assert.deepEqual(upsert(l, { name: 'A', v: 9 }), [{ name: 'A', v: 9 }, { name: 'B', v: 2 }])
  assert.deepEqual(upsert(l, { name: 'C', v: 3 }).map((x) => x.name), ['A', 'B', 'C'])
  assert.equal(uniqueName('A', ['A', 'A (2)']), 'A (3)')
  assert.equal(uniqueName('Z', ['A']), 'Z')
})

test('replay never shows a longer bar that was still running at that moment', () => {
  const H = 3600, D = 24 * H, day = Date.parse('2026-12-09T00:00Z') / 1000
  const at = barClose('crypto', day + 8 * H, 4 * H) // the 4-hour bar of 08:00 is over at 12:00
  const days = [day - D, day, day + D].map((t) => ({ t })), daily = (b: { t: number }) => barClose('crypto', b.t, D)
  assert.deepEqual(cutAt(days, at, daily), [{ t: day - D }]) // the 9th ran on until midnight
  assert.equal(nextTime(days.map(daily), at), day + D) // and is the next one to come
  assert.equal(barClose('idx', day + 6 * H, 4 * H), day + 9 * H) // a stock's last bar ends with the session, 16:00 Jakarta
})

test('replay steps bar by bar from the picked bar and stops at the newest', () => {
  const t = [100, 200, 300, 400]
  assert.equal(nextTime(t, 100), 200)
  assert.equal(nextTime(t, 250), 300) // a start between bars snaps to the next bar
  assert.equal(nextTime(t, 50), 100)
  assert.equal(nextTime(t, 100, 2), 300)
  assert.equal(nextTime(t, 400), null)
  assert.equal(nextTime([], 100), null)
  const bars = t.map((x) => ({ t: x })), close = (b: { t: number }) => b.t + 100
  assert.deepEqual(cutAt(bars, 300, close).map((b) => b.t), [100, 200])
  assert.equal(cutAt(bars, null, close).length, 4)
  assert.equal(delayMs(1), 1000)
  assert.equal(delayMs(10), 100)
  assert.equal(delayMs(0), 1000)
})
