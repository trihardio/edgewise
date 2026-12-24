// desk/runs.ts after a reload: a run goes back to the screen that asked for it, by its tag, and its answer is still saved.
import assert from 'node:assert/strict'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { test } from 'node:test'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  load: (url, ctx, next) => {
    const r = next(url, ctx)
    return url.includes('/src/') && url.endsWith('.ts') ? { ...r, format: 'module', source: stripTypeScriptTypes(String(r.source), { mode: 'transform' }) } : r
  },
})
const kept = new Map<string, string>([['lemma.run-tags', JSON.stringify({ abc: 'stock:BBRI:2026-12-23' })]])
Object.assign(globalThis, { location: { hash: '' }, localStorage: { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => { kept.set(k, v) } } })
const { api } = await import('../src/api.ts')
const { fmtDuration, getDesk, resumeRuns, startRun } = await import('../src/desk/runs.ts')
const { liveRun, savedAnswer } = await import('../src/brief/analyst.ts')
type Bot = Parameters<typeof startRun>[0]

test('a resumed run is the stock card\'s again, and its answer is saved', async () => {
  let land = () => {}
  api.liveRuns = async () => ({ runs: [{ key: 'abc', bot: 'research', bot_name: 'Research Analyst', task: 'Analyse BBRI', started: 1000 }] })
  api.followRun = (_, on) => new Promise((ok) => { land = () => { on({ type: 'result', ok: true, result: 'Buy it', duration_s: 3, t: 2_000_000 } as Parameters<typeof on>[0]); ok() } })
  await resumeRuns()
  assert.equal(liveRun(getDesk().runs, 'BBRI')?.status, 'running')
  assert.equal(savedAnswer('BBRI'), null)
  land()
  assert.deepEqual(savedAnswer('BBRI'), { result: 'Buy it', finished: 2_000_000, duration: 3, as_of: '2026-12-23', task: 'Analyse BBRI' })
})

test('a run time never shows sixty seconds', () => {
  assert.deepEqual([59.4, 59.8, 119.9, 479.8, 736.2].map(fmtDuration), ['59s', '1m 00s', '2m 00s', '8m 00s', '12m 16s'])
})

test('a running run is never dropped from the list, and its tag is kept for a reload', () => {
  api.runBotStream = (id, _task, on) => new Promise(() => { on({ type: 'live', key: `k-${id}` } as Parameters<typeof on>[0]) })
  for (let i = 0; i < 8; i++) startRun({ id: `b${i}`, name: 'Bot' } as Bot, `task ${i}`, `t${i}`)
  assert.equal(getDesk().runs.filter((r) => r.status === 'running').length, 8)
  assert.equal(getDesk().runs.some((r) => r.status === 'done'), false) // the finished one made room
  assert.equal(JSON.parse(kept.get('lemma.run-tags')!)['k-b0'], 't0')
})
