// The Forward test tab: the paper account's day or week (src/lemma/forwardtest/brief.py; plain rules, no AI). Results
// and charts first, then what needs a decision, every closed trade, every open position and each strategy. A strategy
// that keeps losing gets the two ways to improve it: Tune (free) and the Strategy Lab.
import { Check, RefreshCw, Sparkles, SlidersHorizontal, X } from 'lucide-react'
import { useRef, useState, type ReactNode } from 'react'
import {
  api, ApiError, fetchCached, useQuery,
  type Bot, type ForwardBrief as Brief, type ForwardClosed, type ForwardOpen, type ForwardPeriod, type ForwardStrategy, type ForwardUnfilled, type Strategy,
} from '../api'
import { Select } from '../components/Select'
import { Collapse, Info, More, Notice, Segmented, Skeleton, Term } from '../components/ui'
import { startRun } from '../desk/runs'
import { fmtDate, fmtNum, fmtPrice, fmtR, marketOf, PAPER_REASON, tickerOf, tone } from '../lib/format'
import { setState } from '../lib/store'
import { BotRun } from './BotRun'
import { barLayout, stripAt, stripRange } from './forward'
import './forward.css'
import { getJobs, setJobs, useJobs } from './jobs'
import { FORECAST, forwardTask, IMPROVE_BOT } from './tasks'

const PERIODS: Record<string, ForwardPeriod> = { Day: 'day', Week: 'week' }
const MARKET: Record<string, string> = { idx: 'IDX', us: 'US', tw: 'Taiwan', mixed: 'Several markets', crypto: 'Crypto', forex: 'Forex', commodity: 'Commodities' }
const VERDICT: Record<ForwardStrategy['verdict'], string> = {
  waiting: 'No result yet', early: 'Too early', losing: 'Keeps losing', below_backtest: 'Below its backtest',
  no_backtest: 'No backtest', passed: 'Passes',
}
const HOW = { recorded: 'Saved by the Paper button', matched: 'Matched to a scan by its stop', possible: 'Possible match only' } as const

