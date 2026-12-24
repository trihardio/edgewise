import assert from 'node:assert/strict'
import { test } from 'node:test'
import { hasWords } from '../src/lib/match.ts'

test('every typed word counts, in any order, and hyphens do not', () => {
  const name = 'IDX 52-Week High Hold Alt v3 IDX stocks 1d'
  for (const q of ['', '52 week', '52-week', 'hold idx v3', 'HIGH  hold']) assert.ok(hasWords(name, q), q)
  for (const q of ['v4', 'crypto hold', 'weekly']) assert.ok(!hasWords(name, q), q)
})
