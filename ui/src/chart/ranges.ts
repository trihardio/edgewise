// The bottom bar's range buttons: how much time to show, and which timeframe from meta.timeframes fits it.
const DAY = 86_400

export const RANGES = [
  { id: '1D', secs: DAY }, { id: '5D', secs: 5 * DAY }, { id: '1M', secs: 30 * DAY }, { id: '3M', secs: 91 * DAY },
  { id: '6M', secs: 182 * DAY }, { id: 'YTD', secs: 0 }, { id: '1Y', secs: 365 * DAY }, { id: '5Y', secs: 1826 * DAY },
  { id: 'All', secs: 0 },
] as const
export type RangeId = (typeof RANGES)[number]['id']

const UNIT: Record<string, number> = { m: 60, h: 3600, d: DAY, w: 7 * DAY }
export function tfSeconds(tf: string): number | null {
  const m = /^(\d+)([mhdw])$/.exec(tf)
  return m ? Number(m[1]) * UNIT[m[2]] : null
}

const TARGET_BARS = 200 // how many bars a range should show, give or take
const MAX_BARS = 500 // the chart loads 500 bars (chart/state.ts BARS)

/** The span in seconds a range shows now ('All' is every loaded bar). */
export function spanOf(id: RangeId, now = Date.now()): number | 'all' {
  if (id === 'All') return 'all'
  if (id === 'YTD') return (now - Date.UTC(new Date(now).getUTCFullYear(), 0, 1)) / 1000
  return RANGES.find((r) => r.id === id)!.secs
}

/** The timeframe whose bar count (counting 24/7, the most bars a market can have) is nearest 200 and fits the loaded bars. */
export function pickTf(span: number | 'all', tfs: string[]): { tf: string; bars: number | null } {
  const known = tfs.flatMap((tf) => { const s = tfSeconds(tf); return s ? [{ tf, s }] : [] }).sort((a, b) => a.s - b.s)
  if (!known.length) return { tf: tfs[0], bars: null }
  if (span === 'all') return { tf: known[known.length - 1].tf, bars: null }
  const fits = known.filter((k) => span / k.s <= MAX_BARS)
  const pool = fits.length ? fits : [known[known.length - 1]]
  const best = pool.reduce((a, b) => (Math.abs(Math.log(span / b.s / TARGET_BARS)) < Math.abs(Math.log(span / a.s / TARGET_BARS)) ? b : a))
  return { tf: best.tf, bars: Math.round(span / best.s) }
}
