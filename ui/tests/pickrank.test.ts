// The rank, its test record and the reasons beside a setup's grade (lib/pickrank.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { pickRank } from '../src/lib/pickrank.ts'

const coin = { place: 23, of: 150, grade: 'D' as const, beats: 50, wins: 43, why: ['buyers were more active'], against: [] }

test('a scan without a ranking shows nothing, a name without a place says why', () => {
  assert.equal(pickRank({}), null)
  assert.equal(pickRank({ stock_rank: null }), null) // IDX intraday
  assert.equal(pickRank({ coin_rank: null })?.grade, null)
  assert.deepEqual(pickRank({ stock_rank: { grade: null, day: '2026-12-23', why: ['It did not trade.'] } })?.why, ['It did not trade.'])
})

test('the record is said to be the ranking\'s, never the setup\'s', () => {
  const k = pickRank({ coin_rank: coin })!
  assert.equal(k.record, 'won 43 of 100')
  assert.equal(k.title, 'Coins ranked D made money 43 times in 100 in the test')
  assert.match(k.why.join(' '), /the ranking's own stop and target, not this setup's/)
  assert.doesNotMatch(k.why.join(' '), /Against it/) // nothing against it, no empty line
})

test('a ranked stock shows the average win and loss, and promises nothing', () => {
  const k = pickRank({ stock_rank: { grade: 'A', place: 1, of: 412, votes: 3, up20_pct: 53, mean20_pct: 4, win20_pct: 18.8, loss20_pct: -12.1, worst_year_pct: 42, best_year_pct: 73, day: '2026-12-23', why: [] } })!
  assert.equal(k.title, 'Stocks ranked A rose 53 times in 100 in the test')
  assert.match(k.why.join(' '), /gained 18.8% on average, those that fell lost 12.1%.*not a promise/)
})
