// A market's forward bot: play or pause it, how often it looks, and what it did. Crypto in the Screener's crypto tab;
// IDX (D-163) in the Screener's IDX tab and the chart's Paper panel, each its own bot with its own play and pause.
// Every check it scans the screener, one small agent call picks coins or stocks, and paper orders are placed (src/edgewise/forwardtest).
// Paper only. It states its Claude-plan use before Play; nothing here limits the paper book (D-108).
import { ArrowDown, ArrowUp, Bot, Check, ChevronRight, CircleCheck, CircleX, Eye, Pause, Play } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, ApiError, setCached, useQuery, type BotKind, type BotMarket, type BotPick, type BotRunRow, type ForwardBotPatch, type ForwardBotState } from '../api'
import { paperChanged } from '../chart/paper'
import { Collapse, Info, More, Notice, Segmented, Skeleton, Term } from '../components/ui'
import { fmtDate, fmtNum, fmtPrice, fmtR, tickerOf } from '../lib/format'
import { callsLine, callsToday, confluenceText, countdown, earlyLine, emptyText, KINDS, modelName, pickState, placedSince, refreshMs, runCounts, scanLine, stageView, toggleKind, WATCH_WORDS } from './botLogic'
import './forwardbot.css'

const keyOf = (m: BotMarket) => (m === 'crypto' ? 'forward-bot' : `forward-bot-${m}`)
const EVERY: Record<string, 30 | 60> = { '30 min': 30, '1 hour': 60 }
const ICON = { size: 14, strokeWidth: 1.8, 'aria-hidden': true } as const
const KIND_WORD: Record<BotKind, string> = { intraday: 'Intraday', swing: 'Swing' }
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)
const plural = (n: number, one: string, many = one + 's') => `${n} ${n === 1 ? one : many}`

/** Wall clock in ms, updated once a second while `on`. */
function useNow(on: boolean) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    if (!on) return
    setNow(Date.now())
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [on])
  return now
}

// closed to one line by default (the rework, D-134); its own key, so the old open/closed choice does not carry over
const openKey = (m: BotMarket) => (m === 'crypto' ? 'lemma.forwardbot.line' : `lemma.forwardbot.${m}.line`)
function readOpen(m: BotMarket): boolean {
  try { return localStorage.getItem(openKey(m)) === '1' } catch { return false }
}

function PickCard({ p }: { p: BotPick }) {
  const state = pickState(p)
  const long = p.side === 'long'
  return (
    <li className="fb-pick" data-state={state}>
      <header>
        <b className="fb-coin">{tickerOf(p.symbol)}</b>
        <span className="fb-tag">{long ? <ArrowUp {...ICON} /> : <ArrowDown {...ICON} />}{long ? 'Long' : 'Short'}</span>
        <span className="fb-tag">{cap(p.kind)} · {p.tf}</span>
        {p.order === 'limit' && <span className="fb-tag num">Limit {fmtPrice(p.symbol, p.price)}</span>}
        {p.order === 'near_miss' && <span className="fb-tag" data-tone="warn">Near-miss, untested</span>}
        {state === 'placed'
          ? <span className="fb-tag" data-tone="good"><CircleCheck {...ICON} />Placed</span>
          : <span className="fb-tag" data-tone="bad"><CircleX {...ICON} />Refused</span>}
        {p.watch_only && <span className="fb-tag" data-tone="warn"><Eye {...ICON} />Watch only</span>}
      </header>
      {state === 'refused' && <p className="fb-refused" role="note"><b>Refused:</b> {p.error ?? 'no reason was given'}</p>}
      {p.watch_only && <p className="fb-watch"><b>Watch only:</b> {WATCH_WORDS}.</p>}
      <dl className="fb-facts num">
        <div><dt>Strategy</dt><dd>{p.order === 'limit' ? 'None: an untested limit plan' : `${p.strategy} · ${p.strategy_grade ? `grade ${p.strategy_grade}` : 'not graded'}`}</dd></div>
        <div><dt>Confluence</dt><dd>{confluenceText(p)}</dd></div>
        <div><dt>Confidence</dt><dd>{p.confidence === 'flat' ? 'None: every signal is taken' : cap(p.confidence)}</dd></div>
        <div><dt>Risk</dt><dd>{fmtNum(p.risk_pct, 2)}%{p.size !== p.confidence ? ` (${p.size} size)` : ''}</dd></div>
        <div><dt>R:R</dt><dd>{fmtR(p.rr, 1)}</dd></div>
      </dl>
      <p className="fb-why"><b>Why:</b> {p.why || 'none given'}</p>
      <p className="fb-against"><b>Case against:</b> {p.against || 'none given'}</p>
      {p.points.length > 0 && (
        <More label={`Confluence points (${confluenceText(p)})`}>
          <ul className="fb-points">
            {p.points.map((pt, i) => <li key={i} data-ok={pt.ok}>{pt.ok ? <CircleCheck {...ICON} /> : <CircleX {...ICON} />}<span>{pt.label}<span className="sr-only">{pt.ok ? ', met' : ', not met'}</span></span></li>)}
          </ul>
        </More>
      )}
    </li>
  )
}

