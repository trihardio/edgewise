// The Screener's All coins view (screener/coinrows.ts): which limit plans show, and in what order.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { coinRows } from '../src/screener/coinrows.ts'

const plan = (entry: number, score: number) => ({ entry, score }) as never
const coins = [
  { symbol: 'BINANCE:AAAUSDT.P', name: 'AAAUSDT', price: 100, long: plan(95, 20), short: plan(101, 20) },
  { symbol: 'BYBIT:BBBUSDT.P', name: 'BBBUSDT', price: 10, long: null, short: plan(12, 33) },
  { symbol: 'BYBIT:CCCUSDT.P', name: 'CCCUSDT', price: 10, long: null, short: null },
] as never[]
const ids = (side: 'long' | 'short' | null, q = '') => coinRows(coins, side, q).map((r) => `${r.c.name[0]} ${r.side}`)

test('the best score is first, then the limit nearest the price, and a side without a plan is left out', () => {
  assert.deepEqual(ids(null), ['B short', 'A short', 'A long'])
})

test('the side and the search narrow the list', () => {
  assert.deepEqual(ids('long'), ['A long'])
  assert.deepEqual(ids('short', ' aaa '), ['A short'])
  assert.deepEqual(ids(null, 'zzz'), [])
})

test('the coin ranking comes before the score, and a coin without a place sits in the middle', () => {
  const at = (place: number) => ({ place, of: 150 })
  const ranked = [
    { name: 'Last', price: 100, long: plan(99, 90), short: null, coin_rank: { long: at(140), short: at(11) } },
    { name: 'None', price: 100, long: plan(99, 50), short: null, coin_rank: null },
    { name: 'First', price: 100, long: plan(99, 10), short: null, coin_rank: { long: at(2), short: at(149) } },
  ] as never[]
  assert.deepEqual(coinRows(ranked, null, '').map((r) => r.c.name), ['First', 'None', 'Last'])
})