const held = (s: number) => (s < 3_600 ? `${Math.max(1, Math.round(s / 60))} min` : s < 172_800 ? `${fmtNum(s / 3_600, 1)} h` : `${fmtNum(s / 86_400, 1)} days`)
const money = (market: string, v: number) => `${v > 0 ? '+' : ''}${fmtNum(v, market === 'idx' ? 0 : 2)}`
/** "2026-11-29" → "29 Nov"; "2026-W48" → "Week 48, 2026" */
const keyLabel = (key: string) => {
  const w = /^(\d{4})-W(\d{2})$/.exec(key)
  return w ? `Week ${Number(w[2])}, ${w[1]}` : new Date(`${key}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })
}

/** Profit and loss in R, one bar each, around a zero line. */
function RBars({ items, label }: { items: { key: string; name: string; r: number | null; title: string }[]; label: string }) {
  const { zero, bars } = barLayout(items.map((i) => i.r))
  return (
    <figure className="fw-chart">
      <figcaption className="label">{label}</figcaption>
      <ol>
        {items.map((it, i) => (
          <li key={it.key} title={it.title}>
            <span className={`fw-val num ${tone(it.r)}`}>{it.r === null ? '—' : fmtR(it.r, 1)}</span>
            <span className="fw-plot" style={{ '--zero': `${zero}%` } as React.CSSProperties}>
              {bars[i] && <i data-down={bars[i].down || undefined} style={{ top: `${bars[i].top}%`, height: `${bars[i].height}%` }} />}
            </span>
            <span className="fw-name">{it.name}</span>
          </li>
        ))}
      </ol>
    </figure>
  )
}

const targetText = (v: { symbol: string }, t: number | null) => (t === null ? 'none' : fmtPrice(v.symbol, t))

/** One trade's path in R: stop, entry and target as ticks, the worst-to-best range as a bar, where it is now as the dot. */
function Strip({ v, now }: { v: ForwardOpen | ForwardClosed; now: number | null }) {
  const d = v.side === 'long' ? 1 : -1
  const stopR = v.risk ? (d * (v.stop - v.entry) * v.qty) / v.risk : -1
  const range = stripRange([stopR, 0, v.rr, v.best_r, v.worst_r, now])
  const at = (r: number) => `${stripAt(range, r)}%`
  const text = [`now ${fmtR(now, 1)}`, v.best_r !== null && `best ${fmtR(v.best_r, 1)}`, v.worst_r !== null && `worst ${fmtR(v.worst_r, 1)}`,
    `stop ${fmtR(stopR, 1)}`, v.rr !== null && `target ${fmtR(v.rr, 1)}`].filter(Boolean).join(', ')
  return (
    <span className="fw-strip" role="img" aria-label={text} title={text}>
      <i className="fw-tick" data-kind="stop" style={{ left: at(stopR) }} />
      <i className="fw-tick" style={{ left: at(0) }} />
      {v.rr !== null && <i className="fw-tick" data-kind="target" style={{ left: at(v.rr) }} />}
      {v.worst_r !== null && v.best_r !== null && (
        <i className="fw-range" style={{ left: at(v.worst_r), width: `${stripAt(range, v.best_r) - stripAt(range, v.worst_r)}%` }} />
      )}
      {now !== null && <i className="fw-dot" data-tone={tone(now) || undefined} style={{ left: at(now) }} />}
    </span>
  )
}

function Conditions({ v }: { v: ForwardOpen | ForwardClosed }) {
  const su = v.setup
  if (!su) return null
  if (!su.conditions) {
    return <p className="mute">{su.met} of {su.total} conditions held. Which ones is not known: the scan log did not keep them, or the strategy file has changed.</p>
  }
  const list = (kind: 'rule' | 'confluence', title: string) => {
    const rows = su.conditions!.filter((c) => c.kind === kind)
    return rows.length ? (
      <div>
        <h4 className="label">{title}</h4>
        <ul className="fw-conds">
          {rows.map((c) => (
            <li key={c.name} data-ok={c.ok || undefined}>
              {c.ok ? <Check size={13} strokeWidth={2} aria-label="Held" /> : <X size={13} strokeWidth={2} aria-label="Missing" />}
              <span>{c.note ? <>{c.note} <code>{c.name}</code></> : kind === 'rule' ? <code>{c.name}</code> : c.name}</span>
            </li>
          ))}
        </ul>
      </div>
    ) : null
  }
  return <div className="fw-cols">{list('rule', 'Entry rules')}{list('confluence', 'Confluences')}</div>
}

/** Why it was taken, what held at entry, and the levels: the same for open and closed trades. */
function Detail({ v, tz, children }: { v: ForwardOpen | ForwardClosed; tz: string; children?: ReactNode }) {
  const su = v.setup
  const agree = Object.entries(su?.flags ?? {}).filter(([, on]) => on).map(([k]) => k.replace(/_/g, ' '))
  const exit = 'exit' in v ? v.exit : null
  return (
    <div className="fw-detail selectable">
      {children}
      <div>
        <h4 className="label">Why this trade</h4>
        <p>{v.why}</p>
        {su && <p className="mute">{HOW[su.how]}, {fmtDate(su.seen, tz, true)}.{agree.length ? ` Chart checks that agreed: ${agree.join(', ')}.` : ''}</p>}
      </div>
      <Conditions v={v} />
      <dl className="ts-kv num">
        <div><dt>Entry</dt><dd>{fmtPrice(v.symbol, v.entry)}</dd></div>
        <div><dt>{v.stop === v.first_stop ? 'Stop' : 'First stop → last'}</dt><dd>{fmtPrice(v.symbol, v.first_stop)}{v.stop === v.first_stop ? '' : ` → ${fmtPrice(v.symbol, v.stop)}`}</dd></div>
        <div><dt>{v.target === v.first_target ? 'Target' : 'First target → last'}</dt><dd>{targetText(v, v.first_target)}{v.target === v.first_target ? '' : ` → ${targetText(v, v.target)}`}</dd></div>
        {exit !== null && <div><dt>Exit</dt><dd>{fmtPrice(v.symbol, exit)}</dd></div>}
        <div><dt>Best / worst</dt><dd>{fmtR(v.best_r, 1)} / {fmtR(v.worst_r, 1)}</dd></div>
        <div><dt>Result</dt><dd>{v.pnl === null ? '—' : `${money(v.market, v.pnl)} ${v.currency ?? ''}`}</dd></div>
        <div><dt>Opened</dt><dd>{fmtDate(v.opened, tz, true)}</dd></div>
        <div><dt>Held</dt><dd>{held(v.held)}</dd></div>
      </dl>
      {v.managed && <p className="mute">This trade follows its strategy's own exits.{v.parts?.length ? ` It took profit ${v.parts.length === 1 ? 'once' : `${v.parts.length} times`} on the way.` : ''}</p>}
      {v.steps && <p>{v.steps}</p>}
      {v.setup?.why?.length ? <More label="How the trade was graded"><p>{v.setup.why.join('. ')}.</p></More> : null}
      <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ view: 'chart', symbol: v.symbol })}>Open the chart</button>
    </div>
  )
}

function TradeHead({ v, now, tag, tagTone, line }: { v: ForwardOpen | ForwardClosed; now: number | null; tag: string; tagTone?: string; line: string }) {
  return (
    <summary>
      <span className="fw-sym"><b>{tickerOf(v.symbol)}</b> <span className={v.side === 'long' ? 'up' : 'dn'}>{v.side === 'long' ? 'Long' : 'Short'}</span></span>
      <span className="fw-from">{v.setup && v.setup.how !== 'possible' ? `${v.setup.strategy} · ${v.setup.tf} · ${v.setup.met}/${v.setup.total}` : 'Setup unknown'}</span>
      <Strip v={v} now={now} />
      <span className={`fw-r num ${tone(now)}`}>{fmtR(now, 1)}</span>
      <span className="fw-tag" data-tone={tagTone}>{tag}</span>
      <span className="fw-line">{line}</span>
    </summary>
  )
}

const STATUS_TONE: Partial<Record<ForwardOpen['status'], string>> = {
  'Near stop': 'bad', Overdue: 'warn', 'Gave back': 'warn', Working: 'good', 'Near target': 'good',
}

function OpenTrade({ v, tz }: { v: ForwardOpen; tz: string }) {
  return (
    <details className="fw-trade">
      <TradeHead v={v} now={v.r} tag={v.status} tagTone={STATUS_TONE[v.status]} line={v.advice} />
      <Detail v={v} tz={tz} />
    </details>
  )
}

function ClosedTrade({ v, tz }: { v: ForwardClosed; tz: string }) {
  const rv = v.review
  return (
    <details className="fw-trade" open={rv !== null}>
      <TradeHead v={v} now={v.r} tag={PAPER_REASON[v.reason]} tagTone={v.pnl > 0 ? 'good' : v.pnl < 0 ? 'bad' : undefined}
        line={rv ? rv.conclusion : `Closed ${fmtDate(v.closed, tz, true)} after ${held(v.held)}${v.detail ? ` by the early exit: ${v.detail}` : ''}.`} />
      <Detail v={v} tz={tz}>
        {rv && (
          <div className="fw-cols">
            <div>
              <h4 className="label">What went wrong</h4>
              {rv.wrong.length ? <ul className="fw-list">{rv.wrong.map((w) => <li key={w}>{w}</li>)}</ul> : <p>Nothing measured stands out.</p>}
            </div>
            <div>
              <h4 className="label">What could be improved</h4>
              {rv.improve.length ? <ul className="fw-list">{rv.improve.map((w) => <li key={w}>{w}</li>)}</ul> : <p>Nothing from this trade alone.</p>}
            </div>
          </div>
        )}
      </Detail>
    </details>
  )
}

/** Shown only when the brief says the strategy keeps losing, or trails its backtest past the limit. */
function Improve({ s, strategy, bots, onChanged }: {
  s: ForwardStrategy; strategy: Strategy | undefined; bots: Bot[] | undefined; onChanged: () => void
}) {
  const { improve } = useJobs()
  const [confirm, setConfirm] = useState<null | 'tune' | 'ai'>(null)
  const [error, setError] = useState<string | null>(null)
  const lastAsked = useRef<'tune' | 'ai'>('tune')
  if (confirm) lastAsked.current = confirm
  const asked = confirm ?? lastAsked.current // the question keeps its words while it folds shut
  if (!s.request) return null
  if (!strategy) return <p className="mute">Its file is no longer in the app, so it cannot be improved here.</p>
  const runKey = improve[s.spec] ?? null
  // the traded market's own symbol: the strategy card would tune on its newest result, which can be another market's
  const single = s.backtest?.symbol.includes(':') ? s.backtest.symbol : undefined
  const symbol = single ?? strategy.symbols.find((x) => marketOf(x) === s.market)
  const tune = async () => {
    setConfirm(null); setError(null)
    try {
      const { job_id } = await api.improveStrategy({ spec: s.spec, symbol, tf: s.tf })
      setState({ strategy: s.spec })
      setJobs({ tune: { ...getJobs().tune, [s.spec]: job_id }, tab: 'backtest' }) // its card shows the progress and the result
    } catch (e) { setError(e instanceof ApiError ? e.message : String(e)) }
  }
  const start = () => {
    const bot = bots?.find((b) => b.id === IMPROVE_BOT)
    setConfirm(null)
    if (!bot) { setError(`The ${IMPROVE_BOT} bot is not in agents/. Reload the screen.`); return }
    setError(null)
    setJobs({ improve: { ...getJobs().improve, [s.spec]: startRun(bot, forwardTask(s.spec, s.backtest?.id ?? null, s.market, s.tf, s.request!)) } })
  }
  return (
    <div className="fw-improve">
      <div className="ts-actions">
        <button type="button" className="btn btn-sm btn-primary" onClick={() => setConfirm('ai')}>
          <Sparkles size={14} strokeWidth={1.6} aria-hidden="true" />Improve with AI
        </button>
        <button type="button" className="btn btn-quiet btn-sm" disabled={!symbol || strategy.tunable === false} onClick={() => setConfirm('tune')}
          title={strategy.tunable === false ? 'This file has no params: grid, so there is nothing to tune. Improve with AI can add one.'
            : symbol ? undefined : 'The file lists no symbol on this market to tune on.'}>
          <SlidersHorizontal size={14} strokeWidth={1.6} aria-hidden="true" />Tune (free)
        </button>
      </div>
      <Collapse open={confirm !== null}>
        <div className="ts-confirm" role="dialog" aria-label={asked === 'tune' ? 'Tune settings' : 'Improve with AI'}>
          <p>{asked === 'tune' ? FORECAST.tune : `${FORECAST.improve} It also gets this forward test's numbers and its most common loss causes.`}</p>
          <p className="mute num">On {asked === 'tune' ? symbol : s.backtest?.symbol ?? MARKET[s.market] ?? s.market}, {s.tf}.</p>
          <div className="ts-actions">
            <button type="button" className="btn btn-primary btn-sm" onClick={asked === 'tune' ? () => void tune() : start}>
              {asked === 'tune' ? 'Start tuning' : 'Start the Strategy Lab'}
            </button>
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => setConfirm(null)}>Cancel</button>
          </div>
        </div>
      </Collapse>
      {error && <p role="alert" className="ts-err">{error}</p>}
      {runKey !== null && <BotRun runKey={runKey} bots={bots} onDone={onChanged} />}
    </div>
  )
}

