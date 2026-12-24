// Pure maths for the Chart screen's symbol details panel (components/SymbolDetails.tsx): performance tiles,
// seasonal lines, the technical rating, volume against its 30-day average, and number formatting. Daily bars in,
// plain data out, so `npm test` covers it without a browser. Candle `t` is unix seconds.
import type { Candle } from '../api'
import { emaSeries, macd, rsi, smaSeries } from '../chart/oscillators.ts'

const DAY = 86_400

/** Close of the last bar at or before `t`; null when the series starts later (the period is not covered). */
function closeAt(c: Candle[], t: number): number | null {
  let lo = 0
  let hi = c.length - 1
  let at = -1
  while (lo <= hi) {
    const mid = (lo + hi) >> 1
    if (c[mid].t <= t) { at = mid; lo = mid + 1 } else hi = mid - 1
  }
  return at < 0 ? null : c[at].c
}

// ── performance ───────────────────────────────────────────────────────────────────────────────
export const PERF_KEYS = ['1W', '1M', '3M', '6M', 'YTD', '1Y'] as const
export type PerfKey = (typeof PERF_KEYS)[number]

/** Return in % over each period, measured from the close at (or just before) the date that far back from the last bar;
 *  YTD from the last close of the previous year. null when the bars do not reach back that far (nothing is guessed). */
export function performance(c: Candle[]): { key: PerfKey; ret: number | null }[] {
  if (!c.length) return PERF_KEYS.map((key) => ({ key, ret: null }))
  const last = c[c.length - 1]
  const d = new Date(last.t * 1000)
  const back = (months: number) => { // a month before 31 December is 30 November, not 1 December
    const y = d.getUTCFullYear(), m = d.getUTCMonth() - months
    return Date.UTC(y, m, Math.min(d.getUTCDate(), new Date(Date.UTC(y, m + 1, 0)).getUTCDate())) / 1000
  }
  const target: Record<PerfKey, number> = {
    '1W': last.t - 7 * DAY, '1M': back(1), '3M': back(3), '6M': back(6),
    YTD: Date.UTC(d.getUTCFullYear(), 0, 1) / 1000 - 1, '1Y': back(12),
  }
  return PERF_KEYS.map((key) => {
    const base = closeAt(c, target[key])
    return { key, ret: base && base > 0 ? (last.c / base - 1) * 100 : null }
  })
}

// ── seasonals ─────────────────────────────────────────────────────────────────────────────────
export interface SeasonLine { year: number; points: [number, number][] } // [day of year, % since the previous year's last close]

/** Day of year (1-366) with a leap year's days after 28 Feb moved back one, so 1 March is day 60 in every year and the
 *  years' lines sit on top of each other. */
export function seasonDay(tSec: number): number {
  const d = new Date(tSec * 1000)
  const doy = Math.floor((Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 1)) / (DAY * 1000)) + 1
  const y = d.getUTCFullYear()
  const leap = (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0
  return leap && d.getUTCMonth() >= 2 ? doy - 1 : doy
}

/** The last `years` calendar years (this year included), each as the cumulative return since the previous year's last
 *  close, by day of year. A year with no earlier close in the data starts from its own first close. Oldest year first. */
export function seasonals(c: Candle[], years = 3): SeasonLine[] {
  if (!c.length) return []
  const cur = new Date(c[c.length - 1].t * 1000).getUTCFullYear()
  const out: SeasonLine[] = []
  for (let y = cur - years + 1; y <= cur; y++) {
    const from = Date.UTC(y, 0, 1) / 1000
    const bars = c.filter((b) => b.t >= from && b.t < Date.UTC(y + 1, 0, 1) / 1000)
    if (bars.length < 5) continue
    const base = closeAt(c, from - 1) ?? bars[0].c
    if (!(base > 0)) continue
    const pts = new Map<number, number>()
    for (const b of bars) pts.set(seasonDay(b.t), (b.c / base - 1) * 100) // two bars on one day: the later one wins
    out.push({ year: y, points: [...pts.entries()].sort((a, b) => a[0] - b[0]) })
  }
  return out
}

/** A line's value on `day`: its last point at or before the day, null before its first point or after its last. */
export function seasonValueAt(line: SeasonLine, day: number): number | null {
  const pts = line.points
  if (!pts.length || day < pts[0][0] || day > pts[pts.length - 1][0] + 3) return null
  let v: number | null = null
  for (const [d, p] of pts) { if (d <= day) v = p; else break }
  return v
}

// ── technical rating ──────────────────────────────────────────────────────────────────────────
// The rule set, modelled on TradingView's Technical Ratings and computed from the app's own indicators on daily bars.
// Every indicator casts one vote: +1 buy, 0 neutral, -1 sell. A group's score = (buys - sells) / votes, from -1 to +1.
//   Moving averages (12 votes): close above the SMA or EMA of 10, 20, 30, 50, 100, 200 = buy, below = sell
//     (an average with too few bars to exist casts no vote).
//   Oscillators (4 votes): RSI(14) under 30 and rising = buy, over 70 and falling = sell, else neutral.
//     MACD(12,26,9): line above its signal = buy, below = sell.
//     Stochastic(14,3,3): %K under 20 and above %D = buy, over 80 and under %D = sell, else neutral.
//     Momentum(10): rising against the previous bar = buy, falling = sell.
//   Summary: all votes together. Score over 0.5 = Strong buy, over 0.1 = Buy, down to -0.1 = Neutral, down to -0.5 = Sell,
//   below that Strong sell (TradingView's own cut-offs). It is a count of simple rules, not a forecast.
export type RatingLabel = 'Strong sell' | 'Sell' | 'Neutral' | 'Buy' | 'Strong buy'
export interface Vote { name: string; vote: -1 | 0 | 1 }
export interface Group { votes: Vote[]; buy: number; neutral: number; sell: number; score: number; label: RatingLabel }
export interface Technicals { ma: Group; osc: Group; all: Group }

