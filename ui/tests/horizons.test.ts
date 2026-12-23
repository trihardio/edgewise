// The price forecast's figures and words (src/brief/horizonmath.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  barScale, chance, firstSentence, gridMoves, groupVerdict, heightScale, heldText, levelAt, move, moveText, pastCloses, priceText, rangeText, recordText, spansOf, tag, usable,
} from '../src/brief/horizonmath.ts'
import { ALL, BTC, IHSG, ONE, row, TINY, YIELD } from './fixtures/horizons.ts'

const near = (a: number, b: number, e = 1e-6) => assert.ok(Math.abs(a - b) < e, `${a} is not ${b}`)

test('percent from price, and basis points for a yield', () => {
  near(move(IHSG, 5400.1 * 1.1), 10)
  near(move(YIELD, 4.46), 25)
  for (const h of ALL) near(move(h, levelAt(h, 7)), 7, 1e-4)
  assert.equal(moveText(IHSG, -3.456), '−3.5%')
  assert.equal(moveText(IHSG, 9.96), '+10%')
  assert.equal(moveText(IHSG, -0.04), '0%')
  assert.equal(moveText(IHSG, 1250.4), '+1,250%')
  assert.equal(moveText(YIELD, 24.6), '+25 bp')
  assert.equal(rangeText(YIELD, YIELD.rows[0]), '−10 bp to +11 bp')
})

test('huge and tiny prices stay readable', () => {
  assert.equal(priceText(BTC, 104250.5), '104,251')
  assert.equal(priceText(IHSG, 5400.1), '5,400')
  assert.equal(priceText(TINY, 0.0000012), '0.00000120')
  assert.equal(priceText(TINY, 0.00000091), '0.00000091')
  assert.equal(priceText({ ...TINY, price: 3.4e-10 }, 3.4e-10), '0.000000000340')
  assert.equal(priceText(YIELD, 4.2149), '4.21%')
  assert.equal(priceText({ ...IHSG, symbol: 'FX:EURUSD', price: 1.08765 }, 1.08765), '1.0877')
})

test('one to six rows draw, broken ones do not', () => {
  assert.deepEqual(ALL.map((h) => usable(h).length), [6, 6, 2, 4, 1])
  assert.equal(usable({ ...IHSG, rows: [row(0, 5400), { ...row(1, 5400), hi80: null as unknown as number }] }).length, 1)
  assert.equal(usable({ ...IHSG, price: 0 }).length, 0)
  for (const h of ALL) {
    const rows = usable(h), s = heightScale(h, rows, [])
    for (const r of rows) for (const v of [r.lo80, r.lo50, r.mid, r.hi50, r.hi80, h.price]) assert.ok(s.at(v) >= 0 && s.at(v) <= 1, h.name)
    const grid = gridMoves(h, s, 224)
    assert.ok(grid.includes(0) && grid.length <= 9, `${h.name}: ${grid}`)
    const ys = grid.map((m) => s.at(levelAt(h, m)) * 224)
    ys.slice(1).forEach((y, i) => assert.ok(y - ys[i] >= 29.9, `${h.name}: lines too close`))
  }
  assert.equal(heightScale(BTC, BTC.rows, []).log, true)
  assert.equal(heightScale(IHSG, IHSG.rows, []).log, false)
  assert.deepEqual(gridMoves(IHSG, heightScale({ ...IHSG }, [], []), 200), [0]) // a flat line has only today's price
})

