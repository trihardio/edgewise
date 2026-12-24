// Keyboard shortcuts (docs/keyboard-shortcuts.md, TradingView's Mac keys). This one table drives both
// the bindings and the ⌘/ sheet. Order keys (⇧B, ⇧S, ⇧⌥B, ⇧⌥S) are left unbound on purpose.
import { useEffect, useRef, useState, type FormEvent } from 'react'
import type { Meta } from '../api'
import { Dialog } from '../chart/Dialog'
import { cancel, deleteSelected, redo, setTool, toggleHidden, undo } from '../chart/drawings'
import { addSymbol, chartHandle, getUi, setUi, toast, useUi, watchOrder } from '../chart/state'
import { getState, setState } from './store'

export type Group = 'App' | 'Chart' | 'Drawings' | 'Watchlist' | 'Not yet'

export interface Shortcut {
  id: string
  group: Group
  keys: string[] // alternatives, as displayed
  desc: string
  note?: string // why it is not bound here
  global?: boolean // also on other views and inside text fields
  match?: (e: KeyboardEvent) => boolean
  run?: (meta: Meta, e: KeyboardEvent) => void
}

/** Exact modifiers: '⌘', '⌥', '⇧' in any order, or '' for none. ⌃ is used for undo and redo only. */
const mods = (e: KeyboardEvent, m = '') =>
  e.metaKey === m.includes('⌘') && e.altKey === m.includes('⌥') && e.shiftKey === m.includes('⇧') && !e.ctrlKey
// ⌥ changes event.key on a Mac (⌥ R types ®), so ⌥ shortcuts match the physical key.
const alt = (code: string) => (e: KeyboardEvent) => mods(e, '⌥') && e.code === code
const key = (k: string, m = '') => (e: KeyboardEvent) => mods(e, m) && e.key === k
const undoKey = (e: KeyboardEvent, shift: boolean) => e.code === 'KeyZ' && e.metaKey !== e.ctrlKey && !e.altKey && e.shiftKey === shift
const chart = () => chartHandle.current

function step(meta: Meta, by: 1 | -1) {
  const s = getState()
  const order = watchOrder(meta, s.extraSymbols)
  if (!order.length) return
  const i = order.indexOf(s.symbol)
  const next = i < 0 ? order[0] : order[(i + by + order.length) % order.length]
  setState({ symbol: next })
}


