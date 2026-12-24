// ⌘K symbol search: filters the watchlist as you type, then the venues' own lists (GET /api/symbols: Binance and
// Bybit spot and .P perpetuals, LQ45, S&P 500), then opens other symbols as typed.
import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { api, useQuery, type Meta } from '../api'
import { Dialog } from '../chart/Dialog'
import { addSymbol, getUi, PREFIXES, replaceSymbol, setUi, venueOf, watchOrder } from '../chart/state'
import { setState, useStore } from '../lib/store'
import './symbol-input.css'

interface Option { symbol: string; known: boolean; note: string }

const isExact = (o: Option, text: string) => [o.symbol, o.symbol.split(':')[1]].includes(text.trim().toUpperCase())

/** What the typed text could mean: watchlist matches first, then the symbol as typed. */
export function searchOptions(text: string, known: string[]): { options: Option[]; problem: string | null } {
  const t = text.trim().toUpperCase()
  const hits = known.filter((s) => s.includes(t)).map((symbol) => ({ symbol, known: true, note: '' }))
  if (!t) return { options: hits, problem: null }
  const extra: Option[] = []
  let problem: string | null = null
  if (t.includes(':')) {
    const [prefix, rest] = [t.slice(0, t.indexOf(':')), t.slice(t.indexOf(':') + 1)]
    if (!PREFIXES.includes(prefix)) problem = `${prefix}: is not a supported prefix. Use ${PREFIXES.slice(0, 6).map((p) => p + ':').join(', ')} or SYNTH:.`
    else if (rest && !known.includes(t)) extra.push({ symbol: t, known: false, note: 'Open as typed' })
  } else if (/^[\p{L}\p{N}.\-]+$/u.test(t)) {
    const perp = t.endsWith('.P'), base = perp ? t.slice(0, -2) : t
    const coin = (base.endsWith('USDT') ? base : base + 'USDT') + (perp ? '.P' : '') // sol.p -> SOLUSDT.P
    const guesses = perp ? [[`BINANCE:${coin}`, 'Binance perpetual']]
      : !/^[A-Z0-9.\-]+$/.test(t) ? [[`BINANCE:${coin}.P`, 'Binance perpetual'], [`BINANCE:${coin}`, 'Binance pair']] // only Binance lists names like 牛来
      : [[`IDX:${t}`, 'Indonesia stock'], [`US:${t}`, 'US stock'], [`BINANCE:${coin}`, 'Binance pair'], ...(/^[A-Z]{6}$/.test(t) ? [[`FX:${t}`, 'Forex pair']] : [])]
    for (const [symbol, note] of guesses) {
      if (!known.includes(symbol)) extra.push({ symbol, known: false, note })
    }
  } else {
    problem = 'Symbols use letters, digits, dots and dashes, with an optional prefix such as IDX: or BINANCE:.'
  }
  return { options: [...hits, ...extra], problem }
}

/** Matches for the typed text: a symbol of exactly that name, the watchlist, then the venues' lists, then the "as typed" guesses they don't already
 *  cover. `settled` is false while the lists are still being asked, when a guess could name the wrong market. */
export function useSymbolOptions(text: string, open: boolean, known: string[], meta: Meta) {
  const [q, setQ] = useState('')
  useEffect(() => { const t = setTimeout(() => setQ(text.trim()), 150); return () => clearTimeout(t) }, [text])
  const lists = useQuery(open && q ? 'symbols-k:' + q.toUpperCase() : null, () => api.symbols(q, 20))
  const local = searchOptions(text, known)
  const fromLists = (lists.data?.results ?? []).filter((h) => !local.options.some((o) => o.known && o.symbol === h.symbol))
    .map((h) => ({ symbol: h.symbol, known: false, note: `${h.name} · ${venueOf(h.symbol, meta)}` }))
  const listed = [...local.options.filter((o) => o.known), ...fromLists]
  const options: Option[] = [
    ...listed.filter((o) => isExact(o, text)), ...listed.filter((o) => !isExact(o, text)), // ETHUSDT before a watchlist's ETHUSDT.P
    ...local.options.filter((o) => !o.known && !fromLists.some((h) => h.symbol === o.symbol)),
  ]
  return { options, problem: local.problem, settled: q === text.trim() && Boolean(lists.data || lists.error || !q) }
}

