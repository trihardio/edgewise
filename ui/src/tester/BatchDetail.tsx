// A stocks batch read like a single backtest: Overview (pooled gates and the pooled 1%-risk path), Performance
// summary (in-sample vs out-of-sample), List of trades, Monte Carlo, and Analysis (where the result comes from: the R
// distribution, MAE against MFE, and expectancy by year, weekday, exit, holding time, price and liquidity), then the
// per-stock table. Everything pools every stock's out-of-sample trades; the gates are the single-backtest gates.
import { useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from 'react'
import { api, useQuery, type BatchDemo, type BatchJob, type BatchTrade, type BucketRow, type Verdict } from '../api'
import { BotWait } from '../components/BotWait'
import { EquityChart } from '../components/EquityChart'
import { MetricTiles } from '../desk/ReportVisuals'
import '../desk/report.css'
import { MonteCarlo, type McSubject } from '../components/MonteCarlo'
import { GateList, Info, Notice, Skeleton, VerdictSeal } from '../components/ui'
import { fmtDate, fmtNum, fmtSigned, tickerOf, tone } from '../lib/format'
import { Targets } from './Targets'

const TABS = ['Overview', 'Performance summary', 'List of trades', 'Monte Carlo', 'Analysis', 'Stocks'] as const
type Tab = (typeof TABS)[number]

/** The verdict as a sentence, for someone who does not know the engine's words. */
export const HEADLINE: Record<Verdict, string> = { 'forward-test': 'Passed its tests', iterate: 'Not passed yet', reject: 'Failed its tests' }

const MEANING: Record<Verdict, string> = {
  'forward-test': 'The pooled trades pass every gate. That earns a forward test on paper, not proof of profit.',
  iterate: 'Not through the gates yet, or too few pooled out-of-sample trades to judge. Change one thing and run it again.',
  reject: 'Three or more gates fail on the pooled trades. The evidence does not support this strategy on these stocks.',
}
const EXIT: Record<string, string> = { stop: 'Stop', target: 'Target', exit_rule: 'Exit rule', time_stop: 'Time stop', stop_gap: 'Stop, gapped', end_of_data: 'End of data', flat_time: 'Flat time' }
const exitName = (k: string) => EXIT[k] ?? k.replace(/_/g, ' ')
const dash = (v: number | null | undefined) => v === null || v === undefined || !Number.isFinite(v)
const num = (v: number | null | undefined, d = 2) => (dash(v) ? '—' : fmtNum(v!, d))
const sgn = (v: number | null | undefined, d = 2, unit = '') => (dash(v) ? '—' : fmtSigned(v!, d) + unit)

type Row = [key: string, label: string, fmt: (v: number | null) => string, toned?: boolean]
const PERF: Row[] = [
  ['trades', 'Trades', (v) => num(v, 0)],
  ['win_rate_pct', 'Win rate', (v) => (dash(v) ? '—' : fmtNum(v!, 1) + '%')],
  ['expectancy_r', 'Expectancy per trade', (v) => sgn(v, 3, 'R'), true],
  ['median_r', 'Median trade', (v) => sgn(v, 2, 'R'), true],
  ['profit_factor', 'Profit factor (in R)', (v) => num(v)],
  ['avg_win_r', 'Average winner', (v) => sgn(v, 2, 'R'), true],
  ['avg_loss_r', 'Average loser', (v) => sgn(v, 2, 'R'), true],
  ['below_minus_1r_pct', 'Trades worse than -1R', (v) => (dash(v) ? '—' : fmtNum(v!, 1) + '%')],
  ['max_consec_losses', 'Longest losing streak', (v) => num(v, 0)],
  ['avg_trade_pct', 'Average trade, net % of the position', (v) => sgn(v, 2, '%'), true],
  ['avg_win_pct', 'Average winner, net %', (v) => sgn(v, 2, '%'), true],
  ['avg_loss_pct', 'Average loser, net %', (v) => sgn(v, 2, '%'), true],
  ['best_trade_pct', 'Best trade, net %', (v) => sgn(v, 1, '%'), true],
  ['worst_trade_pct', 'Worst trade, net %', (v) => sgn(v, 1, '%'), true],
  ['avg_bars', 'Average bars held', (v) => num(v, 1)],
  ['return_pct', 'Return of the pooled path', (v) => sgn(v, 1, '%'), true],
  ['max_drawdown_pct', 'Max drawdown of the pooled path', (v) => (dash(v) ? '—' : fmtNum(v!, 1) + '%')],
]

// ── Overview ────────────────────────────────────────────────────────────────
function Overview({ job, tz, onRefresh }: { job: BatchJob; tz: string; onRefresh: () => void }) {
  const d = job.detail!
  const passed = Object.values(d.gates).filter((g) => g.pass).length
  const total = Object.keys(d.gates).length
  return (
    <>
      <section className="bd-gates" aria-label="Gates on the pooled trades">
        <VerdictSeal verdict={d.verdict} passed={passed} total={total} note={`${passed} of ${total} gates passed, on every stock's out-of-sample trades pooled`} />
        <p className="side-note">{MEANING[d.verdict]}</p>
        <GateList gates={d.gates} stampKey={`batch:${job.job_id}`} />
      </section>
      <Targets key={job.spec} spec={job.spec} results={job.targets} onSaved={onRefresh} />
      {d.demo ? <Demo demo={d.demo} tz={tz} /> : (
        <Notice title="No demo account for this run">Runs saved before the demo account was added do not keep each trade's stop. Run it again to see the balance.</Notice>
      )}
      {d.equity.length > 1
        ? <EquityChart equity={d.equity} cut={null} tz={tz} label="Out-of-sample, all stocks pooled" />
        : <Notice title="No pooled path">Fewer than two exits out of sample.</Notice>}
      <p className="mute ts-note">Pooled path, account of 100.
        <Info label="How this path is built">The line is an account of 100 taking every stock's out-of-sample trades in exit order, each risking {fmtNum(d.risk_pct, 2)}% of the account.
        Positions that overlap in time are not modelled, so read its swings, not its level. The drawdown gate uses this path; 2× costs uses each stock's own 2×-cost run.</Info></p>
    </>
  )
}

// ── Demo account ────────────────────────────────────────────────────────────
const money = (cur: string, v: number) => (cur === 'IDR' ? `Rp ${fmtNum(v / 1e6, 1).replace(/\.0$/, '')} jt` : `$${fmtNum(v, 0)}`)

function Demo({ demo, tz }: { demo: BatchDemo; tz: string }) {
  const up = demo.end >= demo.start
  return (
    <section aria-label="Demo account">
      <MetricTiles metrics={[
        { label: 'Demo balance', value: money(demo.currency, demo.end), tone: up ? 'good' : 'bad', note: `from ${money(demo.currency, demo.start)}` },
        { label: 'Return', value: sgn(demo.return_pct, 2, '%'), tone: up ? 'good' : 'bad',
          note: demo.orders ? `${sgn(demo.return_p5, 0, '%')} to ${sgn(demo.return_p95, 0, '%')} over ${demo.orders} orders`
            : `${fmtDate(demo.first, tz)} to ${fmtDate(demo.last, tz)}` },
        { label: 'Max drawdown', value: `${num(demo.max_drawdown_pct, 1)}%`,
          tone: demo.halt_at ? 'bad' : 'neutral', note: demo.halt_at ? `hit the ${demo.halt_pct}% halt on ${fmtDate(demo.halt_at, tz)}` : undefined },
        { label: 'Trades taken', value: String(demo.taken), note: demo.skipped ? `${demo.skipped} skipped, no room` : 'none skipped' },
      ]} />
      {demo.curve.length > 1 && <EquityChart equity={demo.curve} cut={null} tz={tz} label={`Demo account, ${demo.currency}`} />}
      <p className="mute ts-note">One account, out-of-sample trades of every stock in time order.
        <Info label="How the demo account works">One account starting at {money(demo.currency, demo.start)}, taking the out-of-sample trades of every stock in time order under config/risk.yaml:
        1% risk a trade, 20% max position, 5% max open risk, the stock bucket cap and no borrowing. Sized on the balance at entry in whole lots; a trade with no room left is skipped.
        Not modelled: the daily loss stop and the same-cluster limit. The drawdown halt is shown, not applied.
        When several stocks enter at once and only some fit, which ones get the room changes the result a lot, so the account is run in {demo.orders ?? 1} random orders of those entries:
        the figures are the median run, the Return note gives the 5th to 95th percentile. Jobs run before 2026-12-13 took them in ticker order.</Info></p>
    </section>
  )
}

// ── Performance summary ─────────────────────────────────────────────────────
function Perf({ job }: { job: BatchJob }) {
  const s = job.detail!.stats
  return (
    <table className="table tests-results">
      <thead><tr><th scope="col">Measure, pooled over every stock</th><th scope="col" className="r">In-sample</th><th scope="col" className="r">Out-of-sample</th></tr></thead>
      <tbody>
        {PERF.map(([key, label, fmt, toned]) => (
          <tr key={key}>
            <th scope="row">{label}</th>
            {(['is', 'oos'] as const).map((k) => {
              const v = s[k][key]
              const n = typeof v === 'number' ? v : null
              return <td key={k} className={`r num ${toned ? tone(n) : ''}`}>{fmt(n)}</td>
            })}
          </tr>
        ))}
        <tr><th scope="row">Expectancy at 2× costs (each stock's own run, all trades)</th><td className="r num mute">—</td>
          <td className={`r num ${tone(s.x2_expectancy_r)}`}>{sgn(s.x2_expectancy_r, 3, 'R')}</td></tr>
      </tbody>
    </table>
  )
}

// ── List of trades ──────────────────────────────────────────────────────────
type TKey = 'symbol' | 'entry_time' | 'exit_time' | 'pct' | 'r' | 'mfe_r' | 'mae_r' | 'bars' | 'reason'
const PAGE = 200

function Trades({ trades, tz, ids, onOpen, coins = false }: { trades: BatchTrade[]; tz: string; ids: Map<string, string>; onOpen: (id: string) => void; coins?: boolean }) {
  const [sort, setSort] = useState<{ key: TKey; dir: 1 | -1 }>({ key: 'exit_time', dir: 1 })
  const [shown, setShown] = useState(PAGE)
  const rows = useMemo(() => [...trades].sort((a, b) => {
    const x = a[sort.key], y = b[sort.key]
    if (x === y) return 0
    if (x === null) return 1
    if (y === null) return -1
    return (x < y ? -1 : 1) * sort.dir
  }), [trades, sort])
  if (!trades.length) return <Notice title="No trades">No stock traded out of sample.</Notice>
  const head = (key: TKey, label: string, right = true) => (
    <th scope="col" className={right ? 'r' : undefined} aria-sort={sort.key === key ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'}>
      <button type="button" className="tests-sort" onClick={() => setSort((s) => ({ key, dir: s.key === key ? (-s.dir as 1 | -1) : 1 }))}>
        {label}{sort.key === key && <span aria-hidden="true" className="tests-sort-dir">{sort.dir === 1 ? 'asc' : 'desc'}</span>}
      </button>
    </th>
  )
  return (
    <>
      <table className="table tests-trades">
        <thead>
          <tr>
            {head('symbol', coins ? 'Coin' : 'Stock', false)}{head('entry_time', 'Entry time', false)}{head('exit_time', 'Exit time', false)}
            {head('pct', 'Net %')}{head('r', 'R')}{head('mfe_r', 'MFE R')}{head('mae_r', 'MAE R')}{head('bars', 'Bars')}{head('reason', 'Exit reason', false)}
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, shown).map((t, i) => (
            <tr key={i}>
              <td>{ids.has(t.symbol)
                ? <button type="button" className="linklike" onClick={() => onOpen(ids.get(t.symbol)!)} title="Open this stock's full result">{tickerOf(t.symbol)}</button>
                : tickerOf(t.symbol)}</td>
              <td className="num">{fmtDate(t.entry_time, tz, true)}</td>
              <td className="num">{fmtDate(t.exit_time, tz, true)}</td>
              <td className={`r num ${tone(t.pct)}`}>{sgn(t.pct, 2, '%')}</td>
              <td className={`r num ${tone(t.r)}`}>{sgn(t.r, 2)}</td>
              <td className="r num">{sgn(t.mfe_r, 2)}</td>
              <td className="r num">{sgn(t.mae_r, 2)}</td>
              <td className="r num">{t.bars}</td>
              <td>{exitName(t.reason)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {shown < rows.length && (
        <p className="ts-note">
          <span className="mute num">{fmtNum(shown, 0)} of {fmtNum(rows.length, 0)} shown. </span>
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setShown((v) => v + PAGE * 5)}>Show {fmtNum(Math.min(PAGE * 5, rows.length - shown), 0)} more</button>
        </p>
      )}
    </>
  )
}

// ── Analysis ────────────────────────────────────────────────────────────────
function RHist({ bins }: { bins: { lo: number; hi: number; trades: number }[] }) {
  const max = Math.max(1, ...bins.map((b) => b.trades))
  const total = bins.reduce((a, b) => a + b.trades, 0)
  return (
    <figure className="bd-card">
      <figcaption><b>R distribution</b><span className="mute"> · out-of-sample trades by result in R (clipped to -3..10)</span></figcaption>
      <div className="bd-hist" role="img" aria-label={`Histogram of ${total} trades by R`}>
        {bins.map((b, i) => (
          <div key={b.lo} className="bd-hcol" title={`${fmtSigned(b.lo, 1)}R to ${fmtSigned(b.hi, 1)}R: ${fmtNum(b.trades, 0)} trades (${fmtNum(total ? (100 * b.trades) / total : 0, 1)}%)`}>
            <span className="bd-hbar" data-sign={b.hi <= 0 ? 'down' : 'up'} style={{ height: `${(100 * b.trades) / max}%` }} />
            {i % 2 === 0 && <span className="bd-hlab num">{b.lo}</span>}
          </div>
        ))}
      </div>
    </figure>
  )
}

const SX = { lo: -3, hi: 0 }
function Scatter({ trades }: { trades: BatchTrade[] }) {
  const pts = useMemo(() => {
    const ok = trades.filter((t) => t.mfe_r !== null && t.mae_r !== null)
    const step = Math.max(1, Math.ceil(ok.length / 1500)) // every k-th trade: a fixed sample, the same on every render
    return { all: ok, shown: ok.filter((_, i) => i % step === 0) }
  }, [trades])
  const SY = { lo: 0, hi: Math.min(10, Math.max(2, Math.ceil(Math.max(...pts.shown.map((t) => t.mfe_r ?? 0))))) } // the data's range, 2R to 10R
  if (!pts.all.length) return <Notice title="No MFE / MAE">These trades were saved before MFE and MAE were recorded. Run the batch again.</Notice>
  const W = 560, H = 300, P = 34
  const x = (v: number) => P + ((Math.min(Math.max(v, SX.lo), SX.hi) - SX.lo) / (SX.hi - SX.lo)) * (W - P - 8)
  const y = (v: number) => H - P - ((Math.min(Math.max(v, SY.lo), SY.hi) - SY.lo) / (SY.hi - SY.lo)) * (H - P - 8)
  const losers = pts.all.filter((t) => t.r <= 0), winners = pts.all.filter((t) => t.r > 0)
  const ranFirst = losers.filter((t) => (t.mfe_r ?? 0) >= 1).length
  const gaveBack = winners.length ? winners.reduce((a, t) => a + ((t.mfe_r ?? t.r) - t.r), 0) / winners.length : null
  return (
    <figure className="bd-card">
      <figcaption><b>MAE against MFE</b><span className="mute"> · each dot is a trade: how far it went against you (x) and for you (y), in R</span></figcaption>
      <div className="bd-legend"><span><i data-sign="up" />Winner</span><span><i data-sign="down" />Loser</span>
        <span className="mute num">{fmtNum(pts.shown.length, 0)} of {fmtNum(pts.all.length, 0)} trades drawn</span></div>
      <svg viewBox={`0 0 ${W} ${H}`} className="bd-scatter" role="img" aria-label="Scatter of maximum adverse excursion against maximum favourable excursion">
        {[-3, -2, -1, 0].map((v) => <g key={`x${v}`}><line x1={x(v)} x2={x(v)} y1={8} y2={H - P} className={v === -1 ? 'bd-ref' : 'bd-gridline'} /><text x={x(v)} y={H - P + 14} className="bd-ax">{v}R</text></g>)}
        {Array.from({ length: SY.hi + 1 }, (_, v) => v).filter((v) => SY.hi <= 6 || v % 2 === 0).map((v) => <g key={`y${v}`}><line x1={P} x2={W - 8} y1={y(v)} y2={y(v)} className={v === 1 ? 'bd-ref' : 'bd-gridline'} /><text x={P - 6} y={y(v) + 3} className="bd-ax" textAnchor="end">{v}</text></g>)}
        {pts.shown.map((t, i) => (
          <circle key={i} cx={x(t.mae_r!)} cy={y(t.mfe_r!)} r={4.5} data-sign={t.r > 0 ? 'up' : 'down'} className="bd-dot">
            <title>{`${tickerOf(t.symbol)} · ${fmtSigned(t.r, 2)}R · MAE ${fmtSigned(t.mae_r!, 2)}R · MFE ${fmtSigned(t.mfe_r!, 2)}R`}</title>
          </circle>
        ))}
      </svg>
      <p className="mute ts-note">
        {fmtNum(losers.length ? (100 * ranFirst) / losers.length : 0, 0)}% of losers were +1R up before they lost. Winners gave back {num(gaveBack, 2)}R on average from their best point to the exit.
        <Info label="How to read this chart">The vertical line is the stop at -1R, the horizontal one +1R. A break-even stop at +1R would have saved the losers that were +1R up, at the cost of some winners{gaveBack !== null && gaveBack > 1 ? '. Winners gave back a lot: a tighter target or a trailing stop may keep more' : ''}.</Info>
      </p>
    </figure>
  )
}

const BREAKDOWNS: [key: keyof NonNullable<BatchJob['detail']>['breakdown'], title: string, label?: (s: string) => string][] = [
  ['year', 'By entry year'], ['weekday', 'By entry weekday'], ['reason', 'By exit', exitName],
  ['hold', 'By bars held'], ['price', 'By entry price'], ['value', 'By value traded a day'],
]

function Breakdown({ title, rows, label }: { title: string; rows: BucketRow[]; label?: (s: string) => string }) {
  const max = Math.max(0.01, ...rows.map((r) => Math.abs(r.expectancy_r ?? 0)))
  return (
    <figure className="bd-card">
      <figcaption><b>{title}</b><span className="mute"> · expectancy per trade</span></figcaption>
      {!rows.length ? <p className="mute ts-note">No trades.</p> : (
        <table className="bd-bars">
          <tbody>
            {rows.map((r) => {
              const v = r.expectancy_r ?? 0
              return (
                <tr key={r.label} title={`${label ? label(r.label) : r.label}: ${fmtNum(r.trades, 0)} trades, win rate ${num(r.win_rate_pct, 1)}%, average ${sgn(r.avg_trade_pct, 2, '%')} net`}>
                  <th scope="row">{label ? label(r.label) : r.label}</th>
                  <td className="bd-track"><span className="bd-zero" /><span className="bd-bar" data-sign={v < 0 ? 'down' : 'up'}
                    style={{ width: `${(50 * Math.abs(v)) / max}%`, [v < 0 ? 'right' : 'left']: '50%' }} /></td>
                  <td className={`r num ${tone(r.expectancy_r)}`}>{sgn(r.expectancy_r, 2, 'R')}</td>
                  <td className="r num mute">{fmtNum(r.trades, 0)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      )}
    </figure>
  )
}

function Analysis({ job, trades }: { job: BatchJob; trades: BatchTrade[] | undefined }) {
  const d = job.detail!
  return (
    <div className="bd-grid">
      <div className="bd-pair bd-wide">
        <RHist bins={d.r_hist} />
        {trades ? <Scatter trades={trades} /> : <Skeleton h={300} />}
      </div>
      {BREAKDOWNS.map(([k, t, l]) => <Breakdown key={k} title={t} rows={d.breakdown[k] ?? []} label={l} />)}
      <p className="mute ts-note bd-wide">Few trades in a bucket is noise.
        <Info label="How to use the buckets">Buckets with few trades are noise: a bar on 10 trades says little. Look for a pattern across buckets (a price band, a holding time,
        an exit type that always loses) before changing a rule, then change one thing and run the batch again.</Info></p>
    </div>
  )
}

// ── tabs ────────────────────────────────────────────────────────────────────
export function BatchDetail({ job, label, tz, ids, onOpen, stocks, stockCount, onRefresh }: {
  job: BatchJob; label: string; tz: string; ids: Map<string, string>; onOpen: (id: string) => void; stocks: ReactNode; stockCount: number
  onRefresh: () => void
}) {
  const [tab, setTab] = useState<Tab>('Overview')
  const refs = useRef<(HTMLButtonElement | null)[]>([])
  const wantTrades = tab === 'List of trades' || tab === 'Analysis' || tab === 'Monte Carlo'
  const tq = useQuery(wantTrades ? `batch-trades:${job.job_id}` : null, () => api.batchTrades(job.job_id))
  const subject = useMemo<McSubject | null>(() => {
    if (!tq.data) return null
    const t = tq.data.trades
    const cut = t.reduce((m, x) => Math.min(m, x.entry_time), Infinity)
    const last = t.reduce((m, x) => Math.max(m, x.exit_time), 0)
    return {
      id: `batch-${job.job_id}`, ran_at: job.started, name: job.name, symbol: label, tf: job.tf,
      period: `${job.start ?? ''} → ${last ? fmtDate(last, tz) : ''}`, cut: Number.isFinite(cut) ? cut : null,
      costs: job.costs ?? { buy_fee_pct: 0, sell_fee_pct: 0, slippage_bps: 0, lot_size: 0 },
      trades: [...tq.data.is_r.map((r) => ({ r, entry_time: 0 })), ...t.map((x) => ({ r: x.r, entry_time: x.entry_time, score: x.score ?? null }))],
    }
  }, [tq.data, job, label, tz])

  if (!job.detail) return <>{stocks}</> // jobs from before 2026-11-25 have only the per-stock table
  const onKey = (e: KeyboardEvent) => {
    const i = TABS.indexOf(tab)
    const j = e.key === 'ArrowRight' ? (i + 1) % TABS.length : e.key === 'ArrowLeft' ? (i + TABS.length - 1) % TABS.length
      : e.key === 'Home' ? 0 : e.key === 'End' ? TABS.length - 1 : -1
    if (j < 0) return
    e.preventDefault()
    setTab(TABS[j]); refs.current[j]?.focus()
  }
  const at = TABS.indexOf(tab)
  const n = job.detail.stats.oos.trades ?? 0
  const loading = wantTrades && !tq.data
  return (
    <>
      <div className="tests-tabs" role="tablist" aria-label="Batch result detail" onKeyDown={onKey}>
        {TABS.map((t, i) => (
          <button key={t} ref={(el) => { refs.current[i] = el }} type="button" role="tab" id={`bd-tab-${i}`} aria-controls={`bd-panel-${i}`}
            aria-selected={tab === t} tabIndex={tab === t ? 0 : -1} onClick={() => setTab(t)}>
            {t === 'Stocks' && job.market === 'crypto' ? 'Coins' : t}{t === 'List of trades' && <span className="num mute"> {fmtNum(n, 0)}</span>}{t === 'Stocks' && <span className="num mute"> {stockCount}</span>}
          </button>
        ))}
      </div>
      <div key={at} className="tests-panel" role="tabpanel" id={`bd-panel-${at}`} aria-labelledby={`bd-tab-${at}`} tabIndex={0}>
        {tq.error && wantTrades && !tq.data ? <Notice title="Trades did not load">{tq.error.message}</Notice>
          : tab === 'Overview' ? <Overview job={job} tz={tz} onRefresh={onRefresh} />
          : tab === 'Performance summary' ? <Perf job={job} />
          : tab === 'Stocks' ? stocks
          : loading ? <BotWait bot="backtest" move="compute" title="Opening the test" />
          : tab === 'List of trades' ? <Trades trades={tq.data!.trades} tz={tz} ids={ids} onOpen={onOpen} coins={job.market === 'crypto'} />
          : tab === 'Monte Carlo' ? <MonteCarlo bt={subject!} tz={tz} load={(o) => api.batchMonteCarlo(job.job_id, o)} />
          : <Analysis job={job} trades={tq.data?.trades} />}
      </div>
    </>
  )
}
