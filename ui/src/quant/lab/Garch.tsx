// Quant → Models → GARCH: GARCH(1,1) and GJR-GARCH(1,1), normal or Student-t shocks, fitted by maximum likelihood on one asset's
// closed daily bars, then measured: parameters with standard errors, forecasts, news impact, residual tests, VaR backtests and a
// walk-forward score against EWMA and the 21-day window. A volatility model: it says nothing about direction.
// Maths and data: src/edgewise/quant/garch.py, route src/edgewise/api/lab_garch.py; vault note "GARCH".
import { useCallback, useEffect, useState } from 'react'
import { request, useQuery } from '../../api'
import { Info, More, Skeleton } from '../../components/ui'
import { fmtNum, fmtSigned } from '../../lib/format'
import { fxCmeOpen, localParts } from '../../lib/hours'
import { useLiveTicks, type LiveTick } from '../../lib/livefeed'
import { LineChart, Panel, PanelSkeletons, Pick, Ready, xAxis, type Line } from '../charts'
import { fmtDay, fmtMonth, pct, saved } from '../format'
import { Surface3D } from '../Surface3D'
import './garch.css'

const ASSETS = [
  { key: 'IHSG', label: 'IHSG' }, { key: 'BBCA', label: 'BBCA' }, { key: 'BBRI', label: 'BBRI' }, { key: 'TLKM', label: 'TLKM' },
  { key: 'BTC', label: 'Bitcoin' }, { key: 'ETH', label: 'Ethereum' }, { key: 'SPX', label: 'S&P 500' }, { key: 'GOLD', label: 'Gold' },
  { key: 'EURUSD', label: 'EUR/USD' },
] as const
type AssetKey = (typeof ASSETS)[number]['key']
const isAsset = (v: unknown): v is AssetKey => ASSETS.some((a) => a.key === v)
const MODELS = ['garch-n', 'gjr-n', 'garch-t', 'gjr-t'] as const
type ModelKey = (typeof MODELS)[number]
const MODEL_PICK = [
  { key: 'auto', label: 'Lowest BIC' }, { key: 'garch-n', label: 'GARCH, normal' }, { key: 'gjr-n', label: 'GJR, normal' },
  { key: 'garch-t', label: 'GARCH, t' }, { key: 'gjr-t', label: 'GJR, t' },
] as const
type ModelChoice = (typeof MODEL_PICK)[number]['key']
const PROXIES = [{ key: 'sq', label: 'Squared return' }, { key: 'range', label: 'High-low range' }] as const
type Proxy = (typeof PROXIES)[number]['key']
const EMPTY: string[] = []

// ── the payload (src/edgewise/quant/garch.py: analyse) ──────────────────────

type N = number | null
interface Test { q: N; p: N; lags: number; df: number; structure: boolean }
interface VarTest { n: number; breaches: N; expected: number; kupiec_p: N; independence_p: N; conditional_p: N }
interface Seg { qlike: number; mse: number; n: number }
interface ScoreRow { is: Seg; oos: Seg; dm_ewma: N; dm_roll: N }
interface Gain { qlike_diff: number; p: N; mse_ratio: number }
interface Fit {
  label: string; params: Record<string, number>; se: Record<string, N>; loglik: number; aic: number; bic: number; k: number
  persistence: number; near_unit_root: boolean; half_life: N; long_run_vol: number; converged: boolean; at_bound: string[]
  h_next: number; vol_now: number; var_now: { '95': number; '99': number }
  term: { days: number[]; vol: number[]; long_run_vol: number }; nic: { shock: number[]; vol: number[] }
  diag: { lb_z: Record<string, Test>; lb_z2: Record<string, Test>; jb: { stat: N; p: N; skew: N; excess_kurtosis: N }; qq: { theory: number[]; sample: number[] }; skew: number; excess_kurtosis: number }
  vol: N[]; var_line: { '95': N[]; '99': N[] }; var_tests: { '95': { is: VarTest; oos: VarTest }; '99': { is: VarTest; oos: VarTest } }
  surface: { horizons: number[]; dates: number[]; z: N[][] }
}
interface Garch {
  key: string; name: string; symbol: string; source: string; tz: string; cal: string; ann: number; n: number; first_date: string; last_date: string
  last_close: number; best: ModelKey; models: Record<ModelKey, Fit>
  split: { cut_date: number; n_is: number; n_oos: number; step: number; refits: number; mean_return: number; daily_sd: number }
  dates: number[]; realised: N[]; ewma_vol: N[]; ewma_next: number; roll_next: number; oos_dates: number[]; oos_returns: N[]
  score: Record<Proxy, Record<string, ScoreRow>>; score_models: string[]; labels: Record<string, string>
  gains: Record<Proxy, { best_garch: ModelKey; ewma: Gain; roll: Gain }>
}

