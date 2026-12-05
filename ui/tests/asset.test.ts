// assetOf must read symbols exactly as the paper order check does (hunt.asset). These are the same pairs as in
// tests/test_forward_bot.py, so the Screener's Paper buttons and the server agree on what is already open.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { assetOf } from '../src/lib/format.ts'

const PAIRS: [string, string, boolean][] = [
  ['BINANCE:SOLUSDT', 'BINANCE:SOLUSDT.P', true], // spot and perpetual
  ['BINANCE:SOLUSDT.P', 'BYBIT:SOLUSDT.P', true], // two exchanges
  ['BINANCE:PEPEUSDT', 'BYBIT:1000PEPEUSDT.P', true], // a contract of 1,000 coins
  ['BINANCE:1000SHIBUSDT.P', 'BYBIT:SHIB1000USDT.P', true],
  ['BINANCE:BTCUSDT.P', 'BINANCE:BTCUSDC', true], // another dollar coin
  ['BINANCE:SOLUSDT.P', 'BINANCE:SOLVUSDT.P', false],
  ['BINANCE:1INCHUSDT', 'BINANCE:INCHUSDT', false],
  ['BINANCE:ETHUSDT', 'BINANCE:ETHBTC', false], // a ratio, not the coin
  ['DEX:solana:AbC', 'DEX:solana:aBc', false], // addresses are case-sensitive
  ['IDX:BBRI', 'IDX:BBCA', false],
  ['NASDAQ:AAPL', 'NASDAQ:AAPL', true],
]

test('one coin under any exchange, contract, dollar coin or multiplier; everything else is itself', () => {
  for (const [a, b, same] of PAIRS) assert.equal(assetOf(a) === assetOf(b), same, `${a} and ${b}`)
})
