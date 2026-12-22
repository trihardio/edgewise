// The startup film as numbers (D-216): many price paths run in from the left, close in on one point, and that point
// becomes the mark beside the name. It is what a lemma does for a proof, drawn with random walks. Pure functions of
// time, so the worker can draw any frame and the test can read it.
export const PATHS = 140
export const STEPS = 96 // points along one path
export const DURATION = 2400
export const FADE_AT = 2050 // the whole splash fades to the app from here
export const WORD = 'Lemma'

const clamp = (v: number) => Math.max(0, Math.min(1, v))
const out = (v: number) => 1 - (1 - v) ** 4
const inOut = (v: number) => (v < 0.5 ? 8 * v ** 4 : 1 - (-2 * v + 2) ** 4 / 2)
const span = (ms: number, from: number, to: number) => clamp((ms - from) / (to - from))

/** How far path `i` has run toward the point, 0 to 1, and how far its tail has followed. Each sets off in its own time. */
const LATE = Array.from({ length: PATHS }, (_, i) => ((i * 61) % PATHS) / PATHS * 260)
export const head = (ms: number, i: number) => inOut(span(ms, LATE[i], LATE[i] + 960))
export const tail = (ms: number, i: number) => inOut(span(ms, 700 + LATE[i], 1500 + LATE[i]))
/** The point: 0 before the first path lands, a little past 1 as they arrive, then 1. */
export const point = (ms: number) => { const u = span(ms, 780, 1300); return u === 0 ? 0 : 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2 }
/** The mark's three strokes and the name, each 0 to 1. */
export const mark = (ms: number) => out(span(ms, 1050, 1700))
export const word = (ms: number, letter: number) => out(span(ms, 980 + letter * 55, 1560 + letter * 55))

function mulberry(seed: number) {
  return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}

/** Each path's height at each step, in units of the stage's height from the point: wide on the left, 0 at the point. */
export const walks: Float32Array[] = (() => {
  const rand = mulberry(20261222)
  return Array.from({ length: PATHS }, (_, i) => {
    const y = new Float32Array(STEPS + 1), lane = ((i + 0.5) / PATHS) * 2 - 1
    let w = 0
    for (let k = 0; k <= STEPS; k++) {
      w += (rand() + rand() + rand() - 1.5) * 0.085 // close to normal: a price's steps
      y[k] = (lane * Math.abs(lane) ** 0.4 * 0.46 + w * 0.3) * (1 - k / STEPS) ** 1.55
    }
    return y
  })
})()
