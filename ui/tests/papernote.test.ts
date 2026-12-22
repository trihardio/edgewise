import assert from 'node:assert/strict'
import { test } from 'node:test'
import { placedNote } from '../src/lib/format.ts'

const r = (symbol: string, side: 'long' | 'short' = 'long', price: number | null = null) => ({ symbol, side, price })

test('a Paper press says what opened and at what price', () => {
  assert.equal(placedNote([r('IDX:POLA', 'long', 1250), r('BINANCE:XUSDT.P', 'short')], false), 'Opened POLA long at 1,250, XUSDT.P short.')
  assert.equal(placedNote([], false), '')
})

test('limit orders keep their message', () => {
  assert.equal(placedNote([r('BINANCE:BTCUSDT.P')], true),
    'Paper limit order placed for BTCUSDT.P: it fills if the price reaches the limit before the order runs out.')
})
