// An indicator's settings, TradingView's dialog: Inputs / Style / Visibility, Defaults, Cancel and Ok. Opened by
// double-clicking the indicator's name in the chart legend (or its gear). Changes show on the chart at once; Cancel puts
// back what was there when the dialog opened. Delta Flow (the same three tabs), Volume Profile and SMC keep their own dialogs (ChartDialogs.tsx).
import { X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { cssVar } from '../components/PriceChart'
import { Select } from '../components/Select'
import { tfLabel } from '../lib/format'
import { ColorButton } from './DrawControls'
import { Dialog } from './Dialog'
import { Menu } from './Menu'
import { cfgOf, IND_DEFAULTS, INDICATORS, prefs, restoreInd, setIndCfg, setIndOff, type IndCfg } from './prefs'

type Field = { k: string; label: string; kind: 'int' | 'bool' | 'select' | 'color'; options?: string[]; min?: number; max?: number }
type Spec = { title: string; inputs: Field[]; style: Field[] }

const MA_TYPES = ['None', 'SMA', 'EMA', 'SMMA (RMA)', 'WMA']
const line = (title: string): Spec => ({ title, inputs: [{ k: 'length', label: 'Length', kind: 'int', min: 1, max: 1000 }], style: [{ k: 'color', label: 'Line', kind: 'color' }] })
/** Each indicator's fields, in TradingView's order and wording. */
const SPECS: Record<string, Spec> = {
  volume: {
    title: 'Vol',
    inputs: [{ k: 'maLength', label: 'MA Length', kind: 'int', min: 1, max: 500 }, { k: 'prevClose', label: 'Color based on previous close', kind: 'bool' }],
    style: [{ k: 'up', label: 'Growing', kind: 'color' }, { k: 'down', label: 'Falling', kind: 'color' }, { k: 'maShow', label: 'Volume MA', kind: 'bool' }, { k: 'maColor', label: 'Volume MA colour', kind: 'color' }],
  },
  ema50: line('EMA'), ema200: line('EMA'), sma20: line('SMA'), sma50: line('SMA'),
  rsi: {
    title: 'RSI',
    inputs: [{ k: 'length', label: 'RSI Length', kind: 'int', min: 1, max: 500 }, { k: 'maType', label: 'MA Type', kind: 'select', options: MA_TYPES }, { k: 'maLength', label: 'MA Length', kind: 'int', min: 1, max: 500 }],
    style: [{ k: 'line', label: 'RSI', kind: 'color' }, { k: 'ma', label: 'RSI-based MA', kind: 'color' }, { k: 'upper', label: 'Upper band', kind: 'int', min: 0, max: 100 }, { k: 'middle', label: 'Middle band', kind: 'int', min: 0, max: 100 }, { k: 'lower', label: 'Lower band', kind: 'int', min: 0, max: 100 }],
  },
  macd: {
    title: 'MACD',
    inputs: [
      { k: 'fast', label: 'Fast Length', kind: 'int', min: 1, max: 500 }, { k: 'slow', label: 'Slow Length', kind: 'int', min: 1, max: 500 },
      { k: 'signal', label: 'Signal Smoothing', kind: 'int', min: 1, max: 50 },
      { k: 'oscMa', label: 'Oscillator MA Type', kind: 'select', options: ['EMA', 'SMA'] }, { k: 'sigMa', label: 'Signal Line MA Type', kind: 'select', options: ['EMA', 'SMA'] },
    ],
    style: [{ k: 'macdLine', label: 'MACD', kind: 'color' }, { k: 'signalLine', label: 'Signal', kind: 'color' }],
  },
}
export const hasIndicatorDialog = (id: string | null): id is string => !!id && id in SPECS

/** A colour left at '' means "the chart's own": show that colour in the swatch. */
function fallback(id: string, k: string): string {
  if (id === 'volume' && k === 'up') return cssVar('--chart-up-vol')
  if (id === 'volume' && k === 'down') return cssVar('--chart-down-vol')
  const d = INDICATORS.find((x) => x.id === id)
  return d ? cssVar(d.color) : '#FFFFFF'
}

function Num({ id, f, value }: { id: string; f: Field; value: number }) {
  const [text, setText] = useState(String(value))
  useEffect(() => { setText(String(value)) }, [value])
  const commit = () => {
    const n = Math.round(Number(text))
    if (text.trim() && Number.isFinite(n)) setIndCfg(id, { [f.k]: Math.min(f.max ?? 1e6, Math.max(f.min ?? 0, n)) })
    else setText(String(value))
  }
  return <input className="input num" type="number" min={f.min} max={f.max} step={1} value={text} aria-label={f.label}
    onChange={(e) => setText(e.target.value)} onBlur={commit} onKeyDown={(e) => { if (e.key === 'Enter') commit() }} />
}

function Row({ id, f, c }: { id: string; f: Field; c: IndCfg }) {
  const v = c[f.k]
  if (f.kind === 'bool') return <label className="dfp-check"><input type="checkbox" checked={v === true} onChange={(e) => setIndCfg(id, { [f.k]: e.target.checked })} />{f.label}</label>
  return (
    <div className="dw-row">
      <span className="dw-lbl">{f.label}</span>
      <div className="dw-ctl">
        {f.kind === 'int' && <Num id={id} f={f} value={Number(v)} />}
        {f.kind === 'select' && (
          <Select value={String(v)} aria-label={f.label} options={f.options!.map((o) => ({ value: o, label: o }))} onChange={(o) => setIndCfg(id, { [f.k]: o })} />
        )}
        {f.kind === 'color' && <ColorButton value={String(v) || fallback(id, f.k)} onChange={(col) => setIndCfg(id, { [f.k]: col })} label={f.label} />}
      </div>
    </div>
  )
}

export function IndicatorDialog({ id, tfs, onClose }: { id: string | null; tfs: string[]; onClose: () => void }) {
  const open = hasIndicatorDialog(id)
  const lastId = useRef(id) // `id` is null while the dialog fades out: the last one drawn stays until it has left
  if (open) lastId.current = id
  const sid = lastId.current
  const c = prefs.use((p) => (sid ? p.indCfg[sid] : undefined))
  const off = prefs.use((p) => (sid ? p.indOff[sid] : undefined))
  const [tab, setTab] = useState<'Inputs' | 'Style' | 'Visibility'>('Inputs')
  const saved = useRef<{ c?: IndCfg; off?: string[] }>({})
  // what Cancel puts back: the settings as they were when the dialog opened
  useEffect(() => { if (open) { saved.current = { c: prefs.get().indCfg[id!], off: prefs.get().indOff[id!] }; setTab('Inputs') } }, [open, id])
  const tabs = useRef<Record<string, HTMLButtonElement | null>>({})
  const [ink, setInk] = useState({ left: 0, width: 0 })
  // not a layout effect: the tabs have no width until Dialog's own effect has opened the <dialog>
  useEffect(() => { const b = tabs.current[tab]; if (b) setInk({ left: b.offsetLeft, width: b.offsetWidth }) }, [tab, open])
  if (!hasIndicatorDialog(sid)) return null
  const spec = SPECS[sid], all = cfgOf(prefs.get(), sid), offTfs = off ?? []
  void c // re-render on any change to this indicator's settings
  const cancel = () => { restoreInd(sid, saved.current.c, saved.current.off); onClose() }
  return (
    <Dialog open={open} onClose={cancel} label={`${spec.title} settings`} className="dw-dlg">
      <form className="dw-box" onKeyDown={(e) => e.stopPropagation()} onSubmit={(e) => { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); onClose() }}>
        <header className="dw-head">
          <h2 className="dw-title">{spec.title}</h2>
          <span className="dw-grow" />
          <button type="button" className="tb-btn tb-icon" aria-label="Cancel and close" onClick={cancel}><X size={18} strokeWidth={1.6} /></button>
        </header>
        <div className="dw-tabs" role="tablist" aria-label="Settings">
          {(['Inputs', 'Style', 'Visibility'] as const).map((t) => (
            <button key={t} ref={(el) => { tabs.current[t] = el }} type="button" role="tab" aria-selected={t === tab} onClick={() => setTab(t)}>{t}</button>
          ))}
          <span className="dw-ink" style={{ transform: `translateX(${ink.left}px)`, width: ink.width }} aria-hidden="true" />
        </div>
        <div className="dw-panel" role="tabpanel">
          {tab === 'Inputs' && spec.inputs.map((f) => <Row key={f.k} id={sid} f={f} c={all} />)}
          {tab === 'Style' && spec.style.map((f) => <Row key={f.k} id={sid} f={f} c={all} />)}
          {tab === 'Visibility' && tfs.map((t) => (
            <label key={t} className="dfp-check">
              <input type="checkbox" checked={!offTfs.includes(t)} onChange={(e) => setIndOff(sid, e.target.checked ? offTfs.filter((x) => x !== t) : [...offTfs, t])} />
              {tfLabel(t)}
            </label>
          ))}
        </div>
        <footer className="dw-foot">
          <Menu label="Defaults" title="Defaults" className="btn btn-quiet btn-sm" trigger={<span>Defaults</span>}>
            {(close) => (
              <button type="button" role="menuitem" onClick={() => { setIndCfg(sid, { ...IND_DEFAULTS[sid] }); setIndOff(sid, []); close() }}>Reset settings</button>
            )}
          </Menu>
          <span className="dw-grow" />
          <button type="button" className="btn btn-quiet btn-sm" onClick={cancel}>Cancel</button>
          <button type="submit" className="btn btn-primary btn-sm">Ok</button>
        </footer>
      </form>
    </Dialog>
  )
}
