import assert from 'node:assert/strict'
import { test } from 'node:test'
import { applyEvent, current, finishAll, lanes, phases, tally, type LiveEvent, type Step } from '../src/desk/live.ts'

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

// ── the run at a glance (2026-11-24) ──

test('lanes follow each teammate from waiting to done, and phases track the run', () => {
  const team = ['fundamentals', 'technicals', 'news.collector']
  let s: Step[] = []
  const at = (ev: LiveEvent, t: number) => { s = applyEvent(s, ev, t) }
  at({ type: 'step', id: 'pack', tool: 'pack', kind: 'crawl', label: 'Gathering the data pack', detail: '', sub: null }, 0)
  assert.deepEqual(phases(s, 'running', true).map((p) => p.status), ['active', 'pending', 'pending', 'pending'])
  at({ type: 'step_done', id: 'pack', ok: true }, 2)
  at({ type: 'step', id: 'a1', tool: 'Agent', kind: 'delegate', label: 'Asking a teammate', detail: 'research-fundamentals', sub: null }, 3)
  at({ type: 'step', id: 'a2', tool: 'Agent', kind: 'delegate', label: 'Asking a teammate', detail: 'news-collector', sub: null }, 3)
  at({ type: 'step', id: 'w1', tool: 'WebSearch', kind: 'search', label: 'Searching the web', detail: 'RAJA', sub: 'research-fundamentals' }, 4)
  at({ type: 'step_done', id: 'w1', ok: false }, 5)
  let l = lanes(s, 'research', team)
  assert.deepEqual(l.map((x) => [x.key, x.status]), [['research-fundamentals', 'working'], ['news-collector', 'working'], ['research-technicals', 'waiting']])
  assert.equal(l[0].tally.search, 1)
  assert.equal(tally(s).failed, 1)
  assert.equal(phases(s, 'running', true).find((p) => p.id === 'team')?.status, 'active')
  at({ type: 'step_done', id: 'a1', ok: true }, 9)
  at({ type: 'step_done', id: 'a2', ok: true }, 9)
  l = lanes(s, 'research', team)
  assert.equal(l[0].status, 'done')
  assert.equal(phases(s, 'running', true).find((p) => p.id === 'answer')?.status, 'active')
  assert.ok(phases(s, 'done', true).every((p) => p.status === 'done'))
})

test('a teammate never briefed in a finished run shows as not used', () => {
  const s = applyEvent([], { type: 'step', id: 'r', tool: 'Read', kind: 'read', label: 'r', detail: '', sub: null }, 1)
  assert.equal(lanes(s, 'research', ['tokenomics'], false)[0].status, 'unused')
  assert.equal(lanes(s, 'research', ['news.collector'])[0].name, 'news collector')
})

test('a failed run marks the phase it failed in, and a teammate briefed twice keeps one lane over the whole span', () => {
  let s: Step[] = []
  const at = (ev: LiveEvent, t: number) => { s = applyEvent(s, ev, t) }
  at({ type: 'step', id: 'a1', tool: 'Agent', kind: 'delegate', label: 'b', detail: 'research-peers', sub: null }, 10)
  at({ type: 'step_done', id: 'a1', ok: true }, 20)
  at({ type: 'step', id: 'a2', tool: 'Agent', kind: 'delegate', label: 'b', detail: 'research-peers', sub: null }, 30)
  const l = lanes(s, 'research', ['peers'])[0]
  assert.equal(l.status, 'working')
  assert.equal(l.at, 10)
  assert.equal(l.end, undefined)
  assert.deepEqual(phases(s, 'error', true).map((p) => p.status), ['done', 'failed', 'pending'])
  assert.equal(phases([], 'done', true).find((p) => p.id === 'team')?.note, 'not used')
})
