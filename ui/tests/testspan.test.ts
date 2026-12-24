import assert from 'node:assert/strict'
import { test } from 'node:test'
import { testSpan, waitLine } from '../src/tester/span.ts'

test('a test shorter than a year is not called a yearly return', () => {
  assert.equal(testSpan('2026-07 to 2026-12: the total of 174 days, not a yearly rate'), 'in 174 days')
  assert.equal(testSpan('1 July to 23 December 2026: the TOTAL of 176 days, not a year'), 'in 176 days')
  assert.equal(testSpan('2024-01-19 to 2026-12-21'), 'a year')
})

test('an account that waits for data says so with its next try, and a missed decision comes first', () => {
  const at = (s: number) => `t${s}`
  const b = { waits: 'only 19 of 21 funds have their 2026-12-23 value', next_try: 200, missed: false }
  assert.equal(waitLine(b, at, 100), 'Waiting for data: only 19 of 21 funds have their 2026-12-23 value. It tries again by itself, next at t200.')
  assert.equal(waitLine(b, at, 300), 'Waiting for data: only 19 of 21 funds have their 2026-12-23 value. It tries again by itself.')
  assert.match(waitLine({ ...b, missed: true }, at, 100)!, /^It was too late to decide/)
  assert.equal(waitLine({ waits: null, next_try: null, missed: false }, at, 100), null)
})
