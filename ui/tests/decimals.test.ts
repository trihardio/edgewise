import assert from 'node:assert/strict'
import { test } from 'node:test'
import { decimalsOf } from '../src/chart/geometry.ts'

test('price-label decimals follow the tick size', () => {
  for (const [tick, d] of [[25, 0], [1, 0], [2.5, 1], [0.25, 2], [0.01, 2], [0.0001, 4], [0.5, 1]] as const) assert.equal(decimalsOf(tick), d, `tick ${tick}`)
  assert.equal(decimalsOf(null), 2)
})
