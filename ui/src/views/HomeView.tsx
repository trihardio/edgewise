// Home: Stockbit's layout, rebuilt for Lemma (2026-11-24). Watchlist on the left; the selected symbol's chart in
// the middle with plans, tests and the Desk underneath; its quote panel on the right (home/QuotePanel.tsx).
// Every figure is read from the API or from the saved plan drafts; nothing is placed or sent.
import { ChevronDown, FileText, FlaskConical, Pencil, Plus, Users, X, type LucideIcon } from 'lucide-react'
import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { Splitter } from '../components/Splitter'
import { api, useQuery, type BacktestSummary, type Bot, type Meta, type Quote, type Spark } from '../api'
import { ChartDialogs } from '../chart/ChartDialogs'
import { prefs, toggleGroup } from '../chart/prefs'
import { removeSymbol, venueOf, watchGroups } from '../chart/state'
import { PriceChart } from '../components/PriceChart'
import { Collapse, Info, Notice, PageBar, Seal, Segmented, Skeleton, Stat } from '../components/ui'
import QuotePanel from '../home/QuotePanel'
import { fmtDate, fmtPct, fmtPrice, fmtR, fmtSigned, priceDecimals, tfLabel, tickerOf, tone, verdictWord } from '../lib/format'
import { useHeld } from '../lib/held'
import { sessions, type Session } from '../lib/sessions'
import { setState, useStore, type PlanDraft, type View } from '../lib/store'
import './chart.css'
import './home.css'

const TESTS_SHOWN = 6
const GROUP_ORDER = ['IDX', 'US', 'Crypto']

type Retry = () => void
type Open = { open: string; view: View }
/** A list with nothing in it yet: a muted icon, a line and the way into the full screen, together and centred in the pane
 *  (the same action in the tab bar steps aside meanwhile, see .hc-tabs in home.css). */
const Empty = ({ icon: Icon, tab, children }: { icon: LucideIcon; tab: Open; children: ReactNode }) => (
  <div className="home-empty">
    <Icon size={20} strokeWidth={1.5} aria-hidden="true" /><p>{children}</p>
    <button type="button" className="btn btn-sm" onClick={() => setState({ view: tab.view })}>{tab.open}</button>
  </div>
)
const retryBtn = (retry: Retry) => <button type="button" className="btn btn-quiet btn-sm" onClick={retry}>Try again</button>

// ── Watchlist ────────────────────────────────────────────────────────────────

const SPARK_W = 56, SPARK_H = 24

/** The session's 15m closes as a small line, with a dashed rule at the previous close (as Stockbit draws it); coloured by
 *  where the last close sits against that rule. Nothing is drawn when there is no intraday data (a suspended stock). */
function SparkLine({ spark }: { spark: Spark | undefined }) {
  if (!spark || spark.error || spark.points.length < 2) return <span className="wl-spark" aria-hidden="true" />
  const { points, prev_close: base } = spark
  const all = base == null ? points : [...points, base]
  const lo = Math.min(...all), hi = Math.max(...all), span = hi - lo || 1
  const y = (v: number) => 2 + ((hi - v) / span) * (SPARK_H - 4)
  const d = points.map((v, i) => `${i ? 'L' : 'M'}${((i / (points.length - 1)) * SPARK_W).toFixed(1)} ${y(v).toFixed(1)}`).join('')
  const dir = base == null ? '' : tone(points[points.length - 1] - base)
  return (
    <svg className={'wl-spark ' + dir} width={SPARK_W} height={SPARK_H} viewBox={`0 0 ${SPARK_W} ${SPARK_H}`} aria-hidden="true">
      {base != null && <line className="sp-base" x1="0" x2={SPARK_W} y1={y(base)} y2={y(base)} />}
      <path className="sp-line" d={d} />
    </svg>
  )
}

