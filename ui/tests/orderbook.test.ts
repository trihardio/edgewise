import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  COL_MS, diffBooks, FlowStore, heatGrid, imbalance, MAX_COLS, parseMessage, RingBuffer, spreadBps, streamUrls,
  type Book, type Trade,
} from '../src/quant/lab/orderbook.ts'

const book = (t: number, bids: [number, number][], asks: [number, number][]): Book => ({
  t, bids: bids.map(([p, q]) => ({ p, q })), asks: asks.map(([p, q]) => ({ p, q })),
})
const trade = (p: number, q: number, sell: boolean, rt = 0): Trade => ({ t: rt, rt, p, q, sell })
const kinds = (cs: ReturnType<typeof diffBooks>) => cs.map((c) => `${c.side}:${c.p}:${c.kind}:${+c.q.toFixed(6)}`)

test('diff: size added, size removed with no trade, a new and a vanished level', () => {
  const a = book(1, [[100, 5], [99, 4], [98, 3]], [[101, 5], [102, 4], [103, 3]])
  const b = book(2, [[100, 7], [99, 1], [98, 3]], [[101, 5], [102, 4], [103, 3]])
  assert.deepEqual(kinds(diffBooks(a, b, [])), ['bid:100:add:2', 'bid:99:cancel:3'])
  // 97 enters the lowest visible price on one side only: bids 99..97 vs 100..98, the level at 97 is outside the common range
  const c = book(3, [[100, 5], [99, 4], [97, 9]], [[101, 5], [102, 4], [103, 3]])
  assert.deepEqual(kinds(diffBooks(a, c, [])), ['bid:98:cancel:3']) // 98 left; 97 is beyond what `a` could show
})

test('diff: a sell trade at a bid is a fill, a buy trade at an ask is a fill, the rest is a cancel', () => {
  const a = book(1, [[100, 5], [99, 4]], [[101, 5], [102, 4]])
  const b = book(2, [[100, 2], [99, 4]], [[101, 1], [102, 4]])
  const out = diffBooks(a, b, [trade(100, 3, true), trade(101, 1, false)])
  assert.deepEqual(kinds(out), ['bid:100:fill:3', 'ask:101:fill:1', 'ask:101:cancel:3'])
})

test('diff: a fill that the level replaced is a fill and an add; a trade on the other side is not a fill', () => {
  const a = book(1, [[100, 5], [99, 4]], [[101, 5], [102, 4]])
  const same = book(2, [[100, 5], [99, 4]], [[101, 5], [102, 4]])
  assert.deepEqual(kinds(diffBooks(a, same, [trade(100, 2, true)])), ['bid:100:fill:2', 'bid:100:add:2'])
  // a buy at 100 (the bid price) cannot fill a bid: the bid's drop is a cancel
  const less = book(2, [[100, 3], [99, 4]], [[101, 5], [102, 4]])
  assert.deepEqual(kinds(diffBooks(a, less, [trade(100, 2, false)])), ['bid:100:cancel:2'])
  assert.deepEqual(diffBooks(a, same, []), [])
})

test('diff: a fill cannot exceed what was resting', () => {
  const a = book(1, [[100, 1]], [[101, 5]])
  const b = book(2, [[100, 0.5]], [[101, 5]])
  const out = diffBooks(a, b, [trade(100, 9, true)])
  assert.deepEqual(kinds(out), ['bid:100:fill:1', 'bid:100:add:0.5'])
})

test('imbalance: -1 all asks, +1 all bids, 0 balanced or empty; only the top n levels count', () => {
  assert.equal(imbalance(book(0, [[100, 3]], [[101, 1]])), 0.5)
  assert.equal(imbalance(book(0, [[100, 1]], [[101, 3]])), -0.5)
  assert.equal(imbalance({ bids: [], asks: [] }), 0)
  const deep = book(0, [[100, 1], [99, 1], [98, 100]], [[101, 1], [102, 1], [103, 1]])
  assert.equal(imbalance(deep, 2), 0)
  assert.ok(imbalance(deep, 3) > 0.9)
})

test('spread in basis points of the mid', () => {
  assert.ok(Math.abs(spreadBps(book(0, [[99.99, 1]], [[100.01, 1]])) - 2) < 1e-9)
})

