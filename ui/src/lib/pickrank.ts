// The place of a pick in the day's ranking and the test record of that grade: `stock_rank` on IDX swing setups
// (src/lemma/screener/idx_order.py), `coin_rank` on crypto setups (coin_rank.py). The record belongs to names ranked like this one, not to
// this name and not to the setup's own stop and target, so no text here calls it the chance of the setup.
import type { CoinRank, Grade, StockRank } from '../api'

export interface PickRank {
  grade: Grade | null // null: not ranked, and `why` says why
  record: string // under the grade: "rose 53 of 100"
  title: string // the same in one sentence, for a hint and a chip
  why: string[] // whole sentences, for the opened row
}
export interface Ranked { stock_rank?: StockRank | null; coin_rank?: CoinRank | null }

export const SAME_SIDE = 'Shorts win more often than longs, but win less and lose more: compare the record only with others on the same side.'
const said = (a: string[]) => { const s = a.join('; '); return `${s[0].toUpperCase()}${s.slice(1)}.` }

/** null when there is nothing to show: another market, IDX intraday, or a scan saved before 2026-12-25. */
export function pickRank(r: Ranked): PickRank | null {
  const s = r.stock_rank
  if (s && !s.grade) return { grade: null, record: 'not ranked', title: s.why.join(' '), why: s.why }
  if (s) {
    return {
      grade: s.grade, record: `rose ${s.up20_pct} of 100`, title: `Stocks ranked ${s.grade} rose ${s.up20_pct} times in 100 in the test`,
      why: [
        `Place ${s.place} of ${s.of} stocks, ranked ${s.grade}.`, ...s.why,
        `Those that rose gained ${s.win20_pct}% on average, those that fell lost ${Math.abs(s.loss20_pct ?? 0)}%. By year, ${s.worst_year_pct} to ${s.best_year_pct} in 100 rose.`,
        'That is the record of the grade in the test, not a promise for this stock or its stop and target.',
      ],
    }
  }
  const c = r.coin_rank
  if (c === undefined || s !== undefined) return null
  if (!c) return { grade: null, record: '', title: 'Not ranked', why: ['It has no place in the ranking: too new, too small, or not on Binance.'] }
  return {
    grade: c.grade, record: `won ${c.wins} of 100`, title: `Coins ranked ${c.grade} made money ${c.wins} times in 100 in the test`,
    why: [
      `Place ${c.place} of ${c.of} coins, ranked ${c.grade}.`,
      ...(c.why.length ? [`For it: ${said(c.why)}`] : []), ...(c.against.length ? [`Against it: ${said(c.against)}`] : []),
      `Such coins made money ${c.wins} times in 100 over 7 days in the test, and beat the usual coin ${c.beats} times in 100. That is with the ranking's own stop and target, not this setup's.`,
      SAME_SIDE,
    ],
  }
}
