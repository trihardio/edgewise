import { Play } from 'lucide-react'
import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react'
import { api, ApiError, fetchCached, useQuery, type Backtest, type BacktestSummary, type Meta, type Strategy, type Trade, type Verdict } from '../api'
import { EquityChart } from '../components/EquityChart'
import { MonteCarlo } from '../components/MonteCarlo'
import { SymbolInput } from '../components/SymbolInput'
import { GateList, Notice, Seal, Skeleton, VerdictSeal } from '../components/ui'
import { fmtDate, fmtNum, fmtPct, fmtPrice, fmtQty, fmtSigned, tickerOf, tone, verdictWord } from '../lib/format'
import { setState, useStore } from '../lib/store'
import './tests.css'

const MEANING: Record<Verdict, string> = {
  'forward-test': 'Passed every gate. That earns a forward test on paper next. It is not proof of profit.',
  iterate: 'Not through the gates yet, or too few out-of-sample trades to judge. Change one thing and test again.',
  reject: 'Three or more gates failed. The evidence does not support this strategy as written.',
}

const EXIT_LABELS: Record<string, string> = { stop: 'Stop', target: 'Target', exit_rule: 'Exit rule', time_stop: 'Time stop' }
const exitLabel = (k: string) => EXIT_LABELS[k] ?? k.replace(/_/g, ' ')

// ── saved results ─────────────────────────────────────────────────────────────

function SavedList({ list, selected, loading, error, retry }: {
  list: BacktestSummary[] | undefined; selected: string | null; loading: boolean; error?: ApiError; retry: () => void
}) {
  const groups = useMemo(() => {
    const m = new Map<string, BacktestSummary[]>()
    for (const b of [...(list ?? [])].sort((a, b) => b.ran_at - a.ran_at)) m.set(b.name, [...(m.get(b.name) ?? []), b])
    return [...m]
  }, [list])

  let body
  if (!list && loading) body = <div className="tests-skel">{[0, 1, 2].map((i) => <Skeleton key={i} h={34} />)}</div>
  else if (!list && error) body = <Notice title="Saved tests did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={retry}>Try again</button>}>{error.message}</Notice>
  else if (!groups.length) body = (
    <Notice title="No saved tests yet">
      A test runs a strategy over past bars with fees and slippage, then checks the out-of-sample part against your gates. Pick a strategy in the run bar and press Run backtest.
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
              <span className="tests-row-verdict" data-verdict={b.verdict}>{verdictWord(b.verdict)}</span>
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
    <aside className="tri-left" aria-label="Saved tests">
      <h2 className="label panel-title">Saved tests</h2>
      {body}
    </aside>
  )
}

// ── run bar ───────────────────────────────────────────────────────────────────

