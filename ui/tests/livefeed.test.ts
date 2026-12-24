// `npm test`: lib/livefeed.ts's pure parts: which feed a symbol takes, relay and quote messages to ticks, the US
// session filter and how ticks move the chart's last bar. No browser, no socket.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { registerHooks, stripTypeScriptTypes } from 'node:module'

registerHooks({ // as tests/charttimeout.test.ts: extensionless imports, and api.ts's parameter property
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  load: (url, ctx, next) => {
    const r = next(url, ctx)
    return url.includes('/src/') && url.endsWith('.ts') ? { ...r, format: 'module', source: stripTypeScriptTypes(String(r.source), { mode: 'transform' }) } : r
  },
})
const { feedOf, foldTick, inSession, liveBar, parseRelay, quoteTicks, relayClosed } = await import('../src/lib/livefeed.ts')

test('feed: Binance streams itself, the relay only when on, IDX and other venues poll', () => {
  assert.equal(feedOf('BINANCE:BTCUSDT', true), 'binance')
  assert.equal(feedOf('BINANCE:ETHUSDT.P', false), 'binance')
  assert.equal(feedOf('NASDAQ:AAPL', true), 'lse')
  assert.equal(feedOf('FX:EURUSD', true), 'lse')
  assert.equal(feedOf('COMEX:GC1!', true), 'lse')
  assert.equal(feedOf('NASDAQ:AAPL', false), 'poll') // no key: nothing changes
  assert.equal(feedOf('IDX:BBRI', true), 'poll') // LSE has no IDX
  assert.equal(feedOf('BYBIT:BTCUSDT', true), 'poll')
})

test('relay message to a tick; status, unavailable and junk are null', () => {
  // shape sent by src/lemma/api/live.py (LseUpstream._on_tick)
  const msg = JSON.stringify({ symbol: 'NASDAQ:AAPL', price: 200.5, bid: 200.4, ask: 200.6, volume: null, t: 1796418000000 })
  assert.deepEqual(parseRelay(msg), { symbol: 'NASDAQ:AAPL', price: 200.5, bid: 200.4, ask: 200.6, volume: undefined, t: 1796418000000, source: 'lse' })
  assert.equal(parseRelay(JSON.stringify({ status: 'off', reason: 'LSE_API_KEY not set' })), null)
  assert.equal(parseRelay(JSON.stringify({ unavailable: ['IDX:BBRI'] })), null)
  assert.equal(parseRelay(JSON.stringify({ symbol: 'X:Y', price: 'NaN', t: 1 })), null)
  assert.equal(parseRelay('nope'), null)
})

test('a closed relay: only its own goodbye ends it; the third failed try in a row starts the quote poll, and it goes on trying', () => {
  assert.deepEqual([1000, 1008].map((c) => relayClosed(c, true, 0)), [{ fails: 0, shut: true, poll: true }, { fails: 0, shut: true, poll: true }])
  let fails = relayClosed(1006, true, 5).fails // a drop after it was open starts the count again
  const tries = Array.from({ length: 6 }, () => { const r = relayClosed(1006, false, fails); fails = r.fails; return r })
  assert.ok(tries.every((r) => !r.shut))
  assert.deepEqual(tries.map((r) => r.poll), [false, false, true, false, false, false])
})

test('polled quotes to ticks: errors and empty prices are left out', () => {
  const q = [
    { symbol: 'IDX:BBRI', last: 4000, error: null },
    { symbol: 'IDX:TLKM', last: null, error: null },
    { symbol: 'NASDAQ:ZZZZ', last: 1, error: 'no data' },
  ]
  assert.deepEqual(quoteTicks(q, 5), [{ symbol: 'IDX:BBRI', price: 4000, t: 5, source: 'poll' }])
})

test('US stocks count regular-session ticks only; other markets every tick', () => {
  const at = (iso: string) => Date.parse(iso)
  assert.equal(inSession('NASDAQ:AAPL', at('2026-12-04T15:00:00Z')), true) // Friday 10:00 New York
  assert.equal(inSession('NASDAQ:AAPL', at('2026-12-04T14:29:00Z')), false) // 09:29, pre-market
  assert.equal(inSession('NASDAQ:AAPL', at('2026-12-04T21:00:00Z')), false) // 16:00, after the close
  assert.equal(inSession('NASDAQ:AAPL', at('2026-12-05T15:00:00Z')), false) // Saturday
  assert.equal(inSession('FX:EURUSD', at('2026-12-04T23:00:00Z')), true)
})

test('ticks move the last bar inside its window only; the next bar waits for the refresh', () => {
  const last = { t: 1000, o: 10, h: 11, l: 9, c: 10.5, v: 7 }
  let acc = foldTick(null, last, 60, 11.5, 1_010_000) // 10 s into the bar
  acc = foldTick(acc, last, 60, 8.5, 1_020_000)
  acc = foldTick(acc, last, 60, 10, 1_030_000)
  assert.deepEqual(liveBar(last, acc), { t: 1000, o: 10, h: 11.5, l: 8.5, c: 10, v: 7 })
  assert.equal(foldTick(acc, last, 60, 99, 1_060_000), acc) // t = 1060: the next bar, not this one
  assert.equal(foldTick(acc, last, 60, 99, 999_000), acc) // before the bar
  assert.equal(foldTick(acc, last, 60, NaN, 1_040_000), acc)
  assert.equal(liveBar(last, null), null)
  assert.equal(liveBar(last, acc, Date.now() + 61_000), null) // no tick for a minute: the polled bar is newer
  const next = { t: 1060, o: 10, h: 10, l: 10, c: 10, v: 1 }
  assert.equal(liveBar(next, acc), null) // ticks of an older bar never land on a newer one
  assert.deepEqual(foldTick(acc, next, 60, 12, 1_061_000), { t: 1060, h: 12, l: 12, c: 12 }) // a new bar starts fresh
})
