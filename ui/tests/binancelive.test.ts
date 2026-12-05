import assert from 'node:assert/strict'
import { test } from 'node:test'
import { parseKline, parseMiniTicker, streamUrl, tickerStreams, withLast, withTick } from '../src/chart/binancelive.ts'

test('stream url: spot, perpetual, and no stream for other venues or 3h', () => {
  assert.equal(streamUrl('BINANCE:BTCUSDT', '1h'), 'wss://stream.binance.com:9443/ws/btcusdt@kline_1h')
  assert.equal(streamUrl('BINANCE:ETHUSDT.P', '15m'), 'wss://fstream.binance.com/market/ws/ethusdt@kline_15m')
  assert.equal(streamUrl('BYBIT:BTCUSDT', '1h'), null)
  assert.equal(streamUrl('IDX:BBRI', '1d'), null)
  assert.equal(streamUrl('BINANCE:BTCUSDT', '3h'), null)
  assert.equal(streamUrl('BINANCE:BTC/USDT', '1h'), null)
})

test('kline message to a bar in unix seconds; junk is null', () => {
  // shape from Binance's kline stream docs: k.t is the bar's open time in ms, prices are strings
  const msg = JSON.stringify({ e: 'kline', k: { t: 1764331200000, o: '91000.1', h: '91500', l: '90800', c: '91200.5', v: '12.5', x: false } })
  assert.deepEqual(parseKline(msg), { t: 1764331200, o: 91000.1, h: 91500, l: 90800, c: 91200.5, v: 12.5 })
  assert.equal(parseKline('{"result":null,"id":1}'), null)
  assert.equal(parseKline('not json'), null)
  assert.equal(parseKline(JSON.stringify({ k: { t: 1, o: 'x', h: '1', l: '1', c: '1', v: '1' } })), null)
})

test('live bar replaces the same bar, appends a newer one, ignores an older one', () => {
  const bars = [{ t: 100, o: 1, h: 2, l: 1, c: 2, v: 5 }, { t: 160, o: 2, h: 3, l: 2, c: 3, v: 1 }]
  const same = withTick(bars, { t: 160, o: 2, h: 4, l: 2, c: 4, v: 2 })
  assert.equal(same.length, 2); assert.equal(same[1].c, 4)
  const next = withTick(bars, { t: 220, o: 4, h: 4, l: 4, c: 4, v: 0 })
  assert.equal(next.length, 3); assert.equal(next[2].t, 220)
  assert.equal(withTick(bars, { t: 100, o: 9, h: 9, l: 9, c: 9, v: 9 }), bars)
  assert.deepEqual(withTick([], { t: 1, o: 1, h: 1, l: 1, c: 1, v: 1 }), [])
})

test('ticker streams: one combined url per venue, other venues left out', () => {
  const s = tickerStreams(['BINANCE:BTCUSDT', 'BINANCE:ETHUSDT', 'BINANCE:BTCUSDT.P', 'IDX:BBRI', 'BYBIT:SOLUSDT'])
  assert.deepEqual(s, [
    { url: 'wss://stream.binance.com:9443/stream?streams=btcusdt@miniTicker/ethusdt@miniTicker', names: { 'btcusdt@miniTicker': 'BINANCE:BTCUSDT', 'ethusdt@miniTicker': 'BINANCE:ETHUSDT' } },
    { url: 'wss://fstream.binance.com/market/stream?streams=btcusdt@miniTicker', names: { 'btcusdt@miniTicker': 'BINANCE:BTCUSDT.P' } },
  ])
  assert.deepEqual(tickerStreams(['IDX:BBRI']), [])
})

test('miniTicker message to [stream, last]; junk is null', () => {
  // shape measured from the live combined stream on 2026-11-28
  const msg = JSON.stringify({ stream: 'btcusdt@miniTicker', data: { e: '24hrMiniTicker', s: 'BTCUSDT', c: '59351.39000000', o: '61701.68' } })
  assert.deepEqual(parseMiniTicker(msg), ['btcusdt@miniTicker', 59351.39])
  assert.equal(parseMiniTicker(JSON.stringify({ stream: 'x', data: { e: 'kline', c: '1' } })), null)
  assert.equal(parseMiniTicker('nope'), null)
})

test('live last recomputes change against the previous daily close', () => {
  const q = { symbol: 'BINANCE:BTCUSDT', last: 100, prev_close: 80, change: 20, change_pct: 25, t: 1, error: null }
  assert.deepEqual(withLast(q, 90), { ...q, last: 90, change: 10, change_pct: 12.5 })
  assert.deepEqual(withLast({ ...q, prev_close: null }, 90), { ...q, prev_close: null, last: 90 })
})
