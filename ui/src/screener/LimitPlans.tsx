// Limit-entry plans in the Screener popup (src/lemma/screener/limits.py), crypto only: the line under a setup, and a
// long and a short plan for every coin. Untested: no backtest covers limit entries. Paper only.
import { ChartCandlestick } from 'lucide-react'
import { useMemo, useState } from 'react'
import type { LimitPlan, ScanCoin, ScanResult, ScanRow, Side } from '../api'
import { Info, Segmented } from '../components/ui'
import { fmtNum, fmtPrice, tickerOf } from '../lib/format'
import { coinRows } from './coinrows'
import { RankCell, RankHead } from './Ranking'
import { PaperButton, type PaperOpen } from './PaperOpen'
import { VenueLogos } from './VenueLogos'

const PAGE = 100
const SIDES: Record<string, Side | null> = { 'Long and short': null, Long: 'long', Short: 'short' }

export const away = (from: number, v: number) => {
  const d = ((v - from) / from) * 100
  return `${d >= 0 ? '+' : ''}${fmtNum(d, 1)}%`
}
const when = (t: number, tz: string) => new Date(t * 1000).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: tz })
const cap = (s: string) => s[0].toUpperCase() + s.slice(1)

export const limitWhy = (p: LimitPlan) =>
  `${p.thesis} Invalidation: ${p.invalidation} The level runs from ${p.zone[0]} to ${p.zone[1]}. Risking the normal amount makes the `
  + `position about ${fmtNum(p.size_pct, 0)}% of the balance, before the position cap. Fees cost ${fmtNum(p.cost_r, 2)}R.`
  + (p.tps?.length ? ` The strategy's part exits stay at the same prices: ${p.tps.map((t) => `${fmtNum(t.pct, 0)}% at ${fmtNum(t.r, 1)}R`).join(', ')}.` : '')

function Actions({ paper, symbol, spec, side, p, jobId, onChart }: {
  paper: PaperOpen; symbol: string; spec: string; side: Side; p: LimitPlan; jobId: string | null; onChart: () => void
}) {
  return (
    <td className="scn-act">
      <PaperButton paper={paper} setup={{ symbol, spec, side, order: 'limit' }} jobId={jobId} expires={p.expires} />
      <button type="button" className="scr-icon" title="Open the chart with the limit plan drawn"
        aria-label={`Open the ${tickerOf(symbol)} chart with the ${side} limit plan drawn`} onClick={onChart}>
        <ChartCandlestick size={15} strokeWidth={1.6} />
      </button>
    </td>
  )
}

/** The line under a setup, in the same columns as its market plan. Its reasoning opens with the setup's row above. */
export function SetupLimit({ r, p, ranked, tz, paper, jobId, onChart }: {
  r: ScanRow; p: LimitPlan; ranked: boolean; tz: string; paper: PaperOpen; jobId: string | null; onChart: () => void
}) {
  const target = p.targets[p.targets.length - 1]
  return (
    <tr className="scn-lim">
      <td />{ranked ? <td /> : null}
      <th scope="row" className="scn-left"><span className="mute">{tickerOf(r.symbol)} limit plan</span><span className="scn-sub">Untested</span></th>
      <td />
      <td className="scn-left"><span className="mute">{cap(p.level)}</span><span className="scn-sub num">until {when(p.expires, tz)}</span></td>
      <td className="num">{fmtPrice(r.symbol, p.entry)}<span className="scn-sub">{away(r.plan.entry, p.entry)}</span></td>
      <td className="num">{fmtPrice(r.symbol, p.stop)}<span className="scn-sub">{away(p.entry, p.stop)}</span></td>
      <td className="num">{fmtPrice(r.symbol, target)}<span className="scn-sub">{away(p.entry, target)}</span></td>
      <td className="num">{fmtNum(p.rr, 1)}</td>
      <td className="scn-wide" />
      <Actions paper={paper} symbol={r.symbol} spec={r.spec} side={r.side} p={p} jobId={jobId} onChart={onChart} />
    </tr>
  )
}