export function SymbolSearch({ meta }: { meta: Meta }) {
  const open = useStore((s) => s.searchOpen)
  const addMode = useStore((s) => s.searchAdd)
  const replacing = useStore((s) => s.searchReplace)
  const extras = useStore((s) => s.extraSymbols)
  const [text, setText] = useState('')
  const [active, setActive] = useState(0)
  const [waiting, setWaiting] = useState<'open' | 'add' | null>(null) // Enter was pressed before the symbol lists answered

  useEffect(() => {
    setWaiting(null)
    if (!open) return
    setText(getUi().searchSeed)
    setUi({ searchSeed: '' })
    setActive(0)
  }, [open])

  const { options, problem, settled } = useSymbolOptions(text, open, watchOrder(meta, extras), meta)
  const sel = Math.min(active, options.length - 1)
  const close = () => setState({ searchOpen: false, searchAdd: false, searchReplace: null })
  const choose = (o: Option, add: boolean) => {
    if (replacing) replaceSymbol(replacing, o.symbol, meta)
    else if (add || addMode) addSymbol(o.symbol, meta)
    setState({ symbol: o.symbol, searchOpen: false, searchAdd: false, searchReplace: null })
  }

  // the answer that Enter waited for: until then the top row may be a guess at the wrong market (AMD as IDX:AMD)
  useEffect(() => { if (open && waiting && settled) { setWaiting(null); if (options[0]) choose(options[0], waiting === 'add') } })
  const list = useRef<HTMLUListElement>(null)
  useEffect(() => { list.current?.children[sel]?.scrollIntoView({ block: 'nearest' }) }, [sel])

  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault()
      setWaiting(null)
      if (options.length) setActive((sel + (e.key === 'ArrowDown' ? 1 : -1) + options.length) % options.length)
    } else if (e.key === 'Enter' && options[sel]) {
      e.preventDefault()
      if (!settled && sel === 0 && !(options[0].known && isExact(options[0], text))) setWaiting(e.shiftKey ? 'add' : 'open')
      else choose(options[sel], e.shiftKey)
    }
  }

  return (
    <Dialog open={open} onClose={close} label="Search symbol" className="ss">
      <div className="ss-box">
        <label className="ss-title" htmlFor="ss-input">Search a stock or coin</label>
        <input id="ss-input" className="input ss-input num" autoFocus autoComplete="off" spellCheck={false}
          role="combobox" aria-expanded={options.length > 0} aria-controls="ss-list"
          aria-activedescendant={options[sel] ? `ss-opt-${sel}` : undefined}
          placeholder="BBRI, NVDA, BTCUSDT.P, or BYBIT:ETHUSDT" value={text}
          onChange={(e) => { setText(e.target.value); setActive(0); setWaiting(null) }} onKeyDown={onKey} />
        <ul id="ss-list" ref={list} role="listbox" aria-label="Matches" className="ss-list">
          {options.map((o, i) => (
            <li key={o.symbol} id={`ss-opt-${i}`} role="option" aria-selected={i === sel} className="ss-opt"
              onMouseMove={() => setActive(i)} onClick={(e) => choose(o, e.shiftKey)}>
              <b className="num">{o.symbol}</b>
              <span className="mute">{o.known ? venueOf(o.symbol, meta) : o.note}</span>
            </li>
          ))}
        </ul>
        {problem && <p className="ss-msg">{problem}</p>}
        {waiting && <p className="ss-msg mute" role="status">Looking up {text.trim().toUpperCase()}</p>}
        {!problem && !options.length && <p className="ss-msg mute">Type a ticker. Your watchlist is filtered as you type.</p>}
        <p className="ss-foot mute">
          <span><kbd>↑</kbd> <kbd>↓</kbd> move</span>{replacing
            ? <span><kbd>Enter</kbd> replace {replacing.split(':').pop()}</span>
            : addMode
            ? <span><kbd>Enter</kbd> add to watchlist</span>
            : <><span><kbd>Enter</kbd> open</span><span><kbd>⇧ Enter</kbd> open and add to watchlist</span></>}<span><kbd>Esc</kbd> close</span>
        </p>
      </div>
    </Dialog>
  )
}
