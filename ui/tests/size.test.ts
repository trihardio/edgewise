import assert from 'node:assert/strict'
import { test } from 'node:test'
import { sizeWords } from '../src/lib/size.ts'

const plan = (qty: number, position_value: number, more = {}) => ({ qty, position_value, lots: null, lot_size: 0, currency: 'USD', ...more })

test('a size is said in units that are true for the market', () => {
  const gold = sizeWords('COMEX:GC1!', plan(5, 20000))
  assert.deepEqual([gold.amount, gold.unit], ['5', 'oz']) // 5 contracts would be 500 oz
  assert.match(gold.note!, /One contract is 100 oz, a micro contract 10\. This size is less than one/)
  assert.doesNotMatch(sizeWords('NYMEX:CL1!', plan(250, 17500)).note!, /less than one/)
  const yen = sizeWords('FX:USDJPY', plan(13.333333, 2000))
  assert.deepEqual([yen.amount, yen.unit], ['2,000', 'USD worth']) // 13.33 is no number of dollars
  assert.equal(sizeWords('FX:EURUSD', plan(1739.13, 2000)).unit, 'EUR')
  assert.equal(sizeWords('CBOT:ZC1!', plan(4.4, 2000)).unit, 'USD worth') // priced in cents
  assert.equal(sizeWords('IDX:BBRI', plan(2500, 1e7, { lots: 25, lot_size: 100, currency: 'IDR' })).unit, 'shares, 25 lots')
  assert.deepEqual([sizeWords('BINANCE:BTCUSDT', plan(0.2, 9000)).unit, sizeWords('BYBIT:ETHUSDT.P', plan(1, 3000)).unit, sizeWords('NASDAQ:AAPL', plan(5, 900)).unit], ['BTC', 'ETH', 'shares'])
})
