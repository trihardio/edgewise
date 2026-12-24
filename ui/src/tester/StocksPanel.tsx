// IDX stocks / NASDAQ stocks / Crypto coins: one strategy over many stocks or coins of one market (the companies, not
// the IHSG or Nasdaq index), as a swing test on daily bars or an intraday test on hourly bars; a coin runs on its
// strategy's own bars. Each symbol is its own backtest with its market's costs; the table ranks them and the tiles pool
// them. Each tab offers only its own market's strategies.
// No AI: plain backtests.
import { Play } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { api, ApiError, useQuery, type BatchJob, type BatchListRow, type BatchMode, type BatchRow, type Strategy } from '../api'
import { Select } from '../components/Select'
import { Collapse, Info, Notice, Stat, Term } from '../components/ui'
import { fmtDate, fmtNum, fmtSigned, tickerOf, tone, verdictWord } from '../lib/format'
import { HEADLINE, BatchDetail } from './BatchDetail'
import { getJobs, setJobs, useJob, useJobs, type StockMarket } from './jobs'

const MARKETS: Record<StockMarket, { name: string; where: string; unit: 'stocks' | 'coins'; universes: [id: string, label: string][]; label: string; prefix: string; example: string; rules: string }> = {
  idx: {
    name: 'IDX', where: 'Indonesian', unit: 'stocks', universes: [['idx_all', 'All IDX'], ['lq45', 'LQ45']], label: 'LQ45', prefix: 'IDX', example: 'BBRI TLKM ASII',
    rules: 'Long only (IDX has no short selling). IDX costs: lots of 100 shares, 0.15% to buy, 0.25% to sell, one tick of slippage a fill at the price\'s band (since 2026-12-10, D-182; jobs run before charged 10 bps and lean optimistic by about 0.09R a trade), on a Rp100M account.',
  },
  us: {
    name: 'NASDAQ', where: 'Nasdaq-listed', unit: 'stocks', universes: [['ndx100', 'Nasdaq-100']], label: 'Nasdaq-100', prefix: 'NASDAQ', example: 'AAPL NVDA MSFT',
    rules: 'Long only (borrow fees are not modelled). US costs: shares one at a time, no commission, 2 bps slippage, on a $10k account. Hourly bars cover regular hours only.',
  },
  // every live coin perpetual on Binance or Bybit (data/crypto_universe.perps, about 500 each; Bybit's stock, ETF,
  // commodity and FX contracts left out), or the Binance top 40 spot pairs
  crypto: {
    name: 'Crypto', where: 'Binance and Bybit', unit: 'coins', universes: [['binance_all', 'All Binance'], ['bybit_all', 'All Bybit'], ['binance_top', 'Binance top 40']],
    label: 'All Binance', prefix: 'BINANCE', example: 'SOLUSDT.P BYBIT:WIFUSDT.P',
    rules: 'Long and short. Crypto costs: 0.10% a side, slippage 2 bps on BTC and ETH and 10 bps on other coins, perpetual funding 0.01% every 8 hours on every position (a floor: real funding swings and can run far higher on crowded coins), on a 10,000 USDT account. Bars at the strategy\'s own timeframe, 24/7 in UTC. Only coins trading today (survivorship), so longs lean optimistic and shorts pessimistic. All Binance or All Bybit is about 500 coins and takes roughly 5 to 15 minutes.',
  },
}
/** A coin runs on its strategy's own bars, so the setup only sets the start and the holding limits. */
const CRYPTO_NOTES: Partial<Record<BatchMode, string>> = {
  swing: 'From 2018 or the coin\'s listing, on the strategy\'s own bars. Held up to 126 days (about 4 months: coins trade every day); from day 105 it exits on the first close in profit. Your minimum: 10% net a trade.',
  intraday: 'The last 2 years, on the strategy\'s own bars. Held up to 15 days; from day 5 it exits on the first close in profit. Your minimum: 3% net a trade.',
}
const MODES: Record<BatchMode, { label: string; note: string }> = {
  swing: { label: 'Swing', note: 'Daily bars from 2018. Held up to 6 months; from 5 months out on the first close in profit. Your minimum: 10% net a trade.' },
  intraday: { label: 'Intraday', note: 'Hourly bars, the last 2 years (all Yahoo keeps). Held up to 3 weeks (15 trading days); from one week (5 trading days) it exits on the first close in profit. Your minimum: 3% net a trade.' },
  bagger: { label: 'Bagger', note: 'Daily bars from 2018, no time cap, for stocks that may multiply. Set up, rules still to come. Graded on wins of +100% or more; a few huge winners are expected.' },
}
type Col = { key: keyof BatchRow; label: string; fmt: (v: number | null | undefined) => string; toned?: boolean }
const n2 = (v: number | null | undefined, d = 2) => (v === null || v === undefined ? '—' : fmtNum(v, d))
const s1 = (v: number | null | undefined) => (v === null || v === undefined ? '—' : fmtSigned(v, 1))
const money = (v: number | null | undefined) => (v === null || v === undefined ? '—' : v >= 1e9 ? `${fmtNum(v / 1e9, 1)} bn` : `${fmtNum(v / 1e6, 0)} M`)
const COLS: (Col & { title?: string })[] = [
  { key: 'trades', label: 'Trades', fmt: (v) => n2(v, 0) },
  { key: 'win_rate_pct', label: 'Win %', fmt: (v) => n2(v, 1) },
  { key: 'avg_trade_pct', label: 'Avg trade %', fmt: s1, toned: true, title: 'Average net gain per trade, % of the money put in (the move on the stock, after costs)' },
  { key: 'avg_win_pct', label: 'Avg win %', fmt: s1, toned: true, title: 'Average winning trade, net %' },
  { key: 'hit_min_pct', label: 'Hit min %', fmt: (v) => n2(v, 0), title: 'Share of trades that reached your minimum (10% swing, 3% intraday)' },
  { key: 'profit_factor', label: 'PF', fmt: (v) => n2(v) },
  { key: 'expectancy_r', label: 'Exp. R', fmt: (v) => (v === null || v === undefined ? '—' : fmtSigned(v, 2)), toned: true },
  { key: 'return_pct', label: 'Account %', fmt: s1, toned: true, title: 'Return of the whole account at 1% risk per trade: a +15% trade adds only about 2%' },
  { key: 'max_drawdown_pct', label: 'Max DD %', fmt: (v) => n2(v, 1) },
  { key: 'value_traded', label: 'Value/day', fmt: money, title: 'Median value traded a day, last 60 days. Under Rp 5 bn the fills are the least believable' },
]
const SUMMARY: [key: string, label: string, fmt: (v: number) => string][] = [
  ['stocks_tested', 'Stocks tested', (v) => fmtNum(v, 0)],
  ['stocks_positive', 'Stocks positive OOS', (v) => fmtNum(v, 0)],
  ['positive_share_pct', 'Share positive', (v) => fmtNum(v, 0) + '%'],
  ['median_expectancy_r', 'Median exp. per stock', (v) => fmtSigned(v, 2) + 'R'],
  ['pooled_trades', 'Pooled OOS trades', (v) => fmtNum(v, 0)],
  ['pooled_expectancy_r', 'Pooled OOS exp.', (v) => fmtSigned(v, 2) + 'R'],
  ['pooled_win_rate_pct', 'Pooled win rate', (v) => fmtNum(v, 1) + '%'],
  ['pooled_profit_factor_r', 'Pooled profit factor', (v) => fmtNum(v, 2)],
  ['pooled_avg_trade_pct', 'Avg trade, net', (v) => fmtSigned(v, 1) + '%'],
  ['pooled_avg_win_pct', 'Avg winner, net', (v) => fmtSigned(v, 1) + '%'],
  ['pooled_hit_min_pct', 'Trades at your minimum', (v) => fmtNum(v, 0) + '%'],
  ['liquid_expectancy_r', 'Liquid stocks exp.', (v) => fmtSigned(v, 2) + 'R'],
]