function WatchRow({ symbol, meta, quote, spark, loading, selected }: { symbol: string; meta: Meta; quote: Quote | undefined; spark: Spark | undefined; loading: boolean; selected: boolean }) {
  // two lines, as in Stockbit: ticker | last, then venue | change
  let last, chg
  if (quote && !quote.error) {
    last = <span className="wl-last num">{fmtPrice(symbol, quote.last)}</span>
    chg = (
      <span className={'wl-chg num ' + tone(quote.change)}>
        {fmtSigned(quote.change, priceDecimals(symbol, quote.last ?? quote.change ?? 0))} ({fmtPct(quote.change_pct)})
      </span>
    )
  } else if (quote?.error) {
    last = <span className="wl-last num mute" title={quote.error}>—<span className="sr-only"> No price: {quote.error}</span></span>
  } else if (loading) {
    last = <span className="wl-last"><Skeleton w={56} h={12} /></span>
    chg = <span className="wl-chg"><Skeleton w={72} h={10} /></span>
  } else last = <span className="wl-last num mute">—</span>

  const tk = tickerOf(symbol)
  const venue = venueOf(symbol, meta) // the continuous-contract note stays in the tooltip: the row has no room for it
  return (
    <li className="wl-item">
      <button type="button" className="home-open wl-row" aria-current={selected || undefined} title="Click to show here, double-click for the full chart"
        onClick={() => setState({ symbol })} onDoubleClick={() => setState({ symbol, view: 'chart' })}>
        <b className="wl-tk">{tickerOf(symbol)}</b>
        {last}
        <span className="wl-venue" title={venue}>{venue.replace(/(, front month| · .*)$/, '')}</span>
        <SparkLine spark={spark} />
        {chg ?? <span className="wl-chg" />}
      </button>
      <span className="wl-act">
        <button type="button" className="wl-act-btn" aria-label={`Change ${tk}`} title="Change symbol"
          onClick={() => setState({ searchOpen: true, searchAdd: true, searchReplace: symbol })}>
          <Pencil size={14} strokeWidth={1.8} aria-hidden="true" />
        </button>
        <button type="button" className="wl-act-btn" aria-label={`Remove ${tk} from the watchlist`} title="Remove from watchlist"
          onClick={() => removeSymbol(symbol, meta)}>
          <X size={14} strokeWidth={1.8} aria-hidden="true" />
        </button>
      </span>
    </li>
  )
}

function Watchlist({ meta, symbol, sess }: { meta: Meta; symbol: string; sess: Session[] }) {
  const extras = useStore((s) => s.extraSymbols)
  const hidden = useStore((s) => s.hiddenSymbols)
  const collapsed = prefs.use((p) => p.collapsed) // shared with the chart's watchlist
  const groups = useMemo(() => watchGroups(meta, extras, hidden), [meta, extras, hidden])
  // same key the chart's watchlist uses, so a visit to either warms the other
  const syms = groups.flatMap((g) => g.rows.map((r) => r.symbol))
  const quotes = useHeld(useQuery(syms.length ? 'quotes:' + syms.join(',') : null, () => api.quotes(syms), 60_000))
  const bySymbol = new Map(quotes.data?.quotes.map((q) => [q.symbol, q]))
  const sparks = useHeld(useQuery(syms.length ? 'sparks:' + syms.join(',') : null, () => api.sparklines(syms), 300_000))
  const sparkBy = new Map(sparks.data?.sparks.map((s) => [s.symbol, s]))
  const sessOf = (label: string) => sess.find((s) => s.label === (label === 'US' ? 'NYSE' : label))
  const ordered = [...groups].sort((a, b) => GROUP_ORDER.indexOf(a.label) - GROUP_ORDER.indexOf(b.label))

  return (
    <section className="panel home-pane wl" aria-label="Watchlist">
      <div className="home-head home-sticky">
        <h2 className="home-title">Symbols <Info label="What the change shows">Change against the previous close.</Info></h2>
        <button type="button" className="tb-btn tb-icon" aria-label="Add symbol to watchlist" title="Add a stock or coin"
          onClick={() => setState({ searchOpen: true, searchAdd: true })}>
          <Plus size={18} strokeWidth={1.6} aria-hidden="true" />
        </button>
      </div>
      {quotes.error && !quotes.data && <Notice title="Prices did not load" action={retryBtn(quotes.refresh)}>{quotes.error.message}</Notice>}
      {!ordered.length && (
        <Notice title="The watchlist is empty">Press + above to add a stock or coin. Symbols you removed come back when you add them again.</Notice>
      )}
      {ordered.map((g) => {
        const s = sessOf(g.label)
        const shut = collapsed.includes(g.label)
        return (
          <section key={g.label} aria-label={g.label}>
            <div className="mk-group">
              <h3 className="label">
                <button type="button" className="mk-toggle" aria-expanded={!shut} onClick={() => toggleGroup(g.label)}>
                  <ChevronDown className="mk-chev" size={14} strokeWidth={1.8} aria-hidden="true" />
                  {g.label}{shut && <span className="mk-count num"> {g.rows.length}</span>}
                </button>
              </h3>
              {s && <span className="mk-sess"><i className="mk-dot" data-on={s.open} aria-hidden="true" />{g.label === 'US' ? 'NYSE ' : ''}{s.state}</span>}
            </div>
            <Collapse open={!shut}>
              <ul className="home-list">
                {g.rows.map((r) => (
                  <WatchRow key={r.symbol} symbol={r.symbol} meta={meta} quote={bySymbol.get(r.symbol)} spark={sparkBy.get(r.symbol)} loading={quotes.loading} selected={r.symbol === symbol} />
                ))}
              </ul>
            </Collapse>
          </section>
        )
      })}
    </section>
  )
}

