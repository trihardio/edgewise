// The paper position drawn on the chart (chart/paperlayer.ts): its profit, dragged prices and axis tags.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Candle, PaperPosition, PaperTrade } from '../src/api.ts'
import { fillsOf, pnlAt, snapPrice, tagTop, tradeBox } from '../src/chart/paperlayer.ts'

test('profit counts the side and the entry fee, like the ledger', () => {
  const p = { qty: 10, entry: 100, entry_fee: 1 }
  assert.equal(pnlAt({ ...p, side: 'long' }, 105), 49)
  assert.equal(pnlAt({ ...p, side: 'short' }, 105), -51)
})

test('profit already banked by a partial stays in the figure', () => {
  const p = { side: 'long', qty: 7, entry: 100, entry_fee: 1, booked: { pnl: 14.5 } } as const
  assert.equal(pnlAt(p, 105), 48.5)
})

test('a dragged IDX price lands on its tick, others on the axis decimals', () => {
  assert.equal(snapPrice(141.4, true, 0), 141)
  assert.equal(snapPrice(1503, true, 0), 1505)
  assert.equal(snapPrice(5760, true, 0), 5750)
  assert.equal(snapPrice(199.8, true, 0), 200)
  assert.equal(snapPrice(69.3567, false, 2), 69.36)
})

test('axis tags move clear of the last-price tag and of each other', () => {
  const last = { top: 90, bottom: 124 } // price line and countdown
  assert.equal(tagTop(200, false, [last]), 190) // clear already
  assert.equal(tagTop(104, false, [last]), 124) // just under the last price: below its countdown
  assert.equal(tagTop(96, true, [last]), 70) // just over it: above
  assert.equal(tagTop(130, false, [{ top: 124, bottom: 144 }, last]), 144) // below both, whatever their order
})

const bars = Array.from({ length: 30 }, (_, i) => ({ t: 1000 + i * 60, o: 100, h: 101, l: 99, c: 100 + i, v: 1 })) as Candle[]
const open = { side: 'long', qty: 10, entry: 100, risk: 50, opened: 1300, stop: 100, target: 130, init: { stop: 95, target: 120 } } as PaperPosition
const closed = { ...open, closed: 1610, exit: 112 } as unknown as PaperTrade

test('a long buys at its entry and sells at each partial and its exit; a short the other way round', () => {
  assert.deepEqual(fillsOf(open), [{ t: 1300, buy: true }])
  const parts = [{ t: 1400, price: 105, qty: 5 }]
  assert.deepEqual(fillsOf({ ...closed, parts }), [{ t: 1300, buy: true }, { t: 1400, buy: false }, { t: 1610, buy: false }])
  assert.deepEqual(fillsOf({ ...closed, side: 'short' }), [{ t: 1300, buy: false }, { t: 1610, buy: true }])
})

test('a closed trade\'s box runs from its fill bar to its exit bar, at the levels it started with', () => {
  assert.deepEqual(tradeBox(closed, bars), { l0: 5, l1: 10, end: 10, stop: 95, target: 120, exit: 112, up: true })
  assert.equal(tradeBox({ ...closed, side: 'short' }, bars)?.up, false)
})

test('an open trade\'s box reaches the last bar, and is 12 bars wide when it has just opened', () => {
  assert.deepEqual(tradeBox(open, bars), { l0: 5, l1: 29, end: 29, stop: 95, target: 120, exit: 129, up: true })
  assert.equal(tradeBox({ ...open, opened: bars[28].t }, bars)?.l1, 40)
})

test('a box inside one bar is one bar wide, one from before the first bar starts off the chart, one that ended before it is not drawn', () => {
  assert.equal(tradeBox({ ...closed, closed: 1310 }, bars)?.l1, 6)
  assert.equal(tradeBox({ ...closed, opened: 880 }, bars)?.l0, -2)
  assert.equal(tradeBox({ ...closed, opened: 700, closed: 900 }, bars), null)
  assert.equal(tradeBox(open, []), null)
})

test('without its first levels the stop comes from the risk at the fill, on the size before partials', () => {
  assert.equal(tradeBox({ ...open, init: undefined }, bars)?.stop, 95)
  assert.equal(tradeBox({ ...open, init: undefined, side: 'short', qty: 5, qty0: 10 }, bars)?.stop, 105)
  assert.equal(tradeBox({ ...open, init: { stop: 95, target: null } }, bars)?.target, null)
})
