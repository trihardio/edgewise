// Settings of Volume Profile / Fixed Range (volprofile.ts), the Inputs of TradingView's own dialog. Every change shows on
// the chart at once; numbers apply on blur or Enter. Colours are fixed to the defaults (VP_DEFAULTS.colors).
import { useEffect, useState } from 'react'
import { Dialog } from './Dialog'
import { prefs, setVp } from './prefs'
import { RangeRow } from './RangeRow'
import { VP_DEFAULTS, VP_LIMITS } from './volprofile'

type Field = keyof typeof VP_LIMITS

function Num({ id, label, field }: { id: string; label: string; field: Field }) {
  const value = prefs.use((p) => p.vp[field])
  const [text, setText] = useState(String(value))
  useEffect(() => { setText(String(value)) }, [value])
  const [min, max] = VP_LIMITS[field]
  const commit = () => { const n = Number(text); if (text.trim() && Number.isFinite(n)) setVp({ [field]: n }); else setText(String(value)) }
  return (
    <>
      <label htmlFor={id} className="label">{label}</label>
      <input id={id} className="input num" type="number" inputMode="numeric" min={min} max={max} step={1} value={text}
        onChange={(e) => setText(e.target.value)} onBlur={commit} />
    </>
  )
}

export function VolumeProfileDialog({ open, onClose, symbol, tf, tz }: { open: boolean; onClose: () => void; symbol: string; tf: string; tz: string }) {
  const o = prefs.use((p) => p.vp)
  return (
    <Dialog open={open} onClose={onClose} label="Volume Profile / Fixed Range settings" className="td">
      <form className="td-box dfp" onSubmit={(e) => { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); onClose() }}>
        <strong>Volume Profile / Fixed Range</strong>
        <div className="dfp-grid">
          <Num id="vp-bars" label="Number of Bars (no range picked)" field="bars" />
          <Num id="vp-rows" label="Row Size" field="rows" />
          <Num id="vp-va" label="Value Area Volume %" field="va" />
          <Num id="vp-poc" label="POC width (px)" field="pocWidth" />
          <Num id="vp-width" label="Profile width % of the range" field="width" />
        </div>
        <RangeRow symbol={symbol} tf={tf} tz={tz} onClose={onClose} />
        <label className="dfp-check"><input type="checkbox" checked={o.pocLabel} onChange={(e) => setVp({ pocLabel: e.target.checked })} />Show POC label</label>
        <p className="mute dfp-note">Volume is spread over each candle&apos;s high-low range; TradingView uses lower-timeframe bars, so rows can differ slightly.</p>
        <div className="td-act">
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setVp({ ...VP_DEFAULTS, on: o.on })}>Reset</button>
          <button type="submit" className="btn btn-sm">Done</button>
        </div>
      </form>
    </Dialog>
  )
}
