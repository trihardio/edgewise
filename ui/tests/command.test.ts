import assert from 'node:assert/strict'
import { test } from 'node:test'
import { CODES, parseCommand } from '../src/lib/command.ts'

const screens = [{ view: 'chart', label: 'Chart' }, { view: 'tests', label: 'Strategy tester' }, { view: 'plan', label: 'Trade plan' }, { view: 'screener', label: 'Screener' }] as const
const parse = (t: string) => parseCommand(t, [...screens])

test('every screen has its own code', () => {
  assert.equal(new Set(Object.values(CODES)).size, Object.keys(CODES).length) // the type already demands every screen
})
test('a code or the start of a name opens a screen', () => {
  assert.deepEqual(parse('bt').go, ['tests'])
  assert.deepEqual(parse('scr').go, ['screener'])
  assert.deepEqual(parse('stra').go, ['tests'])
})
test('a ticker, alone or with a screen', () => {
  assert.deepEqual([parse('bbri').ticker, parse('bbri').view], ['BBRI', null])
  assert.deepEqual([parse('BBRI plan').ticker, parse('BBRI plan').view, parse('BBRI plan').ask], ['BBRI', 'plan', null])
})
test('a sentence goes to Theo, and a screen that ignores the symbol does not swallow two words', () => {
  assert.equal(parse('is bitcoin going up').asking, true)
  assert.equal(parse('why?').asking, true)
  assert.deepEqual([parse('fed news').ticker, parse('fed news').ask], [null, 'fed news'])
})
