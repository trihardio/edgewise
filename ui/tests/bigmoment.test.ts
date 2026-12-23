// The pop-up with a ding (src/lib/bigmoment.ts): each moment once, releases before they happen, insider moves once an hour.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { BigMoment } from '../src/api.ts'
import { cleanMode, cleanSeen, headline, pick, remember } from '../src/lib/bigmoment.ts'

const now = 1_800_000_000_000
const cpi: BigMoment = { id: 'event:1', kind: 'event', title: 'CPI', note: '', start: now / 1000 + 600 }
const whale = (id: string): BigMoment => ({ id, kind: 'insider', title: '$85M of ETH sent to Binance', note: '', start: null })

test('a release counts down in whole minutes, an insider move keeps its own words', () => {
  assert.equal(headline(cpi, now), 'CPI in 10 minutes')
  assert.equal(headline(cpi, now + 550_000), 'CPI in 1 minute')
  assert.equal(headline(whale('a'), now), '$85M of ETH sent to Binance')
})

test('each moment shows once, and a release that has started does not show', () => {
  const seen = cleanSeen(null)
  assert.equal(pick([cpi], seen, now)?.id, 'event:1')
  assert.equal(pick([cpi], remember(seen, cpi, now), now), null)
  assert.equal(pick([cpi], seen, now + 600_000), null)
})

test('insider moves ring once an hour and never hold back a release', () => {
  const seen = remember(cleanSeen({}), whale('a'), now)
  assert.equal(pick([whale('b')], seen, now + 60_000), null)
  assert.equal(pick([whale('b'), cpi], seen, now + 60_000)?.id, 'event:1')
  assert.equal(pick([whale('b')], seen, now + 3_600_000)?.id, 'b')
})

test('damaged storage falls back to a working default', () => {
  assert.deepEqual(cleanSeen({ ids: [1, 'x'], insiderAt: 'no' }), { ids: ['x'], insiderAt: 0 })
  assert.equal(cleanMode('loud'), 'ding')
  assert.equal(cleanMode('off'), 'off')
})