const UNFILLED: Record<ForwardUnfilled['reason'], string> = {
  expired: 'ran out of time', target: 'the price reached the target first', cancelled: 'you cancelled it',
  dropped: 'the bot cancelled it: its plan left the scan',
}

function StrategyRow({ s, children }: { s: ForwardStrategy; children?: ReactNode }) {
  const bad = s.verdict === 'losing' || s.verdict === 'below_backtest'
  return (
    <li className="fw-strat">
      <header>
        <b>{s.name}</b>
        <span className="mute ts-facts"><span>{MARKET[s.market] ?? s.market}</span><span>{s.tf}</span>{s.order === 'limit' && <span>limit entries</span>}{s.order === 'near_miss' && <span>near-miss entries, untested</span>}{s.retired && <span>retired</span>}</span>
        <span className="fw-tag" data-tone={bad ? 'bad' : s.verdict === 'passed' ? 'good' : undefined}>{VERDICT[s.verdict]}</span>
      </header>
      <dl className="ts-kv num">
        <div><dt>Closed</dt><dd>{s.closed}{s.closed ? ` (${s.wins} won)` : ''}</dd></div>
        <div><dt>Average a trade</dt><dd className={tone(s.avg_r)}>{fmtR(s.avg_r, 2)}</dd></div>
        <div><dt>Backtest</dt><dd>{s.backtest ? fmtR(s.backtest.expectancy_r, 2) : '—'}</dd></div>
        <div><dt>Open</dt><dd>{s.open}{s.open ? <span className={tone(s.open_r)}> {fmtR(s.open_r, 1)}</span> : ''}</dd></div>
      </dl>
      <p>{s.why}</p>
      {s.stop_fills && (
        <p className="mute">
          {s.stop_fills.fill_pct === null ? 'No buy stop has filled or run out yet.'
            : `${s.stop_fills.filled} buy ${s.stop_fills.filled === 1 ? 'stop' : 'stops'} filled (${fmtNum(s.stop_fills.fill_pct, 0)}%), ${s.stop_fills.expired} ran out${s.stop_fills.dropped ? `, ${s.stop_fills.dropped} cancelled by the bot` : ''}${s.stop_fills.cancelled ? `, ${s.stop_fills.cancelled} cancelled` : ''}.`}
          <Info label="How buy stops are counted">
            This strategy buys only when the price trades above the signal bar's high. An order that runs out is no trade, in its backtest too,
            so the average above compares with the backtest as it is. Orders you cancelled are not in the fill rate.
          </Info>
        </p>
      )}
      {s.fills && (
        <p className="mute">
          {s.fills.fill_pct === null ? 'No Screener limit order has ended or filled yet.'
            : `${s.fills.filled} limit ${s.fills.filled === 1 ? 'order' : 'orders'} filled (${fmtNum(s.fills.fill_pct, 0)}%), ${s.fills.expired} ran out, ${s.fills.target} missed the move${s.fills.dropped ? `, ${s.fills.dropped} cancelled by the bot` : ''}${s.fills.cancelled ? `, ${s.fills.cancelled} cancelled` : ''}.${s.fills.per_order_r === null ? '' : ` ${fmtR(s.fills.per_order_r, 2)} an order.`}`}
          <Info label="How limit orders are counted">
            R an order is the total R of the closed trades, divided by those trades plus the orders that never filled, each counted as 0R.
            Missed the move means the price reached the target before the limit. Orders the bot cancelled because their plan left the scan
            count as never filled. Orders you cancelled are not in the fill rate or R an order.
            Every backtest enters at market, so limit trades are never compared with one.
          </Info>
        </p>
      )}
      {s.causes.length > 0 && (
        <p className="mute">
          Loss causes so far: {s.causes.map((c) => `${c.text} ${c.n}`).join(', ')}.
          <Info label="What could be improved">{s.causes.map((c) => c.fix).join(' ')} These are ideas to backtest, not findings.</Info>
        </p>
      )}
      {(s.summary || s.status_note || s.backtest) && (
        <More label="About this strategy">
          {s.summary && <p>{s.summary}</p>}
          {s.status_note && <p>Why it was retired: {s.status_note}</p>}
          {s.backtest && <p>Backtest compared: {s.backtest.symbol}, {s.backtest.tf}, {fmtNum(s.backtest.trades, 0)} trades.</p>}
        </More>
      )}
      {children}
    </li>
  )
}

