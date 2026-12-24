// Named chart layouts (the top bar's "Unnamed / Save") and indicator templates (the chevron next to Indicators).
// A layout keeps the symbol, interval, chart type, compare symbols, indicators and their settings; a template only the
// indicators and their settings. Both are saved in this browser (terminal.layouts.v1, terminal.indtemplates.v1).
import { ChevronDown, LayoutTemplate, Save, Square, Trash2 } from 'lucide-react'
import { useEffect, useState, type FormEvent } from 'react'
import { getState, setState, useStore } from '../lib/store'
import { compare, setCompare } from './Compare'
import { Dialog } from './Dialog'
import { cleanLayouts, cleanName, cleanTemplates, uniqueName, upsert, type IndSet, type Known, type Layout, type Template } from './layouts'
import { Menu } from './Menu'
import { createStore, readJson } from './mini'
import { CHART_TYPES, cleanDfp, cleanSmc, cleanVp, IND_DEFAULTS, INDICATORS, PANES, prefs } from './prefs'
import { toast } from './state'

const known: Known = {
  types: CHART_TYPES.map((t) => t.id), indicators: INDICATORS.map((d) => d.id), panes: PANES.map((d) => d.id),
  defaults: IND_DEFAULTS, dfp: cleanDfp, vp: cleanVp, smc: cleanSmc,
}

type Ask = { kind: 'layout' | 'rename' | 'copy' | 'template'; name: string } | null
interface LayoutState { list: Layout[]; current: string | null; templates: Template[]; ask: Ask }
const LKEY = 'terminal.layouts.v1', TKEY = 'terminal.indtemplates.v1'
const saved = readJson(LKEY) as { list?: unknown; current?: unknown } | null
const listNow = () => cleanLayouts((readJson(LKEY) as typeof saved)?.list, known), templatesNow = () => cleanTemplates(readJson(TKEY), known)
const initList = listNow()
export const layouts = createStore<LayoutState>(
  { list: initList, current: initList.some((l) => l.name === saved?.current) ? saved!.current as string : null, templates: templatesNow(), ask: null },
  { key: LKEY, pick: (s) => ({ list: s.list, current: s.current }), read: () => ({ list: listNow() }) },
  { key: TKEY, pick: (s) => s.templates, read: () => ({ templates: templatesNow() }) },
)

export function currentSet(): IndSet {
  const p = prefs.get()
  return { volume: p.volume, indicators: p.indicators, panes: p.panes, dfp: p.dfp, vp: p.vp, smc: p.smc, indCfg: p.indCfg, indOff: p.indOff, hidden: p.hidden }
}
const snapshot = (name: string): Layout => {
  const s = getState()
  return { name, symbol: s.symbol, tf: s.tf, type: prefs.get().type, set: currentSet(), compare: compare.get().symbols, saved: Date.now() }
}
const same = (a: Layout, b: Layout) => JSON.stringify({ ...a, saved: 0 }) === JSON.stringify({ ...b, saved: 0 })

export function saveLayout(name = layouts.get().current) {
  if (!name) { layouts.set({ ask: { kind: 'layout', name: '' } }); return }
  layouts.set({ list: upsert(layouts.get().list, snapshot(name)), current: name })
  toast(`Layout saved: ${name}`)
}

export function loadLayout(name: string, tfs: string[]) {
  const l = layouts.get().list.find((x) => x.name === name)
  if (!l) return
  setState({ symbol: l.symbol, tf: tfs.includes(l.tf) ? l.tf : getState().tf })
  prefs.set({ type: l.type, ...l.set })
  setCompare(l.compare)
  layouts.set({ current: name })
}

export function deleteLayout(name: string) {
  const s = layouts.get()
  layouts.set({ list: s.list.filter((l) => l.name !== name), current: s.current === name ? null : s.current })
}

export const saveTemplate = (name: string) => layouts.set({ templates: upsert(layouts.get().templates, { name, set: currentSet(), saved: Date.now() }) })
export function applyTemplate(name: string) {
  const t = layouts.get().templates.find((x) => x.name === name)
  if (t) { prefs.set({ ...t.set }); toast(`Indicator template applied: ${name}`) }
}
export const deleteTemplate = (name: string) => layouts.set({ templates: layouts.get().templates.filter((t) => t.name !== name) })