function RunBar({ meta, strategies, onDone }: { meta: Meta; strategies: Strategy[] | undefined; onDone: (b: Backtest) => Promise<void> }) {
  const picked = useStore((s) => s.strategy)
  const strat = strategies?.find((s) => s.path === picked) ?? strategies?.[0]
  // null means "the strategy's own default"
  const [symbol, setSymbol] = useState<string | null>(null)
  const [tf, setTf] = useState<string | null>(null)
  const [start, setStart] = useState('')
  const [oos, setOos] = useState('30')
  const [started, setStarted] = useState<number | null>(null)
  const [now, setNow] = useState(0)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (started === null) return
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [started])

  const sym = symbol ?? strat?.symbols[0] ?? ''
  const frame = tf ?? strat?.timeframe ?? '4h'
  const oosNum = Number(oos.replace(',', '.'))
  const startBad = start.trim() !== '' && !/^\d{4}-\d{2}-\d{2}$/.test(start.trim())
  const oosBad = !(oosNum > 0 && oosNum < 100)
  const running = started !== null

  async function run() {
    if (!strat || running || startBad || oosBad || !sym.trim()) return
    setError(null)
    setStarted(Date.now()); setNow(Date.now())
    try {
      const res = await api.runBacktest({ spec: strat.path, symbol: sym.trim(), tf: frame, start: start.trim() || null, oos: oosNum / 100 })
      await onDone(res)
    } catch (e) {
      setError(e instanceof ApiError ? e.message : String(e))
    } finally {
      setStarted(null)
    }
  }

  return (
    <form className="tests-run" onSubmit={(e) => { e.preventDefault(); run() }} aria-label="Run a backtest">
      <label className="field tests-f-strat">
        <span>Strategy</span>
        <select className="input" value={strat?.path ?? ''} disabled={!strategies?.length || running}
          onChange={(e) => { setState({ strategy: e.target.value }); setSymbol(null); setTf(null) }}>
          {!strategies && <option value="">Loading strategies</option>}
          {strategies?.map((s) => <option key={s.path} value={s.path}>{s.name}</option>)}
        </select>
      </label>
      <div className="field tests-f-sym">
        <label htmlFor="tests-sym">Symbol</label>
        <SymbolInput id="tests-sym" meta={meta} value={sym} disabled={running} onChange={setSymbol} />
      </div>
      <label className="field tests-f-tf">
        <span>Timeframe</span>
        <select className="input num" value={frame} disabled={running} onChange={(e) => setTf(e.target.value)}>
          {meta.timeframes.map((t) => <option key={t} value={t}>{t}</option>)}
        </select>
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
      {(error || startBad || oosBad) && (
        <p className="tests-run-msg" role="alert">
          {error ?? (startBad ? 'Start date must look like 2024-01-31, or stay empty to use all the data.' : 'Out-of-sample share must be between 1 and 99 percent.')}
        </p>
      )}
      {running && <p className="tests-run-msg mute" role="status">The engine is fetching bars and running the test. The last result stays on screen until the new one lands.</p>}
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

/** The out-of-sample figures that lead the Overview. Same measures and formats as the Performance summary. */
const STRIP = ['return_pct', 'max_drawdown_pct', 'trades', 'win_rate_pct', 'profit_factor']

function Strip({ bt }: { bt: Backtest }) {
  return (
    <section className="tests-strip" aria-label="Out-of-sample figures">
      <h3 className="label">Out-of-sample</h3>
      <dl>
        {STRIP.map((k) => {
          const [key, label, fmt, toned] = ROWS.find((r) => r[0] === k)!
          const v = bt.stats.oos[key]
          const n = typeof v === 'number' ? v : null
          return <div key={key}><dt>{label}</dt><dd className={`num ${toned ? tone(n) : ''}`}>{fmt(n)}</dd></div>
        })}
      </dl>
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
      <div className={tab === 'Overview' ? 'tests-panel is-overview' : 'tests-panel'} role="tabpanel" id={`tests-panel-${at}`} aria-labelledby={`tests-tab-${at}`} tabIndex={0}>
        {tab === 'Overview' ? <><Strip bt={bt} /><EquityChart equity={bt.equity} cut={bt.cut} tz={tz} /></>
          : tab === 'Performance summary' ? <ResultsTable bt={bt} /> : tab === 'Monte Carlo' ? <MonteCarlo bt={bt} tz={tz} /> : <TradesTable bt={bt} tz={tz} />}
      </div>
    </>
  )
}

// ── the view ─────────────────────────────────────────────────────────────────

function Side({ bt, meta }: { bt: Backtest | undefined; meta: Meta }) {
  if (!bt) return (
    <aside className="tri-side" aria-label="Evidence">
      <h2 className="label panel-title">Gates</h2>
      <p className="side-note mute">The gates from config/risk.yaml are checked here once a result is open.</p>
    </aside>
  )
  const c = bt.costs
  const exits = (bt.stats.all.exits ?? {}) as Record<string, number>
  const lot = c.lot_size > 1 ? `${fmtNum(c.lot_size, 0)} shares` : c.lot_size === 1 ? 'Whole shares' : 'None, fractional'
  return (
    <aside className="tri-side" aria-label="Evidence">
      <section>
        <h2 className="label panel-title">Gates</h2>
        <p className="side-note">{MEANING[bt.verdict]}</p>
        <GateList gates={bt.gates} stampKey={`${bt.id}:${bt.ran_at}`} />
      </section>
      {bt.synthetic && (
        <section>
          <h2 className="label panel-title">Synthetic data</h2>
          <p className="side-note">These bars were generated, not traded. The result checks the plumbing and says nothing about a real market.</p>
        </section>
      )}
      <section>
        <h2 className="label panel-title">Costs assumed</h2>
        <div className="kv"><span>Fee per buy</span><b className="num">{fmtNum(c.buy_fee_pct, 2)}%</b></div>
        <div className="kv"><span>Fee per sell</span><b className="num">{fmtNum(c.sell_fee_pct, 2)}%</b></div>
        <div className="kv"><span>Slippage per fill</span><b className="num">{fmtNum(c.slippage_bps, 1)} bps</b></div>
        <div className="kv"><span>Lot size</span><b>{lot}</b></div>
        <p className="side-note mute">The 2× costs column doubles fees and slippage.</p>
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
        <p className="side-note selectable num tests-path">{bt.report}</p>
        <p className="side-note mute">Ran {fmtDate(bt.ran_at, meta.display_timezone, true)}</p>
      </section>
    </aside>
  )
}

export default function TestsView({ meta }: { meta: Meta }) {
  const tz = meta.display_timezone
  const list = useQuery('backtests', api.backtests)
  const strategies = useQuery('strategies', api.strategies)
  const stored = useStore((s) => s.backtestId)
  const items = list.data?.backtests
  const id = stored && (!items || items.some((b) => b.id === stored)) ? stored : (items?.[0]?.id ?? null)
  const detail = useQuery<Backtest>(id ? 'bt:' + id : null, () => api.backtest(id!))
  const bt = detail.data

  const onDone = async (res: Backtest) => {
    await fetchCached('bt:' + res.id, async () => res) // the run already returned the full result
    setState({ backtestId: res.id })
    list.refresh()
  }

  const oosExp = bt ? (bt.stats.oos.expectancy_r as number | null) : null
  let main
  if (!id && list.loading) main = <div className="tests-skel"><Skeleton h={54} /><Skeleton h={220} /></div>
  else if (!id) main = (
    <Notice title="Nothing to judge yet">
      Choose a strategy and a symbol above, then press Run backtest. The verdict, the equity curve and every trade appear here.
    </Notice>
  )
  else if (!bt && detail.error) main = <Notice title="This result did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={detail.refresh}>Try again</button>}>{detail.error.message}</Notice>
  else if (!bt) main = <div className="tests-skel"><Skeleton h={54} /><Skeleton h={220} /><Skeleton h={120} /></div>
  else main = (
    <>
      <header className="tests-head">
        <VerdictSeal verdict={bt.verdict} passed={bt.gates_passed} total={bt.gates_total} note={`${bt.gates_passed} of ${bt.gates_total} gates passed`} />
        <div className="tests-id">
          <b>{bt.name}</b>
          <span className="tests-id-line">
            <span className="num">{bt.symbol} · {bt.tf}</span>
            <span className="tests-tag" data-synthetic={bt.synthetic}>{bt.synthetic ? 'Synthetic data' : 'Real data'}</span>
          </span>
          <span className="num mute" title={bt.period}>{bt.period}</span>
        </div>
        <div className="tests-fig">
          <span className={`figure ${tone(oosExp)}`}>{oosExp === null ? '—' : fmtSigned(oosExp, 2) + 'R'}</span>
          <span className="mute">Expectancy per trade, out-of-sample</span>
        </div>
      </header>
      <Tabs bt={bt} tz={tz} />
    </>
  )

  return (
    <div className="tri">
      <SavedList list={items} selected={id} loading={list.loading} error={list.error} retry={list.refresh} />
      <section className="tests-main" aria-label="Backtest">
        <div className="tests-pane">
          <RunBar meta={meta} strategies={strategies.data?.strategies} onDone={onDone} />
          {strategies.error && <p className="tests-run-msg" role="alert">Strategies did not load: {strategies.error.message}</p>}
        </div>
        <section className="tests-pane tests-result" aria-label="Result">{main}</section>
      </section>
      <Side bt={bt} meta={meta} />
    </div>
  )
}