export const KEYMAP: Shortcut[] = [
  { id: 'sheet', group: 'App', keys: ['⌘ /'], desc: 'Show keyboard shortcuts', global: true,
    match: (e) => mods(e, '⌘') && e.code === 'Slash', run: () => setState((s) => ({ shortcutsOpen: !s.shortcutsOpen })) },
  { id: 'scan', group: 'App', keys: ['⌘ J'], desc: 'Open or close the Screener popup', global: true,
    match: (e) => mods(e, '⌘') && e.code === 'KeyJ',
    run: (_, e) => { if (!e.repeat) setState((s) => ({ scanOpen: !s.scanOpen, scanFocus: null })) } },
  { id: 'reload', group: 'App', keys: ['⌘ R'], desc: 'Reload', note: 'From the app menu' },
  { id: 'close', group: 'App', keys: ['⌘ W'], desc: 'Close window', note: 'From the app menu' },
  { id: 'quit', group: 'App', keys: ['⌘ Q'], desc: 'Quit', note: 'From the app menu' },

  { id: 'search', group: 'Chart', keys: ['⌘ K'], desc: 'Command line; on the chart, search a symbol', global: true,
    match: (e) => mods(e, '⌘') && e.code === 'KeyK', run: () => { const line = document.getElementById('cmd-line'); if (line) line.focus(); else setState({ searchOpen: true }) } },
  { id: 'type', group: 'Chart', keys: ['A–Z'], desc: 'Change symbol: start typing a ticker',
    match: (e) => mods(e) && /^[a-z]$/i.test(e.key) || mods(e, '⇧') && /^[A-Z]$/.test(e.key),
    run: (_, e) => { setUi({ searchSeed: e.key.toUpperCase() }); setState({ searchOpen: true }) } },
  { id: 'interval', group: 'Chart', keys: ['0–9', ','], desc: 'Change interval: type it, for example 4h',
    match: (e) => mods(e) && /^[0-9,]$/.test(e.key), run: (_, e) => setUi({ prompt: 'interval', promptSeed: e.key === ',' ? '' : e.key }) },
  // ⌘Z / ⌘⇧Z go back and forward through drawing changes and symbol changes in one line (Rassam, 2026-12-20); ⌃ works too
  { id: 'undo', group: 'Chart', keys: ['⌘ Z', '⌃ Z'], desc: 'Undo the last drawing change, or go back to the previous symbol',
    match: (e) => undoKey(e, false), run: () => { if (!undo()) toast('Nothing to undo') } },
  { id: 'redo', group: 'Chart', keys: ['⇧ ⌘ Z'], desc: 'Redo',
    match: (e) => undoKey(e, true), run: () => { if (!redo()) toast('Nothing to redo') } },
  { id: 'left', group: 'Chart', keys: ['←'], desc: 'Move one bar left', match: key('ArrowLeft'), run: () => chart()?.scrollBars(-1) },
  { id: 'right', group: 'Chart', keys: ['→'], desc: 'Move one bar right', match: key('ArrowRight'), run: () => chart()?.scrollBars(1) },
  { id: 'far-left', group: 'Chart', keys: ['⌘ ←'], desc: 'Move further left', match: key('ArrowLeft', '⌘'), run: () => chart()?.scrollFar(-1) },
  { id: 'far-right', group: 'Chart', keys: ['⌘ →'], desc: 'Move further right', match: key('ArrowRight', '⌘'), run: () => chart()?.scrollFar(1) },
  { id: 'zoom-in', group: 'Chart', keys: ['⌘ ↑'], desc: 'Zoom in', match: key('ArrowUp', '⌘'), run: () => chart()?.zoom(0.8) },
  { id: 'zoom-out', group: 'Chart', keys: ['⌘ ↓'], desc: 'Zoom out', match: key('ArrowDown', '⌘'), run: () => chart()?.zoom(1.25) },
  { id: 'wheel', group: 'Chart', keys: ['wheel', '⌘ wheel'], desc: 'Zoom where the pointer is (the chart handles it)' },
  { id: 'shift-wheel', group: 'Chart', keys: ['⇧ wheel'], desc: 'Scroll the chart left or right (the chart handles it)' },
  { id: 'date', group: 'Chart', keys: ['⌥ G'], desc: 'Go to date', match: alt('KeyG'), run: () => setUi({ prompt: 'date', promptSeed: '' }) },
  { id: 'snap', group: 'Chart', keys: ['⌥ S'], desc: 'Copy a chart image to the clipboard', match: alt('KeyS'), run: () => void chart()?.snapshot() },
  { id: 'reset', group: 'Chart', keys: ['⌥ R'], desc: 'Reset chart zoom and scale', match: alt('KeyR'), run: () => chart()?.reset() },
  { id: 'invert', group: 'Chart', keys: ['⌥ I'], desc: 'Invert price scale', match: alt('KeyI'), run: () => chart()?.toggle('invert') },
  { id: 'log', group: 'Chart', keys: ['⌥ L'], desc: 'Log scale on or off', match: alt('KeyL'), run: () => chart()?.toggle('log') },
  { id: 'percent', group: 'Chart', keys: ['⌥ P'], desc: 'Percent scale on or off', match: alt('KeyP'), run: () => chart()?.toggle('percent') },
  { id: 'watch', group: 'Chart', keys: ['⌥ W'], desc: 'Add this symbol to the watchlist', match: alt('KeyW'),
    run: (meta) => { const s = getState().symbol; toast(addSymbol(s, meta) ? `${s} added to the watchlist` : `${s} is already in the watchlist`) } },

  { id: 'trend', group: 'Drawings', keys: ['⌥ T'], desc: 'Trend line: click twice, or drag', match: alt('KeyT'), run: () => setTool('trend') },
  { id: 'hline', group: 'Drawings', keys: ['⌥ H'], desc: 'Horizontal line: click once', match: alt('KeyH'), run: () => setTool('hline') },
  { id: 'alert', group: 'Chart', keys: ['⌥ A'], desc: 'Create an alert', match: alt('KeyA'), run: () => window.dispatchEvent(new CustomEvent('lemma:add-alert', { detail: { symbol: getState().symbol } })) },
  { id: 'hray', group: 'Drawings', keys: ['⌥ J'], desc: 'Horizontal ray: click once', match: alt('KeyJ'), run: () => setTool('hray') },
  { id: 'vline', group: 'Drawings', keys: ['⌥ V'], desc: 'Vertical line: click once', match: alt('KeyV'), run: () => setTool('vline') },
  { id: 'crossline', group: 'Drawings', keys: ['⌥ C'], desc: 'Cross line: click once', match: alt('KeyC'), run: () => setTool('crossline') },
  { id: 'fib', group: 'Drawings', keys: ['⌥ F'], desc: 'Fib retracement: click twice, or drag', match: alt('KeyF'), run: () => setTool('fib') },
  { id: 'rect', group: 'Drawings', keys: ['⇧ ⌥ R'], desc: 'Rectangle: click twice, or drag', match: (e) => mods(e, '⇧⌥') && e.code === 'KeyR', run: () => setTool('rect') },
  { id: 'hide', group: 'Drawings', keys: ['⌘ ⌥ H'], desc: 'Hide or show all drawings', match: (e) => mods(e, '⌘⌥') && e.code === 'KeyH', run: () => toggleHidden() },
  { id: 'esc', group: 'Drawings', keys: ['Esc'], desc: 'Back to the cursor; with nothing in progress, deselect', match: key('Escape'), run: () => cancel() },
  { id: 'del', group: 'Drawings', keys: ['Delete'], desc: 'Remove the selected drawing (a selected position clears the plan levels)',
    match: (e) => key('Delete')(e) || key('Backspace')(e), run: () => { const m = deleteSelected(); if (m) toast(m) } },
  { id: 'tools', group: 'Drawings', keys: ['left bar'], desc: 'Long and short position (they draw the trade plan), measure, magnet: use the left toolbar' },

  { id: 'next', group: 'Watchlist', keys: ['↓', 'Space'], desc: 'Next symbol',
    match: (e) => key('ArrowDown')(e) || key(' ')(e), run: (meta) => step(meta, 1) },
  { id: 'prev', group: 'Watchlist', keys: ['↑', '⇧ Space'], desc: 'Previous symbol',
    match: (e) => key('ArrowUp')(e) || key(' ', '⇧')(e), run: (meta) => step(meta, -1) },

  { id: 'settings', group: 'Not yet', keys: ['⌘ ,'], desc: 'Open settings', note: 'No settings screen yet; settings live in config/settings.yaml.' },
  { id: 'multi', group: 'Not yet', keys: ['⇧ ↓', '⇧ ↑'], desc: 'Select next / previous', note: 'The watchlist selects one symbol at a time in this version.' },
  { id: 'all', group: 'Not yet', keys: ['⌘ A'], desc: 'Select all symbols', note: 'Same reason: no multi-select yet.' },
]

