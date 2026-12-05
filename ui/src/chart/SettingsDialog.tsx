// The chart settings dialog (TradingView's hexagon): Symbol, Status line, Scales and Canvas. Every change shows at once;
// Cancel puts back what was there when the dialog opened.
import { RotateCcw, X } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { chartSettings, resolved, setChartSettings, SETTINGS_DEFAULTS, type ChartSettings } from './chartSettings'
import { Dialog } from './Dialog'
import { createStore } from './mini'

export const settingsUi = createStore<{ open: boolean }>({ open: false })
export const openChartSettings = () => settingsUi.set({ open: true })

type Tab = 'symbol' | 'status' | 'scales' | 'canvas'
const TABS: { id: Tab; label: string }[] = [{ id: 'symbol', label: 'Symbol' }, { id: 'status', label: 'Status line' }, { id: 'scales', label: 'Scales' }, { id: 'canvas', label: 'Canvas' }]
type Bool = { [K in keyof ChartSettings]: ChartSettings[K] extends boolean ? K : never }[keyof ChartSettings]
type Color = { [K in keyof ChartSettings]: ChartSettings[K] extends string ? K : never }[keyof ChartSettings]

const HEX = /^#[0-9a-f]{6}$/i
function Swatch({ k, label, fallback }: { k: Color; label: string; fallback: string }) {
  const v = chartSettings.use((s) => s[k])
  const shown = v || (HEX.test(fallback) ? fallback : '#808080') // a theme value like rgb(… / 0.06) can't seed <input type=color>
  return <input type="color" className="cs-color" aria-label={label} title={v ? label : `${label}: theme default`} value={shown} onChange={(e) => setChartSettings({ [k]: e.target.value })} />
}

function Check({ k, label, bare }: { k: Bool; label: string; bare?: boolean }) {
  const v = chartSettings.use((s) => s[k])
  return <label className="dfp-check"><input type="checkbox" aria-label={bare ? label : undefined} checked={v} onChange={(e) => setChartSettings({ [k]: e.target.checked })} />{!bare && label}</label>
}

function Row({ label, children }: { label: string; children: ReactNode }) {
  return <div className="dw-row"><span className="dw-lbl">{label}</span><div className="dw-ctl">{children}</div></div>
}

export function ChartSettingsDialog() {
  const open = settingsUi.use((s) => s.open)
  const [tab, setTab] = useState<Tab>('symbol')
  const orig = useRef<ChartSettings | null>(null)
  useEffect(() => { if (open) orig.current = chartSettings.get() }, [open])
  const s = chartSettings.use((x) => x)
  const c = resolved(s)
  const close = () => settingsUi.set({ open: false })
  const cancel = () => { if (orig.current) chartSettings.set(orig.current); close() }

  return (
    <Dialog open={open} onClose={cancel} label="Chart settings" className="dw-dlg cs-dlg">
      <div className="cs-box">
        <header className="dw-head"><h2 className="dw-title">Settings</h2>
          <button type="button" className="tb-btn dw-hbtn dw-close" onClick={cancel} aria-label="Close"><X size={18} strokeWidth={1.6} /></button>
        </header>
        <div className="dw-tabs" role="tablist" aria-label="Settings sections">
          {TABS.map((t) => <button key={t.id} type="button" role="tab" aria-selected={tab === t.id} className={'tb-btn' + (tab === t.id ? ' cs-tab-on' : '')} onClick={() => setTab(t.id)}>{t.label}</button>)}
        </div>
        <div className="dw-panel" role="tabpanel">
          {tab === 'symbol' && (
            <>
              <Row label="Body"><Check k="body" label="Show body" bare /><Swatch k="bodyUp" label="Body up" fallback={c.bodyUp} /><Swatch k="bodyDown" label="Body down" fallback={c.bodyDown} /></Row>
              <Row label="Borders"><Check k="borders" label="Show borders" bare /><Swatch k="borderUp" label="Border up" fallback={c.borderUp} /><Swatch k="borderDown" label="Border down" fallback={c.borderDown} /></Row>
              <Row label="Wick"><Check k="wick" label="Show wick" bare /><Swatch k="wickUp" label="Wick up" fallback={c.wickUp} /><Swatch k="wickDown" label="Wick down" fallback={c.wickDown} /></Row>
              <p className="mute dfp-note">Candles use all three; bars use the body colours. Line, area and baseline keep the theme.</p>
            </>
          )}
          {tab === 'status' && (
            <>
              <Check k="showTitle" label="Symbol title" />
              <Check k="showOhlc" label="Open, high, low, close values" />
              <Check k="showChange" label="Bar change values" />
              <Check k="showVolume" label="Volume" />
              <Check k="showIndValues" label="Indicator values" />
            </>
          )}
          {tab === 'scales' && (
            <>
              <Check k="lastPrice" label="Symbol last price label" />
              <Check k="countdown" label="Countdown to bar close" />
            </>
          )}
          {tab === 'canvas' && (
            <>
              <Row label="Background"><Swatch k="background" label="Background" fallback={c.background} /></Row>
              <Row label="Grid lines"><Check k="vertGrid" label="Vertical" /><Check k="horzGrid" label="Horizontal" /><Swatch k="gridColor" label="Grid colour" fallback={c.grid} /></Row>
            </>
          )}
        </div>
        <div className="td-act cs-act">
          <button type="button" className="btn btn-quiet btn-sm cs-reset" onClick={() => chartSettings.set(SETTINGS_DEFAULTS)}><RotateCcw size={14} strokeWidth={1.6} aria-hidden="true" />Theme defaults</button>
          <button type="button" className="btn btn-quiet btn-sm" onClick={cancel}>Cancel</button>
          <button type="button" className="btn btn-primary btn-sm" onClick={close}>Ok</button>
        </div>
      </div>
    </Dialog>
  )
}
