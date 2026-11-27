// Compare symbols (TradingView's "Compare or add symbol"): other symbols drawn over the chart as lines, saved under
// terminal.compare.v1. This file only keeps the list and the picker; PriceChart draws each one as a percent-change line.
import { X } from 'lucide-react'
import { useEffect, useState, type KeyboardEvent } from 'react'
import { api, useQuery, type Meta } from '../api'
import { searchOptions } from '../components/SymbolSearch'
import { tickerOf } from '../lib/format'
import { useStore } from '../lib/store'
import { Dialog } from './Dialog'
import { createStore, readJson, writeJson } from './mini'
import { venueOf, watchOrder } from './state'

const KEY = 'terminal.compare.v1'
const MAX = 5
const load = () => { const v = readJson(KEY); return Array.isArray(v) ? [...new Set(v.filter((x): x is string => typeof x === 'string' && !!x))].slice(0, MAX) : [] }
export const compare = createStore<{ symbols: string[]; open: boolean }>({ symbols: load(), open: false }, (s) => writeJson(KEY, s.symbols))

export const setCompare = (symbols: string[]) => compare.set({ symbols: [...new Set(symbols)].slice(0, MAX) })
export const addCompare = (s: string) => setCompare([...compare.get().symbols, s])
export const removeCompare = (s: string) => setCompare(compare.get().symbols.filter((x) => x !== s))
export const openCompare = () => compare.set({ open: true })

export function CompareDialog({ meta, symbol }: { meta: Meta; symbol: string }) {
  const open = compare.use((s) => s.open)
  const list = compare.use((s) => s.symbols)
  const extras = useStore((s) => s.extraSymbols)
  const [text, setText] = useState('')
  const [active, setActive] = useState(0)
  const [q, setQ] = useState('')
  useEffect(() => { if (open) { setText(''); setActive(0) } }, [open])
  useEffect(() => { const t = setTimeout(() => setQ(text.trim()), 150); return () => clearTimeout(t) }, [text])
  const listed = useQuery(open && q ? 'symbols-k:' + q.toUpperCase() : null, () => api.symbols(q, 20)).data?.results ?? []

  const local = searchOptions(text, watchOrder(meta, extras))
  const options = [
    ...local.options.filter((o) => o.known).map((o) => ({ symbol: o.symbol, note: venueOf(o.symbol, meta) })),
    ...listed.filter((h) => !local.options.some((o) => o.known && o.symbol === h.symbol)).map((h) => ({ symbol: h.symbol, note: `${h.name} · ${venueOf(h.symbol, meta)}` })),
    ...local.options.filter((o) => !o.known && !listed.some((h) => h.symbol === o.symbol)).map((o) => ({ symbol: o.symbol, note: o.note })),
  ].filter((o) => o.symbol !== symbol && !list.includes(o.symbol))
  const sel = Math.min(active, options.length - 1)
  const full = list.length >= MAX
  const close = () => compare.set({ open: false })
  const choose = (s: string) => { if (!full) { addCompare(s); setText('') } }
  const onKey = (e: KeyboardEvent) => {
    if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && options.length) { e.preventDefault(); setActive((sel + (e.key === 'ArrowDown' ? 1 : -1) + options.length) % options.length) }
    else if (e.key === 'Enter' && options[sel]) { e.preventDefault(); choose(options[sel].symbol) }
  }

  return (
    <Dialog open={open} onClose={close} label="Compare symbol" className="ss">
      <div className="ss-box">
        <label className="sr-only" htmlFor="cmp-input">Symbol to compare</label>
        <input id="cmp-input" className="input ss-input num" autoFocus autoComplete="off" spellCheck={false} disabled={full}
          role="combobox" aria-expanded={options.length > 0} aria-controls="cmp-list" aria-activedescendant={options[sel] ? `cmp-opt-${sel}` : undefined}
          placeholder={full ? `Up to ${MAX} compare symbols` : `Compare ${tickerOf(symbol)} with… (BBCA, ETHUSDT, SPY)`} value={text}
          onChange={(e) => { setText(e.target.value); setActive(0) }} onKeyDown={onKey} />
        {list.length > 0 && (
          <ul className="cmp-on" aria-label="Compared now">
            {list.map((s) => (
              <li key={s}><b className="num">{s}</b>
                <button type="button" className="tb-btn tb-icon" onClick={() => removeCompare(s)} aria-label={`Remove ${s}`} title="Remove"><X size={14} strokeWidth={1.8} /></button>
              </li>
            ))}
          </ul>
        )}
        <ul id="cmp-list" role="listbox" aria-label="Matches" className="ss-list">
          {options.map((o, i) => (
            <li key={o.symbol} id={`cmp-opt-${i}`} role="option" aria-selected={i === sel} className="ss-opt" onMouseMove={() => setActive(i)} onClick={() => choose(o.symbol)}>
              <b className="num">{o.symbol}</b><span className="mute">{o.note}</span>
            </li>
          ))}
        </ul>
        {local.problem && <p className="ss-msg">{local.problem}</p>}
        <p className="ss-foot mute"><span><kbd>Enter</kbd> add as a line over the chart, in % change from the first bar on screen</span><span><kbd>Esc</kbd> close</span></p>
      </div>
    </Dialog>
  )
}