const isTyping = (t: EventTarget | null) => t instanceof Element && !!t.closest('input, textarea, select, [contenteditable="true"]')
// Space activates a focused button; let it, except on watchlist rows where Space steps the list.
const ownsSpace = (t: EventTarget | null) => t instanceof Element && !!t.closest('button:not(.wl-pick), a, summary, [role="button"]')

function resolveInterval(text: string, tfs: string[]): string | null {
  const v = text.trim().toLowerCase()
  const tries = [v, /^\d+$/.test(v) ? v + 'm' : '', /^[a-z]$/.test(v) ? '1' + v : '']
  return tries.find((t) => t && tfs.includes(t)) ?? null
}

function Prompts({ meta }: { meta: Meta }) {
  const prompt = useUi((u) => u.prompt)
  const [text, setText] = useState('')
  const [problem, setProblem] = useState<string | null>(null)
  useEffect(() => { setText(getUi().promptSeed); setProblem(null) }, [prompt])
  const close = () => setUi({ prompt: null })
  const tfs = meta.timeframes
  const bounds = prompt === 'date' ? chartHandle.current?.bounds() : null
  const day = (t: number) => new Date(t * 1000).toISOString().slice(0, 10) // times are already zone-shifted

  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (prompt === 'interval') {
      const tf = resolveInterval(text, tfs)
      if (!tf) { setProblem(`${text || 'That'} is not an interval here. Use ${tfs.join(', ')}.`); return }
      setState({ tf })
      close()
    } else if (prompt === 'date') {
      if (!text) { setProblem('Pick a date first.'); return }
      const err = chartHandle.current?.goToDate(text) ?? 'The chart is not open.'
      if (err) { setProblem(err); return }
      close()
    }
  }

  return (
    <Dialog open={prompt !== null} onClose={close} label={prompt === 'date' ? 'Go to date' : 'Change interval'} className="kp">
      <form className="kp-box" onSubmit={submit}>
        <label className="field">
          <span>{prompt === 'date' ? 'Go to date' : 'Interval'}</span>
          <input className="input num" autoFocus value={text} type={prompt === 'date' ? 'date' : 'text'}
            min={bounds ? day(bounds.first) : undefined} max={bounds ? day(bounds.last) : undefined}
            aria-invalid={!!problem} aria-describedby="kp-help"
            onChange={(e) => { setText(e.target.value); setProblem(null) }} />
        </label>
        <p id="kp-help" className={problem ? 'kp-problem' : 'mute'}>
          {problem ?? (prompt === 'date'
            ? (bounds ? `Loaded bars run from ${day(bounds.first)} to ${day(bounds.last)}. Enter moves there.` : 'No bars are loaded yet.')
            : `One of ${tfs.join(', ')}. Enter applies it.`)}
        </p>
      </form>
    </Dialog>
  )
}

