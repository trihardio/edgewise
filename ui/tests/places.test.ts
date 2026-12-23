import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { isScreen, openMark, placeAsked, PLACES, STOPS, tourAsked, wayTo } from '../src/tour/places.ts'

test('a question about where something is finds it, however it is asked', () => {
  const asks: [string, string][] = [["where's the world week?", 'brief-world'], ['Where is the World Week', 'brief-world'], ['hey pip can you open the worldweek for me', 'brief-world'], ['how do I find the economic calendar', 'world-calendar'],
    ['show me the backtest', 'tester'], ['di mana kalender? no, where is the calendar', ''], ['buka crypto brief', 'brief-crypto'], ['where can I see my alerts', 'chart-side'], ['take me to the heat map', 'quant-overview'], ['open brief', 'brief'], ['where do i see how much to buy', 'plan-answer']]
  for (const [q, id] of asks) assert.equal(placeAsked(q)?.id ?? '', id, q)
})

test('a question about the market still goes to the bot', () => {
  for (const q of ['where is gold going?', 'Where could gold trade in a year', 'show me BBRI', 'is the risk high?', 'what is open interest on BTC', 'find me a good stock to buy', 'where will bitcoin be next week', 'where', '']) assert.equal(placeAsked(q), null, q)
})

test('asking for the tour, and the mark that opens a place', () => {
  for (const q of ['show me around', 'start the tour', 'how do I use this app', "I'm new here", 'take me on a tour']) assert.ok(tourAsked(q), q)
  for (const q of ['is there new news on BBRI', 'how do I use leverage']) assert.ok(!tourAsked(q), q)
  assert.deepEqual([openMark('It is there. [open:brief-world]').text, openMark('It is there. [open:brief-world]').place?.id], ['It is there.', 'brief-world'])
  assert.equal(openMark('[open:nowhere] x').place, null)
})

test('ids are unique, each screen leads its own group, and Pip is told about every place', () => {
  assert.equal(new Set(PLACES.map((p) => p.id)).size, PLACES.length)
  const views = PLACES.map((p) => p.view).filter((v, i, all) => v !== all[i - 1])
  assert.equal(new Set(views).size, views.length) // no screen is split in two
  assert.equal(STOPS.filter(isScreen).length, 13)
  assert.equal(wayTo(PLACES.find((p) => p.id === 'brief-world')!), 'Press Brief in the bar at the top, then World.')
  const prompt = readFileSync(new URL('../../agents/lemma/prompt.md', import.meta.url), 'utf8')
  for (const p of PLACES) assert.ok(prompt.includes('`' + p.id + '`'), `${p.id} is missing from Pip's prompt`)
})