function Results({ job, label, tz, onOpen, onRefresh }: { job: BatchJob; label: string; tz: string; onOpen: (id: string) => void; onRefresh: () => void }) {
  const [sort, setSort] = useState<{ key: keyof BatchRow; desc: boolean }>({ key: 'expectancy_r', desc: true })
  // only stocks with an out-of-sample result: no trades or no data says nothing about the strategy
  const rows = useMemo(() => job.rows.filter((r) => !r.error && (r.trades ?? 0) > 0).sort((a, b) => {
    const x = a[sort.key], y = b[sort.key]
    const d = typeof x === 'number' && typeof y === 'number' ? x - y : String(x ?? '').localeCompare(String(y ?? ''))
    return sort.desc ? -d : d
  }), [job.rows, sort])
  const s = job.summary ?? {}
  const verdict = typeof s.verdict === 'string' ? s.verdict : null
  const failed = job.rows.filter((r) => r.error).length
  const idle = job.rows.length - failed - rows.length
  const ids = useMemo(() => new Map(job.rows.filter((r) => r.result_id).map((r) => [r.symbol, r.result_id!])), [job.rows])
  const stocks = (
    <>
      <div className="ts-table-wrap">
        <table className="ts-table num">
          <thead>
            <tr>
              <th scope="col"><button type="button" onClick={() => setSort({ key: 'symbol', desc: sort.key === 'symbol' ? !sort.desc : false })}>{job.market === 'crypto' ? 'Coin' : 'Stock'}</button></th>
              {COLS.map((c) => (
                <th key={c.key} scope="col" aria-sort={sort.key === c.key ? (sort.desc ? 'descending' : 'ascending') : undefined}>
                  <button type="button" title={c.title} onClick={() => setSort({ key: c.key, desc: sort.key === c.key ? !sort.desc : true })}>{c.label}</button>
                </th>
              ))}
              <th scope="col">Gates</th><th scope="col">Verdict</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.symbol}>
                <th scope="row">
                  {r.result_id
                    ? <button type="button" className="linklike" onClick={() => onOpen(r.result_id!)} title="Open this stock's full result">{tickerOf(r.symbol)}</button>
                    : tickerOf(r.symbol)}
                  {r.name && <span className="mute"> {r.name}</span>}
                </th>
                {COLS.map((c) => <td key={c.key} className={c.toned ? tone(r[c.key] as number | null) : ''}>{c.fmt(r[c.key] as number | null)}</td>)}
                <td>{r.gates_passed ?? '—'}/{r.gates_total ?? '—'}</td>
                <td>{r.verdict ? verdictWord(r.verdict) : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {(idle > 0 || failed > 0) && (
        <p className="mute ts-note">
          Hidden: {idle > 0 && `${fmtNum(idle, 0)} ${idle === 1 ? 'stock' : 'stocks'} with no out-of-sample trade`}{idle > 0 && failed > 0 && ', '}
          {failed > 0 && `${fmtNum(failed, 0)} not tested (too little data, or judged a pump-and-dump; the vault report lists why)`}.
        </p>
      )}
    </>
  )
  return (
    <>
      {job.summary && (
        <section className="ts-batch-sum" aria-label="All stocks together">
          {job.detail && <h3 className="ts-batch-head-v">{HEADLINE[job.detail.verdict]}</h3>}
          {verdict && <p className="ts-batch-verdict">{verdict}</p>}
          <div className="tiles">
            {SUMMARY.filter(([k]) => typeof s[k] === 'number').map(([k, raw, fmt]) => [k, job.market === 'crypto' ? raw.replace('Stocks', 'Coins').replace('stock', 'coin') : raw, fmt] as const).map(([k, label, fmt]) => (
              <div className="tile" key={k}><span>{label}{k === 'liquid_expectancy_r' && <Info label="What liquid means">Stocks that trade at least Rp 5 bn a day.</Info>}</span><b className={k.includes('expectancy') ? tone(s[k] as number) : ''}>{fmt(s[k] as number)}</b></div>
            ))}
          </div>
        </section>
      )}
      <BatchDetail job={job} label={label} tz={tz} ids={ids} onOpen={onOpen} stocks={stocks} stockCount={rows.length} onRefresh={onRefresh} />
      {job.report && <p className="mute ts-note selectable">Vault report: {job.report}</p>}
      <p className="mute ts-note">Out-of-sample figures: the last 30% of each stock's bars.
        <Info label="Why results lean optimistic">{label} is today's member list, so past results lean optimistic: stocks that fell out of the index are missing.</Info></p>
    </>
  )
}