const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))
const pts = (xs: number[], ys: N[]): [number, number][] => ys.flatMap((v, i) => (v === null ? [] : [[xs[i], v] as [number, number]]))
const p3 = (v: N) => (v === null ? '—' : v < 0.001 ? '<0.001' : fmtNum(v, 3))

// ── live nowcast ────────────────────────────────────────────────────────────

/** Open by the clock (hours, not holidays): a flat tick on a closed market would read as a quiet day. */
export function marketOpen(cal: string, now: Date): boolean {
  if (cal === 'crypto') return true
  if (cal === 'fx') return fxCmeOpen(now).fx
  if (cal === 'cme') return fxCmeOpen(now).cme
  const { weekday, minutes } = localParts(cal === 'idx' ? 'Asia/Jakarta' : 'America/New_York', now)
  if (weekday === 'Sat' || weekday === 'Sun') return false
  return cal === 'idx' ? minutes >= 540 && minutes < 960 : minutes >= 570 && minutes < 960
}

interface Tick { price: number; at: number; source: LiveTick['source'] }
const SOURCE: Record<Tick['source'], string> = { lse: 'LSE Data', binance: 'Binance stream', poll: 'polled quote' }

/** Tomorrow's variance after today's return so far: h2 = ω + (α + γ·1[e < 0]) e² + β h1, with h1 the variance the model had for today. */
export function nowcast(d: Garch, m: Fit, tick: Tick | null, status: string, clock: number) {
  const ret = tick ? 100 * Math.log(tick.price / d.last_close) : null
  const flowing = tick !== null && ret !== null && Math.abs(ret) < 50 && clock - tick.at < 120_000 && (status === 'live' || status === 'polling')
  if (!flowing || ret === null || !marketOpen(d.cal, new Date(clock))) return { live: false, vol: m.vol_now, ret: null }
  const p = m.params, e = ret - p.mu
  const h2 = p.omega + (p.alpha + (e < 0 ? (p.gamma ?? 0) : 0)) * e * e + p.beta * m.h_next
  return { live: true, vol: Math.sqrt(h2 * d.ann), ret }
}

// ── page ────────────────────────────────────────────────────────────────────

export function Garch() {
  const [init, save] = saved<AssetKey>('garch.asset', 'IHSG', isAsset)
  const [asset, setAsset] = useState<AssetKey>(init)
  const [choice, setChoice] = useState<ModelChoice>('auto')
  const q = useQuery<Garch>(`lab-garch:${asset}`, () => request<Garch>(`/api/lab/garch?asset=${asset}`), 15 * 60_000)
  const [tick, setTick] = useState<Tick | null>(null)
  const [clock, setClock] = useState(() => Date.now())
  const onTick = useCallback((t: LiveTick) => setTick({ price: t.price, at: Date.now(), source: t.source }), [])
  const symbols = q.data && q.data.key === asset ? [q.data.symbol] : EMPTY
  const feed = useLiveTicks(symbols, onTick)
  useEffect(() => setTick(null), [asset])
  useEffect(() => { const id = setInterval(() => setClock(Date.now()), 10_000); return () => clearInterval(id) }, [])
  const go = (a: AssetKey) => { setAsset(a); save(a) }
  return (
    <div className="qm-garch">
      <div className="q-tools qm-garch-tools">
        <span className="q-tools-name">Asset</span>
        <Pick options={ASSETS} value={asset} onChange={go} label="Asset" />
        <span className="q-tools-name">Model</span>
        <Pick options={MODEL_PICK} value={choice} onChange={setChoice} label="Model" />
        {q.data && <span className="qm-garch-source num">{q.data.source} · {q.data.n.toLocaleString('en-US')} daily returns, {fmtDay(q.data.first_date)} to {fmtDay(q.data.last_date)} · {q.data.ann}-day year</span>}
      </div>
      <Ready q={q} h={600} failed="The GARCH page did not load"
        fallback={<><div className="tiles">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={72} />)}</div><div className="q-grid is-two"><PanelSkeletons n={4} blocks={[160]} /></div></>}>
        {(d) => <Body d={d} m={d.models[choice === 'auto' ? d.best : choice]} choice={choice} tick={tick} status={feed.status} clock={clock} />}
      </Ready>
    </div>
  )
}

