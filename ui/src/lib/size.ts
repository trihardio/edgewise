// A sized plan in words. The backend sizes every market in price units: quantity × price is the position's value in the
// account's currency. That quantity has a name only where the price is money per unit; elsewhere the value is said instead.
import type { Plan } from '../api'
import { fmtNum, fmtQty, marketOf, tickerOf } from './format.ts'

/** Unit of the price, units in one futures contract, units in its micro contract (CME contract sizes). */
const GOODS: Record<string, [unit: string, contract: number, micro: number | null]> = {
  GC: ['oz', 100, 10], SI: ['oz', 5000, 1000], PL: ['oz', 50, null], PA: ['oz', 100, null], HG: ['lb', 25000, 2500],
  CL: ['barrels', 1000, 100], BZ: ['barrels', 1000, null], NG: ['mmBtu', 10000, 1000],
}

/** `note`: what a futures contract holds, since a size in ounces cannot always be ordered. */
export function sizeWords(symbol: string, p: Pick<Plan, 'qty' | 'lots' | 'lot_size' | 'position_value' | 'currency'>): { amount: string; unit: string; note: string | null } {
  const market = marketOf(symbol), ticker = tickerOf(symbol), qty = fmtQty(p.qty)
  // USDJPY is priced in yen and corn in cents: there the quantity is no number of dollars or bushels, but its value is right
  const worth = { amount: fmtNum(p.position_value, 0), unit: `${p.currency} worth`, note: null }
  if (market === 'crypto') return { amount: qty, unit: ticker.replace(/(\.P)$/, '').replace(/(USDT|USDC|USD|BUSD|IDR)$/, '') || 'units', note: null }
  if (market === 'forex') return /^[A-Z]{3}USD$/.test(ticker) ? { amount: qty, unit: ticker.slice(0, 3), note: null } : worth
  if (market === 'commodity') {
    const good = GOODS[ticker.replace(/\d*!$/, '')]
    if (!good) return worth
    const [unit, contract, micro] = good, least = micro ?? contract
    return { amount: qty, unit, note: `One contract is ${fmtNum(contract, 0)} ${unit}${micro ? `, a micro contract ${fmtNum(micro, 0)}` : ''}.${p.qty < least ? ' This size is less than one, so it cannot be ordered as a future.' : ''}` }
  }
  return { amount: qty, unit: p.lot_size > 1 && p.lots != null ? `shares, ${fmtNum(p.lots, 0)} lots` : 'shares', note: null }
}
