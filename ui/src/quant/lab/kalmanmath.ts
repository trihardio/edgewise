// Kalman filter, local linear trend, one step at a time: the browser's mirror of src/edgewise/quant/kalman.py (same
// equations, same order). ui/tests/kalmanmath.test.ts checks every row against a fixture the Python tests write, to 1e-9.
//
//   state (level, trend)   x[t] = F x[t-1] + w,  w ~ N(0, q * Qs)   F = [[1,1],[0,1]]   Qs = [[1/3,1/2],[1/2,1]]
//   observation            y[t] = level[t] + v,  v ~ N(0, r)         y = 1e4 * ln(price / first price), basis points
//
// The first two observations start the filter: level = y1, trend = y1 - y0, P = r * [[1,1],[1,2]]. No row uses a later one.

export interface KState { x0: number; x1: number; p00: number; p01: number; p11: number }

export interface Step {
  state: KState
  pred: number // level predicted from the row before
  predVar: number // its variance before the update (the sawtooth's peak)
  s: number // innovation variance, predVar + r
  v: number // innovation, y - pred
  k0: number // Kalman gain on the level
  k1: number // and on the trend
  ll: number // this row's log-likelihood
}

export interface Filtered {
  level: number[]; trend: number[]; p00: number[]; p01: number[]; p11: number[]
  pred: number[]; predVar: number[]; s: number[]; v: number[]; k0: number[]; k1: number[]
  loglik: number
  state: KState
}

export const HORIZON = 16

/** The filter after the first two observations. */
export const startState = (y0: number, y1: number, r: number): KState => ({ x0: y1, x1: y1 - y0, p00: r, p01: r, p11: 2 * r })

/** One predict + update: project the state forward, then fold in `y` weighted by the gain K. */
export function step(prev: KState, y: number, q: number, r: number): Step {
  const a0 = prev.x0 + prev.x1 // predict
  const a1 = prev.x1
  const b00 = prev.p00 + 2 * prev.p01 + prev.p11 + q / 3
  const b01 = prev.p01 + prev.p11 + q / 2
  const b11 = prev.p11 + q
  const s = b00 + r // update
  const k0 = b00 / s
  const k1 = b01 / s
  const v = y - a0
  const state: KState = {
    x0: a0 + k0 * v, x1: a1 + k1 * v,
    p00: b00 - k0 * b00, p01: b01 - k0 * b01, p11: b11 - k1 * b01,
  }
  return { state, pred: a0, predVar: b00, s, v, k0, k1, ll: -0.5 * (Math.log(2 * Math.PI * s) + (v * v) / s) }
}

/** The whole series at once (n >= 3). Rows 0 and 1 carry no innovation (NaN), as in Python. */
export function filterSeries(y: readonly number[], q: number, r: number): Filtered {
  const n = y.length
  if (n < 3) throw new Error('need at least 3 observations')
  const col = () => new Array<number>(n).fill(NaN)
  const o: Filtered = {
    level: col(), trend: col(), p00: col(), p01: col(), p11: col(),
    pred: col(), predVar: col(), s: col(), v: col(), k0: col(), k1: col(), loglik: 0, state: startState(y[0], y[1], r),
  }
  o.level[0] = y[0]; o.trend[0] = 0; o.p00[0] = r; o.p01[0] = 0; o.p11[0] = 0
  let st = startState(y[0], y[1], r)
  o.level[1] = st.x0; o.trend[1] = st.x1; o.p00[1] = st.p00; o.p01[1] = st.p01; o.p11[1] = st.p11
  let ll = 0
  for (let t = 2; t < n; t++) {
    const k = step(st, y[t], q, r)
    st = k.state
    o.level[t] = st.x0; o.trend[t] = st.x1; o.p00[t] = st.p00; o.p01[t] = st.p01; o.p11[t] = st.p11
    o.pred[t] = k.pred; o.predVar[t] = k.predVar; o.s[t] = k.s; o.v[t] = k.v; o.k0[t] = k.k0; o.k1[t] = k.k1
    ll += k.ll
  }
  o.loglik = ll
  o.state = st
  return o
}

/** `h` steps ahead from a state: the mean level and the sd of the next observation (state variance + r). */
export function forecast(st: KState, q: number, r: number, h = HORIZON): { mean: number[]; sd: number[] } {
  let { p00, p01, p11 } = st
  const mean: number[] = [], sd: number[] = []
  for (let k = 1; k <= h; k++) {
    const n00 = p00 + 2 * p01 + p11 + q / 3
    const n01 = p01 + p11 + q / 2
    p11 = p11 + q; p00 = n00; p01 = n01
    mean.push(st.x0 + k * st.x1)
    sd.push(Math.sqrt(p00 + r))
  }
  return { mean, sd }
}

/** The gain the filter settles on: the covariance recursion run until it stops moving (the Riccati fixed point). */
export function steadyGain(q: number, r: number, maxSteps = 20000): { k0: number; k1: number; predVar: number; s: number } {
  let p00 = r, p01 = r, p11 = 2 * r, out = { k0: 0, k1: 0, predVar: 0, s: 0 }
  for (let i = 0; i < maxSteps; i++) {
    const b00 = p00 + 2 * p01 + p11 + q / 3, b01 = p01 + p11 + q / 2, b11 = p11 + q
    const s = b00 + r, k0 = b00 / s, k1 = b01 / s
    const next = { k0, k1, predVar: b00, s }
    const moved = Math.abs(next.k0 - out.k0) + Math.abs(next.k1 - out.k1)
    out = next
    p00 = b00 - k0 * b00; p01 = b01 - k0 * b01; p11 = b11 - k1 * b01
    if (i > 10 && moved < 1e-15) break
  }
  return out
}

/** Basis points of log price from the window's first price p0 back to a price. */
export const toPrice = (p0: number, y: number) => p0 * Math.exp(y / 1e4)
export const toY = (p0: number, price: number) => 1e4 * Math.log(price / p0)

/** Normal density at x. */
export const normalPdf = (x: number, mu: number, sd: number) => Math.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * Math.sqrt(2 * Math.PI))
