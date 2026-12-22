// Quant → Risk (2026-12-05, round 9): the risk measures from Rassam's slides, each on real closes of one asset.
// Value at Risk and expected shortfall with a breach count, drawdown and time under water, beta and its drift, three
// volatility estimators side by side, and the random walk's √n rule. None of it forecasts direction.
// Maths: src/edgewise/quant/risk.py. Vault notes: "Value at Risk and Expected Shortfall", "Maximum Drawdown and Time
// Under Water", "CAPM and Beta", "Volatility Estimators", "Random Walk".
import { useState, type FormEvent } from 'react'
import { api, useQuery, type QuantMeta, type QuantRisk } from '../api'
import { Select } from '../components/Select'
import { Info, More } from '../components/ui'
import { fmtNum, fmtPct, fmtSigned } from '../lib/format'
import { BarChart, LineChart, PAD, Panel, PanelSkeletons, Readout, Ready, extent, grow, padded, scale, ticks, useWidth, xAxis, type Line } from './charts'
import { fmtDay, fmtInt, pct, saved } from './format'

const isStr = (v: unknown): v is string => typeof v === 'string'
const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))
const loss = (v: number) => fmtPct(-v, 2)

// ── tiles ───────────────────────────────────────────────────────────────────

function Tiles({ r }: { r: QuantRisk }) {
  const v95 = r.var.levels.find((l) => l.level === 0.95)!, e975 = r.var.levels.find((l) => l.level === 0.975)!
  const d = r.drawdown, e = r.estimators
  return (
    <div className="q-tiles">
      <Panel title="A bad day, 1 in 20"><p className="figure num dn">{loss(v95.var_hist)}</p>
        <p className="q-tile-sub num">95% one-day VaR · a bell curve says {loss(v95.var_normal)}</p></Panel>
      <Panel title="Average of the worst 2.5%"><p className="figure num dn">{loss(e975.es_hist)}</p>
        <p className="q-tile-sub num">97.5% expected shortfall · a bell curve says {loss(e975.es_normal)}</p></Panel>
      <Panel title="Deepest fall"><p className="figure num dn">{fmtPct(d.max_dd, 1)}</p>
        <p className="q-tile-sub num">{fmtDay(d.peak)} to {fmtDay(d.trough)} · {d.recovered ? `back by ${fmtDay(d.recovered)}` : 'not recovered'}</p></Panel>
      <Panel title="Below the high now"><p className={`figure num ${d.now < 0 ? 'dn' : ''}`}>{fmtPct(d.now, 1)}</p>
        <p className="q-tile-sub num">{d.now < 0 ? `${fmtInt(d.now_sessions)} sessions since the high` : 'At a high'}</p></Panel>
      {r.beta && <Panel title={`Beta to ${r.bench.name}`}><p className="figure num">{fmtNum(r.beta.recent.beta, 2)}</p>
        <p className="q-tile-sub num">Weekly, 2 years · in its worst weeks {fmtNum(r.beta.crash.worst.beta, 2)}</p></Panel>}
      <Panel title="Volatility now (EWMA)"><p className="figure num">{pct(e.now.ewma, 1)}</p>
        <p className="q-tile-sub num">21-day window {pct(e.now.hv, 1)} · GARCH {pct(e.now.garch, 1)}</p></Panel>
    </div>
  )
}

// ── VaR ─────────────────────────────────────────────────────────────────────

