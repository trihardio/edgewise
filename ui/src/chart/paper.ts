// The paper broker's pending orders for one symbol, as rays the chart's TradingView-style painter draws
// (tvdrawings.ts), read-only: entry, stop and target from the time each was placed. Open positions are PaperLines.tsx.
import type { PaperBook, TvShape } from '../api'
import { fmtPrice } from '../lib/format'
import { createStore } from './mini'
import { PAPER_BLUE as BLUE, PAPER_GREEN as GREEN, PAPER_RED as RED } from './paperlayer'

/** Counts the changes made here, so the chart and the Paper panel both read the book again after either makes one. */
export const paperRev = createStore({ n: 0 })
export const paperChanged = () => paperRev.set({ n: paperRev.get().n + 1 })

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
