// The paper broker's pending orders for one symbol, as rays the chart's TradingView-style painter draws
// (tvdrawings.ts), read-only: entry, stop and target from the time each was placed. Open positions are PaperLines.tsx.
import { useEffect, useMemo } from 'react'
import { api, fetchCached, getCached, setCached, useQuery, type PaperBook, type PaperPosition, type Query, type TvShape } from '../api'
import { fmtPrice } from '../lib/format'
import { createStore } from './mini'
import { joinBooks } from './paperbook'
import { PAPER_BLUE as BLUE, PAPER_GREEN as GREEN, PAPER_RED as RED } from './paperlayer'

/** Counts the changes made here, so the chart and the Paper panel both read the books again after either makes one:
 * `n` the bots' book (half a minute of price reads), `hand` Rassam's own (D-205). */
const paperRev = createStore({ n: 0, hand: 0 })
export const paperChanged = () => paperRev.set({ n: paperRev.get().n + 1 })

export const HAND = 'paper-hand'
/** A change to his own book: on screen at once (`edit`), then read from the server. `done`: does a read show the change?
 * One already on its way when the change was made does not, and would undo it on screen, so it is read once more. */
export function handChanged(edit?: (b: PaperBook) => PaperBook, done: (b: PaperBook) => boolean = () => true) {
  const was = getCached<PaperBook>(HAND)
  if (was && edit) setCached(HAND, edit(was))
  const again = () => paperRev.set({ hand: paperRev.get().hand + 1 })
  again()
  void fetchCached(HAND, api.paperHand).then((b) => { if (!done(b)) again() }, () => {}) // a failed read: the next one is 20 s away
}
const has = (b: PaperBook, id: string) => b.positions.some((p) => p.id === id)
export const handOpened = (p: PaperPosition) =>
  handChanged((b) => ({ ...b, positions: [p, ...b.positions.filter((x) => x.id !== p.id)] }), (b) => has(b, p.id) || b.trades.some((t) => t.id === p.id))
export const handClosed = (id: string) => handChanged((b) => ({ ...b, positions: b.positions.filter((p) => p.id !== id) }), (b) => !has(b, id))

/** The bots' paper book and Rassam's own as one. His own shows as soon as it is read, without waiting for the bots'. */
export function usePaperBook(): Query<PaperBook> {
  const bots = useQuery<PaperBook>('paper', api.paper, 60_000), mine = useQuery<PaperBook>(HAND, api.paperHand, 20_000)
  const n = paperRev.use((r) => r.n), hand = paperRev.use((r) => r.hand)
  useEffect(() => { if (n) bots.refresh() }, [n]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (hand) mine.refresh() }, [hand]) // eslint-disable-line react-hooks/exhaustive-deps
  const data = useMemo(() => joinBooks(bots.data, mine.data), [bots.data, mine.data])
  return { data, error: mine.error ?? bots.error, loading: bots.loading || mine.loading, refresh: () => { bots.refresh(); mine.refresh() } }
}

function ray(id: string, t: number, price: number, color: string, text: string): TvShape {
  return {
    id, tool: 'LineToolHorzRay', points: [{ t, price }],
    props: { linecolor: color, linewidth: 1, linestyle: 2, text, textcolor: color, fontsize: 11,
      horzLabelsAlign: 'right', vertLabelsAlign: 'top', showPrice: true },
  }
}

export function paperShapes(book: PaperBook | undefined, symbol: string): TvShape[] {
  if (!book) return []
  const px = (v: number) => fmtPrice(symbol, v)
  const out: TvShape[] = []
  for (const o of book.orders) {
    if (o.symbol !== symbol || o.price === null) continue // a market order has no price to show until it fills
    const what = `${o.side === 'long' ? 'Buy' : 'Sell'} ${o.type}`
    out.push(ray(`paper-${o.id}-e`, o.created, o.price, BLUE, `Paper ${what} ${o.qty} @ ${px(o.price)}`),
      ray(`paper-${o.id}-s`, o.created, o.stop, RED, `Stop ${px(o.stop)}`),
      ...(o.target === null ? [] : [ray(`paper-${o.id}-t`, o.created, o.target, GREEN, `Target ${px(o.target)}`)]))
  }
  return out
}
