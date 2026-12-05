import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  AXES, DEFAULTS, FIT_TOTAL, along, aboveNoise, axisEnds, dot, fitFactors, jacobi, mpEdge, mulberry32, normal, pca3, synth,
} from '../src/quant/lab/pcamath.ts'

const close = (a: number, b: number, tol: number, msg?: string) => assert.ok(Math.abs(a - b) <= tol, `${msg ?? ''} ${a} vs ${b} (±${tol})`)
const sum = (a: number[]) => a.reduce((s, x) => s + x, 0)
const mul = (a: number[][], v: number[]) => a.map((r) => dot(r, v))

test('seeded generator: same seed, same stream; other seed, other stream; always in [0, 1)', () => {
  const a = mulberry32(7), b = mulberry32(7), c = mulberry32(8)
  const xs = Array.from({ length: 1000 }, () => a())
  assert.deepEqual(xs, Array.from({ length: 1000 }, () => b()))
  assert.notDeepEqual(xs.slice(0, 5), Array.from({ length: 5 }, () => c()))
  assert.ok(xs.every((x) => x >= 0 && x < 1))
  close(sum(xs) / xs.length, 0.5, 0.03, 'uniform mean')
})

test('normal draws: mean 0 and variance 1, reproducible', () => {
  const z = normal(mulberry32(3))
  const xs = Array.from({ length: 60000 }, () => z())
  const m = sum(xs) / xs.length
  close(m, 0, 0.02, 'mean')
  close(sum(xs.map((x) => (x - m) ** 2)) / xs.length, 1, 0.03, 'variance')
  const again = normal(mulberry32(3))
  assert.deepEqual(xs.slice(0, 10), Array.from({ length: 10 }, () => again()))
})

test('the factor directions are orthonormal', () => {
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) close(dot(AXES[i], AXES[j]), i === j ? 1 : 0, 1e-12)
})

test('jacobi: a 2 x 2 matrix with known eigenpairs', () => {
  const { values, vectors } = jacobi([[2, 1], [1, 2]])
  close(values[0], 3, 1e-12); close(values[1], 1, 1e-12)
  close(vectors[0][0], Math.SQRT1_2, 1e-9); close(vectors[0][1], Math.SQRT1_2, 1e-9) // (1, 1) / √2, largest entry positive
  close(Math.abs(vectors[1][0]), Math.SQRT1_2, 1e-9); close(vectors[1][0] * vectors[1][1], -0.5, 1e-9)
})

test('jacobi: a 3 x 3 built from known eigenvalues and vectors is recovered', () => {
  const lam = [5, 2, 0.5]
  const a = [0, 1, 2].map((i) => [0, 1, 2].map((j) => sum(lam.map((l, k) => l * AXES[k][i] * AXES[k][j]))))
  const { values, vectors } = jacobi(a)
  values.forEach((v, k) => close(v, lam[k], 1e-10, `value ${k}`))
  vectors.forEach((v, k) => {
    close(Math.abs(dot(v, AXES[k])), 1, 1e-10, `vector ${k}`)
    const av = mul(a, v)
    av.forEach((x, i) => close(x, values[k] * v[i], 1e-10, 'A v = λ v'))
    assert.ok(v.reduce((b, x) => (Math.abs(x) > Math.abs(b) ? x : b), 0) > 0, 'largest entry is positive')
  })
})

test('jacobi: a diagonal matrix and repeated eigenvalues', () => {
  assert.deepEqual(jacobi([[1, 0, 0], [0, 4, 0], [0, 0, 2]]).values, [4, 2, 1])
  const id = jacobi([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
  assert.deepEqual(id.values, [1, 1, 1])
})

test('the synthetic cloud is reproducible and sized by its points slider', () => {
  const a = synth(DEFAULTS), b = synth(DEFAULTS)
  assert.deepEqual(a, b)
  assert.equal(a.length, 900)
  assert.equal(synth({ ...DEFAULTS, n: 120 }).length, 120)
  assert.notDeepEqual(synth({ ...DEFAULTS, v1: 3 })[0], a[0]) // a slider moves the cloud
  assert.notDeepEqual(synth(DEFAULTS, 12)[0], a[0]) // another seed, another cloud
})

test('explained variances sum to 1, descend, and match the cloud that was drawn', () => {
  const p = pca3(synth(DEFAULTS))
  close(sum(p.explained), 1, 1e-12)
  assert.ok(p.explained[0] >= p.explained[1] && p.explained[1] >= p.explained[2])
  // theory for a big sample: covariance = Σ v_k a_k a_kᵀ + noise² I
  const v = [DEFAULTS.v1, DEFAULTS.v2, DEFAULTS.v3]
  const cov = [0, 1, 2].map((i) => [0, 1, 2].map((j) => sum(v.map((x, k) => x * AXES[k][i] * AXES[k][j])) + (i === j ? DEFAULTS.noise ** 2 : 0)))
  const want = jacobi(cov).values, total = sum(want)
  const big = pca3(synth({ ...DEFAULTS, n: 40000 }))
  big.explained.forEach((e, k) => close(e, want[k] / total, 0.01, `share ${k}`))
  close(sum(p.corrValues), 3, 1e-9) // correlation eigenvalues of 3 series add to 3
})

test('noise edge: Marchenko-Pastur, and how many eigenvalues stand above it', () => {
  close(mpEdge(25, 100), 2.25, 1e-12)
  assert.equal(aboveNoise([2.6, 0.3, 0.1], 900), 1) // edge for 3 series over 900 days is about 1.11
  assert.equal(aboveNoise([1.05, 1.0, 0.95], 900), 0)
})

test('fit to data: top three minus the noise, rescaled to the default total', () => {
  const f = fitFactors([10, 4, 2, 1, 1])
  close(f.v1 + f.v2 + f.v3, FIT_TOTAL, 0.02)
  close(f.v1 / f.v2, 9 / 3, 0.05); close(f.v2 / f.v3, 3 / 1, 0.1) // (10-1) : (4-1) : (2-1)
  close(f.noise, Math.sqrt(FIT_TOTAL / 13), 0.01) // the noise variance 1, times the same scale 3.65 / 13
  const three = fitFactors([6, 3, 1]) // nothing left over: no noise
  assert.equal(three.noise, 0)
  close(three.v1 / three.v3, 6, 0.1)
  assert.deepEqual(fitFactors([0, 0, 0, 0]), { v1: 0, v2: 0, v3: 0, noise: 0 })
})

test('colour along PC1 and the axis ends', () => {
  assert.equal(along(0, 2), 0.5)
  assert.equal(along(100, 2), 1)
  assert.equal(along(-100, 2), 0)
  assert.equal(along(5, 0), 1)
  const [lo, hi] = axisEnds([1, 1, 1], [1, 0, 0], 2)
  assert.deepEqual(lo, [-5, 1, 1]); assert.deepEqual(hi, [7, 1, 1])
})
