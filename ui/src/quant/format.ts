// Number and date wording shared by the Quant groups.
import { fmtNum } from '../lib/format'

const int = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 })
const dayFmt = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
const monthFmt = new Intl.DateTimeFormat('en-GB', { month: 'short', year: '2-digit', timeZone: 'UTC' })
const compact = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 })

export const fmtInt = (v: number | null | undefined) => (v === null || v === undefined || !Number.isFinite(v) ? '—' : int.format(v))
/** Whole number with its sign: +4,305 or −24,826 (a true minus, as fmtSigned uses). */
export const fmtSignedInt = (v: number | null | undefined) =>
  v === null || v === undefined || !Number.isFinite(v) ? '—' : (v > 0 ? '+' : v < 0 ? '−' : '') + int.format(Math.abs(v))
export const fmtCompact = (v: number | null | undefined) => (v === null || v === undefined || !Number.isFinite(v) ? '—' : compact.format(v))
/** Percent without a sign, for levels (a yield, a volatility, a share). */
export const pct = (v: number | null | undefined, d = 2) => (v === null || v === undefined || !Number.isFinite(v) ? '—' : fmtNum(v, d) + '%')
/** '2026-11-17' → '17 Nov 2026'. */
export const fmtDay = (iso: string) => dayFmt.format(new Date(iso + 'T00:00:00Z'))
/** '2026-11-17' → 'Nov 26'. */
export const fmtMonth = (iso: string) => monthFmt.format(new Date(iso + 'T00:00:00Z'))
/** A choice that survives a restart. Reads and writes never throw: private windows and blocked storage return the fallback. */
export function saved<T extends string | number>(key: string, fallback: T, valid: (v: unknown) => v is T): [T, (v: T) => void] {
  let v = fallback
  try {
    const raw = JSON.parse(localStorage.getItem('ew.quant.' + key) ?? 'null') as unknown
    if (valid(raw)) v = raw
  } catch { /* fall back */ }
  return [v, (next) => { try { localStorage.setItem('ew.quant.' + key, JSON.stringify(next)) } catch { /* not saved */ } }]
}