function Body({ d, m, choice, tick, status, clock }: { d: Garch; m: Fit; choice: ModelChoice; tick: Tick | null; status: string; clock: number }) {
  const [proxy, setProxy] = useState<Proxy>('sq')
  const now = nowcast(d, m, tick, status, clock)
  const dist = m.params.nu !== undefined ? 't' : 'n'
  return (
    <>
      <Tiles d={d} m={m} choice={choice} now={now} tick={tick} />
      <More label="How GARCH works, in plain words"><How /></More>
      <div className="q-grid is-two">
        <VolPanel d={d} m={m} />
        <TermPanel d={d} m={m} />
        <NicPanel d={d} dist={dist} />
        <ScorePanel d={d} proxy={proxy} setProxy={setProxy} />
        <VarPanel d={d} m={m} />
        <DiagPanel m={m} />
        <TablePanel d={d} />
        <SurfacePanel d={d} m={m} />
      </div>
      <More label="Method, data and caveats"><Method d={d} /></More>
    </>
  )
}

// ── tiles ───────────────────────────────────────────────────────────────────

function Tiles({ d, m, choice, now, tick }: { d: Garch; m: Fit; choice: ModelChoice; now: ReturnType<typeof nowcast>; tick: Tick | null }) {
  const lr = m.near_unit_root
  return (
    <div className="tiles qm-garch-tiles">
      <div className="tile"><span>Conditional vol, next session</span><b className="num">{pct(m.vol_now, 1)}</b>
        <small>{m.label}{choice === 'auto' ? ', lowest BIC' : ''} · EWMA {pct(d.ewma_next, 1)}</small></div>
      <div className="tile"><span>Long-run vol</span><b className="num">{lr ? '—' : pct(m.long_run_vol, 1)}</b>
        <small>{lr ? 'Persistence is at its limit: no stable level' : 'Where the forecast settles, a year'}</small></div>
      <div className="tile"><span>Persistence</span><b className="num">{fmtNum(m.persistence, 4)}</b>
        <small>{lr ? 'Half-life not defined (near 1)' : m.half_life === null ? '—' : `Half-life ${fmtNum(m.half_life, 0)} days: a shock fades by half`}</small></div>
      <div className="tile"><span>1-day VaR, 99%</span><b className="num">{pct(m.var_now['99'], 1)}</b>
        <small>Next session, 95%: {pct(m.var_now['95'], 1)} · loss, % of price</small></div>
      <div className="tile"><span className={now.live ? 'qm-garch-live' : undefined}>{now.live ? 'Nowcast, live' : 'Next session, last close'}</span>
        <b className="num">{pct(now.vol, 1)}</b>
        <small>{now.live && now.ret !== null && tick
          ? `If today closed here: ${fmtSigned(now.ret, 2)}% since the close · ${SOURCE[tick.source]}`
          : `From the ${fmtDay(d.last_date)} close · no live ticks right now`}</small></div>
    </div>
  )
}

// ── panels ──────────────────────────────────────────────────────────────────

function Key({ items }: { items: [string, string][] }) {
  return <p className="q-keyline" aria-hidden="true">{items.map(([cls, text]) => <span key={text}><i className={`q-key ${cls}`} />{text}{' '}</span>)}</p>
}

