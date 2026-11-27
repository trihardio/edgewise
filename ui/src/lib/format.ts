// Number, price and time formatting. One place, so every screen prints figures the same way.
import type { Market } from '../api'

const MINUS = '−' // a real minus sign, same width as the digits

export function marketOf(symbol: string): Market {
  const prefix = symbol.split(':')[0]?.toUpperCase() ?? ''
  if (prefix === 'IDX') return 'idx'
  if (['BINANCE', 'BYBIT', 'OKX', 'COINBASE', 'KRAKEN', 'SYNTH', 'DEX'].includes(prefix)) return 'crypto'
  if (prefix === 'FX' || prefix === 'TVC') return 'forex'
  if (['COMEX', 'NYMEX', 'CBOT', 'ICEUS', 'CME'].includes(prefix)) return 'commodity'
  return 'us'
}

export const tickerOf = (symbol: string) => symbol.split(':').slice(1).join(':') || symbol

/** Decimals a price needs: IDX trades in whole rupiah, small coins need more places. */
export function priceDecimals(symbol: string, price: number): number {
  const m = marketOf(symbol)
  if (m === 'idx') return 0
  if (m === 'forex') {
    const t = tickerOf(symbol).toUpperCase()
    return t === 'USDIDR' ? 0 : t === 'DXY' || t.endsWith('JPY') ? 3 : 5
  }
  const p = Math.abs(price)
  if (p >= 1000) return 1
  if (p >= 1) return 2
  if (p >= 0.01) return 4
  return 8
}

export function fmtNum(v: number | null | undefined, decimals = 2): string {
  if (v === null || v === undefined || !Number.isFinite(v)) return '—'
  const s = Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
  return v < 0 ? MINUS + s : s
}

export const fmtPrice = (symbol: string, v: number | null | undefined) =>
  v === null || v === undefined ? '—' : fmtNum(v, priceDecimals(symbol, v))

export function fmtSigned(v: number | null | undefined, decimals = 2): string {
  if (v === null || v === undefined || !Number.isFinite(v)) return '—'
  return (v > 0 ? '+' : '') + fmtNum(v, decimals)
}

export const fmtPct = (v: number | null | undefined, decimals = 2) =>
  v === null || v === undefined || !Number.isFinite(v) ? '—' : fmtSigned(v, decimals) + '%'

/** Quantity: whole units for stocks, up to 6 places for crypto, trailing zeros dropped. */
export function fmtQty(v: number | null | undefined): string {
  if (v === null || v === undefined || !Number.isFinite(v)) return '—'
  return v.toLocaleString('en-US', { maximumFractionDigits: 6 })
}

/** up / dn class for a signed value, nothing for zero or missing. */
export const tone = (v: number | null | undefined) => (!v ? '' : v > 0 ? 'up' : 'dn')

export function fmtClock(tz: string, d = new Date()): string {
  return new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hour12: false }).format(d)
}

export function tzAbbrev(tz: string, d = new Date()): string {
  const part = new Intl.DateTimeFormat('en-US', { timeZone: tz, timeZoneName: 'short' })
    .formatToParts(d)
    .find((p) => p.type === 'timeZoneName')
  return part?.value ?? tz
}

/** `t` is unix seconds (UTC). */
export function fmtDate(t: number | null | undefined, tz: string, withTime = false): string {
  if (!t) return '—'
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: tz, day: '2-digit', month: 'short', year: 'numeric',
    ...(withTime ? { hour: '2-digit', minute: '2-digit', hour12: false } : {}),
  }).format(new Date(t * 1000))
}

// Gate names as config/risk.yaml spells them → what the screen says.
export const GATE_LABELS: Record<string, string> = {
  min_trades: 'Trades',
  min_profit_factor: 'Profit factor',
  max_drawdown_pct: 'Max drawdown',
  min_expectancy_r: 'Expectancy',
  min_oos_to_is_ratio: 'OOS ÷ in-sample',
  must_survive_2x_costs: 'Survives 2× costs',
  monte_carlo_dd95_max_pct: 'Monte Carlo drawdown',
}

/** "24.0 / 25%" style: the measured value against its threshold. */
export function fmtGate(name: string, value: number | null, threshold: number | boolean | null): string {
  const unit = name.endsWith('_pct') ? '%' : name.endsWith('_r') ? 'R' : ''
  if (name === 'must_survive_2x_costs') return fmtNum(value, 2) + 'R'
  const dec = name === 'min_trades' ? 0 : name === 'max_drawdown_pct' ? 1 : 2
  const limit = typeof threshold === 'number' ? fmtNum(threshold, name === 'min_trades' ? 0 : dec === 1 ? 0 : 2) : ''
  return `${fmtNum(value, dec)} / ${limit}${unit}`
}

/** A reward:risk multiple, or a dash when it cannot be measured (stop on the wrong side). */
export const fmtR = (v: number | null | undefined, decimals = 2) =>
  v === null || v === undefined ? '\u2014' : fmtNum(v, decimals) + 'R'

export const verdictWord = (v: string) => v.toUpperCase()

/** Age as "now", "5m", "3h" or "2d"; `now` in ms. */
export const ago = (t: number, now: number) => {
  const m = Math.max(0, Math.round((now / 1000 - t) / 60))
  return m < 1 ? 'now' : m < 60 ? `${m}m` : m < 48 * 60 ? `${Math.floor(m / 60)}h` : `${Math.floor(m / 1440)}d`
}

/** A timeframe the way TradingView's interval row writes it: 1d is D, 1w is W, intraday as is. */
export const tfLabel = (tf: string) => (tf === '1d' ? 'D' : tf === '1w' ? 'W' : tf)
