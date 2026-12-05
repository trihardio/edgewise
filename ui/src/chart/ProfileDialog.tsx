// The settings dialog Delta Flow and Volume Profile share, TradingView's: Inputs / Style / Visibility, Defaults, Cancel
// and Ok. Every change shows on the chart at once (numbers on blur or Enter); Cancel puts back what was there on opening
// (noted each time `open` turns on). Keep it mounted: Dialog fades it out and keeps the content through the exit.
import { X } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Dialog } from './Dialog'
import { VisTab } from './DrawingDialog'
import type { Vis } from './drawstyle'
import { Menu } from './Menu'
import { prefs } from './prefs'

const TABS = ['Inputs', 'Style', 'Visibility'] as const

export function Num({ label, value, limits, onCommit }: { label: string; value: number; limits: readonly [number, number]; onCommit: (n: number) => void }) {
  const [text, setText] = useState(String(value))
  useEffect(() => { setText(String(value)) }, [value])
  const commit = () => { const n = Number(text); if (text.trim() && Number.isFinite(n)) onCommit(n); else setText(String(value)) }
  return <input className="input num" type="number" min={limits[0]} max={limits[1]} step={1} value={text} aria-label={label}
    onChange={(e) => setText(e.target.value)} onBlur={commit} />
}

export const Row = ({ label, children }: { label: ReactNode; children: ReactNode }) => (
  <div className="dw-row"><span className="dw-lbl">{label}</span><div className="dw-ctl">{children}</div></div>
)

export const Check = ({ label, on, set, title }: { label: string; on: boolean; set: (on: boolean) => void; title?: string }) => (
  <label className="dfp-check" title={title}><input type="checkbox" checked={on} onChange={(e) => set(e.target.checked)} />{label}</label>
)

export function ProfileDialog({ open, id, title, inputs, style, vis, onVis, onReset, onClose }: {
  open: boolean; id: 'dfp' | 'vp'; title: string; inputs: ReactNode; style: ReactNode
  vis: Vis | undefined; onVis: (v: Vis | undefined) => void; onReset: () => void; onClose: () => void
}) {
  const [tab, setTab] = useState<(typeof TABS)[number]>('Inputs')
  const saved = useRef(prefs.get()[id])
  useEffect(() => { if (open) { saved.current = prefs.get()[id]; setTab('Inputs') } }, [open, id])
  const tabs = useRef<Record<string, HTMLButtonElement | null>>({})
  const [ink, setInk] = useState({ left: 0, width: 0 })
  // not a layout effect: the tabs have no width until Dialog's own effect has opened the <dialog>
  useEffect(() => { const b = tabs.current[tab]; if (b) setInk({ left: b.offsetLeft, width: b.offsetWidth }) }, [tab, open])
  const cancel = () => { prefs.set({ [id]: saved.current }); onClose() }
  return (
    <Dialog open={open} onClose={cancel} label={`${title} settings`} className="dw-dlg pf-dlg">
      {/* submitting (Enter, or Ok) blurs the focused number first, so its value is applied before the dialog closes */}
      <form className="dw-box" onKeyDown={(e) => e.stopPropagation()} onSubmit={(e) => { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); onClose() }}>
        <header className="dw-head">
          <h2 className="dw-title">{title}</h2>
          <span className="dw-grow" />
          <button type="button" className="tb-btn tb-icon" aria-label="Cancel and close" onClick={cancel}><X size={18} strokeWidth={1.6} /></button>
        </header>
        <div className="dw-tabs" role="tablist" aria-label="Settings">
          {TABS.map((t) => (
            <button key={t} ref={(el) => { tabs.current[t] = el }} type="button" role="tab" aria-selected={t === tab} onClick={() => setTab(t)}>{t}</button>
          ))}
          <span className="dw-ink" style={{ transform: `translateX(${ink.left}px)`, width: ink.width }} aria-hidden="true" />
        </div>
        <div className="dw-panel" role="tabpanel">
          {tab === 'Inputs' ? inputs : tab === 'Style' ? style : <VisTab vis={vis} onChange={onVis} />}
        </div>
        <footer className="dw-foot">
          <Menu label="Defaults" title="Defaults" className="btn btn-quiet btn-sm" trigger={<span>Defaults</span>}>
            {(close) => <button type="button" role="menuitem" onClick={() => { onReset(); close() }}>Reset settings</button>}
          </Menu>
          <span className="dw-grow" />
          <button type="button" className="btn btn-quiet btn-sm" onClick={cancel}>Cancel</button>
          <button type="submit" className="btn btn-primary btn-sm">Ok</button>
        </footer>
      </form>
    </Dialog>
  )
}