export function CoinPlans({ res, tz, paper, jobId, onChart }: {
  res: ScanResult; tz: string; paper: PaperOpen; jobId: string | null
  onChart: (c: ScanCoin, side: Side, p: LimitPlan) => void
}) {
  const [side, setSide] = useState('Long and short')
  const [search, setSearch] = useState('')
  const [all, setAll] = useState(false)
  const rows = useMemo(() => coinRows(res.coins ?? [], SIDES[side], search), [res.coins, side, search])
  const ranked = !!res.coins?.some((c) => c.coin_rank)
  if (!res.coins) return <p className="scn-empty mute">This scan was made before limit plans. Press Run for a new one.</p>
  return (
    <>
      <p className="scn-note">
        {res.coins.filter((c) => c.long).length} long and {res.coins.filter((c) => c.short).length} short limit plans, all untested: a level backs each one, not a strategy.
        <Info label="How these plans are made">
          {res.coins_note} The limit waits at the nearest open fair value gap, order block, or support or resistance with 3 or more touches, 0.25 to 3 ATR
          from the price. The stop goes past that level, at least 1 ATR from the limit. The target is 2R for intraday and 3R for swing. A plan is left out when
          its fees are over 0.5R, or when the limit or stop is more than 50% away. The order ends after 10 candles, or when the price
          reaches the target first. With no strategy behind it, a plan is never graded above D.
        </Info>
      </p>
      <div className="scn-filter">
        <input className="input scr-search" placeholder="Search…" value={search} onChange={(e) => setSearch(e.target.value)} aria-label="Search coins" />
        <Segmented options={Object.keys(SIDES)} value={side} onChange={setSide} label="Side" />
        <span className="num mute">{rows.length} plans</span>
      </div>
      {rows.length ? (
        <div className="scn-wrap">
          <table className="scn-table">
            <thead>
              <tr>
                <th scope="col">Grade</th>{ranked ? <RankHead coins /> : null}<th scope="col">Risk</th><th scope="col" className="scn-left">Coin</th><th scope="col">Side</th>
                <th scope="col" className="scn-left">Level</th><th scope="col">Checks</th><th scope="col">Price</th><th scope="col">Limit</th>
                <th scope="col">Stop</th><th scope="col">Target</th><th scope="col">R:R</th><th scope="col" className="scn-left">Valid until</th>
                <th scope="col"><span className="sr-only">Paper limit order and chart</span></th>
              </tr>
            </thead>
            <tbody>
              {(all ? rows : rows.slice(0, PAGE)).map(({ c, side: s, p }) => (
                <tr key={`${c.symbol}:${s}`}>
                  <td><span className="ts-grade" data-grade={p.grade} title={`${p.why.join('. ')}.`} aria-label={`Trade grade ${p.grade}`}>{p.grade}</span></td>
                  {ranked ? <RankCell r={{ coin_rank: c.coin_rank?.[s] ?? null }} /> : null}
                  <td><span className="scn-risk" data-risk={p.risk}>{p.risk}</span></td>
                  <th scope="row" className="scn-left"><b>{tickerOf(c.symbol)}</b><VenueLogos venues={c.venues} symbol={c.symbol} /></th>
                  <td className={s === 'long' ? 'up' : 'dn'}>{s === 'long' ? 'Long' : 'Short'}</td>
                  <td className="scn-left">
                    <span className="scn-status">{cap(p.level)} <span className="mute num">{c.tf}</span><Info label="Limit plan">{limitWhy(p)} {p.against}</Info></span>
                    <span className="scn-sub">Untested</span>
                  </td>
                  <td className="num">{p.met}/{p.total}</td>
                  <td className="num">{fmtPrice(c.symbol, c.price)}</td>
                  <td className="num">{fmtPrice(c.symbol, p.entry)} <span className="mute">{away(c.price, p.entry)}</span></td>
                  <td className="num">{fmtPrice(c.symbol, p.stop)} <span className="mute">{away(p.entry, p.stop)}</span></td>
                  <td className="num">{fmtPrice(c.symbol, p.targets[0])} <span className="mute">{away(p.entry, p.targets[0])}</span></td>
                  <td className="num">{fmtNum(p.rr, 1)}</td>
                  <td className="scn-left"><span className="mute">{when(p.expires, tz)}</span></td>
                  <Actions paper={paper} symbol={c.symbol} spec={`limit:${res.kind}`} side={s} p={p} jobId={jobId} onChart={() => onChart(c, s, p)} />
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : <p className="scn-empty mute">{search.trim() ? `No plan matches “${search.trim()}”.` : 'No coin has a usable level in reach.'}</p>}
      {!all && rows.length > PAGE ? (
        <button type="button" className="btn btn-quiet" onClick={() => setAll(true)}>Show all {rows.length} plans</button>
      ) : null}
    </>
  )
}
