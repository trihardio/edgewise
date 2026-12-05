import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { filterSeries, forecast, normalPdf, startState, steadyGain, step, toPrice, toY } from '../src/quant/lab/kalmanmath.ts'

// written by tests/test_kalman.py (the Python filter); null is NaN
interface Case {
  name: string; q: number; r: number; y: number[]; loglik: number
  state: { x: [number, number]; p: [number, number, number] }
  forecast: { mean: number[]; sd: number[] }
  steady: { k0: number; k1: number; pred_var: number; s: number }
  [k: string]: unknown
}
const fixture: { cases: Case[] } = JSON.parse(readFileSync(new URL('./fixtures/kalman-fixture.json', import.meta.url), 'utf8'))
const TOL = 1e-9
const near = (a: number, b: number | null, what: string) => {
  if (b === null) return assert.ok(Number.isNaN(a), `${what}: expected NaN, got ${a}`)
  assert.ok(Math.abs(a - b) <= TOL * Math.max(1, Math.abs(b)), `${what}: ${a} vs ${b}`)
}

for (const c of fixture.cases) {
  test(`kalmanmath reproduces the Python filter to 1e-9: ${c.name}`, () => {
    const f = filterSeries(c.y, c.q, c.r)
    const map: [keyof typeof f, string][] = [['level', 'level'], ['trend', 'trend'], ['p00', 'p00'], ['p01', 'p01'], ['p11', 'p11'],
      ['pred', 'pred'], ['predVar', 'pred_var'], ['s', 's'], ['v', 'v'], ['k0', 'k0'], ['k1', 'k1']]
    for (const [ours, theirs] of map) {
      const want = c[theirs] as (number | null)[]
      assert.equal((f[ours] as number[]).length, want.length)
      want.forEach((w, t) => near((f[ours] as number[])[t], w, `${c.name} ${theirs}[${t}]`))
    }
    near(f.loglik, c.loglik, 'loglik')
    near(f.state.x0, c.state.x[0], 'state x0'); near(f.state.x1, c.state.x[1], 'state x1')
    near(f.state.p00, c.state.p[0], 'state p00'); near(f.state.p01, c.state.p[1], 'state p01'); near(f.state.p11, c.state.p[2], 'state p11')
  })

  test(`kalmanmath forecast and steady-state gain match Python: ${c.name}`, () => {
    const f = filterSeries(c.y, c.q, c.r)
    const fc = forecast(f.state, c.q, c.r, 16)
    fc.mean.forEach((m, i) => near(m, c.forecast.mean[i], `mean[${i}]`))
    fc.sd.forEach((m, i) => near(m, c.forecast.sd[i], `sd[${i}]`))
    const ss = steadyGain(c.q, c.r)
    near(ss.k0, c.steady.k0, 'steady k0'); near(ss.k1, c.steady.k1, 'steady k1')
    near(ss.predVar, c.steady.pred_var, 'steady predVar'); near(ss.s, c.steady.s, 'steady s')
  })
}

test('step() continues a filtered series exactly where filterSeries stopped (the live tick path)', () => {
  const c = fixture.cases[0]
  const head = c.y.slice(0, 80), tail = c.y.slice(80)
  let st = filterSeries(head, c.q, c.r).state
  for (const y of tail) st = step(st, y, c.q, c.r).state
  const whole = filterSeries(c.y, c.q, c.r).state
  for (const k of ['x0', 'x1', 'p00', 'p01', 'p11'] as const) near(st[k], whole[k], `continued ${k}`)
})

test('rows 0 and 1 start the filter; no row looks ahead', () => {
  const c = fixture.cases[0]
  const f = filterSeries(c.y, c.q, c.r), g = filterSeries(c.y.slice(0, 70), c.q, c.r)
  assert.deepEqual(startState(c.y[0], c.y[1], c.r), { x0: c.y[1], x1: c.y[1] - c.y[0], p00: c.r, p01: c.r, p11: 2 * c.r })
  assert.ok(Number.isNaN(f.v[0]) && Number.isNaN(f.v[1]) && !Number.isNaN(f.v[2]))
  for (let t = 0; t < 70; t++) { near(f.level[t], g.level[t], `level[${t}]`); near(f.p00[t], g.p00[t], `p00[${t}]`) }
})

test('price conversions round-trip; the normal density integrates to one', () => {
  assert.ok(Math.abs(toPrice(100, toY(100, 101.234)) - 101.234) < 1e-12)
  let area = 0
  for (let x = -8; x <= 8; x += 0.001) area += normalPdf(x, 0.5, 1.3) * 0.001
  assert.ok(Math.abs(area - 1) < 1e-4)
})