function Breaches({ r }: { r: QuantRisk }) {
  const b = r.var.breaches
  const lines: Line[] = [
    { key: 'move', label: 'Daily move', cls: 'is-ink', pts: r.moves },
    { key: 'var', label: '99% VaR line', cls: 'is-s1', pts: b.series },
  ]
  return (
    <Panel title="Daily moves and the 99% VaR line" plain="Each day’s move against the line that only the worst 1 day in 100 was expected to cross." cls="is-wide"
      info={<Info label="About the VaR line">Each day's line is the 1% worst daily move of the 250 sessions before it: historical VaR, known the
        day before. A day below the line is a breach. Even bell-curve data breaks a 250-day line on about 1.3% of days, not 1%,
        because a 1% cut read off 250 days is noisy. Kupiec's test: p {fmtNum(b.kupiec_p, 3)} (below 0.05: the line is wrong too often).</Info>}>
      <p className="q-lead"><b className="figure num">{fmtInt(b.hits)} / {fmtInt(Math.round(b.expected))}</b>
        <span>days broke the line against the 1% expected, over {fmtInt(b.days)} sessions: big days come in clusters</span></p>
      <LineChart lines={lines} h={220} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label={`${r.name} daily % moves with the rolling 99% VaR line`}
        idle={<>Worst {fmtPct(r.worst_day.pct, 1)} on {fmtDay(r.worst_day.date)} · best {fmtPct(r.best_day.pct, 1)} on {fmtDay(r.best_day.date)}</>}
        tip={(x, ys) => <>{day(x)} · move <b>{fmtPct(ys[0], 2)}</b>{ys[1] !== null && <> · line {fmtPct(ys[1], 2)}</>}</>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />Daily move, % <i className="q-key is-s1" />99% VaR, the day before</p>
    </Panel>
  )
}

function VarTable({ r }: { r: QuantRisk }) {
  const v99 = r.var.levels.find((l) => l.level === 0.99)!
  return (
    <Panel title="VaR and expected shortfall" plain="How much a bad day has cost, and how much the very bad ones cost on average." info={<Info label="About VaR and ES">One day, the last {fmtInt(r.n)} daily moves to {fmtDay(r.asof)}. Historical: read off the moves. Bell curve: from their mean and σ.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(v99.es_hist / v99.var_hist, 2)}×</b>
        <span>the worst 1% days average {loss(v99.es_hist)}, beyond the 99% VaR of {loss(v99.var_hist)}</span></p>
      <table className="table q-vt num">
        <thead><tr><th scope="col">Level</th><th scope="col">VaR</th><th scope="col">bell curve</th><th scope="col">Shortfall</th><th scope="col">bell curve</th></tr></thead>
        <tbody>{r.var.levels.map((l) => (
          <tr key={l.level}><th scope="row">{fmtNum(l.level * 100, l.level === 0.975 ? 1 : 0)}%</th>
            <td className="dn" data-atm="true">{loss(l.var_hist)}</td><td>{loss(l.var_normal)}</td>
            <td className="dn" data-atm="true">{loss(l.es_hist)}</td><td>{loss(l.es_normal)}</td></tr>))}</tbody>
      </table>
      <More label="VaR, shortfall, and why the bell curve is short">
        <p>VaR is the line a loss crosses on 1 day in 20 (95%) or 1 in 100 (99%); it says nothing about how far past the line the
          loss goes. Expected shortfall is the average loss past the line, which is why Basel's market-risk rules moved to a 97.5% shortfall.
          Where the history's numbers exceed the bell curve's, the tails are fat: a stop or a size set from σ alone is too small.</p>
      </More>
    </Panel>
  )
}

// ── drawdown ────────────────────────────────────────────────────────────────

function Drawdown({ r }: { r: QuantRisk }) {
  const d = r.drawdown
  const lines: Line[] = [{ key: 'dd', label: 'Below the high', cls: 'is-s2', pts: d.series }]
  return (
    <Panel title="Drawdown and time under water" plain="How far the price sat below its earlier high, and for how long." cls={r.beta ? undefined : 'is-full'} info={<Info label="About drawdown">The fall from the highest close so far, since {fmtDay(r.since)}. Time under water runs from a high to the day it is regained.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtInt(d.longest_underwater_days)} days</b>
        <span>the longest stretch under a high; the deepest fall was {fmtPct(d.max_dd, 1)}</span></p>
      <LineChart lines={lines} h={170} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label={`${r.name} underwater curve: % below its highest close so far`}
        idle="Hover for a date" tip={(x, ys) => <>{day(x)} · <b>{fmtPct(ys[0], 1)}</b> below the high</>} />
      <dl className="q-facts num">
        {d.by_years.map((b) => <div key={b.years ?? 'all'}><dt>Deepest, {b.years ? `last ${b.years}y` : 'all history'}</dt><dd className="dn">{fmtPct(b.max_dd, 1)}</dd></div>)}
      </dl>
    </Panel>
  )
}

// ── beta ────────────────────────────────────────────────────────────────────

function Scatter({ pts, slope, alpha, h: h0, label, xName, yName }: {
  pts: [number, number][]; slope: number; alpha: number; h: number; label: string; xName: string; yName: string
}) {
  const [ref, w, bh] = useWidth()
  const h = Math.max(h0, bh)
  const [at, setAt] = useState<number | null>(null)
  const [x0, x1] = padded(extent(pts.map((p) => p[0])))
  const [y0, y1] = padded(extent(pts.map((p) => p[1])))
  const x = scale(x0, x1, PAD.l, w - PAD.r), y = scale(y0, y1, h - PAD.b, PAD.t)
  const fit = (v: number) => y(alpha + slope * v)
  return (
    <>
      <Readout>{at === null ? <>Each dot is one week · slope {fmtNum(slope, 2)}</> : <>{xName} <b>{fmtSigned(pts[at][0], 1)}%</b> · {yName} <b>{fmtSigned(pts[at][1], 1)}%</b></>}</Readout>
      <div ref={ref} className="q-plot is-grow" style={grow(h0)}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label={label} onPointerLeave={() => setAt(null)}>
            <g className="q-axis">
              {ticks(y0, y1, 5).map((v) => <g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
                <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{fmtNum(v, 0)}</text></g>)}
              {ticks(x0, x1, 5).map((v) => <text key={v} x={x(v)} y={h - 6} textAnchor="middle">{fmtNum(v, 0)}</text>)}
            </g>
            {y0 < 0 && y1 > 0 && <line className="q-zero" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />}
            {x0 < 0 && x1 > 0 && <line className="q-zero" x1={x(0)} x2={x(0)} y1={PAD.t} y2={h - PAD.b} />}
            {pts.map((p, i) => <circle key={i} className="q-pt is-s1" data-on={at === i} cx={x(p[0])} cy={y(p[1])} r={at === i ? 5 : 3.5} onPointerEnter={() => setAt(i)} />)}
            <line className="q-fit" x1={x(x0)} x2={x(x1)} y1={fit(x0)} y2={fit(x1)} />
          </svg>
        )}
      </div>
    </>
  )
}

