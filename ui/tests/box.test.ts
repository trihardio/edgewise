import assert from 'node:assert/strict'
import { test } from 'node:test'
import { fitBox, pullBox } from '../src/lib/box.ts'

const room = { w: 1600, h: 950, top: 80 }
const box = { x: 900, y: 200, w: 520, h: 600 }

test('a pulled edge moves alone, a corner moves two', () => {
  assert.deepEqual(pullBox(box, 'w', -100, 50, room), { x: 800, y: 200, w: 620, h: 600 })
  assert.deepEqual(pullBox(box, 'se', 60, 40, room), { x: 900, y: 200, w: 580, h: 640 })
  assert.deepEqual(pullBox(box, 'nw', 10, 20, room), { x: 910, y: 220, w: 510, h: 580 })
})

test('a pull stops at the smallest size, the window and the bar, and never pushes the far edge', () => {
  const small = pullBox(box, 'w', 900, 0, room)
  assert.equal(small.w, 340)
  assert.equal(small.x + small.w, box.x + box.w)
  assert.equal(pullBox(box, 'n', 0, -900, room).y, room.top)
  assert.equal(pullBox(box, 'e', 900, 0, room).w, 1600 - 8 - 900)
})

test('a small window shows the box smaller without losing the kept one', () => {
  const tiny = fitBox(box, { w: 500, h: 400, top: 80 })
  assert.ok(tiny.x >= 8 && tiny.x + tiny.w <= 492 && tiny.y >= 80 && tiny.y + tiny.h <= 392)
  assert.deepEqual(fitBox(box, room), box)
})
