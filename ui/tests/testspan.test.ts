import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { PlanCheck } from '../src/api.ts'
import { planLine, testSpan, waitLine } from '../src/tester/span.ts'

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

test('an account says where it stands against its rules, and a passed check is not called proof', () => {
  const check = (day: string, verdict: PlanCheck['checks'][0]['verdict'], result_pct: number | null = null) => ({ day, ends_pct: -9.1, keeps_pct: 18.8, result_pct, verdict })
  const p: PlanCheck = {
    state: 'early', why: null, result_pct: null, line_pct: null, enough: { days: [3, 20], trades: [0, 12] }, checks: [check('2027-03-31', null), check('2027-06-30', null)],
    planned_pct: 16.3, fall_pct: 20, market: null, beta: null, less_bills: false, note: null, luck_passes_pct: 11, years_alone: 7,
  }
  assert.equal(planLine(p), 'Not enough days or trades yet: 3 of 20 days, 0 of 12 trades. Next check 31 Mar 2027.')
  assert.equal(planLine({ ...p, enough: { days: [30, 20], trades: [2, 12] } }), 'Not enough trades yet: 2 of 12. Next check 31 Mar 2027.')
  assert.match(planLine({ ...p, state: 'on_plan', result_pct: 2.14 }), /^On plan so far: \+2\.1%\. Next check 31 Mar 2027\.$/)
  assert.match(planLine({ ...p, state: 'below', result_pct: -12.4, line_pct: -9.1 }), /^Below its line: .12\.4%, the line is .9\.1% today\./)
  assert.equal(planLine({ ...p, state: 'waiting' }), "Not judged yet: its latest days or its market's prices are missing.")
  const kept = [check('2027-03-31', 'kept', 20.1), check('2027-06-30', null)]
  assert.match(planLine({ ...p, state: 'on_plan', result_pct: 20.1, checks: kept }), /passed its check of 31 Mar 2027, which is not proof\.$/)
  assert.match(planLine({ ...p, state: 'ended', why: 'check', checks: [check('2027-03-31', 'ended', -12.4), kept[1]] }), /^Ended by its check of 31 Mar 2027: .12\.4%, its line was .9\.1%\.$/)
  assert.equal(planLine({ ...p, state: 'ended', why: 'fall' }), 'Ended: it fell too far. Its limit is 20% from its top.')
})
