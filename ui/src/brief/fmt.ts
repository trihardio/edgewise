// Number and label helpers for the Brief screen. Rates from the backend are fractions (0.38 = 38%); `_pct` fields are
// already percentages.
import type { BriefTier } from '../api'
import { fmtNum, fmtPct } from '../lib/format'

type Num = number | null | undefined
const ok = (v: Num): v is number => v !== null && v !== undefined && Number.isFinite(v)

/** 0.382 -> "38%". */
export const rate = (v: Num, d = 0) => (ok(v) ? fmtNum(v * 100, d) + '%' : '—')
/** A percentage field: "+0.27%", with a real minus sign. */
export const pct = (v: Num, d = 2) => fmtPct(v, d)
export const dir = (v: Num) => (!ok(v) || v === 0 ? '' : v > 0 ? 'up' : 'dn')

/** Rupiah, compact: Rp1.23T, Rp456.7B, Rp12.3M. Signed when `sign` is set. `approx` puts the proxy mark in front. */
export function rupiah(v: Num, opts: { sign?: boolean; approx?: boolean } = {}): string {
  if (!ok(v)) return '—'
  const a = Math.abs(v)
  const body = a >= 1e12 ? `${fmtNum(a / 1e12, 2)}T` : a >= 1e9 ? `${fmtNum(a / 1e9, 1)}B` : a >= 1e6 ? `${fmtNum(a / 1e6, 1)}M` : fmtNum(a, 0)
  const sign = v < 0 ? '−' : opts.sign && v > 0 ? '+' : ''
  return `${opts.approx ? '≈ ' : ''}${sign}Rp${body}`
}

export const TIER_LABEL: Record<BriefTier | 'not liquid', string> = {
  priority: 'Priority',
  speculative: 'Measured speculative',
  wait: 'Wait for confirmation',
  defensive: 'Defensive (distribution)',
  'not liquid': 'Not liquid',
}

export const KIND_LABEL = { intraday: 'Intraday', swing: 'Swing', bagger: 'Bagger' } as const
export const COST_LABEL = { base: 'fees + 1 tick', fees_only: 'fees only', double: 'double costs' } as const

/** "Friday 20 Nov 2026" from "2026-11-20", no time zone shifts. */
export function longDate(iso: string): string {
  const d = new Date(`${iso}T00:00:00Z`)
  if (Number.isNaN(d.getTime())) return iso
  const weekday = d.toLocaleDateString('en-GB', { weekday: 'long', timeZone: 'UTC' })
  const rest = d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
  return `${weekday} ${rest}`
}

export const shortDate = (iso: string) => {
  const d = new Date(`${iso}T00:00:00Z`)
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })
}

/** The gate key in words: min_profit_factor -> "Min profit factor". */
export const gateWords = (key: string) => {
  const s = key.replace(/_/g, ' ')
  return s.charAt(0).toUpperCase() + s.slice(1)
}

export function scrollToStock(ticker: string) {
  const el = document.getElementById(`bf-${ticker}`)
  if (!el) return
  el.querySelector<HTMLButtonElement>(':scope > .bf-row-btn[aria-expanded=false]')?.click()
  const calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches
  el.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' })
}
