// Words and numbers for the Insider screen. Everything a feed sends is third-party data: it is shown as text, and a
// link is built only from an id that matches its chain's format.
import type { OnchainMove, OnchainSide, OnchainSource } from '../api'

const MINUS = '−'
const UNITS: [number, string][] = [[1e12, 'T'], [1e9, 'B'], [1e6, 'M'], [1e3, 'K']]

/** $13.0M, $412K, −$1.10B (signed: +$3.4M). Under a thousand: whole dollars. */
export function usd(v: number | null | undefined, signed = false, digits = 1): string {
  if (v == null || !Number.isFinite(v)) return '—'
  const a = Math.abs(v)
  const unit = UNITS.find(([size]) => a >= size)
  const body = unit ? `$${(a / unit[0]).toFixed(digits)}${unit[1]}` : `$${Math.round(a)}`
  return (v < 0 ? MINUS : signed && v > 0 ? '+' : '') + body
}

/** 7.9s ago, 35s ago, 4 min ago, 2 h ago: the feed tiles' "last". */
export function ago(sec: number): string {
  const s = Math.max(0, sec)
  if (s < 10) return `${s.toFixed(1)}s ago`
  if (s < 90) return `${Math.round(s)}s ago`
  if (s < 5400) return `${Math.round(s / 60)} min ago`
  return `${Math.round(s / 3600)} h ago`
}

/** bc1q4g…wvgn, 0xbe0e…33e8 */
export const short = (addr: string | null | undefined): string => (!addr ? 'unknown' : addr.length <= 14 ? addr : `${addr.slice(0, 6)}…${addr.slice(-4)}`)

/** Who sent or got a move: the label (a learned one ends in "?"), else the short address; "+3" for the other wallets. */
export function who(s: OnchainSide): string {
  const name = s.owner ? `${s.owner}${s.learned ? '?' : ''}` : short(s.addr)
  return s.n > 1 ? `${name} +${s.n - 1}` : name
}

export const SHAPE: Record<string, string> = {
  coinjoin: 'CoinJoin', consolidation: 'Consolidation', batch: 'Batch payout', transfer: 'Transfer', mint: 'Mint', burn: 'Burn',
}

const BTC_TX = /^[0-9a-f]{64}$/
const ETH_TX = /^0x[0-9a-f]{64}$/

/** The transaction on a public explorer, or null when the id is not a well-formed transaction id. */
export function txUrl(m: Pick<OnchainMove, 'chain' | 'id'>): string | null {
  if (m.chain === 'btc' && BTC_TX.test(m.id)) return `https://mempool.space/tx/${m.id}`
  if (m.chain === 'eth' && ETH_TX.test(m.id)) return `https://etherscan.io/tx/${m.id}`
  return null
}

/** The tile line under a feed's name. */
export function sourceLine(s: OnchainSource, now: number): string {
  if (s.status === 'live' && s.last) return `last ${ago(now - s.last)}`
  if (s.status === 'connecting') return 'connecting'
  if (s.status === 'down') return s.note ? `down: ${s.note}` : 'down'
  return s.last ? `idle, last ${ago(now - s.last)}` : 'idle'
}

/** The flow word a row shows, or the shape when no exchange is involved. */
export function flowWord(m: OnchainMove): string {
  if (m.flow === 'to exchange') return `Into ${m.to.owner ?? 'an exchange'}`
  if (m.flow === 'from exchange') return `Out of ${m.from.owner ?? 'an exchange'}`
  if (m.flow === 'exchange to exchange') return 'Exchange to exchange'
  if (m.flow === 'internal') return `${m.from.owner ?? 'Exchange'} internal`
  return SHAPE[m.shape] ?? m.shape
}
