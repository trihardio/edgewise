import assert from 'node:assert/strict'
import { test } from 'node:test'
import { sizeText } from '../src/screener/sizetest.ts'

test('a setup says how its strategy did on coins of this size', () => {
  const t = { result: 'failed', rank: 57, first: 41, to: 100, trades: 187, win_pct: 21.4, breakeven_pct: 32.1, avg_r: -0.265, period: '2025-26' } as const
  const s = sizeText(t)!
  assert.equal(s.text, 'Failed on coins this size: −0.27R')
  assert.match(s.title, /rank 57.*ranks 41 to 100.*187 trades, 21.4% won \(32.1% needed/)
  const pass = sizeText({ ...t, result: 'supported', avg_r: 0.115, avg_r_without_best_3: -0.097 })!
  assert.equal(pass.text, 'Weak pass on coins this size: +0.12R')
  assert.match(pass.title, /−0\.10R without its 3 best coins\..*not proof/)
})

test('an unproven size never reads as a pass', () => {
  const last = sizeText({ result: 'unknown', rank: 300, first: 201, to: null, trades: 552, win_pct: 42.2, breakeven_pct: 41.9, avg_r: 0.005, period: '2025-26' })!
  assert.equal(last.text, 'Not proven on coins this size: +0.01R')
  assert.match(last.title, /rank 201 and below/)
  assert.equal(sizeText({ result: 'unknown', rank: null })!.text, 'Not tested on coins this size')
  assert.equal(sizeText({ result: 'unavailable', rank: 26 })!.text, 'Coin size not known in this scan')
  assert.equal(sizeText({ result: 'unavailable', rank: null })!.text, 'Coin size not known in this scan')
  assert.equal(sizeText(null), null)
  assert.equal(sizeText(undefined), null)
})
