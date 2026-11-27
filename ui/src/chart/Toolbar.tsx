// The chart's top bar (TradingView's): menu, symbol, intervals, chart type, indicators on the left;
// snapshot, fullscreen and the shortcut sheet on the right. No alert, replay or trade buttons: nothing here sends an order.
import { Activity, Camera, ChartArea, ChartCandlestick, ChartLine, ChartSpline, Check, Keyboard, Maximize, Minimize, Search } from 'lucide-react'
import { useEffect, useState, type ReactNode } from 'react'
import type { Meta } from '../api'
import { AppMenu } from '../components/AppMenu'
import { tickerOf } from '../lib/format'
import { setState } from '../lib/store'
import { DeltaFlowDialog } from './DeltaFlowDialog'
import { BarsIcon } from './icons'
import { Menu } from './Menu'
import { CHART_TYPES, INDICATORS, prefs, setDfp, toggleIndicator, type ChartType } from './prefs'
import { chartHandle, toast } from './state'

const TYPE_ICON: Record<ChartType, ReactNode> = {
  candles: <ChartCandlestick size={18} strokeWidth={1.6} />, bars: <BarsIcon />, line: <ChartLine size={18} strokeWidth={1.6} />,
  area: <ChartArea size={18} strokeWidth={1.6} />, baseline: <ChartSpline size={18} strokeWidth={1.6} />,
}
const INLINE_TFS = 6

function Check1({ on }: { on: boolean }) {
  return <span className="mi-check" aria-hidden="true">{on && <Check size={14} strokeWidth={2} />}</span>
}

function Fullscreen() {
  const [on, setOn] = useState(!!document.fullscreenElement)
  useEffect(() => {
    const f = () => setOn(!!document.fullscreenElement)
    document.addEventListener('fullscreenchange', f)
    return () => document.removeEventListener('fullscreenchange', f)
  }, [])
  const flip = () => {
    const p = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
    p.catch((e: unknown) => toast(`Couldn't change full screen: ${e instanceof Error ? e.message : String(e)}`))
  }
  return (
    <button type="button" className="tb-btn tb-icon" aria-pressed={on} onClick={flip} aria-label="Full screen" title="Full screen">
      {on ? <Minimize size={18} strokeWidth={1.6} /> : <Maximize size={18} strokeWidth={1.6} />}
    </button>
  )
}

export function TopBar({ meta, symbol, tf }: { meta: Meta; symbol: string; tf: string }) {
  const type = prefs.use((p) => p.type)
  const volume = prefs.use((p) => p.volume)
  const inds = prefs.use((p) => p.indicators)
  const dfpOn = prefs.use((p) => p.dfp.on)
  const [dfpOpen, setDfpOpen] = useState(false)
  const tfs = meta.timeframes
  const shown = tfs.slice(0, INLINE_TFS)
  if (!shown.includes(tf) && tfs.includes(tf)) shown.push(tf)
  const more = tfs.filter((x) => !shown.includes(x))
  const active = inds.length + (volume ? 1 : 0) + (dfpOn ? 1 : 0)

  return (
    <header className="cv-top drag-bar">
      <AppMenu />
      <button type="button" className="tb-btn cv-sym" onClick={() => setState({ searchOpen: true })} title="Search symbol (⌘K)" aria-label={`Symbol ${tickerOf(symbol)}. Search another`}>
        <Search size={16} strokeWidth={1.8} aria-hidden="true" />
        <b>{tickerOf(symbol)}</b>
      </button>
      <span className="tb-sep" />
      {shown.map((x) => (
        <button key={x} type="button" className="tb-btn cv-tf num" aria-pressed={x === tf} onClick={() => setState({ tf: x })} title={`${x} bars`}>{x}</button>
      ))}
      {more.length > 0 && (
        <Menu label="More intervals" trigger={<span className="num">{more.includes(tf) ? tf : '…'}</span>}>
          {(close) => more.map((x) => (
            <button key={x} type="button" role="menuitemradio" aria-checked={x === tf} onClick={() => { setState({ tf: x }); close() }}>
              <Check1 on={x === tf} /><span className="num">{x}</span>
            </button>
          ))}
        </Menu>
      )}
      <span className="tb-sep" />
      <Menu label="Chart type" title={`Chart type: ${CHART_TYPES.find((t) => t.id === type)?.label}`} trigger={TYPE_ICON[type]}>
        {(close) => CHART_TYPES.map((t) => (
          <button key={t.id} type="button" role="menuitemradio" aria-checked={t.id === type} onClick={() => { prefs.set({ type: t.id }); close() }}>
            <Check1 on={t.id === type} />{TYPE_ICON[t.id]}{t.label}
          </button>
        ))}
      </Menu>
      <span className="tb-sep" />
      <Menu label="Indicators" title="Indicators" caret={false} trigger={<><Activity size={18} strokeWidth={1.6} aria-hidden="true" /><span className="cv-ind-label">Indicators</span>{active > 0 && <span className="cv-count num">{active}</span>}</>}>
        {(close) => (
          <>
            <button type="button" role="menuitemcheckbox" aria-checked={volume} onClick={() => prefs.set({ volume: !volume })}>
              <Check1 on={volume} />Volume
            </button>
            <hr />
            {INDICATORS.map((d) => (
              <button key={d.id} type="button" role="menuitemcheckbox" aria-checked={inds.includes(d.id)} onClick={() => toggleIndicator(d.id)}>
                <Check1 on={inds.includes(d.id)} />
                <i className="mi-swatch" style={{ background: `var(${d.color})` }} aria-hidden="true" />{d.label}
              </button>
            ))}
            <hr />
            <button type="button" role="menuitemcheckbox" aria-checked={dfpOn} onClick={() => setDfp({ on: !dfpOn })}>
              <Check1 on={dfpOn} />Delta Flow Profile
            </button>
            <button type="button" role="menuitem" onClick={() => { close(); setDfpOpen(true) }}>
              <Check1 on={false} />Delta Flow Profile settings…
            </button>
          </>
        )}
      </Menu>
      <DeltaFlowDialog open={dfpOpen} onClose={() => setDfpOpen(false)} />
      <span className="cv-grow" />
      <button type="button" className="tb-btn tb-icon" onClick={() => void chartHandle.current?.snapshot()} aria-label="Snapshot: copy the chart as an image" title="Snapshot: copy the chart as an image (⌥S)">
        <Camera size={18} strokeWidth={1.6} />
      </button>
      <Fullscreen />
      <button type="button" className="tb-btn tb-icon" onClick={() => setState({ shortcutsOpen: true })} aria-label="Keyboard shortcuts" title="Keyboard shortcuts (⌘/)">
        <Keyboard size={18} strokeWidth={1.6} />
      </button>
    </header>
  )
}
