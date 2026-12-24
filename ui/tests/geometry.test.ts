import assert from 'node:assert/strict'
import { test } from 'node:test'
import { closesAt, keepView, xOfLogical } from '../src/chart/geometry.ts'

// lightweight-charts 5.3.0's logicalToCoordinate, copied: whole bars map to x, any fractional logical gives 0
const ts = { options: () => ({ barSpacing: 6 }), logicalToCoordinate: (l: number) => (Number.isInteger(l) ? 100 + l * 6 : 0) }

test('a mid-bar logical (a 1h anchor seen on 4h) lands between its bars, not at the left edge', () => {
  assert.equal(xOfLogical(ts as never, 10), 160)
  assert.equal(xOfLogical(ts as never, 10.5), 163)
  assert.equal(xOfLogical(ts as never, -0.5), 97) // the half bar before the first, as the delta-flow shade asks
})

test('no x for a logical that is not a number or an empty time scale', () => {
  assert.equal(xOfLogical(ts as never, NaN), null)
  assert.equal(xOfLogical({ ...ts, logicalToCoordinate: () => null } as never, 3.5), null)
})

const bars = (from: number, to: number) => Array.from({ length: to - from }, (_, i) => ({ t: (from + i) * 60 }))

test('the view follows new bars while the newest one is on screen, and stays put when scrolled back', () => {
  const old = bars(0, 100)
  assert.deepEqual(keepView(old, bars(0, 101), { from: 40, to: 107 }), { from: 41, to: 108 }) // one new bar
  assert.deepEqual(keepView(old, bars(0, 101), { from: 10, to: 60 }), { from: 10, to: 60 }) // reading the past
  assert.deepEqual(keepView(old, bars(-50, 100), { from: 10, to: 60 }), { from: 60, to: 110 }) // an older page came in on the left
  assert.deepEqual(keepView(old, bars(0, 100), { from: 40, to: 107 }), { from: 40, to: 107 }) // a tick in the same bar
  assert.deepEqual(keepView(old, bars(0, 50), { from: 40, to: 107 }), { from: 40, to: 107 }) // replay cut the bars at the clicked one
  assert.deepEqual(keepView(old, bars(900, 950), { from: 40, to: 107 }), { from: -10, to: 57 }) // the window started again after a gap
  assert.ok(Number.isFinite(keepView(old, [], { from: 40, to: 107 }).from))
})

test('a compared symbol only gets points at the chart\'s own bars, never from a later one', () => {
  const other = [{ t: 90, c: 1 }, { t: 180, c: 2 }, { t: 200, c: 3 }, { t: 900, c: 4 }]
  assert.deepEqual(closesAt(bars(1, 6), other), [null, 1, 2, 3, 3]) // bars at 60, 120, 180, 240, 300
  assert.deepEqual(closesAt(bars(1, 3), []), [null, null])
})