// ── Trade plans ──────────────────────────────────────────────────────────────

const num = (s: string) => { const v = Number(s.replace(/,/g, '')); return s.trim() !== '' && Number.isFinite(v) ? v : null }
const hasContent = (p: PlanDraft) => [p.entry, p.stop, p.thesis, p.invalidation, p.against, ...p.targets].some((s) => s.trim() !== '')

/** Reward to risk at the first target, the way /api/plan measures it (fees not included). Null when it cannot be measured. */
function draftRR(p: PlanDraft): number | null {
  const e = num(p.entry), s = num(p.stop), t = p.targets.map(num).find((x) => x !== null && x > 0) ?? null
  if (e === null || s === null || t === null) return null
  if (p.side === 'long' ? !(s < e && t > e) : !(s > e && t < e)) return null
  return Math.abs(t - e) / Math.abs(e - s)
}

function Plans({ tab }: { tab: Open }) {
  const plans = useStore((s) => s.plans)
  const drafts = Object.entries(plans).filter(([, p]) => hasContent(p))
  const px = (sym: string, v: string) => { const n = num(v); return n === null ? (v.trim() || '—') : fmtPrice(sym, n) }
  if (!drafts.length) return <Empty icon={FileText} tab={tab}>No draft plans yet. <Info label="About draft plans">A plan you start with "Plan this trade" is kept here until you clear it.</Info></Empty>
  return (
    <ul className="home-list">
      {drafts.map(([sym, p]) => {
        const rr = draftRR(p)
        const targets = p.targets.filter((t) => t.trim())
        return (
          <li key={sym}>
            <button type="button" className="home-open ct-draft" onClick={() => setState({ symbol: sym, view: 'plan' })}>
              <span>
                <b className="num">{tickerOf(sym)}</b><span className="ct-side">{p.side}</span>
                <span className="ct-levels num">
                  Entry {px(sym, p.entry)} · Stop {px(sym, p.stop)} · {targets.length ? `Target ${targets.map((t) => px(sym, t)).join(', ')}` : 'No target'}
                </span>
              </span>
              <span className="ct-rr"><b className="num">{rr === null ? '—' : fmtR(rr)}</b><span>R:R</span></span>
            </button>
          </li>
        )
      })}
    </ul>
  )
}

// ── Strategy tests ───────────────────────────────────────────────────────────

