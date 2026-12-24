import { Play, Plus } from 'lucide-react'
import { useCallback, useEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from 'react'
import { api, ApiError, fetchCached, useQuery, type Backtest, type BacktestSummary, type BatchListRow, type Meta, type CodedStrategy, type Strategy, type Trade, type Verdict } from '../api'
import { BotWait } from '../components/BotWait'
import { EquityChart } from '../components/EquityChart'
import { MonteCarlo } from '../components/MonteCarlo'
import { Select } from '../components/Select'
import { SymbolInput } from '../components/SymbolInput'
import { Collapse, GateList, Info, Notice, PageBar, Panel, Seal, Skeleton, Stat, Term } from '../components/ui'
import { fmtDate, fmtNum, fmtPct, fmtPrice, fmtQty, fmtSigned, tickerOf, tone, verdictWord } from '../lib/format'
import { getState, setState, useStore } from '../lib/store'
import { HEADLINE } from '../tester/BatchDetail'
import type { TermKey } from '../lib/glossary'
import { BuildPanel } from '../tester/BuildPanel'
import { ForwardBrief } from '../tester/ForwardBrief'
import { openBatch, setJobs, useJobs, type TesterTab } from '../tester/jobs'
import { BookChecks, BookView } from '../tester/BookView'
import { batchWords, BOOK_KEY } from '../tester/groups'
import { StrategySelect } from '../tester/StrategySelect'
import { StrategyCard } from '../tester/StrategyCard'
import { StrategyExplain } from '../tester/StrategyExplain'
import { StocksPanel } from '../tester/StocksPanel'
import { StrategyList } from '../tester/StrategyList'
import { Targets } from '../tester/Targets'
import './tests.css'
import '../tester/tester.css'

const MEANING: Record<Verdict, string> = {
  'forward-test': 'Passed every gate. That earns a forward test on paper next. It is not proof of profit.',
  iterate: 'Not through the gates yet, or too few out-of-sample trades to judge. Change one thing and test again.',
  reject: 'Three or more gates failed. The evidence does not support this strategy as written.',
}

const EXIT_LABELS: Record<string, string> = { stop: 'Stop', target: 'Target', exit_rule: 'Exit rule', time_stop: 'Time stop', flat_time: 'Flat time', stop_gap: 'Stop, gapped through', end_of_data: 'End of data' }
const exitLabel = (k: string) => EXIT_LABELS[k] ?? k.replace(/_/g, ' ')

// ── saved results ─────────────────────────────────────────────────────────────

function SavedList({ list, selected, loading, error, retry, only, onlyName, runs, tz }: {
  list: BacktestSummary[] | undefined; selected: string | null; loading: boolean; error?: ApiError; retry: () => void
  /** the picked strategy's file: its tests first, the rest behind "All strategies" */
  only: string | null; onlyName?: string
  /** stocks batches (IDX / NASDAQ tabs); the picked strategy's are listed under "Stock runs" */
  runs?: BatchListRow[]; tz: string
}) {
  const [all, setAll] = useState(false)
  const groups = useMemo(() => {
    const m = new Map<string, BacktestSummary[]>()
    const rows = [...(list ?? [])].filter((b) => all || !only || b.spec === only)
    for (const b of rows.sort((a, b) => b.ran_at - a.ran_at)) m.set(b.name, [...(m.get(b.name) ?? []), b])
    return [...m]
  }, [list, all, only])

  const stockRuns = (runs ?? []).filter((r) => r.status === 'done' && (all || !only || r.spec === only)).slice(0, 8)
  const runsList = stockRuns.length > 0 && (
    <section aria-label="Stock runs">
      <h3 className="label panel-title">Stock runs</h3>
      <ul className="tests-rows">
        {stockRuns.map((r) => (
          <li key={r.job_id}>
            <button type="button" className="tests-row" title={`${r.name}: open this run in the ${r.market === 'us' ? 'NASDAQ stocks' : r.market === 'crypto' ? 'Crypto coins' : 'IDX stocks'} tab`}
              onClick={() => openBatch(r)}>
              <span className="tests-row-sym">
                <b>{r.universe}</b>
                <span className="mute">{r.mode} · {fmtDate(r.started, tz, true)}</span>
              </span>
              <span className="tests-row-verdict" data-verdict={r.verdict_word ?? undefined}>{r.verdict_word ? verdictWord(r.verdict_word) : '—'}</span>
              <span className="tests-row-gates num">
                {r.gates_total ? <><Seal on={r.gates_passed === r.gates_total} />{r.gates_passed}/{r.gates_total}<span className="sr-only"> gates passed</span></> : '—'}
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  )

  let body
  if (!list && loading) body = <div className="tests-skel">{[0, 1, 2].map((i) => <Skeleton key={i} h={34} />)}</div>
  else if (!list && error) body = <Notice title="Saved tests did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={retry}>Try again</button>}>{error.message}</Notice>
  else if (!groups.length) body = runsList || (
    <Notice title={only && !all ? 'No saved tests of this strategy yet' : 'No saved tests yet'}>
      A test runs a strategy over past bars with fees and slippage, then checks the out-of-sample part against your gates. Pick a symbol in the run bar and press Run backtest.
    </Notice>
  )
  else body = groups.map(([name, rows]) => (
    <section key={name} aria-label={name}>
      <h3 className="label panel-title">{name}</h3>
      <ul className="tests-rows">
        {rows.map((b) => (
          <li key={b.id}>
            <button type="button" className="tests-row" aria-current={b.id === selected ? 'true' : undefined} onClick={() => setState({ backtestId: b.id })}>
              <span className="tests-row-sym">
                <b>{tickerOf(b.symbol)}</b>
                <span className="mute">{b.tf} · {b.synthetic ? 'Synthetic' : 'Real'}</span>
              </span>
              <span className="tests-row-verdict" data-verdict={b.verdict}>
                {verdictWord(b.verdict)}
                {b.grade && (
                  <span className="tests-row-grade" data-grade={b.grade} title={`Score ${b.score}. ${b.grade_reason ?? ''}`}>
                    <span className="sr-only"> grade </span>{b.grade}
                  </span>
                )}
              </span>
              <span className="tests-row-gates num">
                <Seal on={b.gates_passed === b.gates_total} />
                {b.gates_passed}/{b.gates_total}
                <span className="sr-only"> gates passed</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  ))

  return (
    <section aria-label="Saved tests" className="ts-saved tt-saved">
      <div className="panel-head tt-sub">
        <span title={only && !all && onlyName ? `Saved tests of ${onlyName}` : 'Saved tests of every strategy'}>Saved tests</span>
        {only && (
          <button type="button" className="btn btn-quiet btn-sm tt-push" aria-pressed={all} onClick={() => setAll((v) => !v)}>
            {all ? 'This strategy' : 'All strategies'}
          </button>
        )}
      </div>
      {groups.length > 0 && runsList}
      {body}
    </section>
  )
}

// ── run bar ───────────────────────────────────────────────────────────────────

function RunBar({ meta, strategies, strat, onPick, onDone }: {
  meta: Meta; strategies: Strategy[] | undefined; strat: Strategy | undefined; onPick: (value: string) => void; onDone: (b: Backtest, spec: string) => Promise<void>
}) {
  // null means "the strategy's own default"
  const [symbol, setSymbol] = useState<string | null>(null)
  const [tf, setTf] = useState<string | null>(null)
  const [start, setStart] = useState('')
  const [oos, setOos] = useState('30')
  const [now, setNow] = useState(0)
  const { run: last } = useJobs() // kept outside: the test goes on while another tab or screen is open
  const started = last?.started ?? null
  const error = last && last.spec === strat?.path ? last.error : null
  useEffect(() => { setSymbol(null); setTf(null) }, [strat?.path]) // the last strategy's symbol is not this one's

  useEffect(() => {
    if (started === null) return
    setNow(Date.now())
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [started])

  const sym = symbol ?? strat?.symbols[0] ?? ''
  const frame = tf ?? strat?.timeframe ?? '4h'
  const oosNum = Number(oos.replace(',', '.'))
  const startBad = start.trim() !== '' && !/^\d{4}-\d{2}-\d{2}$/.test(start.trim())
  const oosBad = !(oosNum > 0 && oosNum < 100)
  const running = started !== null
  const msg = error ?? (startBad ? 'Start date must look like 2024-01-31, or stay empty to use all the data.' : oosBad ? 'Out-of-sample share must be between 1 and 99 percent.' : '')
  const lastMsg = useRef('')
  if (msg) lastMsg.current = msg // the message keeps its words while it folds shut

  async function run() {
    if (!strat || running || startBad || oosBad || !sym.trim()) return
    const run = { spec: strat.path, name: strat.name, started: null, error: null }
    setJobs({ run: { ...run, started: Date.now() } })
    try {
      const res = await api.runBacktest({ spec: strat.path, symbol: sym.trim(), tf: frame, start: start.trim() || null, oos: oosNum / 100 })
      await onDone(res, run.spec)
      setJobs({ run })
    } catch (e) {
      setJobs({ run: { ...run, error: e instanceof ApiError ? e.message : String(e) } })
    }
  }

  return (
    <form className="tests-run" onSubmit={(e) => { e.preventDefault(); run() }} aria-label="Run a backtest">
      <label className="field tests-f-strat">
        <span>Strategy</span>
        <StrategySelect value={strat?.path ?? ''} strategies={strategies} disabled={running} onChange={onPick} />
      </label>
      <div className="field tests-f-sym">
        <label htmlFor="tests-sym">Symbol</label>
        <SymbolInput id="tests-sym" meta={meta} value={sym} disabled={running} onChange={setSymbol} />
      </div>
      <label className="field tests-f-tf">
        <span>Timeframe</span>
        <Select className="num" aria-label="Timeframe" value={frame} disabled={running} onChange={setTf}
          options={meta.timeframes.map((t) => ({ value: t, label: t }))} />
      </label>
      <label className="field tests-f-start">
        <span>Start date, optional</span>
        <input className="input num" placeholder="YYYY-MM-DD" value={start} aria-invalid={startBad} disabled={running} onChange={(e) => setStart(e.target.value)} />
      </label>
      <label className="field tests-f-oos">
        <span>Out-of-sample %</span>
        <input className="input num r" inputMode="decimal" value={oos} aria-invalid={oosBad} disabled={running} onFocus={(e) => e.target.select()} onChange={(e) => setOos(e.target.value)} />
      </label>
      <button type="submit" className="btn btn-primary tests-go" disabled={!strat || running || startBad || oosBad || !sym.trim()}>
        <Play size={14} strokeWidth={1.6} aria-hidden="true" />
        {running ? <>Running <span className="num">{Math.max(0, Math.round((now - started) / 1000))}s</span></> : 'Run backtest'}
      </button>
      <Collapse open={!!msg} className="tests-run-msg-wrap">
        <p className="tests-run-msg" role="alert">{msg || lastMsg.current}</p>
      </Collapse>
      <Collapse open={running} className="tests-run-msg-wrap">
        <p className="tests-run-msg mute" role="status">The engine is fetching bars and testing {last?.name}. The last result stays on screen until the new one lands.</p>
      </Collapse>
    </form>
  )
}

// ── results and trades ───────────────────────────────────────────────────────

type Fmt = (v: number | null | undefined) => string
const r2: Fmt = (v) => (v === null || v === undefined ? '—' : fmtSigned(v, 2) + 'R')
const pct1: Fmt = (v) => (v === null || v === undefined ? '—' : fmtNum(v, 1) + '%')
const ROWS: [key: string, label: string, fmt: Fmt, toned?: boolean][] = [
  ['trades', 'Trades', (v) => fmtNum(v, 0)],
  ['win_rate_pct', 'Win rate', pct1],
  ['avg_win_r', 'Average win', r2],
  ['avg_loss_r', 'Average loss', r2],
  ['expectancy_r', 'Expectancy per trade', r2, true],
  ['profit_factor', 'Profit factor', (v) => fmtNum(v, 2)],
  ['return_pct', 'Return', (v) => fmtPct(v, 1), true],
  ['cagr_pct', 'CAGR', (v) => fmtPct(v, 1), true],
  ['max_drawdown_pct', 'Max drawdown', (v) => fmtPct(v, 1)],
  ['sharpe', 'Sharpe', (v) => fmtNum(v, 2)],
  ['sortino', 'Sortino', (v) => fmtNum(v, 2)],
  ['var95_pct', 'VaR 95%, one bar', (v) => (v === null || v === undefined ? '—' : fmtNum(v, 2) + '%')],
  ['es975_pct', 'Expected shortfall 97.5%', (v) => (v === null || v === undefined ? '—' : fmtNum(v, 2) + '%')],
  ['max_underwater_days', 'Longest time under water', (v) => (v === null || v === undefined ? '—' : fmtNum(v, 0) + ' d')],
  ['tail5_r', 'Worst 5% of trades', r2],
  ['exposure_pct', 'Exposure', pct1],
  ['avg_bars_held', 'Average bars held', (v) => fmtNum(v, 1)],
  ['longest_losing_streak', 'Longest losing streak', (v) => fmtNum(v, 0)],
]

function ResultsTable({ bt }: { bt: Backtest }) {
  const cols = [['all', 'All'], ['is', 'In-sample'], ['oos', 'Out-of-sample'], ['x2', '2× costs']] as const
  return (
    <table className="table tests-results">
      <thead><tr><th scope="col">Measure</th>{cols.map(([k, l]) => <th key={k} scope="col" className="r">{l}</th>)}</tr></thead>
      <tbody>
        {ROWS.map(([key, label, fmt, toned]) => (
          <tr key={key}>
            <th scope="row">{label}</th>
            {cols.map(([k]) => {
              const v = bt.stats[k][key]
              const n = typeof v === 'number' ? v : null
              return <td key={k} className={`r num ${toned ? tone(n) : ''}`}>{fmt(n)}</td>
            })}
          </tr>
        ))}
      </tbody>
    </table>
  )
}

type SortKey = keyof Pick<Trade, 'entry_time' | 'exit_time' | 'side' | 'entry' | 'exit' | 'stop' | 'target' | 'qty' | 'pnl' | 'r' | 'bars' | 'reason'>

function TradesTable({ bt, tz }: { bt: Backtest; tz: string }) {
  const [sort, setSort] = useState<{ key: SortKey; dir: 1 | -1 }>({ key: 'entry_time', dir: 1 })
  const rows = useMemo(() => {
    const out = [...bt.trades]
    out.sort((a, b) => {
      const x = a[sort.key], y = b[sort.key]
      if (x === y) return 0
      if (x === null) return 1
      if (y === null) return -1
      return (x < y ? -1 : 1) * sort.dir
    })
    return out
  }, [bt.trades, sort])

  if (!bt.trades.length) return <Notice title="No trades">The rules never fired on this data. Try an earlier start date or a different symbol.</Notice>

  const head = (key: SortKey, label: string, right = true) => (
    <th scope="col" className={right ? 'r' : undefined} aria-sort={sort.key === key ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'}>
      <button type="button" className="tests-sort" onClick={() => setSort((s) => ({ key, dir: s.key === key ? (-s.dir as 1 | -1) : 1 }))}>
        {label}{sort.key === key && <span aria-hidden="true" className="tests-sort-dir">{sort.dir === 1 ? 'asc' : 'desc'}</span>}
      </button>
    </th>
  )
  const p = (v: number | null) => fmtPrice(bt.symbol, v)
  return (
    <table className="table tests-trades">
      <thead>
        <tr>
          {head('entry_time', 'Entry time', false)}{head('exit_time', 'Exit time', false)}{head('side', 'Side', false)}
          {head('entry', 'Entry')}{head('exit', 'Exit')}{head('stop', 'Stop')}{head('target', 'Target')}
          {head('qty', 'Qty')}{head('pnl', 'P&L')}{head('r', 'R')}{head('bars', 'Bars')}{head('reason', 'Exit reason', false)}
        </tr>
      </thead>
      <tbody>
        {rows.map((t, i) => (
          <tr key={i}>
            <td className="num">{fmtDate(t.entry_time, tz, true)}</td>
            <td className="num">{fmtDate(t.exit_time, tz, true)}</td>
            <td>{t.side === 'long' ? 'Long' : 'Short'}</td>
            <td className="r num">{p(t.entry)}</td>
            <td className="r num">{p(t.exit)}</td>
            <td className="r num">{p(t.stop)}</td>
            <td className="r num">{p(t.target)}</td>
            <td className="r num">{fmtQty(t.qty)}</td>
            <td className={`r num ${tone(t.pnl)}`}>{fmtSigned(t.pnl, 2)}</td>
            <td className={`r num ${tone(t.r)}`}>{fmtSigned(t.r, 2)}</td>
            <td className="r num">{t.bars}</td>
            <td>{exitLabel(t.reason)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

const TABS = ['Overview', 'Performance summary', 'List of trades', 'Monte Carlo'] as const

/** The out-of-sample figures that lead the result, as tiles. Same measures and formats as the Performance summary. */
const STRIP = ['expectancy_r', 'return_pct', 'max_drawdown_pct', 'win_rate_pct', 'trades', 'profit_factor']

const WORDS: Partial<Record<string, TermKey>> = { expectancy_r: 'expectancy', max_drawdown_pct: 'drawdown', win_rate_pct: 'winrate', profit_factor: 'profitfactor' }

function Tiles({ bt }: { bt: Backtest }) {
  return (
    <section className="tt-figs" aria-label="Out-of-sample figures">
      <h3 className="tt-h">The numbers, <Term k="oos">out-of-sample</Term></h3>
      <div className="tiles tt-tiles">
      {STRIP.map((k) => {
        const [key, label, fmt, toned] = ROWS.find((r) => r[0] === k)!
        const v = bt.stats.oos[key]
        const n = typeof v === 'number' ? v : null
        const text = key === 'expectancy_r' ? 'Expectancy' : label
        const word = WORDS[k]
        return (
          <div className="tile" key={key}>
            <span>{word ? <Term k={word}>{text}</Term> : text}</span>
            <b className={`${toned ? tone(n) : ''}`}>{fmt(n)}</b>
          </div>
        )
      })}
      </div>
    </section>
  )
}

/** The gates as a checklist, under the curve and the figures. The side panel's Gates tab keeps costs, exits and targets. */
function Checklist({ bt }: { bt: Backtest }) {
  return (
    <section className="tt-checks" aria-label="Checks it has to pass">
      <h3 className="tt-h">The checks it has to pass: {bt.gates_passed} of {bt.gates_total} passed
        <Info label="Where the checks are set">The pass marks are set in config/risk.yaml.</Info></h3>
      <GateList gates={bt.gates} stampKey={`lead:${bt.id}:${bt.ran_at}`} />
      <p className="tt-words mute">More words: <Term k="walkforward">walk-forward</Term>, <Term k="montecarlo">Monte Carlo</Term>, <Term k="r">R</Term></p>
    </section>
  )
}

function Tabs({ bt, tz }: { bt: Backtest; tz: string }) {
  const [tab, setTab] = useState<(typeof TABS)[number]>('Overview')
  const refs = useRef<(HTMLButtonElement | null)[]>([])
  const onKey = (e: KeyboardEvent) => {
    const i = TABS.indexOf(tab)
    const j = e.key === 'ArrowRight' ? (i + 1) % TABS.length : e.key === 'ArrowLeft' ? (i + TABS.length - 1) % TABS.length
      : e.key === 'Home' ? 0 : e.key === 'End' ? TABS.length - 1 : -1
    if (j < 0) return
    e.preventDefault()
    setTab(TABS[j]); refs.current[j]?.focus()
  }
  const at = TABS.indexOf(tab)
  return (
    <>
      <div className="tests-tabs" role="tablist" aria-label="Result detail" onKeyDown={onKey}>
        {TABS.map((t, i) => (
          <button key={t} ref={(el) => { refs.current[i] = el }} type="button" role="tab" id={`tests-tab-${i}`} aria-controls={`tests-panel-${i}`}
            aria-selected={tab === t} tabIndex={tab === t ? 0 : -1} onClick={() => setTab(t)}>
            {t}{t === 'List of trades' && <span className="num mute"> {bt.trades.length}</span>}
          </button>
        ))}
      </div>
      <div key={at} className={tab === 'Overview' ? 'tests-panel is-overview' : 'tests-panel'} role="tabpanel" id={`tests-panel-${at}`} aria-labelledby={`tests-tab-${at}`} tabIndex={0}>
        {tab === 'Overview' ? <><EquityChart equity={bt.equity} cut={bt.cut} tz={tz} /><Tiles bt={bt} /><Checklist bt={bt} /></>
          : tab === 'Performance summary' ? <ResultsTable bt={bt} /> : tab === 'Monte Carlo' ? <MonteCarlo bt={bt} tz={tz} /> : <TradesTable bt={bt} tz={tz} />}
      </div>
    </>
  )
}

// ── the view ─────────────────────────────────────────────────────────────────

/** The right column: the picked strategy explained (default), or the open result's gates and evidence. */
function Side({ bt, meta, refresh, spec }: { bt: Backtest | undefined; meta: Meta; refresh: () => void; spec: string | undefined }) {
  const [tab, setTab] = useState<'strategy' | 'gates'>('strategy')
  const tabs = [['strategy', 'Strategy'], ['gates', 'Gates']] as const
  return (
    <aside className="panel tt-side" aria-label="Strategy and evidence">
      <div className="ts-tabs sx-tabs" role="tablist" aria-label="Side panel">
        {tabs.map(([id, label]) => (
          <button key={id} type="button" role="tab" id={`side-tab-${id}`} aria-controls="side-panel" aria-selected={tab === id} onClick={() => setTab(id)}>
            {label}{id === 'gates' && bt && <span className="num mute"> {bt.gates_passed}/{bt.gates_total}</span>}
          </button>
        ))}
      </div>
      <div key={tab} id="side-panel" role="tabpanel" aria-labelledby={`side-tab-${tab}`}>
        {tab === 'strategy' ? <StrategyExplain spec={spec} /> : <Evidence bt={bt} meta={meta} refresh={refresh} />}
      </div>
    </aside>
  )
}

function Evidence({ bt, meta, refresh }: { bt: Backtest | undefined; meta: Meta; refresh: () => void }) {
  if (!bt) return <p className="side-note mute">The checks are shown here once a result is open. <Info label="Where the checks are set">The pass marks are set in config/risk.yaml.</Info></p>
  const c = bt.costs
  const exits = (bt.stats.all.exits ?? {}) as Record<string, number>
  const lot = c.lot_size > 1 ? `${fmtNum(c.lot_size, 0)} shares` : c.lot_size === 1 ? 'Whole shares' : 'None, fractional'
  return (
    <>
      <section>
        <h2 className="label panel-title">Gates</h2>
        <p className="side-note">{MEANING[bt.verdict]}</p>
        <GateList gates={bt.gates} stampKey={`${bt.id}:${bt.ran_at}`} />
      </section>
      {bt.spec && <Targets key={bt.spec} spec={bt.spec} results={bt.targets} onSaved={refresh} />}
      {bt.synthetic && (
        <section>
          <h2 className="label panel-title">Synthetic data</h2>
          <p className="side-note">These bars were generated, not traded. The result checks the plumbing and says nothing about a real market.</p>
        </section>
      )}
      <section>
        <h2 className="label panel-title">Costs assumed <Info label="What 2× costs means">The 2× costs column doubles fees and slippage.</Info></h2>
        <div className="kv"><span>Fee per buy</span><b className="num">{fmtNum(c.buy_fee_pct, 2)}%</b></div>
        <div className="kv"><span>Fee per sell</span><b className="num">{fmtNum(c.sell_fee_pct, 2)}%</b></div>
        <div className="kv"><span>Slippage per fill</span><b className="num">{c.slippage_ticks ? `${fmtNum(c.slippage_ticks, 0)} tick` : `${fmtNum(c.slippage_bps, 1)} bps`}</b></div>
        <div className="kv"><span>Lot size</span><b>{lot}</b></div>
      </section>
      <section>
        <h2 className="label panel-title">Exits, all trades</h2>
        {Object.keys(exits).length
          ? Object.entries(exits).sort((a, b) => b[1] - a[1]).map(([k, n]) => (
            <div className="kv" key={k}><span>{exitLabel(k)}</span><b className="num">{fmtNum(n, 0)}</b></div>
          ))
          : <p className="side-note mute">No trades closed.</p>}
      </section>
      <section>
        <h2 className="label panel-title">Vault report</h2>
        <p className="side-note selectable num tests-path" title={bt.report}>{bt.report}</p>
        <p className="side-note mute">Ran {fmtDate(bt.ran_at, meta.display_timezone, true)}</p>
      </section>
    </>
  )
}

const TESTER_TABS: { id: TesterTab; label: string }[] = [
  { id: 'backtest', label: 'Backtest' }, { id: 'idx', label: 'IDX stocks' }, { id: 'us', label: 'NASDAQ stocks' }, { id: 'crypto', label: 'Crypto coins' }, { id: 'forward', label: 'Forward test' }, { id: 'build', label: 'Build a strategy' },
]

const TAB_PLAIN: Partial<Record<TesterTab, ReactNode>> = {
  idx: 'Pick a strategy and which stocks, press Run, then read whether the idea holds across many names and not just one.',
  us: 'Pick a strategy and which stocks, press Run, then read whether the idea holds across many names and not just one.',
  crypto: 'Pick a strategy and which coins, press Run, then read whether the idea holds across many names and not just one.',
  forward: <>Strategies traded with pretend money on new prices, a <Term k="forwardtest">forward test</Term>: what is open, how it went and what each closed trade showed.</>,
  build: 'Describe a trading idea in your own words and have it written as rules that can be tested.',
}

export default function TestsView({ meta }: { meta: Meta }) {
  const tz = meta.display_timezone
  const list = useQuery('backtests', api.backtests)
  const strategies = useQuery('strategies', api.strategies)
  const grades = useQuery('strategy-grades', api.strategyGrades)
  const books = useQuery('paper-books', api.paperBooks, 60_000)
  const archive = useQuery('strategy-archive', api.strategyArchive)
  const bots = useQuery('bots', api.bots)
  const batches = useQuery('batches', api.batchJobs) // shared with the IDX / NASDAQ tabs' history
  const { tab } = useJobs()
  const picked = useStore((s) => s.strategy)
  const stored = useStore((s) => s.backtestId)
  const items = list.data?.backtests
  const strats = strategies.data?.strategies
  // a stored id may be a stock of an IDX or NASDAQ run, which the saved list leaves out: open it anyway
  // the picked strategy without one shows no result, never another strategy's
  const own = strats?.find((s) => s.path === picked)
  const id = stored ?? (own ? own.latest?.id : items?.[0]?.id) ?? null
  const detail = useQuery<Backtest>(id ? 'bt:' + id : null, () => api.backtest(id!))
  const bt = detail.data
  // until one is picked, the strategy is the one whose result is open, so the card, the run bar and the result agree
  const open = own ?? strats?.find((s) => s.path === bt?.spec) ?? strats?.[0]
  // the tab of one market shows a strategy of that market, in the list, the drop-down and the side panel alike
  const strat = (tab === 'idx' || tab === 'us' || tab === 'crypto') && open?.market !== tab ? strats?.find((s) => s.market === tab) ?? open : open
  const book = tab === 'backtest' ? books.data?.books.find((b) => BOOK_KEY + b.rule === picked) : undefined
  useEffect(() => { if (stored && detail.error?.status === 404) setState({ backtestId: null }) }, [stored, detail.error])

  const refreshAll = useRef(() => {})
  refreshAll.current = () => { list.refresh(); strategies.refresh(); grades.refresh(); archive.refresh() }
  const onChanged = useCallback(() => refreshAll.current(), [])
  const openResult = useCallback((rid: string) => { setState({ backtestId: rid }); setJobs({ tab: 'backtest' }) }, [])
  const pick = (s: Strategy) => { setState({ strategy: s.path, backtestId: s.latest?.id ?? null }) }

  const pickBook = (b: CodedStrategy) => { setState({ strategy: BOOK_KEY + b.rule }); setJobs({ tab: 'backtest' }) }
  /** From a drop-down, which lists every strategy: one this tab cannot run opens the tab that can, one written in code its own page. */
  const pickAny = (value: string) => {
    const s = strats?.find((x) => x.path === value)
    if (!s) { setState({ strategy: value }); setJobs({ tab: 'backtest' }); return }
    pick(s)
    if (tab !== 'backtest' && tab !== s.market) setJobs({ tab: s.market === 'idx' || s.market === 'us' || s.market === 'crypto' ? s.market : 'backtest' })
  }

  const onDone = async (res: Backtest, spec: string) => {
    await fetchCached('bt:' + res.id, async () => res) // the run already returned the full result
    const now = getState().strategy
    if (!now || now === spec) setState({ backtestId: res.id }) // another one was picked meanwhile: its result stays, this one is saved
    onChanged()
  }

  let main
  if (!id && list.loading) main = <div className="tests-skel"><Skeleton h={54} /><Skeleton h={220} /></div>
  else if (!id && own?.latest_batch) main = (
    <Notice title={`${own.name}: ${batchWords(own.latest_batch)}`}
      action={<button type="button" className="btn btn-sm" onClick={() => openBatch(own.latest_batch!)}>Open that test</button>}>
      It was tested on many symbols at once. For one symbol, pick it above and press Run backtest.
    </Notice>
  )
  else if (!id) main = (
    <Notice title={own ? `${own.name} is not tested yet` : 'Nothing to judge yet'}>
      {own ? 'Pick a symbol' : 'Choose a strategy and a symbol'} above, then press Run backtest. The verdict, the equity curve and every trade appear here.
    </Notice>
  )
  else if (!bt && detail.error) main = <Notice title="This result did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={detail.refresh}>Try again</button>}>{detail.error.message}</Notice>
  else if (!bt) main = <BotWait bot="backtest" move="compute" title="Opening the test">Its trades, its curve and its grade.</BotWait>
  else main = (
    <>
      <header className="tests-head tt-lead arrive-fade" data-verdict={bt.verdict}>
        <Seal on={bt.gates_passed === bt.gates_total} large>{bt.gates_passed}/{bt.gates_total}</Seal>
        <div className="tt-verdict">
          <h2>{HEADLINE[bt.verdict]} <span className="tests-tag">{verdictWord(bt.verdict)}</span></h2>
          <span className="sr-only">{bt.gates_passed} of {bt.gates_total} gates passed. </span>
          <p>{MEANING[bt.verdict]}</p>
          <div className="tests-id">
            <b>{bt.name}</b>
            <span className="num">{bt.symbol} · {bt.tf}</span>
            <span className="tests-tag" data-synthetic={bt.synthetic}>{bt.synthetic ? 'Synthetic data' : 'Real data'}</span>
            <span className="num mute" title={bt.period}>{bt.period}</span>
          </div>
        </div>
      </header>
      <Tabs bt={bt} tz={tz} />
    </>
  )

  const symbol = strat?.latest?.symbol ?? strat?.symbols[0] ?? ''
  const frame = strat?.latest?.tf ?? strat?.timeframe ?? '1d'
  const gradeOf = (x: Strategy) => grades.data?.grades.find((g) => g.spec === x.path)?.grade ?? x.latest?.grade ?? null
  const topGrade = strats && grades.data ? strats.filter((x) => { const g = gradeOf(x); return g === 'A' || g === 'B' }).length + (books.data?.books.filter((b) => b.grade <= 'B').length ?? 0) : null
  const tabTitle = TESTER_TABS.find((t) => t.id === tab)?.label ?? ''
  return (
    <div className="page tt">
      <PageBar title="Strategy Tester" stats={<>
        <Stat label="Strategies">{strats ? strats.length + (books.data?.books.length ?? 0) : '—'}</Stat>
        <Stat label="Graded B or better">{topGrade ?? '—'}</Stat>
        {tab === 'backtest' && bt && !book && <span className="tt-opt"><Stat label="Open result">{verdictWord(bt.verdict)}</Stat></span>}
      </>}>
        <div role="tablist" aria-label="Tester">
          {TESTER_TABS.map((t) => (
            <button key={t.id} type="button" role="tab" aria-selected={tab === t.id} onClick={() => setJobs({ tab: t.id })}>{t.label}</button>
          ))}
        </div>
        <button type="button" className="btn btn-sm" onClick={() => setJobs({ tab: 'build' })} title="Describe a strategy and let the Strategy Lab build it">
          <Plus size={14} strokeWidth={1.6} aria-hidden="true" />New
        </button>
      </PageBar>
      <div className="page-body tt-fill">
        <div className="tt-grid">
          <div className="tt-left">
            <aside className="panel tt-list" aria-label="Strategies">
              <StrategyList list={strats} grades={grades.data?.grades} selected={book ? BOOK_KEY + book.rule : strat?.path ?? null} error={strategies.error?.message}
                books={books.data?.books} booksError={books.data ? undefined : books.error?.message} onPickBook={pickBook} onPick={pick} onChanged={onChanged} archive={archive.data?.archive} />
            </aside>
            <aside className="panel tt-saved-panel" aria-label="Saved tests">
              <SavedList list={items} selected={id} loading={list.loading} error={list.error} retry={list.refresh}
                only={book ? null : strat?.path ?? null} onlyName={book ? undefined : strat?.name} runs={batches.data?.jobs} tz={tz} />
            </aside>
          </div>
          {book ? <BookView key={book.rule} b={book} tz={tz} /> : tab === 'backtest' ? (
            <section className="panel tt-mid" aria-label="Strategy and result">
              <div className="tt-top arrive">
                <div className="tt-how">
                  <p className="plain">Pick a strategy on the left, pick a market (the symbol), press Run backtest, then read the verdict below. A <Term k="backtest">backtest</Term> replays the rules on past prices.</p>
                  <button type="button" className="btn btn-quiet btn-sm" onClick={() => setJobs({ tab: 'forward' })}>Open the practice account</button>
                </div>
                {strat && <StrategyCard s={strat} bots={bots.data?.bots} symbol={symbol} tf={frame} tz={tz} onOpenResult={openResult} onChanged={onChanged} />}
                <RunBar meta={meta} strategies={strats} strat={strat} onPick={pickAny} onDone={onDone} />
                {strategies.error && <p className="tests-run-msg" role="alert">Strategies did not load: {strategies.error.message}</p>}
              </div>
              <section className="tests-result tt-result arrive" aria-label="Result">{main}</section>
            </section>
          ) : (
            <Panel title={tab === 'forward' ? 'Practice account' : tabTitle} plain={TAB_PLAIN[tab]} className="tt-mid">
              {(tab === 'idx' || tab === 'us' || tab === 'crypto') && (
                /* keyed: each market keeps its own picks instead of inheriting the other tab's */
                <StocksPanel key={tab} market={tab} strategies={strats} selected={strat} onPick={pickAny} tz={tz} onOpen={openResult} />
              )}
              {tab === 'forward' && <ForwardBrief strategies={strats} bots={bots.data?.bots} tz={tz} onChanged={onChanged} />}
              {tab === 'build' && <BuildPanel bots={bots.data?.bots} strategies={strats} onChanged={onChanged} />}
            </Panel>
          )}
          {book ? <BookChecks b={book} /> : <Side bt={tab === 'backtest' ? bt : undefined} meta={meta} refresh={detail.refresh} spec={strat?.path} />}
        </div>
      </div>
    </div>
  )
}
