import assert from 'node:assert/strict'
import { test } from 'node:test'
import { barClose } from '../src/chart/geometry.ts'
import { marketOf, priceDecimals } from '../src/lib/format.ts'
import { fxCmeOpen } from '../src/lib/hours.ts'

// 2026-11-21 is a Saturday, 2026-11-23 a Monday; November is EST (UTC-5).
test('maps prefixes', () => {
    assert.equal(marketOf('FX:EURUSD'), 'forex')
    assert.equal(marketOf('TVC:DXY'), 'forex')
    assert.equal(marketOf('COMEX:GC1!'), 'commodity')
    assert.equal(marketOf('NYMEX:CL1!'), 'commodity')
    assert.equal(marketOf('NASDAQ:AAPL'), 'us')
})
test('picks decimals', () => {
    assert.equal(priceDecimals('FX:EURUSD', 1.0845), 5)
    assert.equal(priceDecimals('FX:USDJPY', 150.1), 3)
    assert.equal(priceDecimals('FX:EURJPY', 160.1), 3)
    assert.equal(priceDecimals('FX:USDIDR', 15800), 0)
    assert.equal(priceDecimals('TVC:DXY', 104), 3)
    assert.equal(priceDecimals('COMEX:GC1!', 2650), 1)
    assert.equal(priceDecimals('NYMEX:NG1!', 3.1), 2)
    assert.equal(priceDecimals('BINANCE:XRPUSDT', 2.1285), 4)
    assert.equal(priceDecimals('BINANCE:SOLUSDT', 150), 2)
})
test('FX is closed on Saturday, CME is halted at 17:30 New York on a weekday', () => {
    const sat = fxCmeOpen(new Date('2026-11-21T15:00:00Z'))
    assert.deepEqual([sat.fx, sat.cme], [false, false])
    const halt = fxCmeOpen(new Date('2026-11-23T22:30:00Z')) // Mon 17:30 NY
    assert.deepEqual([halt.fx, halt.cme, halt.halt], [true, false, true])
    const day = fxCmeOpen(new Date('2026-11-23T20:00:00Z'))
    assert.deepEqual([day.fx, day.cme], [true, true])
    assert.equal(fxCmeOpen(new Date('2026-11-22T22:30:00Z')).fx, true) // Sun 17:30 NY
    assert.equal(fxCmeOpen(new Date('2026-11-22T22:30:00Z')).cme, false)
})

test('a stock\'s daily and weekly bar close with the session, everything else after its length', () => {
  const at = (s: string) => Date.parse(s) / 1000, D = 86_400
  assert.equal(barClose('idx', at('2026-12-23T00:00Z'), D), at('2026-12-23T09:00Z')) // 16:00 Jakarta
  assert.equal(barClose('us', at('2026-12-23T00:00Z'), D), at('2026-12-23T21:00Z')) // 16:00 New York, winter
  assert.equal(barClose('us', at('2026-07-01T00:00Z'), D), at('2026-07-01T20:00Z')) // summer time
  assert.equal(barClose('idx', at('2026-12-21T00:00Z'), 7 * D), at('2026-12-25T09:00Z')) // Monday's bar: Friday
  assert.equal(barClose('crypto', at('2026-12-23T00:00Z'), D), at('2026-12-24T00:00Z'))
  assert.equal(barClose('us', at('2026-12-23T15:00Z'), 3600), at('2026-12-23T16:00Z'))
})