/** Registers every bound row of KEYMAP; mounted once by App. Also renders the small prompts and the toast. */
export function GlobalKeys({ meta }: { meta: Meta }) {
  const text = useUi((u) => u.toast)
  const last = useRef(text) // the toast keeps its words while it fades out
  if (text) last.current = text

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.isComposing) return
      const s = getState()
      const other = s.searchOpen || s.shortcutsOpen || getUi().prompt !== null
      // keys must not reach the chart behind a popup (Delete removes a drawing), and Esc must stay the open
      // dialog's own (preventDefault here would stop it closing): any modal <dialog> counts
      const modal = other || s.scanOpen || document.querySelector('dialog:modal') !== null
      // an open menu too: its own Esc closes it, and its arrows must not change the symbol behind it. Undo still works there
      const menu = document.querySelector('[popover="auto"]:popover-open, .pc-plus-menu:not([data-leaving])') !== null
      const typing = isTyping(e.target)
      for (const sc of KEYMAP) {
        if (!sc.match || !sc.run || !sc.match(e)) continue
        if (!sc.global && (modal || typing || s.view !== 'chart' || (menu && sc.id !== 'undo' && sc.id !== 'redo'))) return
        if (sc.global && (sc.id === 'scan' ? other : modal) && sc.id !== 'sheet') return
        if (sc.id === 'sheet' && s.searchOpen) return
        if ((sc.id === 'next' || sc.id === 'prev') && e.key === ' ' && ownsSpace(e.target)) return
        e.preventDefault()
        sc.run(meta, e)
        return
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [meta])

  return (
    <>
      <Prompts meta={meta} />
      <div className="toast" role="status" aria-live="polite" data-on={!!text}>{text || last.current}</div>
    </>
  )
}
