// The figures and words of the price forecast (Horizons.tsx), kept apart from the drawing so `node --test` can load them.
import type { HorizonRow, Horizons } from '../api'
import { fmtNum, fmtSigned, priceDecimals } from '../lib/format.ts'

/** The rows that can be drawn, nearest first as the backend sends them. */
export const usable = (h: Horizons): HorizonRow[] =>
  Number.isFinite(h.price) && (h.unit === 'bp' || h.price > 0)
    ? (h.rows ?? []).filter((r) => [r.lo80, r.lo50, r.mid, r.hi50, r.hi80].every((v) => Number.isFinite(v)))
    : []

/** Places that fit a forecast: whole numbers from 1,000 up, three digits that count for a very small coin. */
function decimals(h: Horizons): number {
  if (h.unit === 'bp') return 2
  if (h.price >= 1000) return 0
  if (h.price < 0.01) return Math.min(16, 2 - Math.floor(Math.log10(h.price)))
  return Math.min(4, priceDecimals(h.symbol, h.price))
}
export const priceText = (h: Horizons, v: number) => fmtNum(v, decimals(h)) + (h.unit === 'bp' ? '%' : '')

/** How far `v` is from today's price: percent, or basis points for a yield. */
export const move = (h: Horizons, v: number) => (h.unit === 'bp' ? (v - h.price) * 100 : (v / h.price - 1) * 100)
export const levelAt = (h: Horizons, m: number) => (h.unit === 'bp' ? h.price + m / 100 : h.price * (1 + m / 100))
export function moveText(h: Horizons, m: number): string {
  const d = h.unit === 'bp' || Math.abs(m) >= 9.95 ? 0 : 1
  const r = Number(m.toFixed(d)) || 0 // no "−0.0"
  return fmtSigned(r, r === 0 ? 0 : d) + (h.unit === 'bp' ? ' bp' : '%')
}
export const rangeText = (h: Horizons, r: HorizonRow) => `${moveText(h, move(h, r.lo80))} to ${moveText(h, move(h, r.hi80))}`

/** The chance of a rise. With no call it is the past share of rises, and only where that share beat a coin flip on later
 *  years (`base_ok`); elsewhere it is history, said quietly (`share` empty). Null: too little past to say anything. */
export function chance(r: HorizonRow): { share: string; note: string; brief: string } | null {
  const pc = (v: number) => `${fmtNum(v * 100, 0)}%`
  const both = (share: string, note: string) => ({ share, note, brief: note })
  if (r.call && r.p_up != null) return both(pc(r.p_up), r.base_up != null ? `usually ${pc(r.base_up)}` : 'forecast')
  if (r.base_up == null) return null
  return r.base_ok ? both(pc(r.base_up), 'past share') : { share: '', note: `rose ${pc(r.base_up)} of the time before`, brief: `rose ${pc(r.base_up)} before` }
}

/** How often a range made this way really held on later years; empty when it was never checked. */
export function heldText(r: HorizonRow): string {
  const v = r.record?.held80 ?? NaN
  if (!r.record?.forecasts || !Number.isFinite(v)) return ''
  const n = Math.round(v)
  return `${v % 1 === 0.5 && n % 2 ? n - 1 : n}%` // a half goes to the even number, as in the backend's own sentences
}

export interface Tag { kind: 'up' | 'dn' | ''; word: string; more: string }
export function tag(r: HorizonRow): Tag {
  const more: string[] = []
  if (r.call && r.edge) {
    more.push(r.record?.hit != null && r.record.hit_base != null
      ? `right ${fmtNum(r.record.hit, 1)}% of the time, simple guess ${fmtNum(r.record.hit_base, 1)}%` : 'passed its test')
  } else if (r.call) more.push('not proven')
  if (r.judge === 'few') more.push('too few past periods to judge')
  // held over 85% is in the Held column and the row's note, which also says when earlier years held less
  else if (!r.range_ok && !((r.record?.held80 ?? 0) > 85)) more.push((r.record?.held80 ?? 80) < 75 ? 'expect more misses' : 'simpler range as good')
  const word = !r.call ? 'No direction edge' : `${r.edge ? '' : 'Leans '}${r.call}`
  return { kind: !r.call ? '' : r.call === 'up' ? 'up' : 'dn', word: word[0].toUpperCase() + word.slice(1), more: more.join(', ') }
}

export function recordText(r: HorizonRow): string {
  const held = heldText(r)
  if (!r.record || !held) return `${r.label}: this range has no past record yet.`
  return `${r.label}: the range held ${held} of the time in ${fmtNum(r.record.forecasts, 0)} ${r.record.forecasts === 1 ? 'forecast' : 'forecasts'} since ${r.record.from.slice(0, 4)}.`
}

/** The first sentence is the verdict on the page; the rest goes behind the Info button. "U.S. stocks" is not an end. */
export function firstSentence(text: string): [string, string] {
  const m = /^([\s\S]*?[a-z0-9%)][.!?])\s+(?=[A-Z])([\s\S]+)$/.exec(text.trim())
  return m ? [m[1], m[2]] : [text.trim(), '']
}