test('ring buffer: never longer than its capacity, oldest dropped, order kept', () => {
  const r = new RingBuffer<number>(3)
  assert.equal(r.last(), undefined)
  for (let i = 1; i <= 7; i++) r.push(i)
  assert.equal(r.length, 3)
  assert.deepEqual(r.toArray(), [5, 6, 7])
  assert.deepEqual(r.latest(2), [7, 6])
  assert.equal(r.last(), 7)
  r.replaceLast(9)
  assert.deepEqual(r.toArray(), [5, 6, 9])
  r.clear()
  assert.equal(r.length, 0)
  assert.deepEqual(r.toArray(), [])
})

test('stream urls: spot is one combined stream, futures split depth and trades, bad symbols are null', () => {
  assert.deepEqual(streamUrls('BTCUSDT', 'spot'), ['wss://stream.binance.com:9443/stream?streams=btcusdt@depth20@100ms/btcusdt@aggTrade'])
  assert.deepEqual(streamUrls('ETHUSDT', 'perp'), [
    'wss://fstream.binance.com/public/stream?streams=ethusdt@depth20@100ms',
    'wss://fstream.binance.com/market/stream?streams=ethusdt@aggTrade'])
  assert.equal(streamUrls('BTC/USDT', 'spot'), null)
  assert.equal(streamUrls('', 'perp'), null)
})

test('messages: spot depth, futures depth, aggregated trade; junk is null', () => {
  const spot = JSON.stringify({ stream: 'btcusdt@depth20@100ms', data: { lastUpdateId: 1, bids: [['99.5', '1'], ['100', '2']], asks: [['101', '3'], ['100.5', '1']] } })
  const p = parseMessage(spot, 1000)
  assert.ok(p && p.kind === 'book')
  assert.deepEqual(p.book.bids, [{ p: 100, q: 2 }, { p: 99.5, q: 1 }]) // best first, whatever the order sent
  assert.deepEqual(p.book.asks, [{ p: 100.5, q: 1 }, { p: 101, q: 3 }])
  assert.equal(p.book.t, 1000)
  const perp = JSON.stringify({ stream: 'ethusdt@depth20@100ms', data: { e: 'depthUpdate', b: [['10', '1']], a: [['11', '2']] } })
  const q = parseMessage(perp, 5)
  assert.ok(q && q.kind === 'book' && q.book.bids[0].p === 10 && q.book.asks[0].q === 2)
  const agg = JSON.stringify({ stream: 'btcusdt@aggTrade', data: { e: 'aggTrade', p: '100.5', q: '0.25', T: 1764331200123, m: true } })
  const t = parseMessage(agg, 7)
  assert.deepEqual(t, { kind: 'trade', trade: { t: 1764331200123, rt: 7, p: 100.5, q: 0.25, sell: true } })
  assert.equal(parseMessage('not json', 0), null)
  assert.equal(parseMessage(JSON.stringify({ result: null, id: 1 }), 0), null)
  assert.equal(parseMessage(JSON.stringify({ stream: 'x@aggTrade', data: { p: 'a', q: '1', T: 1, m: false } }), 0), null)
  assert.equal(parseMessage(JSON.stringify({ stream: 'x@depth20@100ms', data: { bids: [], asks: [['1', '1']] } }), 0), null)
})

test('store: trades between two snapshots decide fill or cancel; volume and action windows', () => {
  const s = new FlowStore()
  s.onBook(book(1000, [[100, 5], [99, 1]], [[101, 5], [102, 1]]))
  s.onTrade(trade(100, 2, true, 1010))
  s.onTrade(trade(101, 1, false, 1020))
  s.onBook(book(1100, [[100, 3], [99, 3]], [[101, 4], [102, 1]]))
  const acts = s.changes.toArray().map((c) => `${c.side}:${c.p}:${c.kind}:${c.q}`)
  assert.deepEqual(acts.sort(), ['ask:101:fill:1', 'bid:100:fill:2', 'bid:99:add:2'].sort())
  // the pending trades are spent: the next snapshot sees none of them
  s.onBook(book(1200, [[100, 3], [99, 3]], [[101, 4], [102, 1]]))
  assert.equal(s.changes.length, 3)
  assert.deepEqual(s.volume(60_000, 1200), { buy: 1, sell: 2 })
  assert.deepEqual(s.volume(100, 1200), { buy: 0, sell: 0 })
  assert.deepEqual(s.actions(60_000, 1200), { add: 2, cancel: 0, fill: 3 })
})