function Beta({ r }: { r: QuantRisk }) {
  const b = r.beta!
  const c = b.crash
  return (
    <Panel title={`Beta to the ${r.bench.name}`} plain="How much this market moves when the US market moves. Each dot is one week." info={<Info label="About beta">Weekly Friday closes, last 2 years: the slope of the line is beta. Weekly because the two markets do not close at the same moment.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(b.recent.beta, 2)}</b>
        <span>a 1% week in the {r.bench.name} moved {r.name} {fmtNum(b.recent.beta, 2)}% on average · correlation {fmtNum(b.recent.corr, 2)}</span></p>
      <Scatter pts={b.points} slope={b.recent.beta} alpha={b.recent.alpha} h={200} label={`Weekly returns of ${r.name} against the ${r.bench.name}, with the beta line`}
        xName={r.bench.name} yName={r.name} />
      <dl className="q-facts num">
        <div><dt>Worst 10% of weeks</dt><dd>{fmtNum(c.worst.beta, 2)}<span className="mute">corr {fmtNum(c.worst.corr, 2)}</span></dd></div>
        <div><dt>Other weeks</dt><dd>{fmtNum(c.rest.beta, 2)}<span className="mute">corr {fmtNum(c.rest.corr, 2)}</span></dd></div>
        <div><dt>All weeks since {b.since.slice(0, 4)}</dt><dd>{fmtNum(b.full.beta, 2)}</dd></div>
      </dl>
    </Panel>
  )
}

