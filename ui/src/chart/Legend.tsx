// TradingView's legend over the chart: name, timeframe and venue, the Open/Closed pill, O H L C and change,
// then the volume line and one line per indicator. It shows the bar under the crosshair, or the last bar.
import type { ReactNode } from 'react'
import type { Candle, Meta } from '../api'
import { fmtNum, fmtPct, fmtSigned, marketOf, priceDecimals, tickerOf } from '../lib/format'
import { marketOpen, useNow } from './clock'
import { INDICATORS } from './prefs'
import { venueOf } from './state'

const compact = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 })

export interface IndicatorLine { id: string; values: (number | null)[] }
/** An oscillator's legend line: its name, then each plot's value at the crosshair in that plot's colour (TradingView's order). */
export interface OscLine { id: string; label: string; parts: { color: string; values: (number | null)[] }[] }

export function Legend({ meta, symbol, tf, candles, index, volumeOn, lines, osc = [], inverted, children }: {
  meta: Meta; symbol: string; tf: string; candles: Candle[]; index: number; volumeOn: boolean
  lines: IndicatorLine[]; osc?: OscLine[]; inverted: boolean; children?: ReactNode
}) {
  const now = useNow(30_000)
  const open = marketOpen(symbol, meta.display_timezone, now)
  const bar = candles[index]
  if (!bar) return null
  const prev = candles[index - 1]
  const dec = priceDecimals(symbol, bar.c)
  const f = (v: number | null | undefined) => fmtNum(v, dec)
  const tone = bar.c >= bar.o ? 'up' : 'dn'
  const chg = prev ? bar.c - prev.c : null
  const chgPct = prev && prev.c ? (chg! / prev.c) * 100 : null
  const base = tickerOf(symbol).replace(/(USDT|USDC|BUSD|USD)$/, '')
  const crypto = base !== tickerOf(symbol)

  return (
    <div className="pc-legend num" aria-label="Values at the crosshair">
      <div className="lg-row lg-title">
        <b>{tickerOf(symbol)}</b><i aria-hidden="true">·</i><span>{tf}</span><i aria-hidden="true">·</i><span>{venueOf(symbol, meta)}</span>
        <span className="pill" data-open={open} title="Regular weekday hours. Holidays and the IDX lunch break are not accounted for.">{open ? 'Open' : 'Closed'}</span>
        {children}
      </div>
      <div className="lg-row">
        <span><i>O</i><b className={tone}>{f(bar.o)}</b></span>
        <span><i>H</i><b className={tone}>{f(bar.h)}</b></span>
        <span><i>L</i><b className={tone}>{f(bar.l)}</b></span>
        <span><i>C</i><b className={tone}>{f(bar.c)}</b></span>
        <b className={tone}>{chg === null ? '' : `${fmtSigned(chg, dec)} (${fmtPct(chgPct)})`}</b>
      </div>
      {volumeOn && (
        <div className="lg-row lg-sub"><span>Vol{crypto ? ` · ${base}` : ''}</span><b className={tone}>{marketOf(symbol) === 'forex' ? '—' : compact.format(bar.v)}</b></div>
      )}
      {lines.map(({ id, values }) => {
        const d = INDICATORS.find((x) => x.id === id)!
        const v = values[index]
        return (
          <div key={id} className="lg-row lg-sub">
            <span><i className="lg-swatch" style={{ background: `var(${d.color})` }} aria-hidden="true" />{d.label}</span><b>{v === null || v === undefined ? (candles.length < d.n ? `needs ${d.n} bars` : '—') : f(v)}</b>
          </div>
        )
      })}
      {osc.map(({ id, label, parts }) => (
        <div key={id} className="lg-row lg-sub">
          <span>{label}</span>
          {parts.map((pt, k) => { const v = pt.values[index]; return <b key={k} style={{ color: pt.color }}>{v === null || v === undefined ? '—' : fmtNum(v, id === 'rsi' ? 2 : Math.max(2, dec))}</b> })}
        </div>
      ))}
      {inverted && <div className="lg-row lg-sub"><span className="pc-tag">Inverted scale</span></div>}
    </div>
  )
}
