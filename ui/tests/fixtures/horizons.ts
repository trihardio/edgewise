// Made-up price forecasts in the shape of scripts/research/horizons/CONTRACT.md section 2: the ordinary case and the hard ones.
import type { HorizonRow, Horizons } from '../../src/api.ts'

const SPANS: [string, string, string][] = [['1d', '1 day', '2026-12-24'], ['1w', '1 week', '2026-12-31'], ['1m', '1 month', '2027-01-25'], ['3m', '3 months', '2027-03-23'], ['1y', '1 year', '2027-12-23'], ['3y', '3 years', '2029-12-24']]

/** Row `i` of six, its bounds as multiples of `price`. */
export function row(i: number, price: number, wide = [0.012, 0.03, 0.06, 0.11, 0.22, 0.4][i], over: Partial<HorizonRow> = {}): HorizonRow {
  const [span, label, until] = SPANS[i]
  return {
    span, label, until, lo80: price * (1 - wide), lo50: price * (1 - wide / 2), mid: price * (1 + wide / 10), hi50: price * (1 + wide * 0.7), hi80: price * (1 + wide * 1.4),
    p_up: 0.55, base_up: 0.54, base_ok: true, call: null, edge: false, range_ok: true, judge: 'ok', note: '',
    record: { held80: 79.8, forecasts: 9000, periods: 170, from: '2013-01', to: '2026-12', hit: 53.1, hit_base: 52.9 }, ...over,
  }
}
const few: Partial<HorizonRow> = { judge: 'few', range_ok: false, record: { held80: 83.3, forecasts: 1480, periods: 3, from: '2016-02', to: '2026-12', hit: null, hit_base: null } }
const base = { as_of: '2026-12-23', unit: 'pct' as const, method: 'The range is recent volatility scaled to each date.', source: 'vault/30-Research/Horizons.md' }

export const IHSG: Horizons = {
  ...base, symbol: 'IDX:COMPOSITE', name: 'IHSG (Indonesia)', price: 5400.1, verdict: 'In 1 month it should close between 5,076 and 5,854, about 8 times in 10. No span has a direction edge.',
  rows: [0, 1, 2, 3, 4, 5].map((i) => row(i, 5400.1, undefined, i === 5 ? few : i === 3 ? { call: 'up', edge: true, p_up: 0.61, record: { held80: 80.4, forecasts: 3100, periods: 52, from: '2013-01', to: '2026-12', hit: 61.2, hit_base: 55.8 } } : {})),
}
export const BTC: Horizons = {
  ...base, symbol: 'BINANCE:BTCUSDT', name: 'Bitcoin', price: 104250.5, verdict: 'Bitcoin could halve or triple over the years. The near ranges are the useful ones.',
  rows: [0, 1, 2, 3, 4].map((i) => row(i, 104250.5, [0.03, 0.08, 0.17, 0.3, 0.55][i])).concat({ ...row(5, 104250.5, 0.75), hi80: 104250.5 * 6, hi50: 104250.5 * 2.6, mid: 104250.5, ...few, p_up: null, base_up: null, base_ok: false, record: null }),
}
export const TINY: Horizons = { ...base, symbol: 'BINANCE:1000CATUSDT', name: 'The Extremely Long Named Memecoin Of The Unbreakable-Supercalifragilistic Foundation', price: 0.0000012, verdict: 'Only the next week can be judged.', rows: [row(0, 0.0000012, 0.09), row(1, 0.0000012, 0.24)] }
export const YIELD: Horizons = {
  ...base, symbol: 'TVC:US10Y', name: 'US 10-year yield', price: 4.21, unit: 'bp', verdict: 'The yield should close between 3.90% and 4.55% in 1 month, about 8 times in 10.',
  rows: [0, 1, 2, 3].map((i) => ({ ...row(i, 4.21, undefined, { base_ok: false }), lo80: 4.21 - 0.1 * (i + 1), lo50: 4.21 - 0.05 * (i + 1), mid: 4.21, hi50: 4.21 + 0.05 * (i + 1), hi80: 4.21 + 0.11 * (i + 1) })),
}
export const ONE: Horizons = { ...base, symbol: 'IDX:NEWS', name: 'A new listing', price: 50, verdict: 'Too new for more than a day.', rows: [row(0, 50, 0.1, { call: 'down', p_up: 0.44, record: null, note: 'Listed 40 days ago.' })] }
export const ALL = [IHSG, BTC, TINY, YIELD, ONE]
