// The Desk's question history: saved questions and this visit's runs as one list (src/desk/asked.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { SavedRun } from '../src/api.ts'
import { byDay, dayName, rowsOf, search } from '../src/desk/asked.ts'
import type { Run } from '../src/desk/runs.ts'

const saved = (over: Partial<SavedRun>): SavedRun => ({ id: 'a', run_id: 'r1', bot: 'news', bot_name: 'News Desk', question: 'What moved BBRI?', started: 1000, status: 'done', duration_s: 60, ...over })
const run = (over: Partial<Run>): Run => ({ key: 1_000_050, bot: 'news', botName: 'News Desk', task: 'What moved BBRI?', started: 1_000_050, status: 'done', steps: [], runId: 'r1', duration: 60, ...over })

test('a question of this visit shows once, with its live state', () => {
  const rows = rowsOf([saved({ status: 'running' })], [run({ status: 'done' })])
  assert.equal(rows.length, 1)
  assert.equal(rows[0].status, 'done')
  assert.ok(rows[0].run)
})

test('the saved copy says why there is no answer', () => {
  assert.equal(rowsOf([saved({ status: 'stopped' })], [run({ status: 'error' })])[0].status, 'stopped')
  assert.equal(rowsOf([saved({ status: 'running' })], [run({ status: 'error' })])[0].status, 'error')
})

test('newest first, with runs the backend has not listed yet and older ones without a run id', () => {
  const rows = rowsOf([saved({ id: 'old', run_id: null, started: 500 }), saved({ id: 'new', run_id: 'r9', started: 900 })], [run({ runId: undefined, status: 'running' })])
  assert.deepEqual(rows.map((r) => r.id), ['1000050', 'new', 'old'])
})

test('search takes every word, in the question or the name', () => {
  const rows = rowsOf([saved({}), saved({ id: 'b', run_id: 'r2', bot_name: 'Pip', question: 'And gold?' })], [])
  assert.deepEqual(search(rows, 'news bbri').map((r) => r.id), ['a'])
  assert.deepEqual(search(rows, 'gold bbri'), [])
  assert.equal(search(rows, '  ').length, 2)
})

test('days by the calendar, not by 24 hours', () => {
  const now = new Date(2026, 11, 24, 0, 30).getTime(), at = (d: number, h: number, y = 2026) => new Date(y, 11, d, h).getTime()
  assert.equal(dayName(at(24, 0), now), 'Today')
  assert.equal(dayName(at(23, 23), now), 'Yesterday')
  assert.equal(dayName(at(20, 9), now), '20 December')
  assert.equal(dayName(at(20, 9, 2025), now), '20 December 2025')
  const rows = rowsOf([saved({ started: at(23, 23) / 1000 }), saved({ id: 'b', run_id: 'r2', started: at(23, 8) / 1000 }), saved({ id: 'c', run_id: 'r3', started: at(24, 0) / 1000 })], [])
  assert.deepEqual(byDay(rows, now).map((d) => [d.day, d.rows.length]), [['Today', 1], ['Yesterday', 2]])
})