function Body({ b, strategies, bots, tz, onChanged }: {
  b: Brief; strategies: Strategy[] | undefined; bots: Bot[] | undefined; tz: string; onChanged: () => void
}) {
  const s = b.summary
  const failed = Object.keys(b.errors)
  const bars = b.period === 'week'
    ? b.days.map((d) => ({ key: d.day, name: keyLabel(d.day), r: d.r, title: d.r === null ? `${keyLabel(d.day)}: no trade closed` : `${keyLabel(d.day)}: ${fmtR(d.r, 2)} closed` }))
    : [...b.closed].reverse().map((t) => ({ key: t.id, name: tickerOf(t.symbol).replace(/USDT(\.P)?$/, ''), r: t.r, title: `${tickerOf(t.symbol)} ${t.side}: ${fmtR(t.r, 2)}, ${PAPER_REASON[t.reason].toLowerCase()}` }))
  return (
    <div className="fw-body arrive-fade">
      <h2 className="fw-headline">{b.headline}</h2>
      <div className="tiles fw-tiles">
        <div className="tile"><span>Closed result, in <Term k="r">R</Term></span><b className={tone(s.net_r)}>{s.closed ? fmtR(s.net_r, 1) : '—'}</b><small>{s.closed} closed, {s.opened} opened</small></div>
        <div className="tile"><span>Win rate</span><b>{s.win_pct === null ? '—' : `${fmtNum(s.win_pct, 0)}%`}</b><small>{s.wins} won, {s.losses} lost</small></div>
        <div className="tile"><span>Open now</span><b className={tone(s.open_r)}>{s.open ? fmtR(s.open_r, 1) : '—'}</b><small>{s.open} {s.open === 1 ? 'position' : 'positions'}</small></div>
        {s.money.map((m) => (
          <div className="tile" key={m.market}><span>{MARKET[m.market] ?? m.market} balance</span><b>{fmtNum(m.equity, 0)}</b>
            <small>{m.currency} · closed {money(m.market, m.pnl)}</small></div>
        ))}
      </div>
      {bars.length > 0 && b.closed.length > 0 && <RBars items={bars} label={b.period === 'week' ? 'Closed result per day' : 'Result per closed trade'} />}

      {b.attention.length > 0 && (
        <section aria-label="Needs a decision">
          <h3 className="label">Needs a decision</h3>
          <ul className="fw-list selectable">{b.attention.map((a) => <li key={a}>{a}</li>)}</ul>
        </section>
      )}
      {failed.length > 0 && <p className="mute">Some prices could not be read, so parts are missing: {failed.map(tickerOf).join(', ')}.</p>}

      <section aria-label="Closed trades">
        <h3 className="label">Closed trades and what each taught <span className="num mute">{b.closed.length}</span>
          <Info label="How losses are reviewed">
            Each cause is measured: the best price reached, the price in the 24 hours after a stop, Bitcoin's move (crypto only), the fill against the
            setup's entry, costs, the setup's grade and how many like it were opened together. Most losses are normal, so one loss
            proves nothing. Each improvement is an idea to backtest.
          </Info>
        </h3>
        {b.closed.length ? b.closed.map((v) => <ClosedTrade key={v.id} v={v} tz={tz} />) : <p className="mute">None in this {b.period}.</p>}
      </section>

      <section aria-label="Open positions">
        <h3 className="label">Open positions <span className="num mute">{b.open.length}</span>
          <Info label="How to read a position">
            The line runs in R from the stop (red tick) past the entry to the target (green tick). The bar spans its worst to best
            price and the dot is where it stands. 1R is the amount at risk when the trade filled. Select a trade to see why it was taken.
          </Info>
        </h3>
        {b.open.length ? b.open.map((v) => <OpenTrade key={v.id} v={v} tz={tz} />) : <p className="mute">None.</p>}
      </section>

      <section aria-label="Strategies">
        <h3 className="label">Strategies, whole forward test
          <Info label="How strategies are judged">
            Every closed trade so far counts, not only this {b.period}'s, if its setup was saved or matched. A strategy keeps losing when it
            averages below 0R over at least {b.rules.losing_trades} closed trades entered on at least {b.rules.losing_days} different days.
            The forward-test gates in config/risk.yaml set when it can pass. The backtest is always on the same market and timeframe.
          </Info>
        </h3>
        {b.strategies.length
          ? <ul className="fw-strats">{b.strategies.map((x) => (
              <StrategyRow key={`${x.spec}:${x.market}:${x.order ?? 'market'}`} s={x}>
                <Improve s={x} strategy={strategies?.find((y) => y.path === x.spec)} bots={bots} onChanged={onChanged} />
              </StrategyRow>))}</ul>
          : <p className="mute">No trade has a known setup yet. Open trades with the Screener's Paper button.</p>}
      </section>

      {b.unfilled?.length ? (
        <section aria-label="Limit orders that never filled">
          <h3 className="label">Limit orders that never filled <span className="num mute">{b.unfilled.length}</span></h3>
          <ul className="fw-list">
            {b.unfilled.map((u) => (
              <li key={u.id}>
                <b>{tickerOf(u.symbol)}</b> {u.side} at <span className="num">{fmtPrice(u.symbol, u.price)}</span>
                {u.level ? `, ${u.level}` : ''}: {UNFILLED[u.reason]}. <span className="mute">{u.strategy ?? 'Setup unknown'}</span>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </div>
  )
}

export function ForwardBrief({ strategies, bots, tz, onChanged }: {
  strategies: Strategy[] | undefined; bots: Bot[] | undefined; tz: string; onChanged: () => void
}) {
  const [label, setLabel] = useState('Day')
  const [picked, setPicked] = useState<string | null>(null) // null: the running day or week
  const [again, setAgain] = useState(false)
  const [failed, setFailed] = useState<string | null>(null)
  const period = PERIODS[label]
  const list = useQuery('forward-list', api.forwardBriefs, 60_000)
  const current = list.data?.current[period] ?? null
  const key = picked ?? current
  const cacheKey = key && `forward:${period}:${key}`
  const q = useQuery<Brief>(cacheKey, () => api.forwardBrief(period, key!))
  const b = q.data
  const running = key !== null && key === current
  const refresh = async () => {
    if (!key) return
    setAgain(true); setFailed(null)
    try { await fetchCached(cacheKey!, () => api.forwardBrief(period, key, true)) }
    catch (e) { setFailed(e instanceof ApiError ? e.message : String(e)) }
    finally { setAgain(false) }
  }
  const options = [
    ...(current ? [{ value: current, label: `${period === 'day' ? 'Today' : 'This week'} so far` }] : []),
    ...(list.data?.briefs ?? []).filter((x) => x.period === period && x.key !== current)
      .map((x) => ({ value: x.key, label: `${keyLabel(x.key)} · ${x.closed ? `${fmtR(x.net_r, 1)} closed` : 'none closed'}` })),
  ]
  const gone = q.error?.status === 404
  return (
    <div className="fw arrive">
      <header className="fw-bar">
        <Segmented label="Period" options={Object.keys(PERIODS)} value={label} onChange={(v) => { setLabel(v); setPicked(null); setFailed(null) }} />
        {key && <Select className="fw-pick" aria-label="Brief" value={key} options={options} onChange={(v) => { setPicked(v); setFailed(null) }} />}
        {running && (
          <button type="button" className="btn btn-quiet btn-sm" disabled={again || (q.loading && !b)} onClick={() => void refresh()}>
            <RefreshCw size={14} strokeWidth={1.6} aria-hidden="true" />{again ? 'Updating…' : 'Update'}
          </button>
        )}
        {b && <span className="mute num">{b.final ? `Final, written ${fmtDate(b.made, tz, true)}` : `As of ${fmtDate(b.as_of, tz, true)}`}</span>}
        <Info label="When briefs are written">
          A day's brief is saved just after midnight and a week's after Sunday night ({tz}), or when the app next opens, up to a week
          back. The running one is worked out when you open this tab. Plain rules on your paper trades, no AI.
        </Info>
      </header>
      {failed && <p role="alert" className="ts-err">{failed}</p>}
      {list.error && !list.data ? <Notice title="The briefs did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={list.refresh}>Try again</button>}>{list.error.message}</Notice>
        : b ? <Body key={`${b.period}:${b.key}`} b={b} strategies={strategies} bots={bots} tz={tz} onChanged={onChanged} />
        : gone ? <Notice title={running ? 'No paper trades yet' : 'No brief for this period'}>{running ? `No paper trade has been open ${period === 'day' ? 'today' : 'this week'}. Open some with the Screener's Paper buttons.` : 'No paper trade was open or closed then.'}</Notice>
        : q.error ? <Notice title="The brief did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
        : <div className="tests-skel" aria-label="Working out the brief"><p className="mute">Reading every trade's prices. This takes about 10 seconds.</p><Skeleton h={54} /><Skeleton h={120} /><Skeleton h={220} /></div>}
    </div>
  )
}
