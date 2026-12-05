import assert from 'node:assert/strict'
import { test } from 'node:test'
import { barLayout, stripAt, stripRange } from '../src/tester/forward.ts'

test('bars share one zero line and one scale', () => {
  const { zero, bars } = barLayout([3, -1, null, 0])
  assert.equal(zero, 75)
  assert.deepEqual(bars[0], { top: 0, height: 75, down: false })
  assert.deepEqual(bars[1], { top: 75, height: 25, down: true })
  assert.equal(bars[2], null)
  assert.deepEqual(bars[3], { top: 75, height: 0, down: false })
  assert.equal(barLayout([-2]).zero, 0) // only losses: the zero line is the top
  assert.deepEqual(barLayout([]).bars, [])
})

test('every mark on a strip stays inside it, past the stop and the target too', () => {
  const marks = [-1, 0, 2, 3.6, -1.4, null]
  const range = stripRange(marks)
  for (const m of marks) if (m !== null) assert.ok(stripAt(range, m) > 0 && stripAt(range, m) < 100)
  assert.ok(stripAt(range, -1) < stripAt(range, 0) && stripAt(range, 0) < stripAt(range, 2))
  assert.deepEqual(stripRange([NaN, null]), stripRange([])) // nothing known: still a usable range
})
