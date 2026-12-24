// Today, the landing screen (D-216): a plain sentence about the market, a box to ask Pip, then the few things that
// decide where to look next: what the scans found, the next session's odds, what is coming up, the news, which
// markets are open and the practice account. Every figure is another screen's own data, and its panel opens that screen.
// D-219: tiled panes with one-line rows, and the watchlist's own prices as the moving picture (components/Ridge.tsx).
import { ArrowRight, ArrowUp, X } from 'lucide-react'
import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { api, fetchCached, useQuery, type BriefCall, type Meta, type ScreenerGroup, type TodayRow } from '../api'
import { Ridge } from '../components/Ridge'
import { Notice, Panel, Skeleton, Term } from '../components/ui'
import { useVoice } from '../desk/useVoice'
import { Listening, MicButton, VoiceOffer } from '../desk/VoiceOffer'
import { BOT_NAME } from '../lib/bot'
import { fmtClock, fmtNum, fmtSigned, priceDecimals, tickerOf } from '../lib/format'
import { sessions } from '../lib/sessions'
import { setState, useStore, type View } from '../lib/store'
import { startTour } from '../tour/go'
import { MarketsMap } from '../world/MarketsMap'
import './hub.css'

const ASKS = ['What matters in the markets today?', 'Is Bitcoin in an uptrend or a downtrend?', 'What could move Indonesian stocks this week?']
const HINT_KEY = 'lemma.start.done'
const go = (view: View) => setState(view === 'brief' ? { view, briefPage: 'brief' } : { view }) // Today speaks of Indonesia, so its links open the IDX tab
const open = (view: View, label: string) => (
  <button type="button" className="hub-open" onClick={() => go(view)}>{label}<ArrowRight size={14} strokeWidth={1.8} aria-hidden="true" /></button>
)

function fmtIn(sec: number) {
  if (sec <= 0) return 'now'
  const m = Math.round(sec / 60)
  if (m < 60) return `in ${Math.max(1, m)} min`
  const h = Math.round(m / 60)
  return h < 48 ? `in ${h} h` : `in ${Math.round(h / 24)} days`
}
const ago = (sec: number) => (sec < 3600 ? `${Math.max(1, Math.round(sec / 60))}m` : `${Math.round(sec / 3600)}h`)
/** 52% is a coin flip and is called one: the app has measured no edge that close to even. */
const odds = (p: number) => (Math.abs(p - 0.5) < 0.03 ? 'about even' : p > 0.5 ? 'leaning up' : 'leaning down')

function Spark({ pts, up }: { pts: number[]; up: boolean }) {
  if (pts.length < 2) return null
  const lo = Math.min(...pts), span = Math.max(...pts) - lo || 1
  const d = pts.map((v, i) => `${((i / (pts.length - 1)) * 100).toFixed(1)},${(38 - ((v - lo) / span) * 34).toFixed(1)}`).join(' ')
  return (
    <svg className={`hub-spark ${up ? 'up' : 'dn'}`} viewBox="0 0 100 40" preserveAspectRatio="none" aria-hidden="true">
      <polygon points={`0,40 ${d} 100,40`} fill="currentColor" opacity="0.1" />
      <polyline points={d} fill="none" stroke="currentColor" strokeWidth="1.6" vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
    </svg>
  )
}