function Tests({ tz, tab }: { tz: string; tab: Open }) {
  const list = useQuery('backtests', api.backtests)
  const rows: BacktestSummary[] = [...(list.data?.backtests ?? [])].sort((a, b) => b.ran_at - a.ran_at)

  if (!list.data && list.loading) return <div className="home-skel">{[0, 1, 2].map((i) => <Skeleton key={i} h={34} />)}</div>
  if (!list.data && list.error) return <Notice title="Saved tests did not load" action={retryBtn(list.refresh)}>{list.error.message}</Notice>
  if (!rows.length) return (
    <Empty icon={FlaskConical} tab={tab}>No saved tests yet. <Info label="What a test is">A test runs a strategy over past bars with fees and slippage, then checks the out-of-sample part against your gates.</Info></Empty>
  )
  return (
    <>
      <ul className="home-list">
        {rows.slice(0, TESTS_SHOWN).map((b) => (
          <li key={b.id}>
            <button type="button" className="home-open bt-row" onClick={() => setState({ backtestId: b.id, view: 'tests' })}>
              <span className="bt-name">{b.name}</span>
              <span className="bt-verdict" data-verdict={b.verdict}>{verdictWord(b.verdict)}</span>
              <span className="bt-meta">
                <span className="home-tag" data-synthetic={b.synthetic}>{b.synthetic ? 'Synthetic data' : 'Real data'}</span>
                <span className="num">{tickerOf(b.symbol)} · {b.tf} · {fmtDate(b.ran_at, tz)}</span>
              </span>
              <span className="bt-tail">
                <Seal on={b.gates_passed === b.gates_total}>{b.gates_passed}/{b.gates_total}</Seal>
                <span className="sr-only">{b.gates_passed} of {b.gates_total} gates passed</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
      {rows.length > TESTS_SHOWN && <p className="home-foot">{TESTS_SHOWN} of {rows.length} shown, newest first</p>}
    </>
  )
}

// ── Desk ─────────────────────────────────────────────────────────────────────

function Desk({ tab }: { tab: Open }) {
  const bots = useQuery('bots', api.bots)
  const list: Bot[] | undefined = bots.data?.bots
  if (!list && bots.loading) return <div className="home-skel">{[0, 1, 2, 3].map((i) => <Skeleton key={i} h={34} />)}</div>
  if (!list && bots.error) return <Notice title="The bots did not load" action={retryBtn(bots.refresh)}>{bots.error.message}</Notice>
  if (!list?.length) return <Empty icon={Users} tab={tab}>No bots found. <Info label="How to add a bot">Bots are folders in agents/ with an agent.yaml. Add one, run `make map`, then reload.</Info></Empty>
  return (
    <ul className="home-list">
      {list.map((b) => (
        <li className="dk-row" key={b.id}>
          <b>{b.name}</b>
          <span className="dk-count num">{b.subagents.length} {b.subagents.length === 1 ? 'subagent' : 'subagents'}</span>
          <span className="dk-role">{b.role}</span>
        </li>
      ))}
    </ul>
  )
}

// ── Screen ───────────────────────────────────────────────────────────────────

const TABS = [
  { id: 'plans', label: 'Trade plans', open: 'Open Trade Plan', view: 'plan' },
  { id: 'tests', label: 'Strategy tests', open: 'Open Strategy Tester', view: 'tests' },
  { id: 'desk', label: 'Desk', open: 'Open Desk', view: 'desk' },
] as const
type TabId = (typeof TABS)[number]['id']

export default function HomeView({ meta }: { meta: Meta }) {
  const symbol = useStore((s) => s.symbol)
  const [tf, setTf] = useState('1d') // Stockbit opens on the daily; the Chart screen keeps its own timeframe
  const [tabId, setTab] = useState<TabId>('plans')
  const tab = TABS.find((t) => t.id === tabId) ?? TABS[0]

  const [now, setNow] = useState(() => new Date())
  useEffect(() => { const id = setInterval(() => setNow(new Date()), 30_000); return () => clearInterval(id) }, [])
  const sess = sessions(meta.display_timezone, now)
  const idxOpen = sess.find((s) => s.label === 'IDX')?.open ?? false
  const home = useRef<HTMLDivElement>(null)

  // same key and fetcher as the quote panel, so this is one request shared by both
  const snap = useQuery('snapshot:' + symbol, () => api.snapshot(symbol), 60_000).data

  return (
    <div className="page home">
      <PageBar title="Watchlist" stats={<>
        <Stat label="Symbol">{tickerOf(symbol)}</Stat>
        <Stat label="Venue">{venueOf(symbol, meta).replace(/(, front month| · .*)$/, '')}</Stat>
        <Stat label="Last">{snap ? fmtPrice(symbol, snap.last) : '…'}</Stat>
        <Stat label="Day">{snap ? <span className={tone(snap.change)}>{fmtPct(snap.change_pct)}</span> : '…'}</Stat>
      </>}>
        <Segmented options={meta.timeframes} value={tf} onChange={setTf} label="Timeframe" show={tfLabel} />
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ view: 'chart' })}>Open full chart</button>
      </PageBar>
      <div className="page-body home-body" ref={home}>
        <Watchlist meta={meta} symbol={symbol} sess={sess} />
        <div className="home-center">
          <div className="panel hc-chart"><PriceChart meta={meta} symbol={symbol} tf={tf} /></div>
          <ChartDialogs meta={meta} symbol={symbol} tf={tf} />
          <section className="panel home-pane hc-tabs" aria-label={tab.label}>
            <div className="hc-tabbar home-sticky">
              <div role="tablist" aria-label="Plans, tests and Desk">
                {TABS.map((t) => (
                  <button key={t.id} type="button" role="tab" aria-selected={t.id === tabId} onClick={() => setTab(t.id)}>{t.label}</button>
                ))}
              </div>
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ view: tab.view })}>{tab.open}</button>
            </div>
            <div key={tabId} role="tabpanel">
              {tabId === 'plans' && <Plans tab={tab} />}
              {tabId === 'tests' && <Tests tz={meta.display_timezone} tab={tab} />}
              {tabId === 'desk' && <Desk tab={tab} />}
            </div>
          </section>
        </div>
        <QuotePanel meta={meta} symbol={symbol} idxOpen={idxOpen} />
        {/* every panel can be resized by dragging its edge (double-click resets) */}
        <Splitter container={home} pane={() => home.current?.firstElementChild as HTMLElement | null} edge="right" name="--home-left" min={200} max={560} label="Watchlist width" />
        <Splitter container={home} pane={() => home.current?.children[2] as HTMLElement | null} edge="left" name="--home-right" min={240} max={640} label="Quote panel width" />
        <Splitter container={home} pane={() => home.current?.querySelector('.hc-tabs') as HTMLElement | null} edge="top" name="--home-bottom" min={90} max={720} label="Bottom panel height" />
      </div>
    </div>
  )
}