/** The spans a group offers, in order. A span one market lacks is still there when another has it. */
export function spansOf(items: Horizons[]): { span: string; label: string }[] {
  const seen = new Map<string, { label: string; until: string }>()
  for (const r of items.flatMap(usable)) if (!seen.has(r.span)) seen.set(r.span, r)
  return [...seen].sort(([, a], [, b]) => a.until.localeCompare(b.until)).map(([span, { label }]) => ({ span, label }))
}

export function groupVerdict(items: Horizons[], span: string, label: string): string {
  const rows = items.flatMap((h) => usable(h).filter((r) => r.span === span))
  const n = rows.filter((r) => r.call && r.edge).length
  return n ? `Over ${label}, direction has a measured edge in ${n} of ${rows.length}; for the rest, read the range.`
    : `Over ${label}, none of these has a measured direction edge: read the range.`
}

/** Where a level sits on the list's shared bar, 0 to 100. Today's price is at the same place in every row; percent moves
 *  share one scale and yields share another, because a basis point and a percent do not compare. */
export function barScale(items: Horizons[], span: string): { zero: number; at: (h: Horizons, v: number) => number } {
  const reach = { pct: [0, 0], bp: [0, 0] }
  for (const h of items) for (const r of usable(h)) {
    if (r.span !== span) continue
    const e = reach[h.unit]
    e[0] = Math.max(e[0], -move(h, r.lo80))
    e[1] = Math.max(e[1], move(h, r.hi80))
  }
  const [down, up] = reach.pct[0] + reach.pct[1] > 0 ? reach.pct : reach.bp
  const zero = down + up > 0 ? (down / (down + up)) * 100 : 50
  const size = ([d, u]: number[]) => Math.min(d > 0 ? zero / d : Infinity, u > 0 ? (100 - zero) / u : Infinity)
  const k = { pct: size(reach.pct), bp: size(reach.bp) }
  return { zero, at: (h, v) => { const m = move(h, v); return m === 0 ? zero : Math.max(0, Math.min(100, zero + m * k[h.unit])) } }
}

/** The chart's height scale, 0 (bottom) to 1. When the top is over three times the bottom it is a ratio scale, or the
 *  far years would press the near ones flat. */
export function heightScale(h: Horizons, rows: HorizonRow[], closes: number[]): { log: boolean; lo: number; hi: number; at: (v: number) => number } {
  const all = [h.price, ...closes, ...rows.flatMap((r) => [r.lo80, r.hi80])]
  const lo = Math.min(...all), hi = Math.max(...all)
  const log = h.unit === 'pct' && lo > 0 && hi / lo > 3
  const f = log ? Math.log : (v: number) => v
  return { log, lo, hi, at: (v) => (hi > lo ? (f(v) - f(lo)) / (f(hi) - f(lo)) : 0.5) }
}

const RATIO_MOVES = [-99, -98, -95, -90, -80, -70, -50, -30, 0, 50, 100, 200, 400, 900, 1900, 4900, 9900, 99900]
/** Round moves for the grid lines, at least `gap` pixels apart on a plot `px` high. Always has 0, today's price. */
export function gridMoves(h: Horizons, s: ReturnType<typeof heightScale>, px: number, gap = 30): number[] {
  const lo = move(h, s.lo), hi = move(h, s.hi)
  if (!(hi > lo)) return [0]
  if (!s.log) {
    const raw = ((hi - lo) * gap) / px, mag = 10 ** Math.floor(Math.log10(raw))
    const step = [1, 2, 5, 10].map((m) => m * mag).find((v) => v >= raw)!
    const from = Math.ceil(lo / step), n = Math.floor(hi / step) - from + 1
    return Array.from({ length: n }, (_, i) => (from + i) * step)
  }
  const y = (m: number) => s.at(levelAt(h, m)) * px
  const out = [0]
  for (const side of [-1, 1]) {
    let last = y(0)
    for (const m of RATIO_MOVES.filter((v) => v * side > 0 && v >= lo && v <= hi).sort((a, b) => (a - b) * side)) {
      if (Math.abs(y(m) - last) >= gap) { out.push(m); last = y(m) }
    }
  }
  return out.sort((a, b) => a - b)
}

/** The closes to draw before today: none after the forecast's own close, and none at all when they are plainly another
 *  series (a last close over 20% from the forecast's price). */
export function pastCloses(h: Horizons, candles: { t: number; c: number }[]): { t: number; c: number }[] {
  const past = candles.filter((c) => Number.isFinite(c.c) && c.c > 0 && new Date(c.t * 1000).toISOString().slice(0, 10) <= h.as_of.slice(0, 10))
  const last = past.at(-1)
  return past.length > 1 && last && Math.abs(last.c / h.price - 1) <= 0.2 ? past : []
}