/** The name box for saving, renaming and copying (the desktop shell has no window.prompt). */
export function NameDialog() {
  const ask = layouts.use((s) => s.ask)
  const [text, setText] = useState('')
  useEffect(() => { if (ask) setText(ask.name) }, [ask])
  const close = () => layouts.set({ ask: null })
  const s = layouts.get()
  const name = cleanName(text)
  const taken = ask?.kind === 'template' ? [] : s.list.map((l) => l.name).filter((n) => !(ask?.kind === 'rename' && n === s.current))
  const clash = !!name && taken.includes(name)
  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (!ask || !name || clash) return
    if (ask.kind === 'template') { saveTemplate(name); toast(`Indicator template saved: ${name}`) }
    else if (ask.kind === 'rename' && s.current) {
      layouts.set({ list: s.list.map((l) => (l.name === s.current ? { ...l, name } : l)), current: name })
    } else saveLayout(name)
    close()
  }
  const title = ask?.kind === 'template' ? 'Save indicator template' : ask?.kind === 'rename' ? 'Rename layout' : ask?.kind === 'copy' ? 'Copy layout' : 'Save layout'
  return (
    <Dialog open={!!ask} onClose={close} label={title} className="kp">
      <form className="kp-box" onSubmit={submit}>
        <strong>{title}</strong>
        <label htmlFor="lo-name" className="label">Name</label>
        <input id="lo-name" className="input" autoFocus maxLength={60} value={text} onChange={(e) => setText(e.target.value)} />
        {ask?.kind === 'template' && s.templates.some((t) => t.name === name) && <p className="mute">Replaces the template with this name.</p>}
        {clash && <p className="kp-problem">A layout with this name exists.</p>}
        <div className="td-act">
          <button type="button" className="btn btn-quiet btn-sm" onClick={close}>Cancel</button>
          <button type="submit" className="btn btn-primary btn-sm" disabled={!name || clash}>Save</button>
        </div>
      </form>
    </Dialog>
  )
}

/** "Unnamed / Save" with the layouts menu. */
export function LayoutMenu({ tfs }: { tfs: string[] }) {
  const list = layouts.use((s) => s.list)
  const current = layouts.use((s) => s.current)
  // re-render on anything a layout holds, to show whether it has unsaved changes
  prefs.use((p) => p); useStore((s) => s.symbol); useStore((s) => s.tf); compare.use((s) => s.symbols)
  const cur = list.find((l) => l.name === current)
  const dirty = !cur || !same(cur, snapshot(cur.name))
  return (
    <>
      <Menu label="Layouts" title="Manage layouts" className="lo-btn" trigger={<><Square size={16} strokeWidth={1.6} aria-hidden="true" /><span className="lo-name">{current ?? 'Unnamed'}</span></>}>
        {(close) => (
          <>
            <button type="button" onClick={() => { saveLayout(); close() }}>Save layout</button>
            <button type="button" disabled={!current} onClick={() => { layouts.set({ ask: { kind: 'rename', name: current ?? '' } }); close() }}>Rename…</button>
            <button type="button" onClick={() => { layouts.set({ ask: { kind: 'copy', name: uniqueName(`${current ?? 'Unnamed'} copy`, list.map((l) => l.name)) } }); close() }}>Make a copy…</button>
            <button type="button" disabled={!current} onClick={() => { layouts.set({ current: null }); close() }}>New layout (keeps this chart, unnamed)</button>
            {list.length > 0 && <hr />}
            {list.map((l) => (
              <div key={l.name} className="lo-row">
                <button type="button" role="menuitemradio" aria-checked={l.name === current} onClick={() => { loadLayout(l.name, tfs); close() }}>
                  <span className="lo-item">{l.name}</span><span className="mute num">{l.symbol.split(':').pop()} · {l.tf}</span>
                </button>
                <button type="button" className="lo-del" onClick={() => deleteLayout(l.name)} aria-label={`Delete layout ${l.name}`} title="Delete"><Trash2 size={14} strokeWidth={1.6} /></button>
              </div>
            ))}
            <p className="mi-note mute">Layouts are kept in this browser.</p>
          </>
        )}
      </Menu>
      <button type="button" className="tb-btn lo-save" data-dirty={dirty || undefined} onClick={() => saveLayout()} title={dirty ? 'Save layout: unsaved changes' : 'Layout saved'} aria-label="Save layout">
        <Save size={16} strokeWidth={1.6} className="lo-save-ico" aria-hidden="true" /><span className="lo-save-txt">Save</span>
      </button>
    </>
  )
}

/** The chevron next to Indicators: save the current indicators and settings as a template, or apply one. */
export function TemplatesMenu() {
  const templates = layouts.use((s) => s.templates)
  return (
    <Menu label="Indicator templates" title="Indicator templates" caret={false} className="tb-icon lo-tpl" trigger={<ChevronDown size={14} strokeWidth={1.6} aria-hidden="true" />}>
      {(close) => (
        <>
          <button type="button" onClick={() => { layouts.set({ ask: { kind: 'template', name: '' } }); close() }}>
            <LayoutTemplate size={15} strokeWidth={1.6} aria-hidden="true" />Save indicator template…
          </button>
          {templates.length > 0 && <hr />}
          {templates.map((t) => (
            <div key={t.name} className="lo-row">
              <button type="button" onClick={() => { applyTemplate(t.name); close() }}>
                <span className="lo-item">{t.name}</span>
                <span className="mute num">{t.set.indicators.length + t.set.panes.length + (t.set.volume ? 1 : 0) + (t.set.dfp.on ? 1 : 0) + (t.set.vp.on ? 1 : 0) + (t.set.smc.on ? 1 : 0)}</span>
              </button>
              <button type="button" className="lo-del" onClick={() => deleteTemplate(t.name)} aria-label={`Delete template ${t.name}`} title="Delete"><Trash2 size={14} strokeWidth={1.6} /></button>
            </div>
          ))}
          {!templates.length && <p className="mi-note mute">No templates yet. A template keeps the indicators on the chart and their settings.</p>}
        </>
      )}
    </Menu>
  )
}
