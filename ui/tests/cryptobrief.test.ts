// The crypto brief's rules (src/brief/verdicts.ts): verdict tiles, a missing vote versus a neutral one, and the figures shown.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { CryptoForecast, CryptoGroup, CryptoSide } from '../src/api.ts'
import { callView, edgeText, evMove, evShare, keyLabel, netText, reachedPrice, recordText, sinceText, tally, verdictView, voteView } from '../src/brief/verdicts.ts'

const group = (id: string, vote: CryptoGroup['vote']): CryptoGroup => ({ id, label: id, vote, checks: [] })
const side = (o: Partial<CryptoSide> = {}): CryptoSide => ({
  verdict: 'bull', lean: null, net: 2, groups_voting: 5, price: null, change_30d_pct: null,
  groups: [group('a', 'bull'), group('b', 'bull'), group('c', 'neutral'), group('d', 'bear'), group('e', null), group('f', 'bull')],
  against: [], flips: [], since: null, evidence: null, ...o,
})

test('a missing vote reads No data, never Neutral', () => {
  assert.deepEqual(voteView(null), { kind: 'missing', word: 'No data' })
  assert.deepEqual(voteView('neutral'), { kind: 'neutral', word: 'Neutral' })
  assert.notEqual(voteView(null).kind, voteView('neutral').kind)
  assert.deepEqual(tally(side().groups), { bull: 3, bear: 1, neutral: 1, missing: 1 })
})

test('tiles: bull, bear, mixed with and without a lean, and not enough data', () => {
  assert.deepEqual(verdictView(side()), { kind: 'bull', title: 'Bull', sub: '5 of 6 groups voted' })
  assert.equal(verdictView(side({ verdict: 'bear', net: -3 })).title, 'Bear')
  assert.deepEqual(verdictView(side({ verdict: 'mixed', lean: 'bull', net: 1 })), { kind: 'mixed', title: 'Mixed', sub: 'Leaning bull' })
  assert.equal(verdictView(side({ verdict: 'mixed', lean: 'bear', net: -1 })).sub, 'Leaning bear')
  assert.equal(verdictView(side({ verdict: 'mixed', lean: null, net: 0 })).sub, 'No lean')
  const none = verdictView(side({ verdict: null, groups_voting: 2 }))
  assert.equal(none.kind, 'none')
  assert.equal(none.title, 'Not enough data')
  assert.match(none.sub, /2 of 6 groups voted/)
})

test('net, since and measured figures', () => {
  assert.equal(netText(2), '+2'); assert.equal(netText(-1), '−1'); assert.equal(netText(0), '0')
  assert.equal(sinceText(side({ since: '2026-11-20' })), 'Since 2026-11-20')
  assert.match(sinceText(side({ since: null })), /not known/)
  assert.equal(sinceText(side({ verdict: null })), 'No verdict yet')
  assert.equal(evMove(1.234), '+1.2%'); assert.equal(evMove(-0.5), '−0.5%'); assert.equal(evMove(null), '—')
  assert.equal(evShare(58.4), '58%'); assert.equal(evShare(null), '—')
})

test("an hour's call, with one decimal so 54.9% never reads as a call's 55%", () => {
  assert.deepEqual(callView({ p_up: 0.5512, call: 'up' }), { kind: 'bull', mark: '▲', word: 'Up', chance: '55.1% chance higher' })
  assert.equal(callView({ p_up: 0.44, call: 'down' }).word, 'Down')
  assert.deepEqual(callView({ p_up: 0.549, call: null }), { kind: 'neutral', mark: '–', word: 'No clear lean', chance: '54.9% chance higher' })
  assert.equal(reachedPrice(60000, -1.5), 59100)
})

test('the test result and the live record are always shown, also when there is none', () => {
  const hour = { h: 1, p_up: 0.5, call: null, close: [-1, 1] as [number, number], test: { hit: 0.5346, rule_hit: 0.5224, hit_2026: 0.5259, rule_hit_2026: 0.5234 } }
  const sides: CryptoForecast['sides'] = { btc: { hours: [hour], record: null } }
  assert.match(edgeText({ sides }), /Bitcoin 1h direction was right 53\.5% .* 52\.2% .* 52\.6% against 52\.3%/)
  assert.match(edgeText({ sides: { alts: sides.btc } }), /the alts 1h/)
  assert.match(edgeText({ sides: {} }), /No test result/)
  assert.match(recordText('Bitcoin', null), /no live 1h forecast/)
  assert.equal(recordText('Alts', { n: 40, hit_pct: 52.5, calls: 0, calls_hit_pct: null, band_pct: 80 }),
    'Alts live 1h: right 53% of 40, close inside the range 80%.')
})

test('saved briefs are named by the hour they read up to', () => {
  assert.equal(keyLabel('2026-12-01T1400'), '2026-12-01 14:00')
  assert.equal(keyLabel('2026-12-01'), '2026-12-01 daily')
})
