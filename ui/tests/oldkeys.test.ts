import assert from 'node:assert/strict'
import { test } from 'node:test'
import { moveOldKeys } from '../src/lib/oldkeys.ts'

const storage = (from: Record<string, string>) => {
  const m = new Map(Object.entries(from))
  return { m, get length() { return m.size }, key: (i: number) => [...m.keys()][i] ?? null, getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => { m.set(k, v) }, removeItem: (k: string) => { m.delete(k) } }
}

test('old keys move to the new name, a newer value wins, and the rest stays', () => {
  const s = storage({ 'edgewise.a': '1', 'edgewise.b': 'old', 'lemma.b': 'new', 'terminal.v1': '{}', 'my.edgewise.x': '2' })
  moveOldKeys(s)
  assert.deepEqual(Object.fromEntries(s.m), { 'lemma.a': '1', 'lemma.b': 'new', 'terminal.v1': '{}', 'my.edgewise.x': '2' })
  moveOldKeys(s)
  assert.equal(s.m.size, 4)
})

test('a full storage keeps the old value', () => {
  const s = storage({ 'edgewise.a': '1' })
  assert.throws(() => moveOldKeys({ ...s, length: 1, setItem: () => { throw new Error('full') } }))
  assert.equal(s.m.get('edgewise.a'), '1')
})
