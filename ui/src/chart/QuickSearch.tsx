// Quick search (TradingView's lightning button): one box that finds any top-bar action by name — open a symbol, change the
// interval or chart type, turn indicators on or off, open the dialogs. Enter runs the highlighted action.
import { useEffect, useState, type KeyboardEvent } from 'react'
import type { Meta } from '../api'
import { tfLabel } from '../lib/format'
import { setState } from '../lib/store'
import { openAlertDialog, openAlertsPanel } from './AlertDialog'
import { openChartSettings } from './SettingsDialog'
import { openCompare } from './Compare'
import { Dialog } from './Dialog'
import { layouts, saveLayout } from './LayoutMenu'
import { createStore } from './mini'
import { CHART_TYPES, INDICATORS, PANES, prefs, setDfp, setSmc, setVp, toggleIndicator, togglePane } from './prefs'
import { startReplay } from './ReplayBar'
import { chartHandle, setUi } from './state'

export const quick = createStore<{ open: boolean }>({ open: false })
export const openQuickSearch = () => quick.set({ open: true })

interface Action { id: string; group: string; label: string; run: () => void }

function actions(meta: Meta, symbol: string): Action[] {
  const p = prefs.get()
  const on = (b: boolean) => (b ? 'Hide' : 'Show')
  return [
    { id: 'sym', group: 'Symbol', label: 'Open symbol…', run: () => setState({ searchOpen: true }) },
    { id: 'cmp', group: 'Symbol', label: 'Compare or add symbol…', run: openCompare },
    ...meta.timeframes.map((x) => ({ id: 'tf-' + x, group: 'Interval', label: `Interval ${tfLabel(x)}`, run: () => setState({ tf: x }) })),
    { id: 'tf-type', group: 'Interval', label: 'Type an interval…', run: () => setUi({ prompt: 'interval', promptSeed: '' }) },
    ...CHART_TYPES.map((t) => ({ id: 'type-' + t.id, group: 'Chart type', label: `Chart type: ${t.label}`, run: () => prefs.set({ type: t.id }) })),
    { id: 'ind-vol', group: 'Indicators', label: `${on(p.volume)} Volume`, run: () => prefs.set({ volume: !p.volume }) },
    ...INDICATORS.map((d) => ({ id: 'ind-' + d.id, group: 'Indicators', label: `${on(p.indicators.includes(d.id))} ${d.label}`, run: () => toggleIndicator(d.id) })),
    ...PANES.map((d) => ({ id: 'pane-' + d.id, group: 'Indicators', label: `${on(p.panes.includes(d.id))} ${d.label}`, run: () => togglePane(d.id) })),
    { id: 'ind-dfp', group: 'Indicators', label: `${on(p.dfp.on)} Delta Flow Profile`, run: () => setDfp({ on: !p.dfp.on }) },
    { id: 'ind-smc', group: 'Indicators', label: `${on(p.smc.on)} Smart Money Concepts (LuxAlgo)`, run: () => setSmc({ on: !p.smc.on }) },
    { id: 'ind-vp', group: 'Indicators', label: `${on(p.vp.on)} Volume Profile / Fixed Range`, run: () => setVp({ on: !p.vp.on }) },
    { id: 'dlg-dfp', group: 'Settings', label: 'Delta Flow Profile settings…', run: () => setUi({ indDialog: 'dfp' }) },
    { id: 'dlg-vp', group: 'Settings', label: 'Volume Profile settings…', run: () => setUi({ indDialog: 'vp' }) },
    { id: 'dlg-smc', group: 'Settings', label: 'Smart Money Concepts settings…', run: () => setUi({ indDialog: 'smc' }) },
    { id: 'dlg-structure', group: 'Settings', label: 'Structure map settings…', run: () => setUi({ indDialog: 'structure' }) },
    { id: 'tpl', group: 'Indicators', label: 'Save indicator template…', run: () => layouts.set({ ask: { kind: 'template', name: '' } }) },
    { id: 'alert', group: 'Alerts', label: 'Create alert…', run: () => openAlertDialog(symbol) },
    { id: 'alerts', group: 'Alerts', label: 'Alerts list', run: openAlertsPanel },
    { id: 'replay', group: 'Chart', label: 'Bar replay', run: startReplay },
    { id: 'settings', group: 'Chart', label: 'Chart settings…', run: openChartSettings },
    { id: 'save', group: 'Layout', label: 'Save layout', run: () => saveLayout() },
    { id: 'snap', group: 'Chart', label: 'Snapshot: copy the chart as an image', run: () => void chartHandle.current?.snapshot() },
    { id: 'date', group: 'Chart', label: 'Go to date…', run: () => setUi({ prompt: 'date', promptSeed: '' }) },
    { id: 'reset', group: 'Chart', label: 'Reset chart zoom and scale', run: () => chartHandle.current?.reset() },
    { id: 'keys', group: 'Help', label: 'Keyboard shortcuts', run: () => setState({ shortcutsOpen: true }) },
  ]
}

/** Every word typed must appear in the label, group or id (the id carries short names: rsi, macd, 4h), in any order. */
export const matches = (a: Action, text: string) =>
  text.toLowerCase().split(/\s+/).filter(Boolean).every((w) => `${a.group} ${a.label} ${a.id}`.toLowerCase().includes(w))

export function QuickSearch({ meta, symbol }: { meta: Meta; symbol: string }) {
  const open = quick.use((s) => s.open)
  const [text, setText] = useState('')
  const [active, setActive] = useState(0)
  useEffect(() => { if (open) { setText(''); setActive(0) } }, [open])
  const list = open ? actions(meta, symbol).filter((a) => matches(a, text)) : []
  const sel = Math.min(active, list.length - 1)
  const close = () => quick.set({ open: false })
  const run = (a: Action) => { close(); a.run() }
  const onKey = (e: KeyboardEvent) => {
    if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && list.length) { e.preventDefault(); setActive((sel + (e.key === 'ArrowDown' ? 1 : -1) + list.length) % list.length) }
    else if (e.key === 'Enter' && list[sel]) { e.preventDefault(); run(list[sel]) }
  }
  return (
    <Dialog open={open} onClose={close} label="Quick search" className="ss">
      <div className="ss-box">
        <label className="sr-only" htmlFor="qs-input">Action</label>
        <input id="qs-input" className="input ss-input" autoFocus autoComplete="off" spellCheck={false} role="combobox" aria-expanded={list.length > 0}
          aria-controls="qs-list" aria-activedescendant={list[sel] ? `qs-opt-${sel}` : undefined} placeholder="Search actions: interval 4h, RSI, alert, replay…"
          value={text} onChange={(e) => { setText(e.target.value); setActive(0) }} onKeyDown={onKey} />
        <ul id="qs-list" role="listbox" aria-label="Actions" className="ss-list">
          {list.map((a, i) => (
            <li key={a.id} id={`qs-opt-${i}`} role="option" aria-selected={i === sel} className="ss-opt" onMouseMove={() => setActive(i)} onClick={() => run(a)}>
              <b>{a.label}</b><span className="mute">{a.group}</span>
            </li>
          ))}
        </ul>
        {!list.length && <p className="ss-msg mute">No action matches.</p>}
        <p className="ss-foot mute"><span><kbd>↑</kbd> <kbd>↓</kbd> move</span><span><kbd>Enter</kbd> run</span><span><kbd>Esc</kbd> close</span></p>
      </div>
    </Dialog>
  )
}
