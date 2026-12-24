// lib/store.ts with two windows of the app open: a save keeps what the other window saved, and its changes are taken over.
import assert from 'node:assert/strict'
import { test } from 'node:test'

const KEY = 'terminal.v1'
const plan = { side: 'long', entry: '1', stop: '', targets: [''], thesis: '', invalidation: '', against: '', confluence: '' }
const kept = new Map<string, string>([[KEY, JSON.stringify({ symbol: 'IDX:BBCA', extraSymbols: ['IDX:ANTM'] })]])
let heard: ((e: { key: string; newValue: string }) => void) | undefined
Object.assign(globalThis, {
  location: { hash: '' },
  localStorage: { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => { kept.set(k, v) } },
  addEventListener: (_: string, f: typeof heard) => { heard = f },
})
const { getState, setState, setPlan } = await import('../src/lib/store.ts')
const saved = () => JSON.parse(kept.get(KEY)!)
const otherWindow = (patch: object) => { kept.set(KEY, JSON.stringify({ ...saved(), ...patch })) }

test('a save writes only what changed over the other window\'s copy', () => {
  otherWindow({ extraSymbols: ['IDX:ANTM', 'IDX:BBRI'] })
  setPlan('IDX:BBCA', { entry: '9000' })
  assert.deepEqual(saved().extraSymbols, ['IDX:ANTM', 'IDX:BBRI'])
  assert.equal(saved().plans['IDX:BBCA'].entry, '9000')
})

test('the other window\'s plans arrive, but not the symbol it is looking at', () => {
  otherWindow({ symbol: 'IDX:TLKM', briefPage: 'coin', plans: { ...saved().plans, 'IDX:TLKM': plan } })
  heard!({ key: KEY, newValue: kept.get(KEY)! })
  assert.deepEqual(Object.keys(getState().plans), ['IDX:BBCA', 'IDX:TLKM'])
  assert.equal(getState().symbol, 'IDX:BBCA')
  assert.equal(getState().briefPage, 'brief')
})

test('a damaged saved copy is replaced, not kept for ever', () => {
  kept.set(KEY, '{broken')
  setState({ briefStock: 'TLKM' })
  assert.equal(saved().briefStock, 'TLKM')
})
