// `npm test`: the symbol details panel's maths (ui/src/lib/details.ts), no browser.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Candle } from '../src/api.ts'
import { changedFrom, epsLabel, fmtBig, performance, ratingOf, seasonDay, seasonals, seasonValueAt, technicals, volumeVsAvg } from '../src/lib/details.ts'

const DAY = 86_400
const at = (iso: string) => Date.parse(iso + 'T00:00:00Z') / 1000
/** one bar a day from `start`, closes from `f(i)` */
const series = (start: string, n: number, f: (i: number) => number, v = 100): Candle[] =>
  Array.from({ length: n }, (_, i) => { const c = f(i); return { t: at(start) + i * DAY, o: c, h: c * 1.01, l: c * 0.99, c, v } })
const near = (a: number | null, b: number, tol = 1e-9) => assert.ok(a != null && Math.abs(a - b) < tol, `${a} vs ${b}`)

test('performance: each period against the close that far back, YTD against last year-end, null when not covered', () => {
  const c = series('2025-01-01', 699, (i) => 100 + i) // 2025-01-01 .. 2026-11-30, close = 100 + day index
  const p = Object.fromEntries(performance(c).map((x) => [x.key, x.ret]))
  const last = c[c.length - 1]
  const idx = (iso: string) => c.findIndex((b) => b.t === at(iso))
  near(p['1W'], (last.c / c[c.length - 8].c - 1) * 100)
  near(p['1M'], (last.c / c[idx('2026-10-30')].c - 1) * 100) // last bar is 2026-11-30
  near(p['YTD'], (last.c / c[idx('2025-12-31')].c - 1) * 100)
  near(p['1Y'], (last.c / c[idx('2025-11-30')].c - 1) * 100)
  const end = series('2025-01-01', 730, (i) => 100 + i) // ends 2026-12-31: a month back is 30 November, half a year 30 June
  const e = Object.fromEntries(performance(end).map((x) => [x.key, x.ret])), on = (iso: string) => end.find((b) => b.t === at(iso))!.c
  near(e['1M'], (end[729].c / on('2026-11-30') - 1) * 100)
  near(e['6M'], (end[729].c / on('2026-06-30') - 1) * 100)
  const short = performance(series('2026-10-01', 40, (i) => 50 + i))
  assert.equal(short.find((x) => x.key === '1Y')?.ret, null) // 40 bars do not reach back a year
  assert.equal(short.find((x) => x.key === 'YTD')?.ret, null) // nor to last year-end
  assert.ok(short.find((x) => x.key === '1W')?.ret != null)
  assert.ok(performance([]).every((x) => x.ret === null))
})

test('seasonDay: 1 March is day 60 in leap and common years; Dec 31 is 365', () => {
  assert.equal(seasonDay(at('2026-03-01')), 60)
  assert.equal(seasonDay(at('2024-03-01')), 60)
  assert.equal(seasonDay(at('2024-02-29')), 60) // the leap day shares day 60 with 1 March (the later bar wins in seasonals)
  assert.equal(seasonDay(at('2024-02-28')), 59)
  assert.equal(seasonDay(at('2026-12-31')), 365)
  assert.equal(seasonDay(at('2024-12-31')), 365)
  assert.equal(seasonDay(at('2026-01-01')), 1)
})

test('seasonals: three years from the previous year-end close, aligned by day of year', () => {
  const c = series('2023-12-01', 1000, (i) => 100 + (i % 365)) // runs into 2026
  const lines = seasonals(c)
  assert.deepEqual(lines.map((l) => l.year), [2024, 2025, 2026])
  const l25 = lines[1]
  const base = c.filter((b) => b.t < at('2025-01-01')).at(-1)!.c
  const jan2 = c.find((b) => b.t === at('2025-01-02'))!
  near(l25.points.find((p) => p[0] === 2)![1], (jan2.c / base - 1) * 100)
  assert.ok(l25.points.every((p, i, a) => !i || p[0] > a[i - 1][0])) // strictly increasing days
  const cur = lines[2]
  assert.ok(cur.points.at(-1)![0] < 366 && seasonValueAt(cur, 1) != null)
  assert.equal(seasonValueAt(cur, 366), null) // after the current year's last bar
  assert.equal(seasonValueAt(l25, 0), null)
  assert.deepEqual(seasonals([]), [])
})

test('seasonals: a year with no earlier close starts from its own first close', () => {
  const lines = seasonals(series('2026-01-05', 60, (i) => 10 + i), 1)
  assert.equal(lines.length, 1)
  near(lines[0].points[0][1], 0)
})

test('technicals: a steady rise votes buy on every average, a steady fall votes sell; too few bars gives null', () => {
  const up = technicals(series('2025-01-01', 400, (i) => 50 + i))!
  assert.equal(up.ma.votes.length, 12)
  assert.equal(up.ma.buy, 12)
  assert.equal(up.ma.label, 'Strong buy')
  assert.equal(up.osc.votes.length, 4)
  const dn = technicals(series('2025-01-01', 400, (i) => 500 - i))!
  assert.equal(dn.ma.sell, 12)
  assert.equal(dn.all.label, 'Strong sell')
  assert.ok(dn.all.score < -0.5 && up.all.score > 0.5)
  assert.equal(technicals(series('2025-01-01', 20, (i) => i + 1)), null)
  // 60 bars: the 100 and 200 averages do not exist yet, so only the 10, 20, 30, 50 averages vote (8 votes)
  assert.equal(technicals(series('2025-01-01', 60, (i) => 50 + i))!.ma.votes.length, 8)
})

test('ratingOf follows TradingView cut-offs', () => {
  assert.deepEqual([1, 0.51, 0.5, 0.11, 0.1, 0, -0.1, -0.11, -0.5, -0.51].map(ratingOf),
    ['Strong buy', 'Strong buy', 'Buy', 'Buy', 'Neutral', 'Neutral', 'Neutral', 'Sell', 'Sell', 'Strong sell'])
})

test('volumeVsAvg: last bar against the 30 before it; null without volume', () => {
  const c = series('2026-01-01', 40, () => 10, 100)
  c[c.length - 1].v = 300
  const v = volumeVsAvg(c)!
  assert.equal(v.avg, 100)
  assert.equal(v.vol, 300)
  near(v.share, 0.75)
  assert.equal(volumeVsAvg(series('2026-01-01', 40, () => 10, 0)), null)
  assert.equal(volumeVsAvg([]), null)
})

test('changedFrom marks the first differing digit onward', () => {
  assert.equal(changedFrom('61,485.2', '61,487.9'), 5)
  assert.equal(changedFrom('999.9', '1,000.0'), 0)
  assert.equal(changedFrom('100', '100'), 3) // unchanged: nothing coloured
  assert.equal(changedFrom(null, '100'), 3) // first value: nothing coloured
})

test('fmtBig and epsLabel', () => {
  assert.equal(fmtBig(52_358_289_555_456), '52.36 T')
  assert.equal(fmtBig(1_236_946_704_833), '1.24 T')
  assert.equal(fmtBig(950_900_000), '950.90 M')
  assert.equal(fmtBig(12_300), '12.30 K')
  assert.equal(fmtBig(0.42), '0.42')
  assert.equal(fmtBig(-2_000_000_000), '-2.00 B')
  assert.equal(fmtBig(null), '—')
  assert.equal(epsLabel('2025-10-30'), "Oct '25")
})
