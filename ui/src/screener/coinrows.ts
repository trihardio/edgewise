// The rows of the Screener's All coins view (LimitPlans.tsx): one per limit plan.
import type { CoinLimit, ScanCoin, Side } from '../api'

export interface CoinRow { c: ScanCoin; side: Side; p: CoinLimit }

/** Best score first, then the limit nearest the price. */
export function coinRows(coins: ScanCoin[], side: Side | null, search: string): CoinRow[] {
  const q = search.trim().toLowerCase()
  const far = (r: CoinRow) => Math.abs(r.p.entry / r.c.price - 1)
  return coins
    .filter((c) => !q || c.name.toLowerCase().includes(q))
    .flatMap((c) => (['long', 'short'] as const).flatMap((s) => {
      const p = c[s]
      return p && (!side || side === s) ? [{ c, side: s, p }] : []
    }))
    .sort((a, b) => b.p.score - a.p.score || far(a) - far(b))
}
