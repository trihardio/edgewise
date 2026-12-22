import assert from 'node:assert/strict'
import { test } from 'node:test'
import { PROP_OF, PROPS } from '../src/desk/props.ts'
import { PALETTE, SPRITES } from '../src/desk/sprites.ts'

test('every prop grid is 16 columns wide and drawn in palette letters only', () => {
  for (const [name, rows] of Object.entries(PROPS)) {
    for (const [y, row] of rows.entries()) {
      assert.equal(row.length, 16, `${name} row ${y}`)
      for (const ch of row) assert.ok(ch === '.' || ch in PALETTE, `${name} row ${y}: ${ch}`)
    }
  }
  for (const name of Object.values(PROP_OF)) assert.ok(PROPS[name], name)
})

test('every bot sprite is 32 by 32 in palette letters, Theo and the World Desk included', () => {
  assert.ok(SPRITES.lemma && SPRITES.world)
  for (const [name, rows] of Object.entries(SPRITES)) {
    assert.equal(rows.length, 32, name)
    for (const row of rows) {
      assert.equal(row.length, 32, name)
      for (const ch of row) assert.ok(ch === '.' || ch in PALETTE, `${name}: ${ch}`)
    }
  }
})