/** Rows, or the grey blocks they will replace, or what went wrong. */
function Body({ q, what, rows = 4, children }: { q: { data?: unknown; error?: unknown; refresh: () => void }; what: string; rows?: number; children: () => ReactNode }) {
  if (q.data) return children()
  if (q.error) return <Notice title={`${what} did not load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>} />
  return <div className="hub-wait">{Array.from({ length: rows }, (_, i) => <Skeleton key={i} h={22} />)}</div>
}

function Lead({ meta, line }: { meta: Meta; line: string }) {
  const [q, setQ] = useState('')
  const hour = Number(new Intl.DateTimeFormat('en-GB', { hour: '2-digit', hour12: false, timeZone: meta.display_timezone }).format(new Date())) % 24
  const ask = (text: string) => { if (text.trim()) { setState({ theoAsk: text.trim() }); setQ('') } }
  const voice = useVoice((text, now) => { const all = [q.trim(), text].filter(Boolean).join(' '); if (now) ask(all); else setQ(all) })
  const listening = voice.stage === 'listening', reading = voice.stage === 'reading'
  const submit = (e: FormEvent) => { e.preventDefault(); if (listening) void voice.finish(true); else if (!reading) ask(q) }
  return (
    <header className="hub-lead">
      <div className="hub-copy">
      <div className="hub-say">
        <h1>{hour < 4 ? 'Good night' : hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening'}</h1>
        <p>{line}</p>
      </div>
      <form className="hub-ask" onSubmit={submit} onKeyDown={(e) => { if (e.key === 'Escape' && listening) { e.stopPropagation(); voice.cancel() } }}>
        <input {...voice.box(q)} onChange={(e) => setQ(e.target.value)} maxLength={2000} aria-label={`Ask ${BOT_NAME} a question`} placeholder={`Ask ${BOT_NAME} anything about the markets`} />
        <MicButton voice={voice} />
        <button type="submit" aria-label="Ask" disabled={reading || (!listening && !q.trim())}><ArrowUp size={18} strokeWidth={2} aria-hidden="true" /></button>
      </form>
      <div className="hub-asks">
        {listening ? <Listening voice={voice}>Press the mic to check the words, or the arrow to ask.</Listening>
          : reading ? <span role="status">Writing down what you said.</span>
          : voice.stage === 'offer' ? <VoiceOffer voice={voice} />
          : voice.problem ? <span role="alert">{voice.problem}</span>
          : ASKS.map((a) => <button key={a} type="button" onClick={() => ask(a)}>{a}</button>)}
      </div>
      </div>
      <Ridge meta={meta} />
    </header>
  )
}

/** Four steps for someone who has never opened the app. Gone for good once closed. */
function Start() {
  const [done, setDone] = useState(() => { try { return localStorage.getItem(HINT_KEY) === '1' } catch { return false } })
  const explain = useStore((s) => s.explain)
  if (done || !explain) return null
  const close = () => { setDone(true); try { localStorage.setItem(HINT_KEY, '1') } catch { /* storage unavailable: it returns next time */ } }
  const steps: [string, string, () => void][] = [
    ['Read the brief', 'What happened and what is likely next', () => go('brief')],
    ['Find a setup', 'Stocks and coins that match tested rules', () => setState({ scanOpen: true })],
    ['Plan the trade', 'How much to buy and where to get out', () => go('plan')],
    ['Practise first', 'Pretend money at real prices', () => go('tests')],
  ]
  return (
    <section className="hub-start" aria-label="New here? Four steps">
      <b>New here?</b>
      <button type="button" className="btn btn-primary btn-sm" onClick={startTour}>Show me around</button>
      <ol>{steps.map(([name, what, run], i) => <li key={name}><button type="button" onClick={run}><i>{i + 1}</i><span><b>{name}</b><small>{what}</small></span></button></li>)}</ol>
      <button type="button" className="site-icon" onClick={close} aria-label="Hide these steps" title="Hide these steps"><X size={16} strokeWidth={1.8} aria-hidden="true" /></button>
    </section>
  )
}

export default function HubView({ meta }: { meta: Meta }) {
  const tz = meta.display_timezone
  const symbol = useStore((s) => s.symbol)
  const [now, setNow] = useState(() => Date.now() / 1000)
  useEffect(() => { const id = setInterval(() => setNow(Date.now() / 1000), 30_000); return () => clearInterval(id) }, [])
  const quote = useQuery(`hub:quote:${symbol}`, () => api.quotes([symbol]), 60_000)
  const spark = useQuery(`hub:spark:${symbol}`, () => api.sparklines([symbol]), 300_000)
  const scanIdx = useQuery('hub:scan:idx', () => api.scanToday('idx', 'swing'), 300_000)
  const scanCrypto = useQuery('hub:scan:crypto', () => api.scanToday('crypto', 'swing'), 300_000)
  const call = useQuery('hub:call', api.briefCall, 300_000)
  const events = useQuery('events', api.events, 60_000)
  const breaking = useQuery('hub:breaking', api.breaking, 120_000)
  const latest = useQuery('news:macro', () => api.news('macro'), 300_000) // fills the news panel when little is breaking
  const paper = useQuery('hub:paper', api.paperSummary, 60_000)

  // the Tester is the heaviest screen to open: ask for its lists while nothing else is going on
  useEffect(() => {
    const id = window.setTimeout(() => {
      void Promise.allSettled([fetchCached('strategies', api.strategies), fetchCached('strategy-grades', api.strategyGrades), fetchCached('batches', api.batchJobs), import('./TestsView')])
    }, 2500)
    return () => window.clearTimeout(id)
  }, [])

  const next = call.data?.horizons.find((h) => h.key === 'next') ?? call.data?.horizons[0]
  // the same reading as the Brief: the one made after New York's close once it is in, the evening one until then
  const read = (h: BriefCall['horizons'][number]) => (call.data!.night_in ? h.morning : h.evening)
  const p = next && read(next).p_up
  const ahead = (events.data?.events ?? []).filter((e) => e.end > now || e.start + 300 > now)
  const found: (TodayRow & { market: ScreenerGroup })[] = [
    ...(scanIdx.data?.rows ?? []).map((r) => ({ ...r, market: 'idx' as const })),
    ...(scanCrypto.data?.rows ?? []).map((r) => ({ ...r, market: 'crypto' as const })),
  ].sort((a, b) => Number(a.watch_only ?? false) - Number(b.watch_only ?? false) || Number(b.fired) - Number(a.fired) || a.grade.localeCompare(b.grade) || b.met / b.total - a.met / a.total)
  const scans = { data: scanIdx.data && scanCrypto.data, error: scanIdx.error ?? scanCrypto.error, refresh: () => { scanIdx.refresh(); scanCrypto.refresh() } }
  const real = found.filter((r) => !r.watch_only).length // the rest come from retired strategies: nothing to trade there
  const q = quote.data?.quotes[0]

  const on = sessions(tz).filter((s) => s.open).map((s) => ({ IDX: 'Indonesia', NYSE: 'New York', FX: 'forex', CME: 'commodities', Crypto: 'crypto' })[s.label] ?? s.label)
  const list = new Intl.ListFormat('en', { type: 'conjunction' }).format(on)
  const line = [
    `${list.charAt(0).toUpperCase()}${list.slice(1)} ${on.length === 1 ? 'is' : 'are'} trading now.`,
    p === undefined ? '' : `The next Indonesian session is ${odds(p)}.`,
    ahead[0] ? `Next on the calendar: ${ahead[0].title}, ${fmtIn(ahead[0].start - now)}.` : '',
  ].filter(Boolean).join(' ')

  const focus = (r: TodayRow & { market: ScreenerGroup }) => setState({ scanOpen: true, scanFocus: {
    market: r.market, kind: 'swing', symbol: r.symbol, spec: r.spec, side: r.side, tf: r.tf, plan: { entry: r.plan.entry, stop: r.plan.stop, targets: r.plan.targets } } })

  return (
    <div className="hub page">
      <div className="page-body">
        <Lead meta={meta} line={line} />
        <Start />
        <div className="hub-grid">
          <Panel className="hub-setups" title="Setups found today" note={open('screener', 'Screener')}
            plain={<>Stocks and coins that match a strategy's rules. The letter is the <Term k="grade">grade</Term>. <Term k="long">Long</Term> gains if the price rises, short if it falls. Watch only means that strategy failed its tests, so look but do not trade it.</>}>
            <Body q={scans} what="Today's scans" rows={12}>{() => found.length ? (
              <>
                <ul className="hub-list">
                  {found.slice(0, 12).map((r) => (
                    <li key={`${r.symbol}:${r.spec}:${r.side}:${r.tf}`}><button type="button" onClick={() => focus(r)}>
                      <i className="hub-grade" data-grade={r.grade}>{r.grade}</i>
                      <span><b>{tickerOf(r.symbol)}</b><small>{r.strategy}</small></span>
                      <span className="hub-end"><b className={r.side === 'long' ? 'up' : 'dn'}>{r.side === 'long' ? 'Long' : 'Short'}</b><small>{r.watch_only ? 'watch only' : r.fired ? 'all rules met' : `${r.met} of ${r.total} rules met`}</small></span>
                    </button></li>
                  ))}
                </ul>
                <p className="hub-foot">{real ? `${real} from ${real === 1 ? 'a strategy' : 'strategies'} in use` : 'None from a strategy in use'}, {found.length - real} watch only.</p>
              </>
            ) : <Notice title="No setups today">The scans ran and nothing matched. That is a normal day: most days have no trade.</Notice>}</Body>
          </Panel>

          <Panel className="hub-next" title="Indonesia, next session" note={open('brief', 'Brief')}
            plain={<>The chance that the <Term k="ihsg">IHSG</Term> closes higher than the day before, from past days that looked like this one.</>}>
            <Body q={call} what="The IHSG call" rows={2}>{() => p === undefined ? <Notice title="No call yet" /> : (
              <div className="hub-odds">
                <p><b className="num">{Math.round(p * 100)}%</b><span>chance of a rise, {odds(p)}</span></p>
                <div className="hub-meter" role="img" aria-label={`${Math.round(p * 100)}% up, ${100 - Math.round(p * 100)}% down`}><i style={{ width: `${p * 100}%` }} /><i /></div>
                <small>This call was right on {Math.round(read(next!).record.hit * 100)}% of {fmtNum(read(next!).record.n, 0)} past days it was tested on.</small>
                <dl className="hub-later">
                  {call.data!.horizons.filter((h) => h.key !== 'next').map((h) => (
                    <div key={h.key}><dt>{h.key === 'week' ? 'Next 5 sessions' : 'The session after'}</dt><dd className="num">{Math.round(read(h).p_up * 100)}%</dd><dd>right on {Math.round(read(h).record.hit * 100)}% of past days</dd></div>
                  ))}
                </dl>
              </div>
            )}</Body>
          </Panel>

          <Panel className="hub-price" title={tickerOf(symbol)} note={open('chart', 'Chart')}>
            <Body q={quote} what="The price" rows={2}>{() => !q || q.last === null ? <Notice title="No price right now" /> : (
              <button type="button" className="hub-quote" onClick={() => go('chart')} aria-label={`Open the ${tickerOf(symbol)} chart`}>
                <b className="num">{fmtNum(q.last, priceDecimals(symbol, q.last))}</b>
                {q.change_pct !== null && <span className={`num ${q.change_pct >= 0 ? 'up' : 'dn'}`}>{fmtSigned(q.change_pct, 2)}% today</span>}
                <Spark pts={spark.data?.sparks[0]?.points ?? []} up={(q.change_pct ?? 0) >= 0} />
              </button>
            )}</Body>
          </Panel>

          <Panel className="hub-ahead" title="Coming up" note={open('world', 'Calendar')} plain="Announcements that often move prices.">
            <Body q={events} what="The calendar" rows={5}>{() => ahead.length ? (
              <ul className="hub-list is-plain">
                {ahead.slice(0, 4).map((e) => (
                  <li key={`${e.start}:${e.title}`}><span><b>{e.title}</b><small>{new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: tz }).format(e.start * 1000)}, {fmtClock(tz, new Date(e.start * 1000))}</small></span><span className="hub-end num">{fmtIn(e.start - now)}</span></li>
                ))}
              </ul>
            ) : <Notice title="Nothing big ahead">No high-impact release is on the calendar for the coming days.</Notice>}</Body>
          </Panel>

          <Panel className="hub-map" title="Markets open now" note={open('world', 'World')}><MarketsMap tz={tz} /></Panel>

          <Panel className="hub-news" title="Breaking news" note={open('news', 'News')}>
            <Body q={breaking} what="Breaking news" rows={4}>{() => {
              const hot = breaking.data!.items.slice(0, 7), seen = new Set(hot.map((n) => n.url))
              const rest = (latest.data?.items ?? []).filter((n) => !seen.has(n.url)).slice(0, 7 - hot.length)
              const row = (n: { id: string; url: string; title: string; source: string; published: number | null }) => (
                <li key={n.id}><button type="button" onClick={() => window.open(n.url, '_blank', 'noopener,noreferrer')}><span><b className="hub-head">{n.title}</b><small>{n.source}{n.published ? `, ${ago(now - n.published)} ago` : ''}</small></span></button></li>)
              return (
                <>
                  {hot.length ? <ul className="hub-list">{hot.map(row)}</ul> : null}
                  {rest.length ? <><p className="hub-rest">{hot.length ? 'Other world headlines' : `Nothing breaking in ${breaking.data!.hours} hours. The latest world headlines:`}</p><ul className="hub-list">{rest.map(row)}</ul></>
                    : hot.length ? null : <Notice title={`Nothing breaking in ${breaking.data!.hours} hours`}>Quieter headlines are on the News screen.</Notice>}
                </>
              )
            }}</Body>
          </Panel>

          <Panel className="hub-paper" title="Practice account" note={open('tests', 'Trades')} plain={<>What the bots are trading with pretend money.</>}>
            <Body q={paper} what="The paper account" rows={3}>{() => (
              <>
                <ul className="hub-list is-plain">
                  {Object.entries(paper.data!.accounts).filter(([, a]) => a.trades || a.open).slice(0, 3).map(([m, a]) => (
                    <li key={m}><span><b>{({ idx: 'Indonesia', us: 'US stocks', crypto: 'Crypto', forex: 'Forex', commodity: 'Commodities' } as Record<string, string>)[m] ?? m}</b><small>{a.trades} closed, {a.wins} won, {a.open} open</small></span>
                      <span className="hub-end num"><b className={a.realized >= 0 ? 'up' : 'dn'}>{fmtSigned((a.realized / a.start) * 100, 2)}%</b><small>closed trades</small></span></li>
                  ))}
                </ul>
                <p className="hub-foot">Open trades are not counted until they close.</p>
              </>
            )}</Body>
          </Panel>
        </div>
      </div>
    </div>
  )
}
