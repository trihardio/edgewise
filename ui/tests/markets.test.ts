import assert from 'node:assert/strict'
import { test } from 'node:test'
import { barClose } from '../src/chart/geometry.ts'
import { marketOf, priceDecimals, typedNumber } from '../src/lib/format.ts'
import { fxCmeOpen, stockSession } from '../src/lib/hours.ts'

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
test('a typed comma groups thousands or is the decimal sign, and never vanishes', () => {
    const read = ['4,000', '1,234,567.5', '0,5', '49432,1', '0,500', '12.5', ' 7 ', '9,,9', '1,2,3', '', '12.345,6', 'abc'].map(typedNumber)
    assert.deepEqual(read, [4000, 1234567.5, 0.5, 49432.1, 0.5, 12.5, 7, null, null, null, null, null])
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

test('holidays: each exchange has its own, and New York closes early on Christmas Eve', () => {
  const eve = (t: string) => new Date(`2026-12-24T${t}:00Z`), day = new Date('2026-12-25T15:00:00Z') // Fri 10:00 New York
  assert.deepEqual([stockSession('idx', eve('03:00')).open, stockSession('idx', eve('03:00')).holiday], [false, true])
  assert.deepEqual([stockSession('us', eve('17:59')).open, stockSession('us', eve('18:00')).open], [true, false]) // 13:00 New York
  assert.deepEqual([stockSession('us', day).open, fxCmeOpen(day).fx, fxCmeOpen(day).cme], [false, false, false])
  assert.equal(stockSession('idx', new Date('2026-12-28T03:00:00Z')).open, true) // Monday after
  const night = fxCmeOpen(new Date('2026-12-24T23:30:00Z')) // Thu 18:30 New York: Friday's session, which is not held
  assert.deepEqual([night.fx, night.cme, night.cmeHoliday], [false, false, true])
  assert.equal(fxCmeOpen(new Date('2026-12-24T22:30:00Z')).cmeHoliday, true) // 17:30, the pause before it: it does not open at 18:00
  assert.equal(fxCmeOpen(new Date('2026-12-27T23:30:00Z')).cme, true) // Sunday evening
  // 2027 has 261 weekdays; the IDX announcement counts 241 trading days
  let open = 0
  for (let t = Date.parse('2027-01-01T03:00:00Z'); t < Date.parse('2028-01-01T00:00:00Z'); t += 86_400_000) open += Number(stockSession('idx', new Date(t)).open)
  assert.equal(open, 241)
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
