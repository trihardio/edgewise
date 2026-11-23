// The watchlist panel: symbols grouped by market with last price, change and change %, and under it the
// selected symbol's details. Selecting a row sets store.symbol.
import { ChevronDown, ChevronRight, Plus, X } from 'lucide-react'
import { useEffect, useRef } from 'react'
import type { Meta, Query, Quote } from '../api'
import { marketOpen, useNow } from '../chart/clock'
import { prefs, toggleGroup } from '../chart/prefs'
import { addSymbol, prefetchCandles, removeSymbol, venueOf, type WatchGroup } from '../chart/state'
import { fmtPct, fmtPrice, fmtSigned, marketOf, priceDecimals, tickerOf, tone } from '../lib/format'
import { setState, useStore } from '../lib/store'
import { Skeleton } from './ui'

export function Watchlist({ meta, groups, quotes }: { meta: Meta; groups: WatchGroup[]; quotes: Query<{ quotes: Quote[] }> }) {
  const symbol = useStore((s) => s.symbol)
  const tf = useStore((s) => s.tf)
  const collapsed = prefs.use((p) => p.collapsed)
  const list = useRef<HTMLDivElement>(null)
  const bySymbol = new Map(quotes.data?.quotes.map((q) => [q.symbol, q]))
  const order = groups.flatMap((g) => g.rows.map((r) => r.symbol))
  const tabStop = order.includes(symbol) ? symbol : order[0] // one tab stop; arrow keys move the selection

  // Warm the neighbours' candles so stepping through the list is instant; keep focus on the selected row.
  const orderKey = order.join(',')
  useEffect(() => {
    const syms = orderKey.split(',')
    const i = syms.indexOf(symbol)
    if (i >= 0) [syms[i - 1], syms[i + 1]].forEach((s) => s && prefetchCandles(s, tf))
    const el = list.current
    const on = el?.querySelector<HTMLButtonElement>('[aria-current="true"]')
    on?.scrollIntoView({ block: 'nearest' }) // the selected row stays visible when the details block squeezes the list
    if (el && el.contains(document.activeElement) && document.activeElement?.classList.contains('wl-pick')) on?.focus()
  }, [symbol, tf, orderKey])

  const remove = (s: string) => removeSymbol(s, meta)

  return (
    <section className="wl" aria-label="Watchlist">
      <header className="pn-head">
        <h2>Watchlist</h2>
        <button type="button" className="tb-btn tb-icon" onClick={() => setState({ searchOpen: true })} aria-label="Add symbol" title="Add symbol (⌘K, then ⇧ Enter)">
          <Plus size={18} strokeWidth={1.6} aria-hidden="true" />
        </button>
      </header>
      <div className="wl-cols" aria-hidden="true">
        <span>Symbol</span><span>Last</span><span>Chg</span><span>Chg%</span>
      </div>
      <div className="wl-list" ref={list}>
        {quotes.error && !quotes.data && (
          <p className="wl-error">
            Prices didn't load: {quotes.error.message}{' '}
            <button type="button" className="btn btn-quiet btn-sm" onClick={quotes.refresh}>Try again</button>
          </p>
        )}
        {groups.map((g) => {
          const shut = collapsed.includes(g.label)
          return (
            <section key={g.label} aria-label={g.label}>
              <button type="button" className="wl-group" aria-expanded={!shut} onClick={() => toggleGroup(g.label)}>
                {shut ? <ChevronRight size={14} strokeWidth={1.8} aria-hidden="true" /> : <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />}
                {g.label}
              </button>
              {!shut && (
                <ul>
                  {g.rows.map(({ symbol: s, removable }) => {
                    const q = bySymbol.get(s)
                    const on = s === symbol
                    const dec = q?.last != null ? priceDecimals(s, q.last) : 2
                    return (
                      <li key={s} className="wl-row" data-on={on}>
                        <button type="button" className="wl-pick" aria-current={on} tabIndex={s === tabStop ? 0 : -1} title={`${s} · ${venueOf(s, meta)}`} onClick={() => setState({ symbol: s })}>
                          <b>{tickerOf(s)}</b>
                          {q ? (
                            q.error ? (
                              <span className="wl-bad num mute" title={q.error}>—<span className="sr-only">No price: {q.error}</span></span>
                            ) : (
                              <>
                                <span className="num">{fmtPrice(s, q.last)}</span>
                                <span className={'num ' + tone(q.change)}>{fmtSigned(q.change, dec)}</span>
                                <span className={'num ' + tone(q.change_pct)}>{fmtPct(q.change_pct)}</span>
                              </>
                            )
                          ) : quotes.loading ? (
                            <>
                              <span><Skeleton w={52} h={12} /></span><span><Skeleton w={40} h={12} /></span><span><Skeleton w={44} h={12} /></span>
                            </>
                          ) : (
                            <span className="wl-bad num mute">—</span>
                          )}
                        </button>
                        {removable && (
                          <button type="button" className="wl-remove" aria-label={`Remove ${s} from the watchlist`} title="Remove from watchlist" onClick={() => remove(s)}>
                            <X size={14} strokeWidth={1.6} aria-hidden="true" />
                          </button>
                        )}
                      </li>
                    )
                  })}
                </ul>
              )}
            </section>
          )
        })}
      </div>
    </section>
  )
}

/** Under the list: the selected symbol, its last price and change since the previous daily close, and whether its market is open. */
export function SymbolDetails({ meta, symbol, quote, listed }: { meta: Meta; symbol: string; quote: Quote | undefined; listed: boolean }) {
  const now = useNow(30_000)
  const market = marketOf(symbol)
  const open = marketOpen(symbol, meta.display_timezone, now)
  const dec = quote?.last != null ? priceDecimals(symbol, quote.last) : 2
  const t = quote?.error ? '' : tone(quote?.change)
  return (
    <section className="sd" aria-label={`${tickerOf(symbol)} details`}>
      <h2 className="sd-ticker" title={symbol}>{tickerOf(symbol)}</h2>
      <p className="mute sd-where">{venueOf(symbol, meta)} · {meta.markets[market].name}</p>
      {quote?.error ? (
        <p className="mute sd-error" title={quote.error}>No quote: {quote.error}</p>
      ) : (
        <>
          <p className="sd-last"><b className="num">{fmtPrice(symbol, quote?.last)}</b><span className="mute">{meta.markets[market].currency}</span></p>
          <p className={'sd-chg num ' + t}>{fmtSigned(quote?.change, dec)} <span>{fmtPct(quote?.change_pct)}</span></p>
        </>
      )}
      <p className="sd-open"><i className="dot" data-on={open} aria-hidden="true" />Market {open ? 'open' : 'closed'}</p>
      <p className="mute sd-ref">vs previous daily close</p>
      {!listed && (
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => addSymbol(symbol, meta)}>
          <Plus size={14} strokeWidth={1.6} aria-hidden="true" />Add to watchlist
        </button>
      )}
    </section>
  )
}