test('no edge shows the past share, no history shows no chance, an edge shows its record', () => {
  assert.deepEqual(chance(row(1, 100)), { share: '54%', note: 'past share', brief: 'past share' })
  assert.deepEqual(chance(row(1, 100, 0.1, { call: 'up', p_up: 0.61 })), { share: '61%', note: 'usually 54%', brief: 'usually 54%' })
  for (const base_ok of [false, undefined]) assert.deepEqual(chance(row(1, 100, 0.1, { base_ok })), { share: '', note: 'rose 54% of the time before', brief: 'rose 54% before' }) // history, never a chance
  assert.equal(chance(row(5, 100, 0.4, { p_up: null, base_up: null })), null)
  assert.deepEqual(tag(IHSG.rows[0]), { kind: '', word: 'No direction edge', more: '' })
  assert.deepEqual(tag(IHSG.rows[3]), { kind: 'up', word: 'Up', more: 'right 61.2% of the time, simple guess 55.8%' })
  assert.deepEqual(tag(IHSG.rows[5]), { kind: '', word: 'No direction edge', more: 'too few past periods to judge' })
  assert.deepEqual(tag(ONE.rows[0]), { kind: 'dn', word: 'Leans down', more: 'not proven' })
  assert.equal(tag(row(1, 100, 0.1, { call: 'up', edge: true, record: null })).more, 'passed its test')
  const rec = IHSG.rows[0].record!
  assert.deepEqual([79.8, 91, 60].map((held80) => tag(row(1, 100, 0.1, { range_ok: false, record: { ...rec, held80 } })).more), ['simpler range as good', '', 'expect more misses'])
})

test('the record line, with and without a record', () => {
  assert.equal(recordText(IHSG.rows[1]), '1 week: the range held 80% of the time in 9,000 forecasts since 2013.')
  assert.deepEqual([82.5, 83.5, 82.6].map((held80) => heldText(row(1, 100, 0.1, { record: { ...IHSG.rows[0].record!, held80 } }))), ['82%', '84%', '83%'])
  assert.deepEqual([heldText(IHSG.rows[1]), heldText(ONE.rows[0])], ['80%', ''])
  assert.equal(recordText(ONE.rows[0]), '1 day: this range has no past record yet.')
})

test('the list: spans, verdict and one shared bar', () => {
  assert.deepEqual(spansOf([TINY, IHSG]).map((s) => s.span), ['1d', '1w', '1m', '3m', '1y', '3y'])
  assert.equal(groupVerdict(ALL, '3m', '3 months'), 'Over 3 months, direction has a measured edge in 1 of 3; for the rest, read the range.')
  assert.match(groupVerdict(ALL, '1d', '1 day'), /none of these has/) // a lean that is not proven is no edge
  for (const span of ['1d', '1w', '1m', '3m', '1y', '3y']) {
    const b = barScale(ALL, span)
    for (const h of ALL) {
      near(b.at(h, h.price), b.zero)
      for (const r of h.rows.filter((x) => x.span === span)) {
        const xs = [r.lo80, r.lo50, h.price, r.hi50, r.hi80].map((v) => b.at(h, v))
        assert.ok(xs[0] >= 0 && xs[4] <= 100 && xs.every((v, i) => !i || v >= xs[i - 1]), `${h.name} ${span}: ${xs}`)
      }
    }
  }
  assert.deepEqual([barScale([], '1d').zero, barScale([YIELD], '1d').zero > 0], [50, true])
})

test('the first sentence, and the past prices worth drawing', () => {
  assert.deepEqual(firstSentence('U.S. stocks may rise 5.2% by 3.9.2027. Nothing is certain. Really.'), ['U.S. stocks may rise 5.2% by 3.9.2027.', 'Nothing is certain. Really.'])
  assert.deepEqual(firstSentence('One sentence'), ['One sentence', ''])
  const bars = ['2026-12-21', '2026-12-22', '2026-12-23', '2026-12-24'].map((d, i) => ({ t: Date.parse(d) / 1000, c: 5390 + i }))
  assert.equal(pastCloses(IHSG, bars).length, 3) // nothing after the forecast's own close
  assert.equal(pastCloses(IHSG, bars.map((b) => ({ ...b, c: b.c * 10 }))).length, 0)
  assert.equal(pastCloses(IHSG, []).length, 0)
})
