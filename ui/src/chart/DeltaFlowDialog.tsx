// Settings of the Delta Flow Profile (deltaflow.ts). Every change shows on the chart at once; numbers apply on blur or Enter.
import { useEffect, useState } from 'react'
import { DFP_DEFAULTS, DFP_LIMITS, type Level, type Polarity } from './deltaflow'
import { Dialog } from './Dialog'
import { prefs, setDfp } from './prefs'
import { RangeRow } from './RangeRow'

function Num({ id, label, field }: { id: string; label: string; field: 'lookback' | 'rows' | 'width' }) {
  const value = prefs.use((p) => p.dfp[field])
  const [text, setText] = useState(String(value))
  useEffect(() => { setText(String(value)) }, [value])
  const [min, max] = DFP_LIMITS[field]
  const commit = () => { const n = Number(text); if (text.trim() && Number.isFinite(n)) setDfp({ [field]: n }); else setText(String(value)) }
  return (
    <>
      <label htmlFor={id} className="label">{label}</label>
      <input id={id} className="input num" type="number" inputMode="numeric" min={min} max={max} step={1} value={text}
        onChange={(e) => setText(e.target.value)} onBlur={commit} />
    </>
  )
}

export function DeltaFlowDialog({ open, onClose, symbol, tf, tz }: { open: boolean; onClose: () => void; symbol: string; tf: string; tz: string }) {
  const o = prefs.use((p) => p.dfp)
  return (
    <Dialog open={open} onClose={onClose} label="Delta Flow Profile settings" className="td">
      {/* submitting (Enter, or Done) blurs the focused number first, so its value is applied before the dialog closes */}
      <form className="td-box dfp" onSubmit={(e) => { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); onClose() }}>
        <strong>Delta Flow Profile</strong>
        <label className="dfp-check"><input type="checkbox" checked={o.money} onChange={(e) => setDfp({ money: e.target.checked })} />Money flow profile</label>
        <label className="dfp-check"><input type="checkbox" checked={o.delta} onChange={(e) => setDfp({ delta: e.target.checked })} />Delta profile (net buying or selling per row)</label>
        <div className="dfp-grid">
          <label htmlFor="dfp-pol" className="label">Polarity method</label>
          <select id="dfp-pol" className="input" value={o.polarity} onChange={(e) => setDfp({ polarity: e.target.value as Polarity })}>
            <option value="bar">Bar polarity</option>
            <option value="pressure">Buying / selling pressure</option>
          </select>
          <label htmlFor="dfp-level" className="label">Level of significance</label>
          <select id="dfp-level" className="input" value={o.level} onChange={(e) => setDfp({ level: e.target.value as Level })}>
            <option value="developing">Developing</option>
            <option value="final">Final</option>
            <option value="off">Off</option>
          </select>
          <Num id="dfp-look" label="Lookback (bars)" field="lookback" />
          <Num id="dfp-rows" label="Number of rows" field="rows" />
          <Num id="dfp-width" label="Profile width %" field="width" />
        </div>
        <RangeRow symbol={symbol} tf={tf} tz={tz} onClose={onClose} />
        <p className="mute dfp-note">Buying and selling are estimated from each candle, not from real trades.</p>
        <div className="td-act">
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setDfp({ ...DFP_DEFAULTS, on: o.on })}>Reset</button>
          <button type="submit" className="btn btn-sm">Done</button>
        </div>
      </form>
    </Dialog>
  )
}
