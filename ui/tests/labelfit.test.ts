// `npm test`: chart labels stay on the visible part of their box or line (chart/labelfit.ts fitX). Rassam, 2026-11-28: SMC's
// "Discount" was cut to "ount" at the pane's left edge because its zone started off screen.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { fitX } from '../src/chart/labelfit.ts'

const W = 1000

test('a centred label on a zone that starts off screen slides onto the visible part', () => {
  // zone from x = -800 to 600: its centre (-100) is off screen; a 60 px label moves to start at the pane edge + 4
  assert.equal(fitX(-100, 'center', 60, -800, 600, W), 34)
})

test('a label already on the visible part does not move', () => {
  assert.equal(fitX(300, 'center', 60, 100, 600, W), 300)
  assert.equal(fitX(110, 'left', 60, 100, 600, W), 110)
})

test('left and right aligned labels are kept inside the right edge too', () => {
  assert.equal(fitX(990, 'left', 60, 0, 1400, W), 936) // would run past the pane's right edge
  assert.equal(fitX(1300, 'right', 60, 0, 1400, W), 996)
})

test('too little of the box shows: the label is left alone and scrolls off with it', () => {
  assert.equal(fitX(-20, 'center', 60, -100, 30, W), -20)
})
