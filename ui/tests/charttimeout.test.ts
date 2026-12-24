// The chart's candle requests stop waiting. Without a timeout, one request a stuck API worker never answered kept the
// chart blank (no bars, no error, no Try again): every 30 s refresh shared that same pending promise (fetchCached).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { registerHooks, stripTypeScriptTypes } from 'node:module'

registerHooks({
  resolve: (spec, ctx, next) => { // the app imports without '.ts' (Vite resolves it); Node needs the extension
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  load: (url, ctx, next) => { // api.ts has a constructor parameter property, which strip-only mode refuses
    const r = next(url, ctx)
    return url.includes('/src/') && url.endsWith('.ts') ? { ...r, format: 'module', source: stripTypeScriptTypes(String(r.source), { mode: 'transform' }) } : r
  },
})
Object.assign(globalThis, { location: { hash: '' }, localStorage: { getItem: () => null, setItem: () => {} } }) // lib/store.ts reads both on import
const { loadCandles, loadOlder, slideBars } = await import('../src/chart/state.ts')
const { api } = await import('../src/api.ts')

const answer = () => new Response(JSON.stringify({ symbol: 'IDX:COMPOSITE', tf: '1h', source: 'yfinance', candles: [] }))

test('chart candle loads hand fetch a timeout signal', async () => {
  const seen: (AbortSignal | null | undefined)[] = []
  globalThis.fetch = (async (_url: string, init?: RequestInit) => { seen.push(init?.signal); return answer() }) as typeof fetch
  await loadCandles('IDX:COMPOSITE', '1h')
  await loadOlder('IDX:COMPOSITE', '1h', 1762000000)
  assert.equal(seen.length, 2)
  for (const s of seen) assert.ok(s instanceof AbortSignal, 'no signal: a stalled request keeps the chart blank')
})

test('the paper account read has a timeout too (the panel, the chart lines and the Screener buttons share it)', async () => {
  let signal: AbortSignal | null | undefined
  globalThis.fetch = (async (_url: string, init?: RequestInit) => { signal = init?.signal; return new Response('{}') }) as typeof fetch
  await api.paper()
  assert.ok(signal instanceof AbortSignal, 'no signal: a stalled read keeps the Paper panel empty')
})

test('a timed-out candle load becomes the error the chart shows with Try again', async () => {
  globalThis.fetch = (async () => { throw new DOMException('timed out', 'TimeoutError') }) as typeof fetch
  await assert.rejects(loadCandles('IDX:COMPOSITE', '1h'), /gave no answer in time/)
})

test('a refresh joins the bars held, or starts again when it no longer reaches them', () => {
  const at = (...t: number[]) => t.map((x) => ({ t: x }))
  assert.deepEqual(slideBars(at(1, 2, 3), at(3, 4)), at(1, 2, 3, 4))
  assert.deepEqual(slideBars(at(1, 2, 3), at(7, 8)), at(7, 8)) // 4 to 6 were never loaded: no hole in the middle
  assert.deepEqual(slideBars([], at(7, 8)), at(7, 8))
  assert.deepEqual(slideBars(at(1, 2), []), at(1, 2))
})
