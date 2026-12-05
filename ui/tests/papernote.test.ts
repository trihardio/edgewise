import assert from 'node:assert/strict'
import { test } from 'node:test'
import { placedNote } from '../src/lib/format.ts'

const r = (symbol: string, type: 'market' | 'limit' | 'stop', side: 'long' | 'short' = 'long') =>
  ({ symbol, spec: 's', side, ok: true, error: null, refused: [], type })

test('a setup placed on a buy stop is named, apart from the ones bought at market', () => {
  assert.equal(placedNote([r('IDX:POLA', 'stop')], false),
    'Paper buy stop placed for POLA: it fills only if the price trades through the order before it runs out.')
  assert.equal(placedNote([r('IDX:POLA', 'stop'), r('IDX:BBCA', 'stop'), r('IDX:TLKM', 'market')], false),
    'Paper buy stops placed for POLA, BBCA: they fill only if the price trades through the order before it runs out. '
    + 'Paper order placed for TLKM: it fills at the next 1-minute open.')
  assert.equal(placedNote([r('BINANCE:XUSDT.P', 'stop', 'short')], false).startsWith('Paper sell stop placed for XUSDT.P'), true)
})

test('market and limit orders keep their messages', () => {
  assert.equal(placedNote([r('IDX:TLKM', 'market'), r('IDX:BBRI', 'market')], false),
    'Paper orders placed for TLKM, BBRI: they fill at the next 1-minute open.')
  assert.equal(placedNote([r('BINANCE:BTCUSDT.P', 'limit')], true),
    'Paper limit order placed for BTCUSDT.P: it fills if the price reaches the limit before the order runs out.')
  assert.equal(placedNote([], false), '')
})
