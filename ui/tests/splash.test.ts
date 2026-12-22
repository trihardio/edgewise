// `npm test`: the startup film (src/splash/fan.ts) read as numbers, frame by frame.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { DURATION, FADE_AT, PATHS, STEPS, WORD, head, mark, point, tail, walks, word } from '../src/splash/fan.ts'

test('every path starts apart on the left and ends on the one point', () => {
  assert.equal(walks.length, PATHS)
  const first = walks.map((y) => y[0])
  assert.ok(Math.min(...first) < -0.3 && Math.max(...first) > 0.3, 'they fill the height of the window')
  for (const y of walks) {
    assert.equal(y.length, STEPS + 1)
    assert.ok(y.every((v) => Number.isFinite(v) && Math.abs(v) < 1))
    assert.ok(Math.abs(y[STEPS]) < 1e-9)
  }
})

test('the heads lead the tails, and neither turns back', () => {
  for (let i = 0; i < PATHS; i++) {
    let h = 0, t = 0
    for (let ms = 0; ms <= DURATION; ms += 10) {
      assert.ok(head(ms, i) >= h && tail(ms, i) >= t && head(ms, i) >= tail(ms, i), `path ${i} at ${ms} ms`)
      h = head(ms, i); t = tail(ms, i)
    }
    assert.equal(head(0, i), 0)
    assert.equal(tail(1800, i), 1) // the worker stops drawing paths here
  }
})

test('the mark and the whole name stand still before the fade, inside three seconds', () => {
  assert.ok(FADE_AT < DURATION && DURATION <= 3000)
  for (const ms of [FADE_AT - 100, FADE_AT, DURATION]) {
    assert.equal(mark(ms), 1)
    assert.ok(Math.abs(point(ms) - 1) < 1e-9)
    for (let i = 0; i < WORD.length; i++) assert.equal(word(ms, i), 1)
  }
  assert.equal(point(0), 0)
  assert.equal(word(0, 0), 0)
})
