import assert from 'node:assert/strict'
import { test } from 'node:test'
import { xOfLogical } from '../src/chart/geometry.ts'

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