function BetaDrift({ r }: { r: QuantRisk }) {
  const b = r.beta!
  const lines: Line[] = [{ key: 'beta', label: 'Beta, 52 weeks', cls: 'is-s1', pts: b.rolling }]
  return (
    <Panel title="Beta drifts" plain="How that link with the US market has changed over the years." info={<Info label="About rolling beta">Beta over the 52 weeks to each date. A hedge sized on one year's beta is wrong the next.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(b.rolling_range[0], 2)} to {fmtNum(b.rolling_range[1], 2)}</b>
        <span>the range of one-year beta since {b.since.slice(0, 4)}; in a crash correlations jump toward one</span></p>
      <LineChart lines={lines} h={170} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 1)} label={`${r.name} rolling 52-week beta to the ${r.bench.name}`}
        idle="Hover for a date" tip={(x, ys) => <>{day(x)} · beta <b>{fmtNum(ys[0], 2)}</b></>} />
    </Panel>
  )
}

// ── volatility estimators ───────────────────────────────────────────────────

function Estimators({ r }: { r: QuantRisk }) {
  const e = r.estimators
  const lines: Line[] = [
    { key: 'hv', label: '21-day window', cls: 'is-s3', pts: e.series.hv },
    { key: 'ewma', label: 'EWMA', cls: 'is-s1', pts: e.series.ewma },
    { key: 'garch', label: 'GARCH', cls: 'is-s2', pts: e.series.garch },
  ]
  return (
    <Panel title="Three ways to read volatility" plain="Three measures of how jumpy the price is. They react at different speeds." cls="is-full"
      info={<Info label="About the estimators">Annualised %, each a forecast for the day from returns up to the day before. Window: every one of 21 days counts the same.
        EWMA (RiskMetrics λ {e.lambda}): yesterday counts most, memory about {fmtNum(e.ewma_memory_days, 0)} days. GARCH(1,1): EWMA plus a pull to a long-run {pct(e.garch.long_run, 1)}, half of a shock gone in {fmtNum(e.garch.half_life_days, 0)} sessions.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(e.biggest_daily_fall.hv, 1)} pts</b>
        <span>the window's biggest one-day drop in 3 years, when a big day left it (EWMA {fmtNum(e.biggest_daily_fall.ewma, 1)}, GARCH {fmtNum(e.biggest_daily_fall.garch, 1)})</span></p>
      <LineChart lines={lines} h={210} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} zero={false} label={`${r.name} volatility by three estimators, 3 years`}
        idle="Hover for a date" tip={(x, ys) => <>{day(x)} · window <b>{pct(ys[0], 1)}</b> · EWMA <b>{pct(ys[1], 1)}</b> · GARCH <b>{pct(ys[2], 1)}</b></>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-s3" />21-day window <i className="q-key is-s1" />EWMA λ {e.lambda} <i className="q-key is-s2" />GARCH(1,1)</p>
    </Panel>
  )
}

// ── random walk ─────────────────────────────────────────────────────────────

function RandomWalk({ r }: { r: QuantRisk }) {
  const w = r.random_walk
  const bars = w.rows.map((x) => ({ label: `${x.n}d`, value: x.vr, cls: 'is-s1' }))
  const far = w.rows[w.rows.length - 1]
  return (
    <Panel title="The √n rule" plain="Whether moves over longer stretches add up like coin flips, or trend, or pull back." info={<Info label="About the √n rule">A coin-flip walk spreads like √n: the spread of n-day moves should be the one-day spread × √n, a ratio of 1. Above 1 moves carry on (trend), below 1 they pull back. Overlapping windows, since {fmtDay(w.since)}.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(far.vr, 2)}</b>
        <span>variance ratio over {far.n} days: {far.vr > 1.15 ? 'moves carried on more than a coin-flip walk' : far.vr < 0.85 ? 'moves pulled back more than a coin-flip walk' : 'close to a coin-flip walk'}</span></p>
      <BarChart bars={bars} h={170} fmt={(v) => fmtNum(v, 2)} label={`${r.name} variance ratio by horizon; 1 is a random walk`}
        idle="1.00 = a random walk" tip={(i) => <>{w.rows[i].n} days · spread <b>{pct(w.rows[i].measured, 1)}</b> · √n rule {pct(w.rows[i].sqrt_rule, 1)}</>} />
    </Panel>
  )
}

