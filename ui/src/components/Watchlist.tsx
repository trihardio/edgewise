// The watchlist panel: symbols grouped by market with last price, change and change %. Selecting a row sets store.symbol.
// The selected symbol's details sit under it (components/SymbolDetails.tsx).
import { ChevronDown, Plus, X } from 'lucide-react'
import { useEffect, useRef } from 'react'
import type { Meta, Query, Quote } from '../api'
import { prefs, toggleGroup } from '../chart/prefs'
import { prefetchCandles, removeSymbol, venueOf, type WatchGroup } from '../chart/state'
import { fmtPct, fmtPrice, fmtSigned, priceDecimals, tickerOf, tone } from '../lib/format'
import { setState, useStore } from '../lib/store'
import { Collapse, Skeleton } from './ui'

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
    const was = el?.scrollTop
    on?.scrollIntoView({ block: 'nearest' }) // the selected row stays visible when the details block squeezes the list
    if (el && el.scrollTop !== was) { // only when that scroll moved the list: a click on a visible row must not shift it
      // the pinned group header covers the list's top; a row it cuts in half scrolls wholly out from under it (a selected one wholly into view)
      const top = el.getBoundingClientRect().top
      const pinned = Math.max(top, ...[...el.querySelectorAll('.wl-group')].map((h) => h.getBoundingClientRect()).filter((r) => r.top <= top + 1).map((r) => r.bottom))
      const cut = [...el.querySelectorAll<HTMLElement>('.wl-row')].find((r) => { const b = r.getBoundingClientRect(); return b.top < pinned - 0.5 && b.bottom > pinned + 0.5 })
      if (cut) el.scrollTop += cut === on?.closest('.wl-row') ? cut.getBoundingClientRect().top - pinned : cut.getBoundingClientRect().bottom - pinned
    }
    if (el && el.contains(document.activeElement) && document.activeElement?.classList.contains('wl-pick')) on?.focus()
  }, [symbol, tf, orderKey])

  const remove = (s: string) => removeSymbol(s, meta)

  return (
    <section className="wl" aria-label="Watchlist">
      <header className="pn-head">
        <h2>Watchlist</h2>
        <button type="button" className="tb-btn tb-icon" onClick={() => setState({ searchOpen: true, searchAdd: true })} aria-label="Add symbol" title="Add a stock or coin">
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
                <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />{/* turns to point right when the group is shut (chart.css) */}
                {g.label}
              </button>
              <Collapse open={!shut}>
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
              </Collapse>
            </section>
          )
        })}
      </div>
    </section>
  )
}
