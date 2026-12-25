// The Screener popup: pick a market and a kind, press Run, and get the symbols that line up with a live strategy now,
// each graded as a trade with its risk (src/lemma/screener/scan.py). Plain code on free data, no AI. Paper only.
import { ChartCandlestick, ChevronRight, Play, X } from 'lucide-react'
import { useEffect, useRef, useState, type MouseEvent } from 'react'
import { api, ApiError, useQuery, type Grade, type Meta, type MoverRow, type ScanJob, type ScanKind, type ScanRow, type ScanToday, type ScreenerGroup, type SizeTest, type TodayRow } from '../api'
import { Dialog } from '../chart/Dialog'
import { DoNotHold } from '../components/DoNotHold'
import { Collapse, Info, Notice, Segmented, Term } from '../components/ui'
import { fmtNum, fmtPrice, tickerOf } from '../lib/format'
import { pickRank } from '../lib/pickrank'
import { RankCell, RankHead, RankWhy } from './Ranking'
import { ScanWait } from './ScanWait'
import { sizeText } from './sizetest'
import { openSetup } from '../chart/openSetup'
import { setState, useStore, type ScanFocus } from '../lib/store'
import '../tester/tester.css' // .ts-grade, the Tester's grade box
import './scan.css'
import { away, CoinPlans, limitWhy, SetupLimit } from './LimitPlans'
import { PaperAll, PaperButton, usePaperOpen, type PaperOpen } from './PaperOpen'
import { VenueLogos } from './VenueLogos'

const MARKETS: Record<string, ScreenerGroup> = { IDX: 'idx', Crypto: 'crypto', US: 'us' }
const KINDS: Record<string, ScanKind> = { Intraday: 'intraday', Swing: 'swing' }
const COINS = 'All coins' // crypto only: limit plans for every coin, from the newest scan
const PUMPS = 'Pumps' // crypto only: the pump bot's live list of fast movers, not a strategy scan
const KIND_INFO: Record<ScanKind, string> = {
  intraday: 'Strategies on lower timeframes (15 minutes to 4 hours) that hold minutes to a couple of days.',
  swing: 'Strategies on higher timeframes (4 hours to daily) that hold days to weeks.',
}
const FLAGS: Record<string, string> = {
  trend: 'trend', structure: 'structure', volume: 'volume', level: 'at a level', relative_strength: 'relative strength',
  volatility: 'volatility regime',
}
const POLL_MS = 1500
const STAGE: Record<MoverRow['stage'], string> = { early: 'Early pump', extended: 'Extended', dumping: 'Dumping', quiet: 'Quiet' }
const sgn = (v: number | null, d = 1) => (v == null ? '—' : `${v >= 0 ? '+' : ''}${fmtNum(v, d)}%`)

/** How this strategy did on coins of this size, under its name. */
function SizeNote({ t }: { t?: SizeTest | null }) {
  const s = sizeText(t)
  return s && t ? <span className="scn-sub scn-size num" data-result={t.result} title={s.title}>{s.text}</span> : null
}

