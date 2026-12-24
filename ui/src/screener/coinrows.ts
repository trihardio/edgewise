// The rows of the Screener's All coins view (LimitPlans.tsx): one per limit plan.
import type { CoinLimit, ScanCoin, Side } from '../api'

export interface CoinRow { c: ScanCoin; side: Side; p: CoinLimit }

/** Best place in the coin ranking first (a coin without one sits in the middle), then the best score, then the limit nearest the price. */
export function coinRows(coins: ScanCoin[], side: Side | null, search: string): CoinRow[] {
  const q = search.trim().toLowerCase()
  const place = ({ c, side: s }: CoinRow) => { const k = c.coin_rank?.[s]; return k ? k.place / k.of : 0.5 }
  const far = (r: CoinRow) => Math.abs(r.p.entry / r.c.price - 1)
  return coins
    .filter((c) => !q || c.name.toLowerCase().includes(q))
    .flatMap((c) => (['long', 'short'] as const).flatMap((s) => {
      const p = c[s]
      return p && (!side || side === s) ? [{ c, side: s, p }] : []
    }))
    .sort((a, b) => place(a) - place(b) || b.p.score - a.p.score || far(a) - far(b))
}