export const ratingOf = (score: number): RatingLabel =>
  score > 0.5 ? 'Strong buy' : score > 0.1 ? 'Buy' : score >= -0.1 ? 'Neutral' : score >= -0.5 ? 'Sell' : 'Strong sell'

function group(votes: Vote[]): Group {
  const buy = votes.filter((v) => v.vote > 0).length
  const sell = votes.filter((v) => v.vote < 0).length
  const score = votes.length ? (buy - sell) / votes.length : 0
  return { votes, buy, sell, neutral: votes.length - buy - sell, score, label: ratingOf(score) }
}

const sign = (x: number): -1 | 0 | 1 => (x > 0 ? 1 : x < 0 ? -1 : 0)

export function technicals(c: Candle[]): Technicals | null {
  if (c.length < 30) return null
  const n = c.length - 1
  const close = c.map((b) => b.c)
  const last = close[n]
  const ma: Vote[] = []
  for (const len of [10, 20, 30, 50, 100, 200]) {
    const s = smaSeries(close, len)[n]
    const e = emaSeries(close, len)[n]
    if (s != null) ma.push({ name: `SMA ${len}`, vote: sign(last - s) })
    if (e != null) ma.push({ name: `EMA ${len}`, vote: sign(last - e) })
  }
  const osc: Vote[] = []
  const r = rsi(close, 14)
  if (r[n] != null && r[n - 1] != null) {
    osc.push({ name: 'RSI 14', vote: r[n]! < 30 && r[n]! > r[n - 1]! ? 1 : r[n]! > 70 && r[n]! < r[n - 1]! ? -1 : 0 })
  }
  const m = macd(close)
  if (m.macd[n] != null && m.signal[n] != null) osc.push({ name: 'MACD 12 26 9', vote: sign(m.macd[n]! - m.signal[n]!) })
  const raw = c.map((_, i) => {
    if (i < 13) return null
    const win = c.slice(i - 13, i + 1)
    const hh = Math.max(...win.map((b) => b.h))
    const ll = Math.min(...win.map((b) => b.l))
    return hh > ll ? ((c[i].c - ll) / (hh - ll)) * 100 : null
  })
  const k = smaSeries(raw, 3)
  const d = smaSeries(k, 3)
  if (k[n] != null && d[n] != null) {
    osc.push({ name: 'Stochastic 14 3 3', vote: k[n]! < 20 && k[n]! > d[n]! ? 1 : k[n]! > 80 && k[n]! < d[n]! ? -1 : 0 })
  }
  if (n >= 11) osc.push({ name: 'Momentum 10', vote: sign((close[n] - close[n - 10]) - (close[n - 1] - close[n - 11])) })
  return { ma: group(ma), osc: group(osc), all: group([...ma, ...osc]) }
}

// ── volume ────────────────────────────────────────────────────────────────────────────────────
/** The last bar's volume against the average of the `n` bars before it (TradingView's "Avg Volume (30D)" is the same
 *  idea). `share` = volume / (volume + average): the split bar's left part. null when the feed carries no volume (forex). */
export function volumeVsAvg(c: Candle[], n = 30): { vol: number; avg: number; share: number } | null {
  if (c.length < 2) return null
  const vol = c[c.length - 1].v
  const prev = c.slice(Math.max(0, c.length - 1 - n), c.length - 1)
  const avg = prev.reduce((s, b) => s + b.v, 0) / prev.length
  if (!(avg > 0) || !(vol >= 0)) return null
  return { vol, avg, share: vol + avg > 0 ? vol / (vol + avg) : 0.5 }
}

// ── formatting ────────────────────────────────────────────────────────────────────────────────
/** Index of the first character that differs between the old and new price text: that digit and the ones after it are
 *  what TradingView colours on an update. No old text, or no change: nothing to colour (index = length). */
export function changedFrom(prev: string | null, next: string): number {
  if (prev == null || prev === next) return next.length
  let i = 0
  while (i < next.length && i < prev.length && prev[i] === next[i]) i++
  return i
}

const UNITS: [number, string][] = [[1e12, 'T'], [1e9, 'B'], [1e6, 'M'], [1e3, 'K']]
/** 52.36 T, 1.24 B, 950.90 M, 12.30 K; under a thousand with up to 2 decimals. null: "—". */
export function fmtBig(v: number | null | undefined, digits = 2): string {
  if (v == null || !Number.isFinite(v)) return '—'
  const a = Math.abs(v)
  for (const [size, u] of UNITS) if (a >= size) return `${(v / size).toFixed(digits)} ${u}`
  return v.toLocaleString('en-US', { maximumFractionDigits: 2 })
}

/** "Oct '25" from an ISO date: the label under an EPS dot. */
export function epsLabel(iso: string): string {
  const mon = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][Number(iso.slice(5, 7)) - 1] ?? ''
  return `${mon} '${iso.slice(2, 4)}`
}
