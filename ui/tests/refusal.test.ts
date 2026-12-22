import assert from 'node:assert/strict'
import { test } from 'node:test'
import { refusalText } from '../src/lib/format.ts'

const c = (id: string, label: string, value: unknown = null, limit: unknown = null) => ({ id, label, pass: false, value, limit })

test('a refused order says the number that broke the rule, not only the rule', () => {
  // the VELVETUSDT.P refusal of 2026-11-28: the new position plus WLFI went over the crypto_alts bucket
  assert.equal(refusalText(c('bucket', 'Bucket crypto_alts within its cap', 15.72, 15)), 'Bucket crypto_alts within its cap: would be 15.72%, limit 15%')
  assert.equal(refusalText(c('crypto_leverage', 'Crypto exposure within max leverage', 3.4, 3)), 'Crypto exposure within max leverage: would be 3.4×, limit 3×')
  assert.equal(refusalText(c('cluster', 'Positions in the same bucket', 4, 3)), 'Positions in the same bucket: would be 4, limit 3')
  assert.equal(refusalText(c('daily_loss', 'Daily paper loss under the halt', 3.2, 3)), 'Daily paper loss under the halt: now 3.2%, limit 3%')
})

test('a yes/no rule keeps its label alone', () => {
  assert.equal(refusalText(c('duplicate', 'No open paper position in this symbol')), 'No open paper position in this symbol')
})

test('margin checks (D-108): leverage as a multiple, margin as %, liquidation against the stop', () => {
  assert.equal(refusalText(c('max_leverage', 'Leverage within the Binance max for this size', 25, 20)), 'Leverage within the Binance max for this size: would be 25×, limit 20×')
  assert.equal(refusalText(c('margin_used', 'Margin in use within equity', 104.5, 100)), 'Margin in use within equity: would be 104.5%, limit 100%')
  assert.equal(refusalText(c('liquidation', 'Stop triggers before liquidation', 0.095771, 0.0916)), 'Stop triggers before liquidation: liquidation at 0.09577, stop at 0.0916')
})

test('a same-coin refusal names the position that blocks it (2026-12-19: an open BTC short blocked "Paper sell")', () => {
  assert.equal(refusalText(c('duplicate', 'No open paper position or order on the same coin or symbol', 'BINANCE:BTCUSDT.P short position')),
    'Already open: BINANCE:BTCUSDT.P short position. One position or order per coin (D-125): close, reverse or cancel it first')
})
