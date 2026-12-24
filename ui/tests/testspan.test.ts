import assert from 'node:assert/strict'
import { test } from 'node:test'
import { testSpan } from '../src/tester/span.ts'

test('a test shorter than a year is not called a yearly return', () => {
  assert.equal(testSpan('2026-07 to 2026-12: the total of 174 days, not a yearly rate'), 'in 174 days')
  assert.equal(testSpan('1 July to 23 December 2026: the TOTAL of 176 days, not a year'), 'in 176 days')
  assert.equal(testSpan('2024-01-19 to 2026-12-21'), 'a year')
})
