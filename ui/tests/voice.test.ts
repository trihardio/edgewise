import assert from 'node:assert/strict'
import { test } from 'node:test'
import { micProblem, toPcm } from '../src/lib/voice.ts'

test('samples become 16-bit little-endian, and a too loud one is held at the limit', () => {
  assert.deepEqual([...new Int16Array(toPcm(new Float32Array([0, 1, -1, 2, -2, 0.5])))], [0, 32767, -32767, 32767, -32767, 16384])
})

test('a blocked microphone says where to allow it', () => {
  assert.match(micProblem(Object.assign(new Error('Permission denied'), { name: 'NotAllowedError' })), /privacy settings/)
  assert.match(micProblem(new Error('busy')), /busy/)
})
