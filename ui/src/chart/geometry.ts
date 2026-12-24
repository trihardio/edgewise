// Bar index <-> time. Drawings are anchored to a real bar time (unix s, UTC) and a price, so they
// survive timeframe changes and the backend's sliding window. A time past the last bar (or before the
// first) is extrapolated with the typical bar length.
import type { ITimeScaleApi, Logical, Time } from 'lightweight-charts'
import type { Candle, Market } from '../api'
import { localParts } from '../lib/hours.ts' // with its extension so `node --test` (tests/geometry.test.ts) can load it
import type { Box } from './drawings'

/** Only a bar's opening time matters here, so the bars to come (withFuture) work like real ones. */
type Opens = readonly Pick<Candle, 't'>[]

/** Pane x of a bar index that may be fractional. lightweight-charts 5.3's logicalToCoordinate returns 0 for any
 *  non-integer logical, so a drawing anchored mid-bar (placed on 1h, seen on 4h) collapsed onto the pane's left edge
 *  and vanished. Bars are evenly spaced, so the whole bar's x plus the fraction of a bar's spacing is exact. */
export function xOfLogical(ts: Pick<ITimeScaleApi<Time>, 'logicalToCoordinate' | 'options'>, l: number): number | null {
  if (!Number.isFinite(l)) return null
  const i = Math.floor(l), x = ts.logicalToCoordinate(i as Logical)
  return x === null ? null : x + (l - i) * ts.options().barSpacing
}

/** A candle range after a drag of `dl` bars. An edge stops at the other edge, the body keeps its length, and neither goes
 * past the loaded bars (a start older than them stays as it is while the end is dragged). */
export function dragRange<R extends { from: number; to: number }>(c: Opens, r: R, part: 'from' | 'to' | 'body', dl: number): R {
  const at = (t: number) => Math.round(logicalOfTime(c, t)), i = at(r.from), j = at(r.to), d = Math.round(dl)
  const lo = part === 'to' ? i - j : Math.min(0, -i), hi = part === 'from' ? j - i : Math.max(0, c.length - 1 - j)
  const n = Math.max(lo, Math.min(hi, d))
  if (!n) return r
  return { ...r, ...(part === 'to' ? {} : { from: timeOfLogical(c, i + n) }), ...(part === 'from' ? {} : { to: timeOfLogical(c, j + n) }) }
}

/** Index of the last bar that opened at or before `t`; -1 when `t` is before the first bar. */
export function barAt(candles: Opens, t: number): number {
  let lo = 0, hi = candles.length - 1, ans = -1
  while (lo <= hi) { const mid = (lo + hi) >> 1; if (candles[mid].t <= t) { ans = mid; lo = mid + 1 } else hi = mid - 1 }
  return ans
}

/** The visible range once the bars changed. With the newest bar on screen it follows the new ones, like TradingView; scrolled
 * back, the same bars stay where they are, however many were added before or after them. */
export function keepView(prev: Opens, next: Opens, view: { from: number; to: number }) {
  const end = prev.length - 1, anchor = Math.max(0, Math.min(end, Math.floor(view.from)))
  const follow = view.to >= end && (next.at(-1)?.t ?? 0) > prev[end].t
  const moved = follow ? next.length - prev.length : barAt(next, prev[anchor].t) - anchor
  return { from: view.from + moved, to: view.to + moved }
}

/** Another symbol's close as known at each of the chart's bars: its last bar at or before that time, null before its first.
 * Its own times never reach the chart: they would shift every bar index the drawings and the legend use. */
export function closesAt(bars: Opens, other: readonly Pick<Candle, 't' | 'c'>[]): (number | null)[] {
  let i = -1
  return bars.map((b) => {
    while (i + 1 < other.length && other[i + 1].t <= b.t) i++
    return i < 0 ? null : other[i].c
  })
}

/** When a running bar closes (unix s): a stock's daily bar with its session, its weekly bar with Friday's, any other after its whole length,
 *  a stock's not later than its session. */