function MoversView({ meta, onChart }: { meta: Meta; onChart: (s: string) => void }) {
  const q = useQuery('crypto-movers', api.cryptoMovers, 60_000) // 'movers' is the ticker tape's key
  if (!q.data) return q.error ? <Notice title="The movers did not load">{q.error.message}</Notice> : <p className="scn-empty mute">Loading the fastest movers.</p>
  const at = new Date(q.data.as_of).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: meta.display_timezone })
  return (
    <>
      <p className="scn-note">The {q.data.rows.length} perpetuals moving fastest and hardest now, at {at}.<Info label="How stage and bias are set">{q.data.rules}</Info></p>
      <div className="scn-wrap">
        <table className="scn-table">
          <thead><tr>
            <th scope="col" className="scn-left">Symbol</th><th scope="col" className="scn-left">Stage</th><th scope="col">Bias</th>
            <th scope="col">1h</th><th scope="col">24h</th><th scope="col"><Term k="rvol">RVOL</Term> 1h</th><th scope="col">Range 1h</th>
            <th scope="col"><Term k="funding">Funding</Term> /h</th><th scope="col"><Term k="oi">OI</Term> 1h</th><th scope="col">Value 24h</th><th scope="col"><span className="sr-only">Chart</span></th>
          </tr></thead>
          <tbody>
            {q.data.rows.map((r) => (
              <tr key={r.symbol}>
                <th scope="row" className="scn-left"><b>{tickerOf(r.symbol)}</b><VenueLogos venues={r.venues} symbol={r.symbol} /></th>
                <td className="scn-left"><span className="scn-status"><span className="scn-stage" data-stage={r.stage}>{STAGE[r.stage]}</span><Info label="Why">{r.why}</Info></span></td>
                <td className={r.bias === 'long' ? 'up' : r.bias === 'short' ? 'dn' : 'mute'}>{r.bias === 'long' ? 'Long' : r.bias === 'short' ? 'Short' : 'None'}</td>
                <td className={`num ${(r.chg_1h ?? 0) >= 0 ? 'up' : 'dn'}`}>{sgn(r.chg_1h)}</td>
                <td className={`num ${(r.chg_24h ?? 0) >= 0 ? 'up' : 'dn'}`}>{sgn(r.chg_24h)}</td>
                <td className="num">{r.rvol_1h == null ? '—' : `${fmtNum(r.rvol_1h, 1)}x`}</td>
                <td className="num">{r.vlt_1h == null ? '—' : `${fmtNum(r.vlt_1h, 1)}%`}</td>
                <td className="num">{sgn(r.funding_h, 4)}</td>
                <td className="num">{sgn(r.oi_chg_1h)}</td>
                <td className="num">{r.value_24h == null ? '—' : `$${fmtNum(r.value_24h / 1e6, 1)}M`}</td>
                <td>
                  <button type="button" className="scr-icon" title="Open the chart" aria-label={`Open the ${tickerOf(r.symbol)} chart`} onClick={() => onChart(r.symbol.endsWith('.P') ? r.symbol : `${r.symbol}.P`)}>
                    <ChartCandlestick size={15} strokeWidth={1.6} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}

function GradeBox({ grade, label }: { grade: Grade | null; label: string }) {
  return <span className="ts-grade" data-grade={grade ?? undefined} aria-label={`${label} ${grade ?? 'none'}`}>{grade ?? '–'}</span>
}

const WATCH = 'Watch only, no tested edge'

/** One setup: a line that reads at a glance, and its whole reasoning opening under it. */
function Row({ r, ranked, onChart, onLimitChart, focused, paper, jobId, tz }: {
  r: ScanRow; ranked: boolean; onChart: () => void; onLimitChart: () => void; focused?: boolean; paper: PaperOpen; jobId: string | null; tz: string
}) {
  const tgt = r.plan.targets[r.plan.targets.length - 1]
  const agree = Object.entries(r.flags).filter(([, v]) => v).map(([k]) => FLAGS[k] ?? k)
  const lim = r.plan.limit
  const size = sizeText(r.size_test)
  const [open, setOpen] = useState(!!focused)
  const ref = useRef<HTMLTableRowElement>(null)
  useEffect(() => { if (focused) { setOpen(true); ref.current?.scrollIntoView({ block: 'center' }) } }, [focused])
  const press = (e: MouseEvent) => { if (!(e.target as Element).closest('button, a, [popover]')) setOpen((o) => !o) }
  const eta = r.eta && r.eta.median_days != null
    ? `~${fmtNum(r.eta.median_days, r.eta.median_days < 3 ? 1 : 0)} ${r.eta.unit}` : null
  return (
    <>
      <tr ref={ref} className="scn-row" data-focus={focused || undefined} data-open={open} data-lim={lim ? true : undefined} onClick={press}>
        <td><GradeBox grade={r.grade} label="Trade grade" /></td>
        {ranked ? <RankCell r={r} /> : null}
        <th scope="row" className="scn-left">
          <button type="button" className="scn-name" aria-expanded={open} title="Show why" onClick={() => setOpen(!open)}>
            <ChevronRight size={14} strokeWidth={1.8} aria-hidden="true" /><b>{tickerOf(r.symbol)}</b>
          </button>
          <VenueLogos venues={r.venues} symbol={r.symbol} />
          {r.name && !tickerOf(r.symbol).startsWith(r.name) ? <span className="scn-sub">{r.name}</span> : null}
          <span className="scn-sub" title={r.strategy}>{r.strategy}</span>
        </th>
        <td className="scn-left">
          <b className={r.side === 'long' ? 'up' : 'dn'}>{r.side === 'long' ? 'Long' : 'Short'}</b>
          <span className="scn-sub scn-riskword" data-risk={r.risk}>{r.risk} risk</span>
        </td>
        <td className="scn-left">
          {r.fired ? <b className="scn-fired">Entry fired</b> : <span>Setting up</span>} <span className="mute num">{r.met} of {r.total} rules</span>
          {r.missing.length ? <span className="scn-sub" title={r.missing.join('; ')}>needs {r.missing[0]}</span> : null}
          {r.watch_only ? <span className="scn-tag">{WATCH}</span> : null}
          {r.avoid ? <span className="scn-tag">Weak quarter</span> : null}
          <SizeNote t={r.size_test} />
        </td>
        <td className="num">
          {fmtPrice(r.symbol, r.plan.entry)}
          {r.plan.entry_stop ? <span className="scn-sub" title={`Bought only if the price trades up to this within ${r.plan.entry_stop.within_bars} sessions of the signal. No fill, no trade.`}>{r.side === 'long' ? 'buy stop' : 'sell stop'}</span> : null}
          {lim === null ? <span className="scn-sub" title="No level to wait at between the price and the stop, or fees would cost over 0.5R">no limit plan</span> : null}
        </td>
        <td className="num">{fmtPrice(r.symbol, r.plan.stop)}<span className="scn-sub">{away(r.plan.entry, r.plan.stop)}</span></td>
        <td className="num">{fmtPrice(r.symbol, tgt)}<span className="scn-sub">{away(r.plan.entry, tgt)}</span></td>
        <td className="num">{r.rr == null ? '—' : fmtNum(r.rr, 1)}</td>
        <td className="scn-left scn-wide">
          {eta ?? <span className="mute">no timing yet</span>}
          {r.eta ? <span className="scn-sub">{fmtNum(r.eta.hit_pct, 0)}% get there</span> : null}
        </td>
        <td className="scn-act">
          <PaperButton paper={paper} setup={r} jobId={jobId} stop={!!r.plan.entry_stop} />
          <button type="button" className="scr-icon" title="Open the chart with the setup drawn" aria-label={`Open the ${tickerOf(r.symbol)} chart with the setup drawn`} onClick={onChart}>
            <ChartCandlestick size={15} strokeWidth={1.6} />
          </button>
        </td>
      </tr>
      {lim ? <SetupLimit r={r} p={lim} ranked={ranked} tz={tz} paper={paper} jobId={jobId} onChart={onLimitChart} /> : null}
      <tr className="scn-detail">
        <td colSpan={ranked ? 11 : 10}>
          <Collapse open={open}>
            {r.avoid ? <DoNotHold d={r.avoid} /> : null}
            <div className="scn-why selectable">
              <section>
                <h4>What lines up</h4>
                <p>{r.met} of {r.total} conditions hold on the last closed bar.{r.missing.length ? ` Missing: ${r.missing.join('; ')}.` : ''}</p>
                <p>Chart checks that agree: {agree.length ? agree.join(', ') : 'none'}.{r.pump ? ` Pump flag: ${r.pump}.` : ''}</p>
                {r.why.length ? <p className="scn-cap">{r.why.join('. ')}.</p> : null}
              </section>
              <RankWhy r={r} />
              <section>
                <h4>The strategy</h4>
                <p>{r.strategy}, on {r.tf} bars. Backtest grade {r.strategy_grade ?? 'none'}.</p>
                {r.watch_only ? <p className="scn-warn">{WATCH}. It is a retired strategy, shown to watch.</p> : null}
                {size ? <p>{size.text}. {size.title}</p> : null}
              </section>
              <section>
                <h4>Getting out</h4>
                {r.plan.tps?.length ? <p>{r.plan.tps.map((t, i) => `TP${i + 1}: close ${fmtNum(t.pct, 0)}% at ${fmtPrice(r.symbol, t.price)} (+${fmtNum(t.r, 1)}R)`).join('; ')}; the rest runs to the final exit.</p> : null}
                {r.plan.manage || r.plan.target_note ? <p>{r.plan.manage ? `${r.plan.manage} ` : ''}{r.plan.target_note ? `${r.plan.target_note}.` : ''}</p> : null}
                {r.plan.tps?.length || r.plan.manage || r.plan.target_note ? <p>A paper trade opened at market does this by itself.</p> : <p>Stop at {fmtPrice(r.symbol, r.plan.stop)}, target at {fmtPrice(r.symbol, tgt)}.</p>}
                {r.eta && eta ? <p>{r.eta.hit_pct}% of {r.eta.n} backtest trades reached {r.eta.level_r}R; the middle half took {r.eta.p25_days} to {r.eta.p75_days} {r.eta.unit}.</p> : null}
                {r.eta && !eta ? <p>{fmtNum(r.eta.hit_pct, 0)}% get there; no timing yet.</p> : null}
                {r.hold ? <p>{r.hold}</p> : null}
              </section>
              {lim ? (
                <section>
                  <h4>Limit plan, untested</h4>
                  <p>{limitWhy(lim)}</p>
                  <p className="scn-warn">{lim.against}</p>
                </section>
              ) : null}
            </div>
          </Collapse>
        </td>
      </tr>
    </>
  )
}

/** Every setup today's scans of this market and kind matched, newest first, with whether the last scan still lists it. */
function TodayView({ data, error, meta, onChart, day, paper }: {
  data: ScanToday | null; error: string | null; meta: Meta; onChart: (r: TodayRow) => void; day: 'today' | 'yesterday'; paper: PaperOpen
}) {
  const Day = day === 'today' ? 'Today' : 'Yesterday'
  if (error) return <Notice title={`${Day}'s scans could not be read`}>{error}</Notice>
  if (!data) return <p className="scn-empty mute">Reading {day}'s scans…</p>
  const hm = (t: number) => new Date(t * 1000).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: meta.display_timezone })
  if (!data.runs.length) return <p className="scn-empty mute">{day === 'today' ? 'No scan of this market and kind has run today. Press Run, or watch it from the bell.' : 'No scan of this market and kind ran yesterday.'}</p>
  const last = data.runs[data.runs.length - 1]
  const ranked = data.rows.some((r) => pickRank(r))
  return (
    <>
      <p className="scn-note">
        {data.runs.length} {data.runs.length === 1 ? 'scan' : 'scans'} {day} matched {data.rows.length} {data.rows.length === 1 ? 'setup' : 'setups'}.
        <Info label={`Scans ${day}`}>
          {data.runs.map((r) => `${hm(r.t)} · ${r.matches} ${r.matches === 1 ? 'match' : 'matches'}${r.partial ? ' (partial)' : ''}`).join('; ')}.
          {' '}Strategies in the last scan: {last.strategies.join(', ') || 'none'}. The list starts empty each day at midnight ({data.timezone}).
        </Info>
      </p>
      {data.rows.length ? (
        <div className="scn-wrap">
          <table className="scn-table">
            <thead>
              <tr>
                <th scope="col">Grade</th>{ranked ? <RankHead coins={data.rows.some((r) => r.coin_rank)} /> : null}<th scope="col" className="scn-left">Symbol</th><th scope="col">Side</th>
                <th scope="col" className="scn-left">Strategy</th><th scope="col" className="scn-left">Status</th>
                <th scope="col" className="scn-left">Now</th><th scope="col">First seen</th><th scope="col">Last seen</th>
                <th scope="col">Scans</th><th scope="col"><span className="sr-only">Paper trade and chart</span></th>
              </tr>
            </thead>
            <tbody>
              {data.rows.map((r) => (
                <tr key={`${r.symbol}:${r.spec}:${r.side}`} data-gone={!r.listed_now || undefined}>
                  <td><GradeBox grade={r.grade} label="Trade grade" /></td>
                  {ranked ? <RankCell r={r} /> : null}
                  <th scope="row" className="scn-left">
                    <b>{tickerOf(r.symbol)}</b><VenueLogos venues={r.venues} symbol={r.symbol} />
                    {r.name && !tickerOf(r.symbol).startsWith(r.name) ? <span className="scn-sub">{r.name}</span> : null}
                  </th>
                  <td className={r.side === 'long' ? 'up' : 'dn'}>{r.side === 'long' ? 'Long' : 'Short'}</td>
                  <td className="scn-left">
                    <span className="scn-strat">{r.strategy}</span>
                    <span className="scn-sub num">{r.tf}, strategy grade {r.strategy_grade ?? 'none'}</span>
                    {r.watch_only ? <span className="scn-tag">{WATCH}</span> : null}
                    {r.avoid ? <span className="scn-tag">Weak quarter</span> : null}
                    <SizeNote t={r.size_test} />
                  </td>
                  <td className="scn-left">
                    {r.fired ? <b className="scn-fired">Entry fired</b> : <span>Setting up, {r.met} of {r.total}</span>}
                    {!r.fired && r.ever_fired ? <span className="scn-sub">fired earlier {day === 'today' ? 'today' : 'that day'}</span> : null}
                  </td>
                  <td className="scn-left">{r.listed_now ? 'Listed' : <span className="mute">Gone</span>}</td>
                  <td className="num">{hm(r.first)}</td>
                  <td className="num">{hm(r.last)}</td>
                  <td className="num">{r.times}</td>
                  <td className="scn-act">
                    {r.listed_now && day === 'today' ? <PaperButton paper={paper} setup={r} jobId={null} /> : null}
                    <button type="button" className="scr-icon" title="Open the chart with the setup as last seen" aria-label={`Open the ${tickerOf(r.symbol)} chart`} onClick={() => onChart(r)}>
                      <ChartCandlestick size={15} strokeWidth={1.6} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </>
  )
}

export function ScanDialog({ open, onClose, meta, focus }: {
  open: boolean; onClose: () => void; meta: Meta; focus?: ScanFocus | null
}) {
  const label = (rec: Record<string, string>, v: string) => Object.keys(rec).find((k) => rec[k] === v) ?? Object.keys(rec)[0]
  // The choice is saved, so it is still there after opening a coin's chart or restarting the app. A setup from the bell
  // shows its own market and kind until the popup closes, without changing the saved choice.
  const savedMarket = useStore((s) => s.scanMarket), savedKind = useStore((s) => s.scanKind)
  const [alert, setAlert] = useState<{ market: string; kind: string } | null>(null)
  const marketLabel = alert?.market ?? (savedMarket in MARKETS ? savedMarket : 'Crypto')
  const wanted = alert?.kind ?? (savedKind in KINDS || savedKind === PUMPS ? savedKind : 'Swing')
  const market = MARKETS[marketLabel]
  const kindLabel = wanted === PUMPS && market !== 'crypto' ? 'Intraday' : wanted // only crypto has Pumps
  const choose = (m: string, k: string) => { setAlert(null); setState({ scanMarket: m, scanKind: k }) }
  const setMarket = (m: string) => choose(m, wanted)
  const setKind = (k: string) => choose(marketLabel, k)
  const pumps = market === 'crypto' && kindLabel === PUMPS
  const kind = KINDS[kindLabel] ?? 'intraday'
  const key = `${market}:${pumps ? 'pumps' : kind}`
  useEffect(() => { // a setup from the bell: open on its market and kind
    if (!open) setAlert(null)
    else if (focus) setAlert({ market: label(MARKETS, focus.market), kind: label(KINDS, focus.kind) })
  }, [open, focus]) // eslint-disable-line react-hooks/exhaustive-deps
  const paper = usePaperOpen(open && !pumps, key)
  const [picked, setShow] = useState('Now') // Now, All coins: the newest scan; Today, Yesterday: that day's matches
  const show = picked === COINS && market !== 'crypto' ? 'Now' : picked
  const past = show === 'Today' || show === 'Yesterday'
  const [today, setToday] = useState<ScanToday | null>(null)
  const [todayErr, setTodayErr] = useState<string | null>(null)
  useEffect(() => { if (focus) setShow('Now') }, [focus])
  const [job, setJob] = useState<ScanJob | null>(null)
  const [error, setError] = useState<{ title: string; text: string } | null>(null)
  const missed = useRef(0) // polls in a row without an answer
  const current = useRef(key)
  current.current = key
  const fail = (title: string) => (e: Error) => { if (current.current === key) setError({ title, text: e.message }) }

  useEffect(() => { // the last scan of this market and kind, so the popup opens on a result
    if (!open) return
    setJob(null); setError(null); missed.current = 0
    if (pumps) return
    api.scanLatest(market, kind).then((j) => { if (current.current === key) setJob(j) }).catch(fail('The last scan did not load'))
  }, [open, key]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => { // Today: read now, then once a minute while it is shown (the Setup Watch adds scans in the background)
    if (!open || pumps || !past) return
    let live = true
    const read = () => api.scanToday(market, kind, show === 'Yesterday' ? 1 : 0)
      .then((d) => { if (live && current.current === key) { setToday(d); setTodayErr(null) } })
      .catch((e: Error) => { if (live) setTodayErr(e.message) })
    setToday(null); setTodayErr(null); void read()
    const id = setInterval(read, 60_000)
    return () => { live = false; clearInterval(id) }
  }, [open, show, key]) // eslint-disable-line react-hooks/exhaustive-deps

  const running = job?.status === 'queued' || job?.status === 'running'
  useEffect(() => {
    if (!open || !job || !running) return
    const t = setTimeout(() => {
      api.scanGet(job.job_id).then((j) => {
        if (current.current !== key) return
        if (missed.current) setError(null)
        missed.current = 0
        setJob(j)
      }).catch((e: Error) => { // the scan has its own process and outlives a backend restart: keep asking, unless it is gone
        if (current.current !== key) return
        const gone = e instanceof ApiError && e.status === 404
        if (gone || ++missed.current > 3) fail('No news from the scan')(e)
        setJob((j) => (j && !gone ? { ...j } : null))
      })
    }, POLL_MS)
    return () => clearTimeout(t)
  }, [open, job, running, key])

  const run = () => {
    setError(null)
    if (past) setShow('Now') // the progress shows there
    api.scanStart(market, kind).then(({ job_id }) => api.scanGet(job_id))
      .then((j) => { if (current.current === key) setJob(j) })
      .catch(fail('The scan did not start'))
  }

  const res = job?.status === 'done' ? job.result : undefined
  const said = res?.stock_order ?? res?.coin_order, order = said?.day ? said : undefined // without a day no row has a place
  const isFocus = (r: ScanRow) => Boolean(focus && r.symbol === focus.symbol && r.spec === focus.spec && r.side === focus.side)
  const focusGone = Boolean(focus && res && focus.market === market && !res.rows.some(isFocus))
  const chartFocus = () => {
    if (!focus) return
    const { entry, stop, targets } = focus.plan
    openSetup(focus.symbol, { tf: meta.timeframes.includes(focus.tf) ? focus.tf : undefined,
      plan: entry != null && stop != null ? { side: focus.side, entry, stop, targets } : undefined })
    onClose()
  }
  const asOf = res ? new Date(res.as_of).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: meta.display_timezone }) : null
  const p = job?.progress
  return (
    <Dialog open={open} onClose={onClose} label="Scan for setups" className="scn">
      <header className="scn-head">
        <h2>Scan for setups</h2>
        <p className="mute">Symbols where most of a {res?.watch_only ? 'retired' : 'live'} strategy's conditions hold now, graded as a trade. Press a row to see why. Paper only.</p>
      </header>
      <div className="scn-bar">
        <Segmented options={Object.keys(MARKETS)} value={marketLabel} onChange={setMarket} label="Market" />
        <Segmented options={market === 'crypto' ? [...Object.keys(KINDS), PUMPS] : Object.keys(KINDS)} value={kindLabel} onChange={setKind} label="Kind" />
        <Info label={`What ${kindLabel.toLowerCase()} means`}>{pumps ? 'The pump bot: the coins moving fastest and hardest now, with the stage of the move and the side the pump study supports. Live, no Run needed.' : KIND_INFO[kind]}</Info>
        {pumps ? null : <Segmented options={['Now', 'Today', 'Yesterday', ...(market === 'crypto' ? [COINS] : [])]} value={show} onChange={setShow} label="Show" />}
        {pumps ? null : (
          <button type="button" className="btn btn-primary scn-run" onClick={run} disabled={running}>
            <Play size={14} strokeWidth={1.8} aria-hidden="true" /> {running ? 'Running' : 'Run'}
          </button>
        )}
      </div>
      <div className="scn-body">
        {pumps ? <MoversView meta={meta} onChart={(s) => { openSetup(s); onClose() }} /> : null}
        {paper.note ? <p className="scn-note" role="status">{paper.note}</p> : null}
        {!pumps && past ? (
          <TodayView data={today} error={todayErr} meta={meta} day={show === 'Today' ? 'today' : 'yesterday'} paper={paper} onChart={(r) => {
            const { entry, stop, targets } = r.plan
            openSetup(r.symbol, { tf: meta.timeframes.includes(r.tf) ? r.tf : undefined,
              plan: entry != null && stop != null ? { side: r.side, entry, stop, targets } : undefined })
            onClose()
          }} />
        ) : null}
        {pumps || !past ? (<>
        {error ? <Notice title={error.title}>{error.text}</Notice> : null}
        {running && p ? (
          <ScanWait key={job!.job_id} market={market} p={p} />
        ) : null}
        {job?.status === 'error' ? <Notice title="The scan stopped">{job.error}</Notice> : null}
        {!job && !error && !pumps ? <p className="scn-empty mute">No scan yet for {marketLabel} {kindLabel.toLowerCase()}. Press Run.</p> : null}
        {res && show === COINS ? (
          <CoinPlans res={res} tz={meta.display_timezone} paper={paper} jobId={job?.job_id ?? null} onChart={(c, side, pl) => {
            openSetup(c.symbol, { tf: meta.timeframes.includes(c.tf) ? c.tf : undefined, plan: { side, entry: pl.entry, stop: pl.stop, targets: pl.targets } })
            onClose()
          }} />
        ) : null}
        {res && show !== COINS ? (
          <>
            <p className="scn-note">
              {res.note}
              <Info label="What was scanned">
                {res.watch_why ? `${res.watch_why} These rows never ring the bell. ` : ''}{res.what}, {res.scanned} symbols, as of {asOf}. A row needs at least {fmtNum(res.min_share * 100, 0)}% of a
                strategy's entry rules and confluences. Strategies: {res.strategies.map((s) => `${s.name} (${s.tf}, grade ${s.grade ?? 'none'}${s.watch ? ', retired, watch only' : ''})`).join('; ') || 'none'}.
                {res.errors.length ? ` ${res.errors.length} symbols or rules could not be read: ${res.errors.slice(0, 3).join('; ')}.` : ''}
                {' '}The trade grade is capped one letter above the strategy's backtest grade; risk comes from the stop distance, volatility, liquidity, the strategy's grade and pump flags. {said?.note}
              </Info>
            </p>
            {!res.strategies.length || res.watch_only ? ( // nothing live for this kind: one click to the kind that has strategies
              <p className="scn-note">
                <button type="button" className="btn btn-quiet" onClick={() => setKind(kind === 'intraday' ? 'Swing' : 'Intraday')}>
                  Show {kind === 'intraday' ? 'swing' : 'intraday'} setups
                </button>
              </p>
            ) : null}
            {focusGone ? (
              <p className="scn-note">
                {tickerOf(focus!.symbol)} is not in the newest scan: its conditions changed after the alert.
                <button type="button" className="btn btn-quiet" onClick={chartFocus}>Open the chart as alerted</button>
              </p>
            ) : null}
            <PaperAll paper={paper} rows={res.rows} jobId={job?.job_id ?? null} />
            {res.rows.length ? (
              <div className="scn-wrap">
                <table className="scn-table">
                  <thead>
                    <tr>
                      <th scope="col"><Term k="grade">Grade</Term></th>{order ? <RankHead note={order.note} coins={!!res.coin_order} /> : null}<th scope="col" className="scn-left">Symbol and strategy</th>
                      <th scope="col" className="scn-left">Side</th><th scope="col" className="scn-left">Rules</th><th scope="col">Entry</th>
                      <th scope="col"><Term k="stop">Stop</Term></th><th scope="col"><Term k="target">Target</Term></th>
                      <th scope="col"><Term k="rr">R:R</Term></th><th scope="col" className="scn-left scn-wide">Time to target</th>
                      <th scope="col" className="scn-act"><span className="sr-only">Paper trade and chart</span></th>
                    </tr>
                  </thead>
                  <tbody>
                    {res.rows.map((r) => {
                      const chart = (pl: { entry: number; stop: number; targets: number[] }) => {
                        openSetup(r.symbol, { tf: meta.timeframes.includes(r.tf) ? r.tf : undefined, plan: { side: r.side, entry: pl.entry, stop: pl.stop, targets: pl.targets } })
                        onClose()
                      }
                      return <Row key={`${r.symbol}:${r.spec}:${r.side}`} r={r} ranked={!!order} focused={isFocus(r)} paper={paper} jobId={job?.job_id ?? null} tz={meta.display_timezone}
                        onChart={() => chart(r.plan)} onLimitChart={() => { if (r.plan.limit) chart(r.plan.limit) }} />
                    })}
                  </tbody>
                </table>
              </div>
            ) : null}
          </>
        ) : null}
        </>) : null}
      </div>
      <button type="button" className="scn-x" aria-label="Close" title="Close (Esc)" onClick={onClose}><X size={16} strokeWidth={1.8} aria-hidden="true" /></button>
    </Dialog>
  )
}