function Cone({ r }: { r: QuantRisk }) {
  const c = r.random_walk.cone
  const n = c.path.length
  const band = (k: number) => Array.from({ length: n }, (_, i): [number, number] => [i, k * c.sigma_then * Math.sqrt(i)])
  const lines: Line[] = [
    { key: 'path', label: r.name, cls: 'is-ink', pts: c.path },
    { key: 'p2', label: '+2σ√n', cls: 'is-s1', pts: band(2) }, { key: 'm2', label: '−2σ√n', cls: 'is-s1', pts: band(-2) },
    { key: 'p1', label: '+1σ√n', cls: 'is-s3', pts: band(1) }, { key: 'm1', label: '−1σ√n', cls: 'is-s3', pts: band(-1) },
  ]
  return (
    <Panel title="Last year against the √n cone" plain="Where the price went over the past year against the range a random path would have stayed in." cls="is-wide" info={<Info label="About the cone">The cone was drawn on {fmtDay(c.start)} from the daily σ of the year before ({pct(c.sigma_then, 2)}): 1σ√n and 2σ√n. Log %, so a fall and a rise of the same size look the same.</Info>}>
      <p className="q-lead"><b className={`figure num ${c.end < 0 ? 'dn' : 'up'}`}>{fmtPct(c.end, 1)}</b>
        <span>against a 1σ band of ±{pct(c.end_band, 1)} · outside 2σ on {pct(c.outside_2sd, 0)} of sessions (a walk: about 5%)</span></p>
      <LineChart lines={lines} h={170} {...xAxis(lines)} xFmt={(x) => `${Math.round(x)}`} yFmt={(y) => fmtNum(y, 0)} label={`${r.name} path over the last 252 sessions inside its random-walk cone`}
        idle="Sessions from the start" tip={(x, ys) => <>Session {Math.round(x)} · <b>{fmtPct(ys[0], 1)}</b> · 2σ ±{pct(ys[1], 1)}</>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />{r.name}, log % <i className="q-key is-s3" />1σ√n <i className="q-key is-s1" />2σ√n</p>
    </Panel>
  )
}

// ── page ────────────────────────────────────────────────────────────────────

function Body({ r }: { r: QuantRisk }) {
  return (
    <>
      <Tiles r={r} />
      <div className="q-grid">
        <Breaches r={r} />
        <VarTable r={r} />
        <Drawdown r={r} />
        {r.beta && <Beta r={r} />}
        {r.beta && <BetaDrift r={r} />}
        <Estimators r={r} />
        <Cone r={r} />
        <RandomWalk r={r} />
      </div>
    </>
  )
}

export function Risk({ meta }: { meta: QuantMeta }) {
  const [init, save] = saved('risk', 'IHSG', isStr)
  const [asset, setAsset] = useState(init)
  const [text, setText] = useState(init.includes(':') ? init : '')
  const q = useQuery(`q:risk:${asset}`, () => api.quant.risk(asset), 15 * 60_000)
  const pick = (k: string) => { setAsset(k); save(k) }
  const submit = (e: FormEvent) => {
    e.preventDefault()
    const v = text.trim().toUpperCase()
    if (v) pick(v.includes(':') ? v : `IDX:${v}`)
  }
  return (
    <>
      <form className="q-tools" onSubmit={submit} aria-label="Asset for the risk measures">
        <span className="q-tools-name">Risk of</span>
        <Select aria-label="Asset" className="q-select" value={asset.includes(':') ? '' : asset} onChange={pick}
          options={meta.assets.map((a) => ({ value: a.key, label: a.name, hint: a.key }))} />
        <span className="q-tools-name">or an IDX stock</span>
        <input className="input q-sym-in" aria-label="IDX stock, for example BBRI" placeholder="BBRI" value={text} onChange={(e) => setText(e.target.value)} />
        <button type="submit" className="btn btn-quiet btn-sm">Show</button>
      </form>
      <Ready q={q} h={420} failed="The risk measures could not be computed"
        fallback={<><div className="q-tiles"><PanelSkeletons n={6} blocks={[40]} /></div><div className="q-grid"><PanelSkeletons n={6} blocks={[160]} /></div></>}>
        {(r) => <Body r={r} />}
      </Ready>
    </>
  )
}
