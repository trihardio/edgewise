// The crypto brief's words and rules, kept apart from CryptoBrief.tsx so node can test them.
// A verdict is a reading of the checks so far, never a forecast; the next hours have their own words at the end. A vote
// of null (no data) is not a neutral vote.
import type { CryptoDaySide, CryptoForecast, CryptoGroup, CryptoHour, CryptoRecord, CryptoSide, CryptoVote } from '../api'

export type VerdictKind = 'bull' | 'bear' | 'mixed' | 'none'
export interface VerdictView { kind: VerdictKind; title: string; sub: string }

/** The tile's big word and the line under it. `mixed` says which way it leans, or that it does not. */
export function verdictView(side: CryptoSide): VerdictView {
  const total = side.groups.length
  switch (side.verdict) {
    case 'bull': return { kind: 'bull', title: 'Bull', sub: `${side.groups_voting} of ${total} groups voted` }
    case 'bear': return { kind: 'bear', title: 'Bear', sub: `${side.groups_voting} of ${total} groups voted` }
    case 'mixed': return { kind: 'mixed', title: 'Mixed', sub: side.lean ? `Leaning ${side.lean}` : 'No lean' }
    default: return { kind: 'none', title: 'Not enough data', sub: `${side.groups_voting} of ${total} groups voted; 3 are needed` }
  }
}

export type VoteKind = 'bull' | 'bear' | 'neutral' | 'missing'
/** A missing check reads "No data", never "Neutral". */
export const voteView = (v: CryptoVote): { kind: VoteKind; word: string } =>
  v === 'bull' ? { kind: 'bull', word: 'Bull' } : v === 'bear' ? { kind: 'bear', word: 'Bear' } : v === 'neutral' ? { kind: 'neutral', word: 'Neutral' } : { kind: 'missing', word: 'No data' }

export function tally(groups: CryptoGroup[]) {
  const t = { bull: 0, bear: 0, neutral: 0, missing: 0 }
  for (const g of groups) t[voteView(g.vote).kind]++
  return t
}

/** Net votes with a real minus sign: +2, −1, 0. */
export const netText = (n: number) => (n > 0 ? `+${n}` : n < 0 ? `−${-n}` : '0')

/** "Since 2026-11-20", or why there is no date. */
export const sinceText = (side: CryptoSide) =>
  side.verdict === null ? 'No verdict yet' : side.since ? `Since ${side.since}` : 'Start of this run not known (it needs saved daily briefs)'

const sign = (v: number, d: number) => `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(d)}`
/** A measured average move: +1.2%; a dash when it could not be measured. */
export const evMove = (v: number | null) => (v === null || !Number.isFinite(v) ? '—' : `${sign(v, 1)}%`)
/** A share of periods that rose: 58%. */
export const evShare = (v: number | null) => (v === null || !Number.isFinite(v) ? '—' : `${Math.round(v)}%`)

// ── the next hours ──
/** The price `pct` percent away from the last close. */
export const reachedPrice = (close: number, pct: number) => close * (1 + pct / 100)

/** An hour's call. One decimal, so 54.9% is not shown as 55% beside "No clear lean". */
export function callView(r: Pick<CryptoHour, 'p_up' | 'call'>) {
  const chance = `${(r.p_up * 100).toFixed(1)}% chance higher`
  if (r.call === 'up') return { kind: 'bull', mark: '▲', word: 'Up', chance }
  if (r.call === 'down') return { kind: 'bear', mark: '▼', word: 'Down', chance }
  return { kind: 'neutral', mark: '–', word: 'No clear lean', chance }
}

const pc = (v: number) => `${(v * 100).toFixed(1)}%`
/** How good the direction was when tested, next to the best simple rule (always up, repeat the last candle, ...). */
export function edgeText(f: Pick<CryptoForecast, 'sides'>): string {
  const t = f.sides.btc?.hours[0]?.test ?? f.sides.alts?.hours[0]?.test
  if (!t) return 'No test result for this forecast.'
  return `Trust the range more than the direction: tested on 2024-01 to 2026-10, the ${f.sides.btc ? 'Bitcoin' : 'alts'} 1h direction was right ${pc(t.hit)} of the time, `
    + `against ${pc(t.rule_hit)} for the best simple rule (2026 alone: ${pc(t.hit_2026)} against ${pc(t.rule_hit_2026)}). That is too little to cover trading costs.`
}

/** The next-day direction's one test, and how the range held in it. */
export function dailyEdgeText(name: string, s: CryptoDaySide): string {
  const t = s.test, band = t.bands.close
  return `${name}: tested once on ${t.n.toLocaleString('en-US')} days from 2024-01 to 2026-11, the direction was right ${pc(t.hit)} against ${pc(t.rule_hit)} for the best simple rule`
    + ` (2026 alone: ${pc(t.hit_2026)} against ${pc(t.base_2026)}), ${s.gate === 'passed' ? 'which passed its test' : 'so it has no measured edge and is not shown as a call'}.`
    + (band ? ` The close landed inside the range on ${pc(band.cover)} of those days.` : '')
}

/** The 1-hour forecasts made live and scored since. */
export const recordText = (name: string, r: CryptoRecord | null) =>
  !r ? `${name}: no live 1h forecast has been scored yet.`
    : `${name} live 1h: right ${Math.round(r.hit_pct)}% of ${r.n}${r.calls_hit_pct === null ? '' : `, calls right ${Math.round(r.calls_hit_pct)}% of ${r.calls}`}, close inside the range ${Math.round(r.band_pct)}%.`

/** A saved brief's name in the picker: "2026-12-01 14:00", "2026-12-01 daily". */
export const keyLabel = (key: string) =>
  key.includes('T') ? `${key.slice(0, 10)} ${key.slice(11, 13)}:${key.slice(13)}` : `${key} daily`