test('store: the last minute of a busy book is all counted', () => {
  const s = new FlowStore()
  for (let i = 0; i <= 600; i++) { // ten books a second for a minute, 40 levels that all change every time
    const q = 1 + (i % 2)
    s.onBook(book(i * 100, Array.from({ length: 20 }, (_, k) => [100 - k, q] as [number, number]), Array.from({ length: 20 }, (_, k) => [101 + k, q] as [number, number])))
  }
  assert.deepEqual(s.actions(60_000, 60_000), { add: 300 * 40, cancel: 300 * 40, fill: 0 })
})

test('store: heat columns carry the last book over quiet time, stay in bounds and can be gridded', () => {
  const s = new FlowStore()
  s.onBook(book(COL_MS * 10, [[100, 5], [99, 1]], [[101, 5], [102, 1]]))
  s.onBook(book(COL_MS * 14, [[100, 6], [99, 1]], [[101, 5], [102, 1]]))
  const cols = s.cols.toArray()
  assert.deepEqual(cols.map((c) => c.i), [10, 11, 12, 13, 14])
  assert.equal(cols[2].bids[0].q, 5) // carried from column 10
  assert.equal(cols[4].bids[0].q, 6)
  // same 250 ms column: replaced, not added
  s.onBook(book(COL_MS * 14 + 10, [[100, 7], [99, 1]], [[101, 5], [102, 1]]))
  assert.equal(s.cols.length, 5)
  assert.equal(s.cols.last()!.bids[0].q, 7)
  // a long silence starts a fresh picture, a long run never passes the capacity
  s.onBook(book(COL_MS * (14 + MAX_COLS + 5), [[100, 1]], [[101, 1]]))
  assert.equal(s.cols.length, 1)
  for (let k = 0; k < MAX_COLS + 50; k++) s.onBook(book(COL_MS * (100_000 + k), [[100, 1]], [[101, 1]]))
  assert.equal(s.cols.length, MAX_COLS)
  const g = heatGrid(s.cols.toArray(), 10, 4)!
  assert.equal(g.cols, MAX_COLS / 4)
  assert.equal(g.cells.length, g.cols * 10)
  assert.ok(g.lo <= 100 && g.hi >= 101 && g.vmax > 0)
})

test('heat grid: resting size lands in the row of its price, path is the last trade else the mid', () => {
  const cols = [
    { i: 0, bids: [{ p: 100, q: 5 }, { p: 99, q: 2 }], asks: [{ p: 101, q: 3 }, { p: 102, q: 1 }], px: null },
    { i: 1, bids: [{ p: 100, q: 5 }, { p: 99, q: 2 }], asks: [{ p: 101, q: 3 }, { p: 102, q: 1 }], px: 100.2 },
  ]
  const g = heatGrid(cols, 8)!
  assert.equal(g.cols, 2)
  assert.equal(g.path[0], 100.5) // no trade yet: the mid
  assert.equal(g.path[1], 100.2)
  const total = Array.from(g.cells.slice(0, 8)).reduce((a, v) => a + v, 0)
  assert.equal(total, 11) // every level of the first column is on the grid once
  assert.equal(heatGrid([], 8), null)
})

test('store: a dropped feed starts a fresh picture and invents no book changes', () => {
  const s = new FlowStore()
  s.onBook(book(1000, [[100, 5], [99, 1]], [[101, 5], [102, 1]]))
  s.onTrade(trade(100, 1, true, 1010))
  s.gap()
  s.onBook(book(90_000, [[100, 1], [99, 1]], [[101, 1], [102, 1]]))
  assert.equal(s.changes.length, 0)
  assert.equal(s.cols.length, 1)
  assert.equal(s.trades.length, 1) // the tape keeps what was seen
  const g = heatGrid(s.cols.toArray(), 4, 1)!
  assert.equal(g.t0, Math.floor(90_000 / COL_MS))
})
