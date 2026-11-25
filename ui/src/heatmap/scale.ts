// Colour buckets, legend labels, tile text sizing and number formatting for the heatmap.
// The seven colours live in heatmap.css (measured from TradingView); this file only decides which one a tile gets.
import type { Market } from '../api'
import { fmtPct } from '../lib/format'

/** -3..-1 losers (3 = strongest), 0 flat, 1..3 gainers. */
export type Bucket = -3 | -2 | -1 | 0 | 1 | 2 | 3

/**
 * TradingView's heatmap, measured 2026-11-23 (see heatmap.css): a change under 0.5% either way is "flat",
 * then three steps of equal width. TradingView picks the step width per dataset (its legend read: S&P 500 3,
 * Nasdaq-100 5, all US stocks 15, all Indonesia 2.5, crypto coins 5). Here it is fixed per market so the
 * same colour always means the same move: S&P 500 and crypto as TradingView shows them, IDX from its
 * all-Indonesia map (TradingView has no LQ45-only heatmap preset we could find).
 */
export const FLAT_HALF = 0.5
export const STEP: Record<Market, number> = { us: 3, idx: 2.5, crypto: 5, forex: 0.5, commodity: 2 }

export function bucketOf(pct: number, step: number): Bucket {
  const a = Math.abs(pct)
  if (a < FLAT_HALF) return 0
  const k = Math.min(3, Math.floor((a - FLAT_HALF) / step) + 1)
  return (pct < 0 ? -k : k) as Bucket
}

export const BUCKETS: readonly Bucket[] = [-3, -2, -1, 0, 1, 2, 3]

/** Legend labels sit at the middle of each step, as TradingView's do (S&P 500: -8 -5 -2 0 2 5 8). */
export function legendLabel(b: Bucket, step: number): string {
  if (b === 0) return '0%'
  const mid = FLAT_HALF + (Math.abs(b) - 0.5) * step
  return `${b < 0 ? '−' : ''}${+mid.toFixed(2)}%`
}

/** What a bucket covers, in words, for the legend's tooltip. */
export function legendRange(b: Bucket, step: number): string {
  if (b === 0) return `Between −${FLAT_HALF}% and +${FLAT_HALF}%`
  const lo = FLAT_HALF + (Math.abs(b) - 1) * step
  const hi = lo + step
  const sign = b < 0 ? '−' : '+'
  return Math.abs(b) === 3 ? `${sign}${+lo.toFixed(2)}% or more` : `${sign}${+lo.toFixed(2)}% to ${sign}${+hi.toFixed(2)}%`
}

// ── tile text ────────────────────────────────────────────────────────────────────────────────────
export interface TileText { fs: number; pct: boolean; label: string }

const MIN_FS = 9 // below this a label is noise: the tile stays blank, as on TradingView
const MAX_FS = 24
const CHAR = 0.62 // average glyph width as a share of font size, caps and tabular digits

/** Font size for a tile of w×h px, or null when nothing legible fits. Falls back from ticker+% to ticker only. */
export function textFit(w: number, h: number, ticker: string, change: number | null): TileText | null {
  const label = fmtPct(change, 2)
  const area = Math.sqrt(w * h) / 7 // bigger tiles get bigger type, not just whatever the width allows
  const pad = 6
  const both = Math.min((w - pad) / (CHAR * Math.max(ticker.length, label.length)), (h - pad) / 2.6, area, MAX_FS)
  if (both >= MIN_FS) return { fs: both, pct: true, label }
  const one = Math.min((w - pad) / (CHAR * ticker.length), (h - pad) / 1.4, 13)
  return one >= MIN_FS ? { fs: one, pct: false, label } : null
}

// ── figures ──────────────────────────────────────────────────────────────────────────────────────
const compact = new Intl.NumberFormat('en-US', { notation: 'compact', minimumFractionDigits: 2, maximumFractionDigits: 2 })
/** 2810000000000 -> "2.81T". */
export const fmtBig = (v: number) => compact.format(v)
