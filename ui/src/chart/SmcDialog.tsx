// Settings of Smart Money Concepts (smc.ts), in the order and wording of LuxAlgo's Inputs tab. Every change shows on
// the chart at once; numbers apply on blur or Enter.
import { useEffect, useState } from 'react'
import { Select } from '../components/Select'
import { Dialog } from './Dialog'
import { prefs, setSmc, SMC_OPTIONS } from './prefs'
import { SMC_DEFAULTS, SMC_LIMITS, type SmcOpts } from './smc'

type Key = keyof SmcOpts
type Row = { k: Key; label: string } | { head: string }

const ROWS: Row[] = [
  { head: 'Smart Money Concepts' },
  { k: 'mode', label: 'Mode' }, { k: 'style', label: 'Style' },
  { head: 'Real time internal structure' },
  { k: 'internal', label: 'Show Internal Structure' }, { k: 'internalBull', label: 'Bullish Structure' }, { k: 'internalBear', label: 'Bearish Structure' },
  { k: 'confluence', label: 'Confluence Filter' }, { k: 'internalLabel', label: 'Internal Label Size' },
  { head: 'Real time swing structure' },
  { k: 'swing', label: 'Show Swing Structure' }, { k: 'swingBull', label: 'Bullish Structure' }, { k: 'swingBear', label: 'Bearish Structure' },
  { k: 'swingLabel', label: 'Swing Label Size' }, { k: 'swingPoints', label: 'Show Swings Points' }, { k: 'swingLength', label: 'Swing length' },
  { k: 'strongWeak', label: 'Show Strong/Weak High/Low' },
  { head: 'Order blocks' },
  { k: 'obInternal', label: 'Internal Order Blocks' }, { k: 'obInternalCount', label: 'Internal blocks shown' },
  { k: 'obSwing', label: 'Swing Order Blocks' }, { k: 'obSwingCount', label: 'Swing blocks shown' },
  { k: 'obFilter', label: 'Order Block Filter' }, { k: 'obMitigation', label: 'Order Block Mitigation' }, { k: 'obMitigated', label: 'Keep broken blocks (ended where broken)' },
  { head: 'EQH/EQL' },
  { k: 'eq', label: 'Equal High/Low' }, { k: 'eqBars', label: 'Bars Confirmation' }, { k: 'eqThreshold', label: 'Threshold' }, { k: 'eqLabel', label: 'Label Size' },
  { head: 'Fair value gaps' },
  { k: 'fvg', label: 'Fair Value Gaps' }, { k: 'fvgAuto', label: 'Auto Threshold' }, { k: 'fvgExtend', label: 'Extend FVG' },
  { head: 'Premium & discount zones' },
  { k: 'zones', label: 'Premium/Discount Zones' },
]

function Num({ id, k }: { id: string; k: Key }) {
  const value = prefs.use((p) => p.smc[k]) as number
  const [text, setText] = useState(String(value))
  useEffect(() => { setText(String(value)) }, [value])
  const [min, max] = (SMC_LIMITS as Record<string, readonly [number, number]>)[k] ?? [0, 1e9]
  const commit = () => { const n = Number(text); if (text.trim() && Number.isFinite(n)) setSmc({ [k]: n }); else setText(String(value)) }
  return <input id={id} className="input num" type="number" min={min} max={max} step={k === 'eqThreshold' ? 0.05 : 1} value={text} onChange={(e) => setText(e.target.value)} onBlur={commit} />
}

function Field({ k, label }: { k: Key; label: string }) {
  const o = prefs.use((p) => p.smc)
  const id = `smc-${k}`, v = o[k], opts = SMC_OPTIONS[k]
  if (typeof v === 'boolean') return <label className="dfp-check smc-wide"><input type="checkbox" checked={v} onChange={(e) => setSmc({ [k]: e.target.checked })} />{label}</label>
  return (
    <>
      {opts ? <span className="label">{label}</span> : <label htmlFor={id} className="label">{label}</label>}
      {opts ? (
        <Select aria-label={label} value={String(v)} options={opts.map((x) => ({ value: x, label: x }))} onChange={(x) => setSmc({ [k]: x } as Partial<SmcOpts>)} />
      ) : <Num id={id} k={k} />}
    </>
  )
}

export function SmcDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const on = prefs.use((p) => p.smc.on)
  return (
    <Dialog open={open} onClose={onClose} label="Smart Money Concepts settings" className="td">
      <form className="td-box dfp smc" onSubmit={(e) => { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); onClose() }}>
        <strong>Smart Money Concepts</strong>
        <div className="dfp-grid smc-grid">
          {ROWS.map((r) => ('head' in r
            ? <p key={r.head} className="smc-head mute">{r.head}</p>
            : <Field key={r.k} k={r.k} label={r.label} />))}
        </div>
        <p className="mute dfp-note">After LuxAlgo&apos;s Smart Money Concepts (CC BY-NC-SA 4.0). Swings are confirmed bars later, so labels appear back at the swing.</p>
        <div className="td-act">
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setSmc({ ...SMC_DEFAULTS, on })}>Reset</button>
          <button type="submit" className="btn btn-primary btn-sm">Done</button>
        </div>
      </form>
    </Dialog>
  )
}
