// The command line in the top bar (D-219): type a function code, a ticker, both, or a question. ⌘K puts the cursor here;
// on the chart, which has its own toolbar, ⌘K opens the symbol search instead.
import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react'
import type { Meta } from '../api'
import { venueOf, watchOrder } from '../chart/state'
import { BOT_NAME } from '../lib/bot'
import { CODES, parseCommand } from '../lib/command'
import { setState, useStore, type View } from '../lib/store'
import { HUB, NAV } from './AppMenu'
import { useSymbolOptions } from './SymbolSearch'

const SCREENS = [HUB, ...NAV]
const nameOf = (v: View) => SCREENS.find((s) => s.view === v)!
interface Row { id: string; code: string; label: string; note: string; run: () => void }

export function CommandLine({ meta }: { meta: Meta }) {
  const extras = useStore((s) => s.extraSymbols)
  const [text, setText] = useState('')
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(0)
  const [waiting, setWaiting] = useState(false) // Enter was pressed before the symbol lists answered
  const input = useRef<HTMLInputElement>(null)
  const p = useMemo(() => parseCommand(text, SCREENS), [text])
  const found = useSymbolOptions(p.ticker ?? '', open && Boolean(p.ticker), watchOrder(meta, extras), meta)

  const done = (f: () => void) => () => { setText(''); setOpen(false); setWaiting(false); input.current?.blur(); f() }
  const go: Row[] = p.go.map((v) => ({ id: v, code: CODES[v], label: nameOf(v).label, note: nameOf(v).hint, run: done(() => setState({ view: v })) }))
  const symbols: Row[] = p.ticker ? found.options.slice(0, 8).map((o) => ({
    id: o.symbol, code: CODES[p.view ?? 'chart'], label: o.symbol, note: o.known ? venueOf(o.symbol, meta) : o.note,
    run: done(() => setState({ symbol: o.symbol, view: p.view ?? 'chart' })) })) : []
  const ask: Row[] = p.ask ? [{ id: 'ask', code: BOT_NAME.toUpperCase(), label: `Ask ${BOT_NAME}`, note: p.ask, run: done(() => setState({ theoAsk: p.ask })) }] : []
  const exact = p.go.length > 0 && CODES[p.go[0]] === text.trim().toUpperCase()
  const rows = p.asking ? ask : exact ? [...go, ...symbols, ...ask] : [...symbols, ...go, ...ask]
  const sel = Math.min(active, rows.length - 1)
  const settled = !p.ticker || found.settled || exact

  const enter = () => { if (!settled && sel === 0) setWaiting(true); else rows[sel]?.run() }
  useEffect(() => { if (waiting && settled) { setWaiting(false); rows[0]?.run() } }) // the answer that Enter waited for
  const onKey = (e: KeyboardEvent) => {
    if (e.nativeEvent.isComposing) return
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); setOpen(true)
      if (rows.length) setActive((sel + (e.key === 'ArrowDown' ? 1 : -1) + rows.length) % rows.length)
    } else if (e.key === 'Enter') { e.preventDefault(); if (open) enter() }
    else if (e.key === 'Escape') { if (text) setText(''); else input.current?.blur(); setWaiting(false) }
  }
  const list = useRef<HTMLUListElement>(null)
  useEffect(() => { list.current?.children[sel]?.scrollIntoView({ block: 'nearest' }) }, [sel])

  return (
    <div className="cmd" data-open={open || undefined} onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget as Node)) { setOpen(false); setWaiting(false) } }}>
      <label className="cmd-line">
        <i className="cmd-cursor" aria-hidden="true" />
        <input id="cmd-line" ref={input} value={text} role="combobox" aria-label="Command line: a screen, a symbol or a question" autoComplete="off" spellCheck={false} maxLength={2000}
          aria-expanded={open && rows.length > 0} aria-controls="cmd-list" aria-activedescendant={open && rows[sel] ? `cmd-${sel}` : undefined}
          placeholder={`Type BBRI, BTC PLAN, a screen, or a question for ${BOT_NAME}`}
          onChange={(e) => { setText(e.target.value); setActive(0); setOpen(true); setWaiting(false) }} onFocus={() => setOpen(true)} onKeyDown={onKey} />
        {waiting ? <span className="cmd-wait">Looking up {p.ticker}</span> : <kbd>⌘K</kbd>}
      </label>
      {open && rows.length > 0 && (
        <ul id="cmd-list" ref={list} role="listbox" aria-label="Suggestions" className="cmd-list">
          {rows.map((r, i) => (
            <li key={r.id} id={`cmd-${i}`} role="option" aria-selected={i === sel} onMouseMove={() => setActive(i)}
              onMouseDown={(e) => e.preventDefault()} onClick={r.run}>
              <b className="fn-code">{r.code}</b><span>{r.label}</span><small>{r.note}</small>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
