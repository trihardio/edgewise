// What the lists and drop-downs of strategies share.
import type { Market, Strategy } from '../api'
import { verdictWord } from '../lib/format'

export const BOOK_KEY = 'book:' // the store keeps one picked strategy: a file path, or this and the book's rule

/** Stock strategies carry a trade kind: the label beside the name, and the Brief pick list the strategy feeds. */
export const KIND_LABEL = { swing: 'Swing', intraday: 'Intraday', bagger: 'Bagger' } as const

export const GROUPS: { market: Market | 'tw' | 'mixed'; label: string }[] = [
  { market: 'idx', label: 'IDX stocks' }, { market: 'us', label: 'US stocks' }, { market: 'crypto', label: 'Crypto' },
  { market: 'tw', label: 'Taiwan stocks' }, { market: 'mixed', label: 'Several markets' },
  { market: 'forex', label: 'Forex' }, { market: 'commodity', label: 'Commodities' },
]

/** A test over many stocks in a few words: "Fail on lq45 · 4/9 gates". */
export const batchWords = (r: NonNullable<Strategy['latest_batch']>) =>
  `${r.verdict_word ? verdictWord(r.verdict_word) : 'tested'} on ${r.universe}${r.gates_total ? ` · ${r.gates_passed}/${r.gates_total} gates` : ''}`