export function barClose(market: Market, open: number, secs: number): number {
  const tz = market === 'idx' ? 'Asia/Jakarta' : market === 'us' ? 'America/New_York' : null
  if (!tz) return open + secs
  if (secs < 86_400) {
    const session = barClose(market, Math.floor(open / 86_400) * 86_400, 86_400)
    return open < session ? Math.min(open + secs, session) : open + secs
  }
  const day = Math.floor(open / 86_400), toFriday = secs > 86_400 ? (11 - ((day + 3) % 7)) % 7 : 0 // day 0 (1 Jan 1970) was a Thursday
  const noon = (day + toFriday) * 86_400 + 43_200
  return noon + (16 * 60 - localParts(tz, new Date(noon * 1000)).minutes) * 60 // both close at 16:00 (lib/sessions.ts)
}

/** Typical bar length in seconds: the median of the last 50 gaps, so weekends do not skew it. */
export function barStep(c: Opens): number {
  const gaps: number[] = []
  for (let i = Math.max(1, c.length - 50); i < c.length; i++) gaps.push(c[i].t - c[i - 1].t)
  if (!gaps.length) return 3600
  gaps.sort((a, b) => a - b)
  return gaps[gaps.length >> 1] || 3600
}

/** Fractional bar index of time `t`. */
export function logicalOfTime(c: Opens, t: number, step = barStep(c)): number {
  const n = c.length
  if (!n) return NaN
  if (t >= c[n - 1].t) return n - 1 + (t - c[n - 1].t) / step
  if (t <= c[0].t) return (t - c[0].t) / step
  const i = barAt(c, t)
  return i + (t - c[i].t) / (c[i + 1].t - c[i].t)
}

/** Time of a fractional bar index. */
export function timeOfLogical(c: Opens, l: number, step = barStep(c)): number {
  const n = c.length
  if (l >= n - 1) return c[n - 1].t + (l - (n - 1)) * step
  if (l <= 0) return c[0].t + l * step
  const i = Math.floor(l)
  return c[i].t + (l - i) * (c[i + 1].t - c[i].t)
}

const DAY = 86400, FUTURE = 500 // bars to come; past them every step counts as a bar again
const LATE = 1800 // how late a feed may bring a bar
const futures = new WeakMap<Opens, Opens>()

/** The bars, then the opening times of the bars to come, so a time after the last bar sits in the same place on every
 * timeframe and stays there once its bars are real. The hours come from the bars themselves: each weekday repeats its
 * fullest whole day of the last four weeks, so a holiday, a half day or today's unfinished session is not copied. With too
 * few bars for that, a stock repeats the times it has traded at, and forex and commodities trade all day on weekdays.
 * A bar whose time has passed without it arriving (a half day, a holiday, a stock that stopped trading) is left out.
 * Crypto never closes and a weekly bar has no hours, so their bars are returned as they are.
 * shortcut: coming holidays are not known, and a clock change counts only once its bars load. Upgrade with an exchange calendar. */