function VolPanel({ d, m }: { d: Garch; m: Fit }) {
  const lines: Line[] = [
    { key: 'model', label: m.label, cls: 'is-s1', pts: pts(d.dates, m.vol) },
    { key: 'ewma', label: 'EWMA', cls: 'is-s2', pts: pts(d.dates, d.ewma_vol) },
    { key: 'real', label: 'Realised', cls: 'is-ink', pts: pts(d.dates, d.realised) },
  ]
  return (
    <Panel title="Conditional volatility against realised" plain="The model’s guess of how jumpy each day would be, beside what happened." cls="is-wide" aside={`last ${d.dates.length} days, annualised`}
      info={<Info label="About this chart">The model's volatility for each day, known the evening before, from parameters fitted on the whole history (a description, not a test: the scoreboard is the test). Realised is the standard deviation of the last 21 daily returns, so it lags: it learns about a shock only after it has happened.</Info>}>
      <LineChart lines={lines} h={240} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label={`${d.name}: model volatility, EWMA and 21-day realised volatility, annualised %`}
        idle={<>Hover a day · model now {pct(m.vol_now, 1)}, EWMA {pct(d.ewma_next, 1)}, 21-day window {pct(d.roll_next, 1)}</>}
        tip={(x, ys) => <>{day(x)} · model <b>{pct(ys[0], 1)}</b> · EWMA {pct(ys[1], 1)} · realised {pct(ys[2], 1)}</>} />
      <Key items={[['is-s1', m.label], ['is-s2', 'EWMA, λ 0.94'], ['is-ink', 'Realised, 21 days']]} />
    </Panel>
  )
}

function TermPanel({ d, m }: { d: Garch; m: Fit }) {
  const t = m.term
  const lines: Line[] = [{ key: 'f', label: 'Forecast', cls: 'is-s1', pts: t.vol.map((v, i) => [i, v]) }]
  if (!m.near_unit_root) lines.push({ key: 'lr', label: 'Long-run', cls: 'is-s3', pts: t.days.map((_, i) => [i, t.long_run_vol]) })
  const at = (n: number) => t.vol[t.days.indexOf(n)]
  return (
    <Panel title="Forecast term structure" plain="The expected swing size over the coming weeks." aside={m.near_unit_root ? 'persistence at its limit: trust the first weeks only' : 'average vol over the next n days'}
      info={<Info label="About the term structure">The average volatility, annualised, over the next n days, given today's state. Calm days start low and drift up to the long-run level; stormy days start high and drift down, at the speed the persistence sets. Parameters are not re-estimated at each horizon, and their uncertainty is not shown.</Info>}>
      <LineChart lines={lines} h={240} xDomain={[0, t.days.length - 1]} xTicks={[0, 4, 5, 7, 9]} xFmt={(x) => `${t.days[Math.round(x)]}d`} yFmt={(y) => fmtNum(y, 0)} zero={false}
        label={`${d.name}: forecast volatility averaged over 1 to 252 days ahead, annualised %`}
        idle={<>1 day {pct(at(1), 1)} · 21 days {pct(at(21), 1)} · 1 year {pct(at(252), 1)}{m.near_unit_root ? '' : ` · long-run ${pct(t.long_run_vol, 1)}`}</>}
        tip={(x, ys) => <>Next {t.days[Math.round(x)]} days · <b>{pct(ys[0], 1)}</b></>} />
      <Key items={[['is-s1', 'Forecast'], ...(m.near_unit_root ? [] : [['is-s3', 'Long-run level'] as [string, string]])]} />
    </Panel>
  )
}

function NicPanel({ d, dist }: { d: Garch; dist: 'n' | 't' }) {
  const a = d.models[`garch-${dist}` as ModelKey], b = d.models[`gjr-${dist}` as ModelKey]
  const lines: Line[] = [
    { key: 'g', label: 'GARCH', cls: 'is-s2', pts: a.nic.shock.map((x, i) => [x, a.nic.vol[i]]) },
    { key: 'j', label: 'GJR-GARCH', cls: 'is-s1', pts: b.nic.shock.map((x, i) => [x, b.nic.vol[i]]) },
  ]
  const g = b.params.gamma ?? 0
  return (
    <Panel title="News impact curve" plain="Whether a fall raises nervousness more than a rise of the same size." aside="tomorrow's vol after a shock today"
      info={<Info label="About the news impact curve">Tomorrow's annualised volatility as a function of today's return surprise, with today's variance held at the sample average. GARCH is a symmetric bowl. GJR adds γ on falls only, so the left side is steeper when γ is above zero: the leverage effect. Same shock distribution ({dist === 't' ? 'Student-t' : 'normal'}) for both.</Info>}>
      <LineChart lines={lines} h={240} {...xAxis(lines)} xFmt={(x) => `${fmtSigned(x, 1)}%`} yFmt={(y) => fmtNum(y, 0)} zero={false}
        label={`${d.name}: next-day volatility against today's return, GARCH and GJR-GARCH`}
        idle={<>γ = {fmtNum(g, 3)}{b.se.gamma !== null && b.se.gamma !== undefined ? ` ± ${fmtNum(b.se.gamma, 3)}` : ''}: a fall adds {fmtNum(g, 3)} to α = {fmtNum(b.params.alpha, 3)} (GARCH: α = {fmtNum(a.params.alpha, 3)})</>}
        tip={(x, ys) => <>Today {fmtSigned(x, 2)}% · GARCH <b>{pct(ys[0], 1)}</b> · GJR <b>{pct(ys[1], 1)}</b></>} />
      <Key items={[['is-s2', 'GARCH'], ['is-s1', 'GJR-GARCH']]} />
    </Panel>
  )
}

function verdict(d: Garch, proxy: Proxy) {
  const g = d.gains[proxy], e = g.ewma
  const name = d.labels[g.best_garch]
  const diff = `QLIKE ${fmtSigned(e.qlike_diff, 3)} against EWMA`
  if (e.p === null) return { big: fmtSigned(e.qlike_diff, 3), text: `${name}: ${diff}; too few days to test it.` }
  if (e.qlike_diff < 0 && e.p < 0.05) return { big: fmtSigned(e.qlike_diff, 3), text: `${name} beats EWMA out of sample (${diff}, Diebold-Mariano p = ${fmtNum(e.p, 3)}).` }
  if (e.qlike_diff < 0) return { big: fmtSigned(e.qlike_diff, 3), text: `${name} is slightly ahead of EWMA, within the noise (${diff}, p = ${fmtNum(e.p, 3)}).` }
  return { big: fmtSigned(e.qlike_diff, 3), text: `${name} does not beat EWMA out of sample (${diff}, p = ${fmtNum(e.p, 3)}).` }
}

function ScorePanel({ d, proxy, setProxy }: { d: Garch; proxy: Proxy; setProxy: (p: Proxy) => void }) {
  const rows = d.score[proxy]
  const bestOos = Math.min(...d.score_models.map((k) => rows[k].oos.qlike))
  const v = verdict(d, proxy)
  return (
    <Panel title="Out-of-sample scoreboard" plain="How the forecasts did on days the model had not seen." cls="is-wide" aside={<Pick options={PROXIES} value={proxy} onChange={setProxy} label="Variance proxy" />}
      info={<Info label="About the scoreboard">Each model forecasts the next day's variance; the forecast is scored against a proxy for what happened: the squared return (noisy, unbiased) or the high-low range (Parkinson: less noisy, but it skips the overnight gap, so it reads low for stocks, and flat bars are left out). QLIKE = ln f + y/f, lower is better; it punishes a forecast that is too low hardest. MSE is on variance (%⁴) and is dominated by a few days. In sample: fitted on the first 60% and scored on the same days. Out of sample: refitted every {d.split.step} days on all earlier data, scored on the last 40%. The best of four is chosen after the fact, so its p-value flatters it a little.</Info>}>
      <p className="q-lead"><b className="figure num">{v.big}</b><span>{v.text}</span></p>
      <div className="q-scroll-x">
        <table className="table q-vt num qm-garch-table">
          <thead><tr><th>Model</th><th>QLIKE in sample</th><th>QLIKE out of sample</th><th>MSE in sample</th><th>MSE out of sample</th><th>QLIKE vs EWMA</th><th>p vs EWMA</th><th>p vs 21 days</th></tr></thead>
          <tbody>
            {d.score_models.map((k) => {
              const r = rows[k]
              return (
                <tr key={k} className={r.oos.qlike === bestOos ? 'qm-garch-best' : undefined}>
                  <th scope="row">{d.labels[k]}</th>
                  <td>{fmtNum(r.is.qlike, 3)}</td><td>{fmtNum(r.oos.qlike, 3)}</td>
                  <td>{fmtNum(r.is.mse, 2)}</td><td>{fmtNum(r.oos.mse, 2)}</td>
                  <td>{k === 'ewma' ? '—' : fmtSigned(r.oos.qlike - rows.ewma.oos.qlike, 3)}</td>
                  <td className={r.dm_ewma !== null && r.dm_ewma < 0.05 ? 'qm-garch-reject' : undefined}>{k === 'ewma' ? '—' : p3(r.dm_ewma)}</td>
                  <td className={r.dm_roll !== null && r.dm_roll < 0.05 ? 'qm-garch-reject' : undefined}>{k === 'roll' ? '—' : p3(r.dm_roll)}</td>
                </tr>)
            })}
          </tbody>
        </table>
      </div>
      <p className="qm-garch-flag num">{d.split.n_is.toLocaleString('en-US')} days in sample, {d.split.n_oos.toLocaleString('en-US')} out of sample from {day(d.split.cut_date)} ({d.split.refits} refits). Bold: the lowest out-of-sample QLIKE, and p below 0.05.</p>
    </Panel>
  )
}

function VarPanel({ d, m }: { d: Garch; m: Fit }) {
  const lines: Line[] = [
    { key: 'r', label: 'Return', cls: 'is-ink', pts: pts(d.oos_dates, d.oos_returns) },
    { key: 'v95', label: 'VaR 95%', cls: 'is-s2', pts: pts(d.oos_dates, m.var_line['95']) },
    { key: 'v99', label: 'VaR 99%', cls: 'is-s3', pts: pts(d.oos_dates, m.var_line['99']) },
  ]
  const oos99 = m.var_tests['99'].oos
  return (
    <Panel title="Value at Risk and its backtest" plain="The expected worst-day loss, and how often it was beaten." cls="is-wide" aside={`${m.label}, out of sample`}
      info={<Info label="About the VaR backtest">One-day VaR: the loss the model says is exceeded on 5% (or 1%) of days, mean plus volatility times the quantile of the shock distribution. A breach is a return below the line. Kupiec: are there as many breaches as promised? Independence: do breaches avoid coming in runs? Christoffersen's conditional coverage tests both at once. Bold p below 0.05 means the line is wrong. The line for each day uses only data up to the day before and the latest refit; the chart shows the out-of-sample days, returns are log returns in %.</Info>}>
      <LineChart lines={lines} h={240} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label={`${d.name}: daily returns with the 95% and 99% VaR lines`}
        idle={<>Last {d.oos_dates.length} out-of-sample days · 99% line breached {oos99.breaches ?? '—'} times of {fmtNum(oos99.n, 0)} (about {fmtNum(oos99.expected, 0)} expected)</>}
        tip={(x, ys) => <>{day(x)} · return <b>{fmtSigned(ys[0], 2)}%</b> · line 95% {fmtSigned(ys[1], 2)}% · 99% {fmtSigned(ys[2], 2)}%</>} />
      <Key items={[['is-ink', 'Daily return, %'], ['is-s2', '95% VaR line'], ['is-s3', '99% VaR line']]} />
      <div className="q-scroll-x">
        <table className="table q-vt num qm-garch-table">
          <thead><tr><th>Line</th><th>Days</th><th>Breaches</th><th>Expected</th><th>Kupiec p</th><th>Independence p</th><th>Christoffersen p</th></tr></thead>
          <tbody>
            {(['95', '99'] as const).flatMap((lv) => (['is', 'oos'] as const).map((sg) => {
              const t = m.var_tests[lv][sg]
              const cell = (p: N) => <td className={p !== null && p < 0.05 ? 'qm-garch-reject' : undefined}>{p3(p)}</td>
              return (
                <tr key={lv + sg}>
                  <th scope="row">{lv}%, {sg === 'is' ? 'in sample' : 'out of sample'}</th>
                  <td>{fmtNum(t.n, 0)}</td><td>{t.breaches ?? '—'}</td><td>{fmtNum(t.expected, 1)}</td>
                  {cell(t.kupiec_p)}{cell(t.independence_p)}{cell(t.conditional_p)}
                </tr>)
            }))}
          </tbody>
        </table>
      </div>
    </Panel>
  )
}

function DiagPanel({ m }: { m: Fit }) {
  const q = m.diag.qq
  const lines: Line[] = [
    { key: 'qq', label: 'Residuals', cls: 'is-s1', pts: q.theory.map((x, i) => [x, q.sample[i]]) },
    { key: 'fit', label: 'Perfect fit', cls: 'is-s3', pts: q.theory.map((x) => [x, x]) },
  ]
  const jb = m.diag.jb
  const rows: [string, Test][] = [['z', m.diag.lb_z['10']], ['z', m.diag.lb_z['20']], ['z²', m.diag.lb_z2['10']], ['z²', m.diag.lb_z2['20']]]
  return (
    <Panel title="Residual diagnostics" plain="What the model failed to explain. Little pattern left is good." cls="is-wide" aside="z = shock ÷ model volatility"
      info={<Info label="About the residual tests">If the model is right, z = (return − mean) ÷ model volatility is a plain random sample from the shock distribution. QQ: z against that distribution's quantiles; points on the line are a fit, a bend at the ends means the tails are off. Ljung-Box on z looks for left-over drift; on z² for left-over volatility clustering (the GARCH job). Jarque-Bera compares skew and kurtosis with the normal, so a t fit can fail it and still be the right shape. Bold p below 0.05 means structure is left.</Info>}>
      <div className="qm-garch-split">
        <div>
          <LineChart lines={lines} h={220} {...xAxis(lines)} xFmt={(x) => fmtNum(x, 1)} yFmt={(y) => fmtNum(y, 0)}
            label="Quantile-quantile plot of the standardised residuals against the fitted shock distribution"
            idle={<>Skew {fmtNum(m.diag.skew, 2)} · excess kurtosis {fmtNum(m.diag.excess_kurtosis, 2)}</>}
            tip={(x, ys) => <>Theory {fmtNum(x, 2)} · residuals <b>{fmtNum(ys[0], 2)}</b></>} />
          <Key items={[['is-s1', 'Standardised residuals'], ['is-s3', 'Perfect fit']]} />
        </div>
        <div className="q-scroll-x">
          <table className="table q-vt num qm-garch-table">
            <thead><tr><th>Ljung-Box on</th><th>Lags</th><th>Q</th><th>p</th></tr></thead>
            <tbody>
              {rows.map(([name, t]) => (
                <tr key={name + t.lags}><th scope="row">{name}</th><td>{t.lags}</td><td>{fmtNum(t.q, 1)}</td>
                  <td className={t.p !== null && t.p < 0.05 ? 'qm-garch-reject' : undefined}>{p3(t.p)}</td></tr>))}
            </tbody>
          </table>
          <dl className="q-facts num">
            <div><dt>Jarque-Bera</dt><dd className={jb.p !== null && jb.p < 0.05 ? 'qm-garch-reject' : undefined}>{fmtNum(jb.stat, 1)}<span>p {p3(jb.p)}</span></dd></div>
            <div><dt>Skew</dt><dd>{fmtNum(jb.skew, 2)}</dd></div>
            <div><dt>Excess kurtosis</dt><dd>{fmtNum(jb.excess_kurtosis, 2)}</dd></div>
          </dl>
        </div>
      </div>
    </Panel>
  )
}

function TablePanel({ d }: { d: Garch }) {
  const cell = (m: Fit, k: string, dec = 3) => {
    const v = m.params[k]
    if (v === undefined) return <td>—</td>
    const s = m.se[k]
    return <td>{fmtNum(v, dec)}{s !== null && s !== undefined ? <small>± {fmtNum(s, dec)}</small> : m.at_bound.includes(k) ? <small>at its limit</small> : null}</td>
  }
  return (
    <Panel title="Model comparison" plain="The candidate models side by side. Lower scores fit better." cls="is-wide" aside={`fitted on all ${d.n.toLocaleString('en-US')} days, returns in %`}
      info={<Info label="About the comparison">Maximum likelihood on the whole history. ± is one standard error from the inverse numerical Hessian (classical, not robust to a wrong shock distribution); none where a parameter sits on its limit. AIC and BIC (lower is better; BIC charges more per parameter) compare the four fits on the same data: they say which description fits best, not which forecasts best. μ is the mean return per day and ω is in %² per day. Persistence is α + β (+ γ/2 for GJR).</Info>}>
      <div className="q-scroll-x">
        <table className="table q-vt num qm-garch-table">
          <thead><tr><th>Model</th><th>Log-lik</th><th>AIC</th><th>BIC</th><th>μ</th><th>ω</th><th>α</th><th>β</th><th>γ</th><th>ν</th><th>Persistence</th></tr></thead>
          <tbody>
            {MODELS.map((k) => {
              const m = d.models[k]
              return (
                <tr key={k} className={k === d.best ? 'qm-garch-best' : undefined}>
                  <th scope="row">{m.label}</th>
                  <td>{fmtNum(m.loglik, 1)}</td><td>{fmtNum(m.aic, 1)}</td><td>{fmtNum(m.bic, 1)}</td>
                  {cell(m, 'mu')}{cell(m, 'omega')}{cell(m, 'alpha')}{cell(m, 'beta')}{cell(m, 'gamma')}{cell(m, 'nu', 1)}
                  <td>{fmtNum(m.persistence, 4)}</td>
                </tr>)
            })}
          </tbody>
        </table>
      </div>
      <p className="qm-garch-flag num">Bold: the lowest BIC. A persistence above 0.995 means the model is at the edge of a unit root: its long-run level and half-life are not meaningful.</p>
    </Panel>
  )
}

function SurfacePanel({ d, m }: { d: Garch; m: Fit }) {
  const s = m.surface
  return (
    <Panel title="Forecast volatility through time" plain="How the forecast has changed day by day." cls="is-wide" aside="annualised %, by horizon"
      info={<Info label="About the surface">For a date in the last {d.dates.length} days, the volatility the model forecast for the next 1, 5, 10, 21, 63, 126 and 252 days. Drag to rotate. Parameters are the whole-history fit, so this describes the model, it is not a record of what was known then.</Info>}>
      <Surface3D h={360} z={s.z} cols={s.horizons.map((h) => `${h}d`)} rows={s.dates.map((t) => fmtMonth(new Date(t * 1000).toISOString().slice(0, 10)))}
        colTitle="Days ahead" rowTitle="As of" fmt={(v) => pct(v, 0)}
        label={`${d.name}: ${m.label} forecast volatility by horizon over the last ${d.dates.length} days`}
        idle="Height: forecast volatility, annualised · drag to rotate"
        tip={(r, c, v) => <>{day(s.dates[r])} · next {s.horizons[c]} days · <b>{pct(v, 1)}</b></>} />
    </Panel>
  )
}

// ── words ───────────────────────────────────────────────────────────────────

function How() {
  return (
    <div className="qm-garch-how">
      <p><b>The idea.</b> Big moves follow big moves and calm follows calm: volatility clusters, even when the direction is a coin flip. GARCH forecasts the variance of the next return as a mix of three things.</p>
      <pre className="qm-garch-eq num">{`variance(t+1) = ω + α · surprise(t)² + β · variance(t)
surprise(t)   = return(t) − μ

GJR adds    + γ · surprise(t)²   only when surprise(t) < 0`}</pre>
      <ul>
        <li><b>ω</b> is a small constant that keeps variance from ever reaching zero.</li>
        <li><b>α</b> is the reaction: how much yesterday's surprise moves tomorrow's variance.</li>
        <li><b>β</b> is the memory: how much of yesterday's variance carries over.</li>
        <li><b>γ</b> (GJR only) is the extra reaction to a fall. When it is above zero, bad news raises volatility more than good news of the same size: the leverage effect.</li>
      </ul>
      <p><b>Why α + β must stay below 1.</b> That sum is the persistence. Below 1, variance drifts back to its long-run level ω ÷ (1 − α − β), and a shock loses half its effect after ln 0.5 ÷ ln(persistence) days. At 1 there is no long-run level: every shock stays (the page marks a persistence above 0.995 as unreliable). For GJR the sum is α + β + γ/2, because a fall is half of all shocks.</p>
      <p><b>What the t distribution adds.</b> Daily returns have fatter tails than a bell curve. The Student-t shock has one extra number, ν (degrees of freedom): the smaller it is, the fatter the tails, and a large ν is the normal curve. It stops a few extreme days from distorting α and β, and it sets the tails of the VaR line. Forecasts of volatility change little; VaR changes more.</p>
      <p><b>How it is fitted.</b> Maximum likelihood: choose μ, ω, α, β (γ, ν) that make the observed returns most probable. Out of sample, the model is refitted as time passes and each day's forecast uses only what was known the evening before.</p>
    </div>
  )
}

function Method({ d }: { d: Garch }) {
  return (
    <div className="qm-garch-how">
      <ul>
        <li><b>Data.</b> {d.name}: daily closed bars from {d.source}, the bar of today left out while it forms. Returns are 100 × log returns. {d.symbol === 'COMEX:GC1!' ? 'Gold is the continuous front-month future: it jumps at each roll. ' : ''}{d.key === 'EURUSD' ? 'EUR/USD starts in 2010: the free source has wrong bars in 2008. ' : ''}IDX stocks have many days with an unchanged close (tick size, thin trade): the model treats them as small returns.</li>
        <li><b>Annualising.</b> √{d.ann} × daily volatility: {d.ann} {d.ann === 365 ? 'days, because crypto trades every day' : 'trading days (stocks, forex, commodities)'}.</li>
        <li><b>Fit.</b> Constrained maximum likelihood (SLSQP) on returns scaled to unit variance; ω &gt; 0, α, β ≥ 0, α + γ ≥ 0, persistence ≤ 0.9999. Standard errors from the numerical Hessian. Checked against the arch package on the same series: see the vault note.</li>
        <li><b>Out of sample.</b> First fit on the first 60% of the days, then refitted every {d.split.step} days on all earlier data (expanding window); {d.split.refits} refits here. A forecast for day t uses returns to t − 1 and the latest refit only.</li>
        <li><b>Baselines.</b> EWMA with λ = 0.94 (RiskMetrics, zero mean) and the sample variance of the last 21 returns, both with nothing to fit.</li>
        <li><b>Claims.</b> This measures volatility forecasts on the history shown. It is not a claim about direction, and a better volatility forecast is not a trading edge by itself.</li>
      </ul>
    </div>
  )
}
