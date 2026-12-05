// How a strategy did on coins of this size, in one line for a setup (the Screener's `size_test`, D-128).
import type { SizeTest } from '../api'

const signed = (v: number) => `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(2)}R`

/** "Failed on coins this size: −0.27R in 187 trades", and the details for its tooltip. Null when never tested by size. */
export function sizeText(t: SizeTest | null | undefined): { text: string; title: string } | null {
  if (!t) return null
  if (t.result === 'unavailable') {
    return { text: 'Coin size not known in this scan', title: 'Some Binance candles were missing, so this coin could be in another size group. The bot skips it. Run the scan again.' }
  }
  if (t.rank === null) return { text: 'Not tested on coins this size', title: 'Only Binance perps with 30 days of candles were ranked by size.' }
  const group = t.to ? `volume ranks ${t.first} to ${t.to}` : `volume rank ${t.first} and below`
  const at = `This coin is rank ${t.rank}. Tested group: ${group}.`
  if (t.avg_r === undefined || t.trades === undefined) return { text: 'Not proven on coins this size', title: at }
  const result = { supported: 'Weak pass', failed: 'Failed', unknown: 'Not proven' }[t.result]
  return {
    text: `${result} on coins this size: ${signed(t.avg_r)}`,
    title: `${at} In the ${t.period} test: ${t.trades} trades, ${t.win_pct}% won (${t.breakeven_pct}% needed to break even), `
      + `${signed(t.avg_r)} a trade on average${t.avg_r_without_best_3 === undefined ? '' : `, ${signed(t.avg_r_without_best_3)} without its 3 best coins`}.`
      + (t.result === 'supported' ? ' The rule was met, but that is not proof of an edge.' : ''),
  }
}