export function withFuture(c: Opens, market: Market, step = barStep(c)): Opens {
  if (market === 'crypto' || c.length < 2 || step >= 7 * DAY) return c
  const made = futures.get(c)
  if (made) return made
  const end = c[c.length - 1].t, dayOf = (t: number) => Math.floor(t / DAY), allDay = market === 'forex' || market === 'commodity'
  const workday = (d: number) => (d + 3) % 7 < 5 // day 0 (1 Jan 1970) was a Thursday
  const today = dayOf(end), first = dayOf(c[0].t), days = new Map<number, number[]>()
  for (let i = c.length - 1; i >= 0 && c[i].t > end - 29 * DAY; i--) {
    const d = dayOf(c[i].t), times = days.get(d)
    if (times) times.unshift(c[i].t - d * DAY)
    else days.set(d, [c[i].t - d * DAY])
  }
  const week: number[][] = Array.from({ length: 7 }, () => []), seen = new Set<number>()
  let usual: number[] = []
  for (const [d, times] of days) { // newest first: of two equally full days the newer one is kept
    if (workday(d)) times.forEach((x) => seen.add(x))
    if (d === today || d === first) continue // may be cut short
    if (times.length > week[d % 7].length) week[d % 7] = times
    if (workday(d) && times.length > usual.length) usual = times
  }
  if (allDay && usual.length * step < 20 * 3600) usual = Array.from({ length: Math.ceil((DAY - (end % step)) / step) }, (_, i) => (end % step) + i * step)
  else if (!usual.length) usual = [...seen].sort((a, b) => a - b)
  const out = [...c], from = Math.max(end, Date.now() / 1000 - step - LATE)
  for (let d = today; out.length < c.length + FUTURE && d < today + 2 * FUTURE; d++) {
    const own = week[d % 7]
    for (const x of workday(d) && own.length < 0.7 * usual.length ? usual : own) if (d * DAY + x > from) out.push({ t: d * DAY + x } as Candle)
  }
  futures.set(c, out)
  return out
}

/** Bar replay hides bars that are already real, so its bars to come are those, then the full chart's. */
export function replayFuture(shown: Opens, all: Opens, market: Market) { futures.set(shown, withFuture(all, market)) }

/** Where the long/short box sits on these bars: its edges as times (what is saved) and as bar indexes (what is drawn). One
 * with no saved place starts at the last bar, 12 bars wide; one saved before 2026-11-29 has its width in bars (`span`). */
export function placeBox(c: Opens, market: Market, saved?: Box) {
  const step = barStep(c), bars = withFuture(c, market, step)
  const t = saved?.t ?? c[c.length - 1].t, l0 = logicalOfTime(bars, t, step)
  const l1 = saved?.end === undefined ? l0 + (saved?.span ?? 12) : logicalOfTime(bars, saved.end, step)
  return { t, end: saved?.end ?? timeOfLogical(bars, l1, step), l0, l1 }
}

/** Time of a bar index, for a box edge: the bars to come count too. */
export function boxTime(c: Opens, market: Market, l: number) {
  const step = barStep(c)
  return timeOfLogical(withFuture(c, market, step), l, step)
}

/** The box after its right edge, its entry (the left edge) or all of it was dragged by `dl` bars. Edges move by whole bars
 * and the box keeps 2 bars or more; one already narrower here (placed on a lower timeframe) keeps its own width. An edge
 * that was not dragged keeps its exact time, so moving only the price never changes the box's times. */
export function dragBox(c: Opens, market: Market, box: Box, part: 'right' | 'entry' | 'body', dl: number): { t: number; end: number } {
  const { t, end, l0, l1 } = placeBox(c, market, box), at = (l: number) => boxTime(c, market, l)
  if (part === 'body') return dl ? { t: at(l0 + dl), end: at(l1 + dl) } : { t, end }
  const by = Math.round(dl), min = Math.min(2, l1 - l0)
  if (part === 'right') {
    const right = Math.max(l0 + min, l1 + by)
    return { t, end: right === l1 || !by ? end : at(right) }
  }
  const left = Math.min(l1 - min, Math.round(l0 + dl))
  return { t: left === l0 || !by ? t : at(left), end }
}

export const roundTo = (v: number, dec: number) => Math.round(v * 10 ** dec) / 10 ** dec

/** A drawing's price: the pointer's own, cut only to 10 digits. Rounding it to the shown decimals made a line jump between
 * levels on cheap coins and stocks (0.01 on a $1.05 coin is 1% of its price; Rassam, 2026-12-20). */
export const freePrice = (v: number) => Number(v.toPrecision(10))
/** Decimals for a typed or dragged plan price: steps of about 0.01% of the price, never coarser than `shown`. */
export const planDecimals = (price: number, shown: number) =>
  (price > 0 ? Math.min(12, Math.max(shown, Math.ceil(4 - Math.log10(price)))) : shown)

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
