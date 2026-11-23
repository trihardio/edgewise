import assert from 'node:assert/strict'
import { test } from 'node:test'
import { applyEvent, current, finishAll, type LiveEvent, type Step } from '../src/desk/live.ts'

const run = (events: LiveEvent[]) => events.reduce<Step[]>((steps, ev, i) => applyEvent(steps, ev, 1000 + i), [])
const step = (id: string, kind: 'read' | 'crawl' = 'read', sub: string | null = null): LiveEvent =>
  ({ type: 'step', id, tool: 'x', kind, label: id, detail: '', sub })

test('a tool call starts a running step and its result closes it', () => {
  const s = run([step('a'), { type: 'step_done', id: 'a', ok: true }])
  assert.equal(s.length, 1)
  assert.equal(s[0].status, 'done')
  assert.equal(s[0].end, 1001)
})

test('a failed tool call is marked failed, and an unknown id changes nothing', () => {
  const s = run([step('a'), { type: 'step_done', id: 'zzz', ok: true }, { type: 'step_done', id: 'a', ok: false }])
  assert.equal(s[0].status, 'failed')
})

test('thinking and writing keep one running step each, and a tool call closes them', () => {
  const s = run([
    { type: 'think', sub: null }, { type: 'think', sub: null },
    { type: 'say', chars: 10, sub: null }, { type: 'say', chars: 25, sub: null },
    step('a'),
  ])
  assert.deepEqual(s.map((x) => [x.kind, x.status]), [['think', 'done'], ['say', 'done'], ['read', 'running']])
  assert.equal(s[1].detail, '25 characters')
})

test('steps run in parallel stay open, and the stage follows the latest one running', () => {
  const s = run([step('a'), step('b', 'crawl'), { type: 'step_done', id: 'b', ok: true }])
  assert.deepEqual(s.map((x) => x.status), ['running', 'done'])
  assert.equal(current(s)?.id, 'a') // b finished, a is still going
  assert.equal(current(finishAll(s, 2000))?.id, 'b') // run over: the last step that ran
  assert.equal(current([]), null)
})

test('work done by a teammate keeps its name', () => {
  assert.equal(run([step('a', 'read', 'research-technicals')])[0].sub, 'research-technicals')
})