// ── history: every finished run of this market, the picked strategy's first ─────────
function History({ rows, spec, market, current, tz }: { rows: BatchListRow[]; spec: string; market: StockMarket; current: string | null; tz: string }) {
  const [all, setAll] = useState(false)
  const [shown, setShown] = useState(10)
  const list = all || !spec ? rows : rows.filter((j) => j.spec === spec)
  return (
    <section className="ts-recent" aria-label="History of stock runs">
      <div className="ts-head">
        <h3 className="label">History{list.length > 0 && <span className="num mute"> {list.length}</span>}</h3>
        <button type="button" className="btn btn-quiet btn-sm" aria-pressed={all} onClick={() => setAll((v) => !v)}>{all ? 'This strategy' : 'All strategies'}</button>
      </div>
      {!list.length ? <p className="mute ts-note">{all ? 'No runs yet.' : 'No runs of this strategy yet. Run it above, or show all strategies.'}</p> : (
        <div className="ts-table-wrap">
          <table className="ts-table num">
            <thead><tr>
              <th scope="col">Run</th>{all && <th scope="col">Strategy</th>}<th scope="col">{market === 'crypto' ? 'Coins' : 'Stocks'}</th><th scope="col">Setup</th>
              <th scope="col">Filter</th><th scope="col">Trades</th><th scope="col"><Term k="expectancy">Exp. R</Term></th><th scope="col">Gates</th><th scope="col">Verdict</th>
            </tr></thead>
            <tbody>
              {list.slice(0, shown).map((j) => (
                <tr key={j.job_id} aria-current={j.job_id === current ? 'true' : undefined}>
                  <th scope="row"><button type="button" className="linklike" onClick={() => setJobs({ batch: { ...getJobs().batch, [market]: j.job_id } })}
                    title="Open this run">{fmtDate(j.started, tz, true)}</button></th>
                  {all && <td>{j.name}</td>}
                  <td>{j.universe ?? '—'} <span className="mute">{j.done}/{j.total}</span></td>
                  <td>{MODES[j.mode]?.label ?? j.mode}</td>
                  <td>{j.filter === 'clean' ? 'On' : 'Off'}</td>
                  <td>{j.pooled_trades ?? '—'}</td>
                  <td className={tone(j.pooled_expectancy_r ?? null)}>{j.pooled_expectancy_r == null ? '—' : fmtSigned(j.pooled_expectancy_r, 2)}</td>
                  <td>{j.gates_total ? `${j.gates_passed}/${j.gates_total}` : '—'}</td>
                  <td>{j.status !== 'done' ? j.status : j.verdict_word ? verdictWord(j.verdict_word) : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {list.length > shown && <button type="button" className="btn btn-quiet btn-sm" onClick={() => setShown((v) => v + 20)}>Show {Math.min(20, list.length - shown)} more</button>}
    </section>
  )
}

export function StocksPanel({ market, strategies, selected, tz, onOpen }: {
  market: StockMarket; strategies: Strategy[] | undefined; selected: Strategy | undefined; tz: string; onOpen: (id: string) => void
}) {
  const m = MARKETS[market]
  const batch = useJobs().batch[market] ?? null
  const own = strategies?.filter((s) => s.market === market)
  const [spec, setSpec] = useState<string | null>(null)
  const [mode, setMode] = useState<BatchMode>('swing')
  const [universe, setUniverse] = useState<string>(m.universes[0][0])
  const [filter, setFilter] = useState<'clean' | 'none'>('clean')
  const [custom, setCustom] = useState('')
  const [start, setStart] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [asked, setAsked] = useState(false) // the button was pressed and the run has no id yet
  const job = useJob<BatchJob>(batch ? 'batch:' + batch : null, () => api.batchJob(batch!))
  const recent = useQuery('batches', api.batchJobs)
  const refreshRecent = useRef(recent.refresh)
  refreshRecent.current = recent.refresh
  const mine = (recent.data?.jobs ?? []).filter((j) => (j.market ?? 'idx') === market)  // runs saved before NASDAQ were IDX
  const finished = !!job.data && job.data.status !== 'running'
  useEffect(() => { if (finished) refreshRecent.current() }, [finished, batch])
  const path = spec ?? (selected?.market === market ? selected.path : own?.[0]?.path) ?? ''
  // the test mode follows the strategy's label (swing, intraday, bagger); it can still be changed by hand
  const kindOfPath = strategies?.find((s) => s.path === path)?.kind
  useEffect(() => { if (kindOfPath) setMode(market === 'crypto' && !CRYPTO_NOTES[kindOfPath] ? 'swing' : kindOfPath) }, [path, kindOfPath, market])
  const symbols = custom.split(/[\s,;]+/).map((t) => t.trim().toUpperCase()).filter(Boolean).map((t) => (t.includes(':') ? t : `${m.prefix}:${t}`))
  const startBad = start.trim() !== '' && !/^\d{4}-\d{2}-\d{2}$/.test(start.trim())
  const gone = job.error?.status === 404 // its file is no longer there, whatever was read before
  const running = asked || (!gone && (job.data?.status === 'running' || (batch !== null && !job.data && !job.error)))

  async function run() {
    if (running) return
    setError(null); setAsked(true)
    try {
      const { job_id } = await api.runBatch({ spec: path, mode, ...(universe === 'custom' ? { symbols } : { universe }), start: start.trim() || null, filter })
      setJobs({ batch: { ...getJobs().batch, [market]: job_id } })
      refreshRecent.current()
    } catch (e) { setError(e instanceof ApiError ? e.message : String(e)) }
    finally { setAsked(false) }
  }

  return (
    <div className="ts-idx arrive">
      <form className="ts-idx-form" onSubmit={(e) => { e.preventDefault(); run() }} aria-label={`Backtest across ${m.name} stocks`}>
        <label className="field ts-idx-strat">
          <span>Strategy</span>
          <Select aria-label="Strategy" value={path} disabled={!own?.length || running} onChange={setSpec}
            placeholder={own ? `No ${m.name} strategies yet` : 'Loading strategies'}
            options={(own ?? []).map((s) => ({ value: s.path, label: s.name, hint: s.timeframe }))} />
        </label>
        <fieldset className="ts-seg" disabled={running}>
          <legend>Setup</legend>
          {(Object.keys(MODES) as BatchMode[]).filter((k) => market !== 'crypto' || CRYPTO_NOTES[k]).map((k) => (
            <button key={k} type="button" aria-pressed={mode === k} onClick={() => setMode(k)}>{MODES[k].label}</button>
          ))}
        </fieldset>
        <fieldset className="ts-seg" disabled={running}>
          <legend>{m.unit === 'coins' ? 'Coins' : 'Stocks'}</legend>
          {m.universes.map(([id, label]) => (
            <button key={id} type="button" aria-pressed={universe === id} onClick={() => setUniverse(id)}>{label}</button>
          ))}
          <button type="button" aria-pressed={universe === 'custom'} onClick={() => setUniverse('custom')}>My list</button>
        </fieldset>
        <fieldset className="ts-seg" disabled={running}>
          <legend>Junk filter</legend>
          <button type="button" aria-pressed={filter === 'clean'} onClick={() => setFilter('clean')}
            title="Skip entries while a stock is under the minimum price, thinly traded, suspended, or in a pump or its dump, and skip stocks the pump reviewer judged manipulated">On</button>
          <button type="button" aria-pressed={filter === 'none'} onClick={() => setFilter('none')} title="Test every bar of every stock, junk included">Off</button>
        </fieldset>
        <label className="field ts-idx-start">
          <span>Start date, optional</span>
          <input className="input num" placeholder="YYYY-MM-DD" value={start} aria-invalid={startBad} disabled={running} onChange={(e) => setStart(e.target.value)} />
        </label>
        <span className="ts-idx-gowrap">
          <button type="submit" className="btn btn-primary ts-idx-go"
            disabled={!path || running || startBad || (universe === 'custom' && (symbols.length === 0 || symbols.length > 60))}>
            <Play size={14} strokeWidth={1.6} aria-hidden="true" />{running ? 'Running…' : `Run on ${m.name} ${m.unit}`}
          </button>
          <Info label="What this run assumes">
            <b>{MODES[mode].label}.</b> {(market === 'crypto' && CRYPTO_NOTES[mode]) || MODES[mode].note}<br />
            {filter === 'clean' ? 'Junk filter on: no entries while a stock is under the minimum price (config/screener.yaml), thinly traded, suspended or in a pump or its dump, judged with the data known that day, and no stocks the pump reviewer called manipulated. ' : 'Junk filter off: every bar of every stock can trade. '}
            {universe === 'idx_all' && 'All IDX is about 840 stocks, illiquid ones included, and takes several minutes; each row shows its value traded a day. '}<br />
            {m.rules}<br />
            Each {m.unit === 'coins' ? 'coin' : 'stock'} gets its own backtest with {m.name === 'IDX' ? 'IDX' : m.name === 'Crypto' ? 'crypto' : 'US'} costs; the table ranks them and the tiles show whether the idea holds across many names, not just one.
          </Info>
        </span>
        <Collapse open={universe === 'custom'} className="ts-idx-list">
          <label className="field">
            <span>Tickers ({m.example.split(' ').join(', ')}, … up to 60)</span>
            <input className="input" value={custom} placeholder={m.example} disabled={running} onChange={(e) => setCustom(e.target.value)} />
          </label>
        </Collapse>
        {error && <p role="alert" className="ts-err ts-idx-note">{error}</p>}
      </form>

      {batch === null ? (
        <Notice title={`Test a strategy across ${m.where} ${m.unit}`}>
          Pick {/^[AEIOU]/.test(m.name) ? 'an' : 'a'} {m.name} strategy, a setup and {m.label} or your own list, then press Run.
        </Notice>
      ) : job.error && (gone || !job.data) ? (
        <Notice title="This run did not load">{job.error.message}</Notice>
      ) : !job.data ? <p className="mute ts-note">Starting…</p> : (
        <section className="ts-batch arrive-fade" aria-label={`${job.data.name} on ${m.name} ${m.unit}`}>
          <header className="ts-batch-head">
            <b>{job.data.name}</b>
            <span className="ts-batch-facts">
              <Stat label="Setup">{MODES[job.data.mode]?.label ?? job.data.mode}</Stat>
              <Stat label="Timeframe">{job.data.tf}</Stat>
              <Stat label="Junk filter">{job.data.filter === 'clean' ? 'On' : 'Off'}</Stat>
              <Stat label="Started">{fmtDate(job.data.started, tz, true)}</Stat>
            </span>
            {job.data.status === 'running' && (
              <span className="ts-progress" role="progressbar" aria-valuemin={0} aria-valuemax={job.data.total} aria-valuenow={job.data.done}>
                <i style={{ width: `${job.data.total ? (100 * job.data.done) / job.data.total : 0}%` }} />
                <span className="num">{job.data.done}/{job.data.total}</span>
              </span>
            )}
            {job.data.status === 'error' && <span role="alert" className="ts-err">{job.data.error ?? 'The run failed.'}</span>}
          </header>
          <Results job={job.data} label={job.data.universe === 'custom' ? m.label : job.data.universe ?? m.label} tz={tz} onOpen={onOpen} onRefresh={job.refresh} />
        </section>
      )}

      <History rows={mine} spec={path} market={market} current={batch} tz={tz} />
    </div>
  )
}
