// tester/jobs.ts: the ids of running jobs outlive a reload of the page, and a finished single test does not touch them.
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

const kept = new Map<string, string>([['lemma.tester.jobs', JSON.stringify({ tune: { 'strategies/a.yaml': 't1' }, batch: { idx: 'b1' } })]])
const store = { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => { kept.set(k, v) } }
Object.assign(globalThis, { location: { hash: '' }, localStorage: store, sessionStorage: store })

test('tune and batch ids come back after a reload and are saved with every change', async () => {
  const { getJobs, setJobs } = await import('../src/tester/jobs.ts')
  assert.deepEqual([getJobs().tune, getJobs().batch, getJobs().run], [{ 'strategies/a.yaml': 't1' }, { idx: 'b1' }, null])
  setJobs({ batch: { ...getJobs().batch, us: 'b2' } })
  setJobs({ run: { spec: 'strategies/a.yaml', name: 'A', started: 1, error: null } })
  assert.deepEqual(JSON.parse(kept.get('lemma.tester.jobs')!), { tune: { 'strategies/a.yaml': 't1' }, batch: { idx: 'b1', us: 'b2' } })
})
