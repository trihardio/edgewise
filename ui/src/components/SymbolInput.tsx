// A symbol field with a type-ahead list: "btc" suggests BTCUSDT, "bank" suggests BBCA (GET /api/symbols, free lists).
// Empty or untouched, the list offers the chart's symbol and the watchlist. A full symbol outside the lists
// (e.g. IDX:ADRO) can still be typed and used as is.
import { ChevronDown } from 'lucide-react'
import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { api, useQuery, type Meta } from '../api'
import { venueOf, watchOrder } from '../chart/state'
import { useStore } from '../lib/store'
import './symbol-input.css'

interface Option { symbol: string; note: string }

export function SymbolInput({ id, meta, value, onChange, disabled }: {
  id: string; meta: Meta; value: string; onChange: (symbol: string) => void; disabled?: boolean
}) {
  const chartSymbol = useStore((s) => s.symbol)
  const extras = useStore((s) => s.extraSymbols)
  const [open, setOpen] = useState(false)
  const [typed, setTyped] = useState(false) // the list searches only after a keystroke, not for the preset value
  const [active, setActive] = useState(0)
  const [q, setQ] = useState('')
  const [waiting, setWaiting] = useState(false) // Enter came before the list for this text did
  useEffect(() => { const t = setTimeout(() => setQ(value.trim()), 150); return () => clearTimeout(t) }, [value])

  const searching = open && typed && q !== ''
  const hits = useQuery(searching ? 'symbols:' + q.toUpperCase() : null, () => api.symbols(q))
  let options: Option[]
  if (searching) {
    options = (hits.data?.results ?? []).map((h) => ({ symbol: h.symbol, note: h.name }))
    const asTyped = q.toUpperCase()
    if (asTyped.includes(':') && !options.some((o) => o.symbol === asTyped)) options.push({ symbol: asTyped, note: 'Use as typed' })
  } else {
    const list = [chartSymbol, ...watchOrder(meta, extras).filter((s) => s !== chartSymbol)]
    options = list.map((s) => ({ symbol: s, note: s === chartSymbol ? 'On the chart' : venueOf(s, meta) }))
  }
  const sel = Math.min(active, options.length - 1)
  const rows = useRef<HTMLUListElement>(null)
  useEffect(() => { rows.current?.children[sel]?.scrollIntoView({ block: 'nearest' }) }, [sel])

  const pick = (o: Option) => { onChange(o.symbol); setOpen(false); setTyped(false); setWaiting(false) }
  // the list lags the typing: until it answers, its first row belongs to the letters before (BBR of BBRI)
  const settled = !typed || (q === value.trim() && Boolean(!q || hits.data || hits.error))
  useEffect(() => { if (waiting && settled) { setWaiting(false); if (open && options[0]) pick(options[0]) } })
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault()
      setWaiting(false)
      if (!open) { setOpen(true); setActive(0); return }
      if (options.length) setActive((sel + (e.key === 'ArrowDown' ? 1 : -1) + options.length) % options.length)
    } else if (e.key === 'Enter' && open && (options[sel] || !settled)) {
      e.preventDefault() // pick, don't submit the form
      if (settled) pick(options[sel])
      else setWaiting(true)
    } else if (e.key === 'Escape' && open) {
      e.preventDefault()
      setWaiting(false)
      setOpen(false)
    }
  }

  const listId = id + '-list'
  return (
    <div className="si" onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) { setOpen(false); setWaiting(false) } }}>
      <input id={id} className="input num si-input" value={value} spellCheck={false} autoComplete="off" disabled={disabled}
        role="combobox" aria-expanded={open} aria-controls={listId} aria-autocomplete="list"
        aria-activedescendant={open && options[sel] ? `${id}-opt-${sel}` : undefined}
        placeholder="BTC, BBCA, Apple…"
        onChange={(e) => { onChange(e.target.value); setTyped(true); setOpen(true); setActive(0); setWaiting(false) }}
        onFocus={(e) => e.currentTarget.select()} onKeyDown={onKey} />
      <button type="button" className="btn btn-quiet btn-sm" disabled={disabled} aria-label="Show symbols" title="Show symbols"
        aria-expanded={open} aria-controls={listId}
        onClick={() => { setOpen(!open); setTyped(false); setWaiting(false); setActive(0); document.getElementById(id)?.focus() }}>
        <ChevronDown size={15} strokeWidth={1.6} aria-hidden="true" />
      </button>
      {open && (
        <ul id={listId} ref={rows} role="listbox" aria-label="Symbols" className="si-list">
          {options.map((o, i) => (
            <li key={o.symbol} id={`${id}-opt-${i}`} role="option" aria-selected={i === sel} className="si-opt"
              onMouseDown={(e) => e.preventDefault()} onMouseMove={() => setActive(i)} onClick={() => pick(o)}>
              <b className="num">{o.symbol.split(':')[1] ?? o.symbol}</b>
              <span className="si-note">{o.note}</span>
              <span className="si-venue">{o.symbol.split(':')[0]}</span>
            </li>
          ))}
          {searching && !options.length && (
            <li className="si-msg">{hits.loading ? 'Searching…' : hits.error ? hits.error.message
              : 'No match in Binance USDT pairs, LQ45 or the S&P 500. Type a full symbol such as IDX:ADRO.'}</li>
          )}
        </ul>
      )}
    </div>
  )
}
