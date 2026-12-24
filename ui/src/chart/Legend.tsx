// TradingView's legend over the chart: name, timeframe and venue, the Open/Closed pill, O H L C and change,
// then the volume line and one line per indicator. It shows the bar under the crosshair, or the last bar.
import { Ellipsis, Eye, EyeOff, Trash2 } from 'lucide-react'
import type { ReactNode } from 'react'
import type { Candle, Meta } from '../api'
import { fmtNum, fmtPct, fmtSigned, marketOf, priceDecimals, tickerOf } from '../lib/format'
import { marketOpen, useNow } from './clock'
import { chartSettings } from './chartSettings'
import { Menu } from './Menu'
import { INDICATORS, prefs, removeIndicator, toggleIndHidden } from './prefs'
import { setUi, venueOf } from './state'

/** TradingView's settings glyph on a legend line: a hexagon with a dot. */
const SettingsGlyph = () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="1.2" aria-hidden="true">
    <path d="M9 1.8 15.2 5.4v7.2L9 16.2 2.8 12.6V5.4z" strokeLinejoin="round" /><circle cx="9" cy="9" r="2.3" />
  </svg>
)

/** One indicator's legend line. Hover (or focus) shows TradingView's bar: hide/show, settings, remove and more. */
function IndRow({ id, name, children }: { id: string; name: ReactNode; children?: ReactNode }) {
  const hidden = prefs.use((p) => p.indAllOff || p.hidden.includes(id))
  const showValues = chartSettings.use((x) => x.showIndValues)
  const settings = true
  const open = () => { if (settings) setUi({ indDialog: id }) } // its settings, like double-clicking the name in TradingView
  return (
    <div className="lg-row lg-sub lg-ind" data-hidden={hidden || undefined}>
      <span className="lg-name" onDoubleClick={open} title="Double-click for settings">{name}</span>
      {!hidden && showValues && children}
      <span className="lg-tools">
        <button type="button" aria-pressed={hidden} aria-label={hidden ? 'Show' : 'Hide'} title={hidden ? 'Show' : 'Hide'} onClick={() => toggleIndHidden(id)}>
          {hidden ? <EyeOff size={16} strokeWidth={1.5} /> : <Eye size={16} strokeWidth={1.5} />}
        </button>
        {settings && <button type="button" aria-label="Settings" title="Settings" onClick={open}><SettingsGlyph /></button>}
        <button type="button" aria-label="Remove" title="Remove" onClick={() => removeIndicator(id)}><Trash2 size={16} strokeWidth={1.5} /></button>
        <Menu label="More" caret={false} className="lg-more" trigger={<Ellipsis size={16} strokeWidth={1.5} />}>
          {(close) => (
            <>
              <button type="button" role="menuitem" onClick={() => { toggleIndHidden(id); close() }}>{hidden ? 'Show' : 'Hide'}</button>
              {settings && <button type="button" role="menuitem" onClick={() => { open(); close() }}>Settings…</button>}
              <button type="button" role="menuitem" onClick={() => { removeIndicator(id); close() }}>Remove</button>
            </>
          )}
        </Menu>
      </span>
    </div>
  )
}

const compact = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 })

export interface IndicatorLine { id: string; values: (number | null)[]; label?: string; color?: string } // label and colour from its settings
/** An oscillator's legend line: its name, then each plot's value at the crosshair in that plot's colour (TradingView's order). */
export interface OscLine { id: string; label: string; parts: { color: string; values: (number | null)[] }[] }
/** An indicator drawn over the price with no value per bar (Delta Flow, Volume Profile, SMC): its name and inputs. */
export interface OverlayLine { id: 'dfp' | 'vp' | 'smc' | 'structure'; label: string }

export function Legend({ meta, symbol, tf, candles, index, volumeOn, lines, osc = [], overlays = [], inverted, children }: {
  meta: Meta; symbol: string; tf: string; candles: Candle[]; index: number; volumeOn: boolean
  lines: IndicatorLine[]; osc?: OscLine[]; overlays?: OverlayLine[]; inverted: boolean; children?: ReactNode
}) {
  const now = useNow(30_000)
  const cs = chartSettings.use((x) => x) // the top bar's Status line settings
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
      {cs.showTitle && <div className="lg-row lg-title">
        <b>{tickerOf(symbol)}</b><i aria-hidden="true">·</i><span>{tf}</span><i aria-hidden="true">·</i><span>{venueOf(symbol, meta)}</span>
        <span className="pill" data-open={open} title="Regular hours, exchange holidays included. The IDX lunch break counts as open.">{open ? 'Open' : 'Closed'}</span>
        {children}
      </div>}
      <div className="lg-row">
        {cs.showOhlc && <>
          <span><i>O</i><b className={tone}>{f(bar.o)}</b></span>
          <span><i>H</i><b className={tone}>{f(bar.h)}</b></span>
          <span><i>L</i><b className={tone}>{f(bar.l)}</b></span>
          <span><i>C</i><b className={tone}>{f(bar.c)}</b></span>
        </>}
        {cs.showChange && <b className={tone}>{chg === null ? '' : `${fmtSigned(chg, dec)} (${fmtPct(chgPct)})`}</b>}
      </div>
      {volumeOn && cs.showVolume && (
        <IndRow id="volume" name={`Vol${crypto ? ` · ${base}` : ''}`}><b className={tone}>{marketOf(symbol) === 'forex' ? '—' : compact.format(bar.v)}</b></IndRow>
      )}
      {lines.map(({ id, values, label, color }) => {
        const d = INDICATORS.find((x) => x.id === id)!
        const v = values[index]
        return (
          <IndRow key={id} id={id} name={<><i className="lg-swatch" style={{ background: color ?? `var(${d.color})` }} aria-hidden="true" />{label ?? d.label}</>}>
            <b>{v === null || v === undefined ? (candles.length < d.n ? `needs ${d.n} bars` : '—') : f(v)}</b>
          </IndRow>
        )
      })}
      {osc.map(({ id, label, parts }) => (
        <IndRow key={id} id={id} name={label}>
          {parts.map((pt, k) => { const v = pt.values[index]; return <b key={k} style={{ color: pt.color }}>{v === null || v === undefined ? '—' : fmtNum(v, id === 'rsi' ? 2 : Math.max(2, dec))}</b> })}
        </IndRow>
      ))}
      {overlays.map(({ id, label }) => <IndRow key={id} id={id} name={label} />)}
      {inverted && <div className="lg-row lg-sub"><span className="pc-tag">Inverted scale</span></div>}
    </div>
  )
}
