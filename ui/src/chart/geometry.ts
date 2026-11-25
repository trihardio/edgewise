// Bar index <-> time. Drawings are anchored to a real bar time (unix s, UTC) and a price, so they
// survive timeframe changes and the backend's sliding window. A time past the last bar (or before the
// first) is extrapolated with the typical bar length.
import type { Candle } from '../api'

/** Index of the last bar that opened at or before `t`; -1 when `t` is before the first bar. */
export function barAt(candles: Candle[], t: number): number {
  let lo = 0, hi = candles.length - 1, ans = -1
  while (lo <= hi) { const mid = (lo + hi) >> 1; if (candles[mid].t <= t) { ans = mid; lo = mid + 1 } else hi = mid - 1 }
  return ans
}

/** Typical bar length in seconds: the median of the last 50 gaps, so weekends do not skew it. */
export function barStep(c: Candle[]): number {
  const gaps: number[] = []
  for (let i = Math.max(1, c.length - 50); i < c.length; i++) gaps.push(c[i].t - c[i - 1].t)
  if (!gaps.length) return 3600
  gaps.sort((a, b) => a - b)
  return gaps[gaps.length >> 1] || 3600
}

/** Fractional bar index of time `t`. */
export function logicalOfTime(c: Candle[], t: number, step = barStep(c)): number {
  const n = c.length
  if (!n) return NaN
  if (t >= c[n - 1].t) return n - 1 + (t - c[n - 1].t) / step
  if (t <= c[0].t) return (t - c[0].t) / step
  const i = barAt(c, t)
  return i + (t - c[i].t) / (c[i + 1].t - c[i].t)
}

/** Time of a fractional bar index. */
export function timeOfLogical(c: Candle[], l: number, step = barStep(c)): number {
  const n = c.length
  if (l >= n - 1) return c[n - 1].t + (l - (n - 1)) * step
  if (l <= 0) return c[0].t + l * step
  const i = Math.floor(l)
  return c[i].t + (l - i) * (c[i + 1].t - c[i].t)
}

export const roundTo = (v: number, dec: number) => Math.round(v * 10 ** dec) / 10 ** dec

/** Average true range over the last 14 bars; null with fewer than 15 bars. */
export function atr14(c: Candle[]): number | null {
  if (c.length < 15) return null
  let sum = 0
  for (let i = c.length - 14; i < c.length; i++) {
    sum += Math.max(c[i].h - c[i].l, Math.abs(c[i].h - c[i - 1].c), Math.abs(c[i].l - c[i - 1].c))
  }
  return sum / 14
}

/** "3d 4h", "2h 15m", "45m": a span of seconds, in the two largest units. */
export function fmtSpan(secs: number): string {
  const s = Math.abs(Math.round(secs))
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60)
  if (d) return h ? `${d}d ${h}h` : `${d}d`
  if (h) return m ? `${h}h ${m}m` : `${h}h`
  return `${m}m`
}

/** Decimals a price label needs: the tick's own decimal places (25 -> 0, 2.5 -> 1, 0.25 -> 2, 0.0001 -> 4); 2 when unknown. */
export const decimalsOf = (tick: number | null) => {
  if (!tick) return 2
  for (let d = 0; d < 8; d++) if (Math.abs(tick * 10 ** d - Math.round(tick * 10 ** d)) < 1e-9) return d
  return 8
}