function RunView({ run, tz, market }: { run: BotRunRow; tz: string; market: BotMarket }) {
  const c = runCounts(run)
  return (
    <article className="fb-run">
      <p className="fb-run-head num">
        {fmtDate(run.started, tz, true)}{run.finished === null ? ' · still running' : ''} · {run.kinds.map(cap).join(' and ') || 'no kind'}
      </p>
      <dl className="fb-tiles num">
        <div><dt>Setups triggered</dt><dd>{c.found}</dd></div>
        <div><dt>Offered to the agent</dt><dd>{c.candidates}</dd></div>
        <div><dt>Picked</dt><dd>{c.picked}</dd><dd className="mute">{c.placed} placed, {c.refused} refused</dd></div>
      </dl>
      {(run.scans?.length ?? 0) > 0 && (
        <ul className="fb-scans num" aria-label="This check's scans">{run.scans!.map((s) => <li key={s.kind}>{scanLine(s, market)}</li>)}</ul>
      )}
      {run.error && <p className="fb-err" role="alert">This run failed: {run.error}</p>}
      {run.market && (
        <p className="fb-note"><b>Market read:</b> Bitcoin {run.market.btc ?? 'no read'}, alts {run.market.alts ?? 'no read'} <span className="mute num">(crypto brief {run.market.key}; recorded only, never used to pick or size)</span></p>
      )}
      {run.note && <p className="fb-note"><b>{run.candidates ? "Agent's note:" : 'Note:'}</b> {run.note}</p>}
      {(run.cancelled?.length ?? 0) > 0 && (
        <p className="fb-note">
          <b>Cancelled:</b> {run.cancelled!.map((x) => `${tickerOf(x.symbol)} ${x.side} limit at ${fmtPrice(x.symbol, x.price)}${x.ok ? '' : ` (not cancelled: ${x.error})`}`).join('; ')}{' '}
          <span className="mute">(its plan left this check's scan)</span>
        </p>
      )}
      {run.picks.length
        ? <ul className="fb-picks">{run.picks.map((p, i) => <PickCard key={i} p={p} />)}</ul>
        : !run.error && <p className="mute">{emptyText(run)}</p>}
    </article>
  )
}

export function ForwardBot({ tz, onState, market = 'crypto' }: { tz: string; onState?: (s: string | null) => void; market?: BotMarket }) {
  const [ms, setMs] = useState(30_000)
  const q = useQuery<ForwardBotState>(keyOf(market), () => api.forwardBot(market), ms)
  const bot = q.data
  const [open, setOpen] = useState(() => readOpen(market))
  const [busy, setBusy] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const seen = useRef<Set<string> | null>(null)
  const alive = useRef(true)
  const now = useNow(!!bot && bot.running && bot.next_at !== null)

  useEffect(() => { alive.current = true; return () => { alive.current = false } }, [])
  useEffect(() => { setMs(refreshMs(bot)) }, [bot])
  // an order the bot placed since the last read: the chart and the Paper panel read the book again (not on the first load)
  useEffect(() => {
    if (!bot) return
    const { keys, fresh } = placedSince(seen.current, bot)
    seen.current = keys
    if (fresh) paperChanged()
  }, [bot])

  const toggleOpen = () => {
    const next = !open
    setOpen(next)
    try { localStorage.setItem(openKey(market), next ? '1' : '0') } catch { /* private window: it just opens again next time */ }
  }

  const save = async (patch: ForwardBotPatch) => {
    if (busy) return
    setBusy(true)
    setProblem(null)
    try {
      setCached(keyOf(market), await api.forwardBotSet(patch, market))
      setTimeout(() => { if (alive.current) q.refresh() }, 1500) // the stage moves right after a change: read it again
    } catch (e) {
      setProblem(e instanceof ApiError ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  const title = market === 'idx' ? 'IDX forward bot' : 'Forward bot'
  const stage = bot ? stageView(bot.stage, market) : null
  const next = bot && bot.running ? countdown(bot.next_at, now) : null
  const word = bot ? (bot.running ? 'Playing' : 'Paused') : null
  useEffect(() => { onState?.(word) }, [word, onState])
  useEffect(() => () => onState?.(null), [onState])
  // the one Play / Pause control: in the closed line, or at the top of the open body (never both)
  const playBtn = bot ? (
    <button type="button" className={bot.running ? 'btn btn-quiet' : 'btn btn-primary'} disabled={busy} onClick={() => save({ running: !bot.running })}>
      {bot.running ? <Pause {...ICON} /> : <Play {...ICON} />}
      {busy ? 'Saving…' : bot.running ? 'Pause' : 'Play'}
    </button>
  ) : null

  let body = null
  if (bot) {
    const [latest, ...earlier] = bot.runs
    body = (
      <>
        {q.error && <p className="fb-err" role="alert">Could not refresh: {q.error.message} Showing the last answer.</p>}
        <p className="fb-plan">
          <Bot {...ICON} />
          <span className="num">AI calls: {callsToday(bot.ai)}.</span>
          <Info label="About the bot's AI calls">
            One small {modelName(bot.ai.model)} call per check, from your Claude plan. Playing starts these calls; pausing stops them.
            {market === 'idx' ? ' It checks on weekdays from 09:00 to 17:00 Jakarta time, when IDX bars can be new, and trades in your IDX paper account.' : ''}
            {bot.ai.cost_today_usd !== null ? ` Estimated at API prices: about $${fmtNum(bot.ai.cost_today_usd, 2)} today.` : ''}
          </Info>
        </p>
        <div className="fb-ctl">
          <span className="fb-hint">Check every</span>
          <Segmented label="Check every" options={Object.keys(EVERY)} value={bot.every_min === 60 ? '1 hour' : '30 min'}
            onChange={(v) => { if (EVERY[v] !== bot.every_min) save({ every_min: EVERY[v] }) }} />
          <span className="fb-hint">Look for</span>
          <div className="fb-kinds" role="group" aria-label="Look for">
            {KINDS.map((k) => (
              <button key={k} type="button" className="scr-chip" aria-pressed={bot.kinds.includes(k)} disabled={busy}
                onClick={() => { const kinds = toggleKind(bot.kinds, k); if (kinds) save({ kinds }) }}>
                {bot.kinds.includes(k) && <Check {...ICON} />}{KIND_WORD[k]}
              </button>
            ))}
          </div>
          <span className="fb-hint">At least one stays on.</span>
        </div>
        {bot.early && (
          <div className="fb-ctl fb-kinds" role="group" aria-label="Early exits">
            <button type="button" className="scr-chip" aria-pressed={bot.early.on} disabled={busy} onClick={() => save({ early: !bot.early!.on })}>
              {bot.early.on && <Check {...ICON} />}Early exits
            </button>
            {bot.early.rules.map((r) => (
              <button key={r.id} type="button" className="scr-chip" aria-pressed={r.on} disabled={busy || !bot.early!.on}
                onClick={() => save({ early_rules: { [r.id]: !r.on } })}>
                {r.on && <Check {...ICON} />}{r.label}
              </button>
            ))}
            <span className="fb-hint">{earlyLine(bot.early)}</span>
            <Info label="About early exits">
              A rule closes a bot trade before its stop when a closed candle of its setup shows the trade's reason is gone; it
              never moves the stop. Tested 2026-12-10: none passed, out of 20 rules on 218,719 history fills of the bot's
              limit plans and 6 on 574 IDX strategy trades. One runs anyway as a paper forward test, gate not passed
              (D-182): Stale trade on crypto swing plans, closing a plan still under 0R at its 3rd daily close. On history
              it added R and cut drawdown at a lower win rate (vault: 2026-12-10 Forward bot early exits).
            </Info>
          </div>
        )}
        <h3 className="label">Latest run</h3>
        {latest ? <RunView run={latest} tz={tz} market={market} /> : <p className="mute">No run yet. Results show here after the first check.</p>}
        {earlier.length > 0 && (
          <div className="fb-earlier">
            <h3 className="label">Earlier runs</h3>
            {earlier.map((r) => (
              <More key={r.id} label={`${fmtDate(r.started, tz, true)} · ${plural(r.picks.length, 'pick')}${r.error ? ' · failed' : ''}`}>
                <RunView run={r} tz={tz} market={market} />
              </More>
            ))}
          </div>
        )}
      </>
    )
  }

  return (
    <section className="fb" aria-label={title} aria-busy={busy || undefined}>
      <h2 className="fb-top">
        <button type="button" className="fb-toggle" aria-expanded={open} aria-controls={`fb-body-${market}`} onClick={toggleOpen}>
          <ChevronRight {...ICON} className="fb-chev" />
          {title}
        </button>
        {bot && <span className="fb-state" data-on={bot.running}>{bot.running ? <Play {...ICON} /> : <Pause {...ICON} />}{bot.running ? `Playing, every ${bot.every_min === 60 ? '1 hour' : '30 min'}` : 'Paused'}</span>}
        {bot && (
          <span className="fb-end">
            <span className="fb-state-plan">{callsLine(bot.ai)}.</span>
            {problem && <span className="fb-err" role="alert">Not saved: {problem}</span>}
            {playBtn}
          </span>
        )}
      </h2>
      <p className="plain">A bot that practises on new prices with pretend money. Open it to see what it picked and why.</p>
      {bot ? (
        <dl className="fb-now num">
          <div>
            <dt>Doing now</dt>
            <dd role="status">{stage!.label}</dd>
            <dd>{bot.stage_note || (bot.running ? 'Between checks it places nothing.' : 'It places no new orders.')}</dd>
          </div>
          <div>
            <dt>Holding
              <Info label="How much it risks">Each trade risks a share of equity by size: high {fmtNum(bot.sizes.high, 2)}%, medium {fmtNum(bot.sizes.medium, 2)}%, low {fmtNum(bot.sizes.low, 2)}%, never above {fmtNum(bot.sizes.cap, 2)}%.{market === 'crypto' ? ' Limit plans have no strategy and no test behind them, so they always use the low size.' : ''} The figure here is for information; paper trading has no portfolio limits.</Info>
            </dt>
            <dd>{plural(bot.open.positions, 'open position')}, {plural(bot.open.orders, 'waiting order')}</dd>
            <dd>{bot.open.risk_pct === null ? 'Risk not known' : `${fmtNum(bot.open.risk_pct, 2)}% of equity at risk`} in <Term k="paper">paper trades</Term></dd>
          </div>
          <div>
            <dt>Next</dt>
            <dd>{next ? `Check ${next}` : 'No check planned'}</dd>
            <dd>{next === 'overdue' ? 'Checks wait while this Mac\'s lid is shut. Open it and the check starts.' : bot.running ? 'May open new paper orders; Pause stops that.' : 'Press Play to start checking.'} Open trades keep their stops and targets.</dd>
          </div>
        </dl>
      ) : q.loading ? <div className="fb-wait" aria-hidden="true">{[0, 1].map((i) => <Skeleton key={i} h={22} />)}</div>
        : <Notice title="The forward bot did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error?.message}</Notice>}
      <Collapse open={open && !!bot}><div id={`fb-body-${market}`} className="fb-body">{body}</div></Collapse>
    </section>
  )
}
