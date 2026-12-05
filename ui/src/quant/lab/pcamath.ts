// Maths of the Quant → Models → PCA page, no imports so `node --test` loads it: a seeded random generator, the
// three-factor cloud the sliders draw, a Jacobi eigen solver for small symmetric matrices, and the fit of the sliders
// to the eigenvalues of a real dataset. The real-data decomposition is done by the backend (src/edgewise/quant/pca.py).

/** A seeded uniform generator on [0, 1) (mulberry32): the same seed gives the same cloud on every render. */
export function mulberry32(seed: number): () => number {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

/** Standard normal draws from a uniform generator (Box-Muller, both values of each pair used). */
export function normal(rng: () => number): () => number {
  let spare: number | null = null
  return () => {
    if (spare !== null) { const s = spare; spare = null; return s }
    const u = 1 - rng(), v = rng() // 1 - rng() is in (0, 1], so the log is finite
    const r = Math.sqrt(-2 * Math.log(u))
    spare = r * Math.sin(2 * Math.PI * v)
    return r * Math.cos(2 * Math.PI * v)
  }
}

export interface Factors { v1: number; v2: number; v3: number; noise: number; n: number }
/** The sliders' start: three factor variances, the noise's standard deviation, and the number of points. */
export const DEFAULTS: Factors = { v1: 2.1, v2: 1.1, v3: 0.45, noise: 0.25, n: 900 }
/** The three factors add to this in a fit, so a fitted cloud is as big as the default one (only the ratios shape it). */
export const FIT_TOTAL = DEFAULTS.v1 + DEFAULTS.v2 + DEFAULTS.v3

export const dot = (a: number[], b: number[]) => a.reduce((s, x, i) => s + x * b[i], 0)

// The directions the factors push the three series: one near the diagonal, then two at right angles to it
// (Gram-Schmidt on rough directions, so the cloud is long along a diagonal as in a basket of related assets).
function orthonormal(rough: number[][]): number[][] {
  const out: number[][] = []
  for (const r of rough) {
    const v = r.slice()
    for (const u of out) { const d = dot(v, u); for (let k = 0; k < 3; k++) v[k] -= d * u[k] }
    const len = Math.hypot(...v)
    out.push(v.map((x) => x / len))
  }
  return out
}
export const AXES = orthonormal([[0.6, 0.55, 0.58], [-0.109, 0.193, 0.975], [-0.865, 0.307, 0.396]])

/** `f.n` days of three series: factor k moves them along AXES[k] with variance v_k, plus round noise. */
export function synth(f: Factors, seed = 11): number[][] {
  const z = normal(mulberry32(seed))
  const sd = [Math.sqrt(Math.max(f.v1, 0)), Math.sqrt(Math.max(f.v2, 0)), Math.sqrt(Math.max(f.v3, 0))]
  const pts: number[][] = []
  for (let i = 0; i < Math.round(f.n); i++) {
    const g = [z() * sd[0], z() * sd[1], z() * sd[2]]
    pts.push([0, 1, 2].map((j) => g[0] * AXES[0][j] + g[1] * AXES[1][j] + g[2] * AXES[2][j] + f.noise * z()))
  }
  return pts
}

export function mean(pts: number[][]): number[] {
  const m = pts[0].map(() => 0)
  for (const p of pts) p.forEach((v, k) => { m[k] += v / pts.length })
  return m
}

/** Sample covariance (n - 1) of rows. */
export function covariance(pts: number[][]): number[][] {
  const m = mean(pts), d = m.length
  const c = m.map(() => m.map(() => 0))
  for (const p of pts) for (let i = 0; i < d; i++) for (let j = i; j < d; j++) c[i][j] += (p[i] - m[i]) * (p[j] - m[j]) / (pts.length - 1)
  for (let i = 0; i < d; i++) for (let j = 0; j < i; j++) c[i][j] = c[j][i]
  return c
}

/** Correlation matrix from a covariance matrix. */
export const correlation = (c: number[][]) => c.map((row, i) => row.map((v, j) => v / Math.sqrt(c[i][i] * c[j][j])))

/** Eigenvalues (descending) and eigenvectors (`vectors[k]` belongs to `values[k]`; its largest entry is positive) of a
 *  symmetric matrix, by cyclic Jacobi rotations. Fine for the 3 x 3 and small N this page needs. */
export function jacobi(m: number[][], sweeps = 60): { values: number[]; vectors: number[][] } {
  const n = m.length
  const a = m.map((r) => r.slice())
  const v: number[][] = m.map((_, i) => m.map((__, j) => (i === j ? 1 : 0)))
  for (let s = 0; s < sweeps; s++) {
    let off = 0, diag = 0
    for (let i = 0; i < n; i++) { diag += a[i][i] ** 2; for (let j = i + 1; j < n; j++) off += a[i][j] ** 2 }
    if (off <= 1e-24 * (diag + off)) break
    for (let p = 0; p < n - 1; p++) {
      for (let q = p + 1; q < n; q++) {
        if (Math.abs(a[p][q]) < 1e-300) continue
        const theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
        const t = Math.sign(theta || 1) / (Math.abs(theta) + Math.sqrt(theta * theta + 1))
        const c = 1 / Math.sqrt(t * t + 1), sn = t * c
        for (let k = 0; k < n; k++) { const x = a[k][p], y = a[k][q]; a[k][p] = c * x - sn * y; a[k][q] = sn * x + c * y }
        for (let k = 0; k < n; k++) { const x = a[p][k], y = a[q][k]; a[p][k] = c * x - sn * y; a[q][k] = sn * x + c * y }
        for (let k = 0; k < n; k++) { const x = v[k][p], y = v[k][q]; v[k][p] = c * x - sn * y; v[k][q] = sn * x + c * y }
      }
    }
  }
  const order = a.map((_, i) => i).sort((i, j) => a[j][j] - a[i][i])
  const vectors = order.map((i) => {
    const col = v.map((r) => r[i])
    const big = col.reduce((b, x) => (Math.abs(x) > Math.abs(b) ? x : b), 0)
    return big < 0 ? col.map((x) => -x) : col
  })
  return { values: order.map((i) => Math.max(a[i][i], 0)), vectors }
}

export interface Pca3 { mean: number[]; values: number[]; vectors: number[][]; explained: number[]; corrValues: number[] }

/** PCA of a cloud of 3-vectors: covariance PCA, plus the eigenvalues of its correlation matrix for the noise check. */
export function pca3(pts: number[][]): Pca3 {
  const c = covariance(pts)
  const { values, vectors } = jacobi(c)
  const total = values.reduce((s, x) => s + x, 0)
  return { mean: mean(pts), values, vectors, explained: values.map((x) => x / total), corrValues: jacobi(correlation(c)).values }
}

/** Upper edge of the Marchenko-Pastur law for the eigenvalues of an n-series correlation matrix over t days. */
export const mpEdge = (n: number, t: number) => (1 + Math.sqrt(n / t)) ** 2

/** How many correlation-matrix eigenvalues stand above the noise edge. */
export const aboveNoise = (corrValues: number[], t: number) => corrValues.filter((x) => x > mpEdge(corrValues.length, t)).length

/** The sliders for a dataset's eigenvalues (descending): the top three each minus the noise, and the noise's standard
 *  deviation, where the noise variance is the mean of the eigenvalues left over (the maximum-likelihood factor model of
 *  Tipping and Bishop, 1999). Rescaled so the three factors add to FIT_TOTAL: only the ratios are the data's. */
export function fitFactors(eig: number[]): Omit<Factors, 'n'> {
  const rest = eig.slice(3)
  const s2 = rest.length ? rest.reduce((s, x) => s + x, 0) / rest.length : 0
  const v = [0, 1, 2].map((k) => Math.max((eig[k] ?? 0) - s2, 0))
  const c = v.reduce((s, x) => s + x, 0) > 0 ? FIT_TOTAL / v.reduce((s, x) => s + x, 0) : 1
  const r = (x: number) => Math.round(x * 100) / 100
  return { v1: r(v[0] * c), v2: r(v[1] * c), v3: r(v[2] * c), noise: r(Math.sqrt(s2 * c)) }
}

/** 0..1 along the colour ramp for a PC1 score: ±3 standard deviations fill it, so one wild day does not wash it out. */
export const along = (score: number, sd: number) => Math.max(0, Math.min(1, (score / (sd || 1) + 3) / 6))

/** The two ends of a PC axis through `centre`: ± `k` standard deviations along the unit vector `v`. */
export function axisEnds(centre: number[], v: number[], sd: number, k = 3): [number[], number[]] {
  return [centre.map((c, i) => c - k * sd * v[i]), centre.map((c, i) => c + k * sd * v[i])]
}
