// Rassam's own paper trades (src/lemma/forwardtest/hand.py, D-205) beside the bots': the two books joined for the
// screen, and the stop and target an instant order takes. Pure, so the tests can run it.
import type { PaperAccount, PaperBook, Side } from '../api'
import { idxTick } from './paperlayer.ts'

/** Both books as one, his own trades first and marked `hand`. One balance a market, with both books' results on it, as
 * the forward-test brief counts it. Either may still be loading. */
export function joinBooks(bots: PaperBook | undefined, mine: PaperBook | undefined): PaperBook | undefined {
  if (!mine) return bots
  const hand = { ...mine, positions: mine.positions.map((p) => ({ ...p, hand: true })), trades: mine.trades.map((t) => ({ ...t, hand: true })) }
  if (!bots) return { ...hand, accounts: {} } // half a balance would pass for the whole one
  const accounts: Record<string, PaperAccount> = { ...bots.accounts }
  for (const [m, a] of Object.entries(mine.accounts)) {
    const b = bots.accounts[m]
    accounts[m] = b ? { ...b, realized: b.realized + a.realized, open_pnl: b.open_pnl + a.open_pnl, equity: b.equity + a.equity - a.start, trades: b.trades + a.trades, wins: b.wins + a.wins } : a
  }
  return {
    as_of: mine.as_of, accounts,
    positions: [...hand.positions, ...bots.positions], orders: [...mine.orders, ...bots.orders],
    trades: [...hand.trades, ...bots.trades].sort((a, b) => b.closed - a.closed), errors: { ...bots.errors, ...mine.errors },
  }
}

/** The stop and target of an order filled now at `price`: the plan's where they are on the right side, else 1 ATR (1% of
 * the price with no ATR) and 2R, the long/short tool's own defaults. So a press never waits for levels to be typed. */
export function instantLevels(side: Side, price: number, atr: number | null, stop: number | null, target: number | null, idx: boolean): { stop: number; target: number } {
  const d = side === 'long' ? 1 : -1, clean = (v: number) => Number(v.toPrecision(10))
  const tick = idx ? idxTick(price) : 0
  let risk = Math.max(atr ?? price * 0.01, tick)
  if (price - risk <= 0) risk = price * 0.01
  const s = stop !== null && d * (price - stop) > tick / 2 ? stop : price - d * risk
  let t = target !== null && d * (target - price) > tick / 2 ? target : price + d * 2 * Math.abs(price - s)
  if (t <= 0) t = price * 0.01 // a short with a stop more than half the price away
  return { stop: clean(s), target: clean(t) }
}
