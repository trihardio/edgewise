// Quant → Models → Kalman filter: a recursive denoiser. The server (src/lemma/quant/kalman.py) reads the symbol's recent bars,
// tunes the process noise Q and measurement noise R by maximum likelihood and returns the filtered history; this page continues
// it one observation at a time with kalmanmath.ts (the same equations, checked against Python to 1e-9), at most once a second.
// Crypto on Binance runs live (1 s bars). Every other symbol replays its last session as a tick stream while its market is shut.
import { useCallback, useEffect, useMemo, useReducer, useRef, useState, type PointerEvent } from 'react'
import { request, useQuery } from '../../api'
import { Select } from '../../components/Select'
import { Info, More } from '../../components/ui'
import { fmtNum, fmtPrice } from '../../lib/format'
import { useLiveTicks, type LiveTick } from '../../lib/livefeed'
import { extent, Panel, padded, PanelSkeletons, Ready, Readout, scale, ticks, useWidth } from '../charts'
import { saved } from '../format'
import { filterSeries, forecast, HORIZON, normalPdf, steadyGain, step, toPrice, toY, type KState } from './kalmanmath'
import './kalman.css'

interface Series {
  symbol: string; name: string; source: string; tf: string; step_s: number; live: boolean; last_bar: number; age_s: number
  sessions: number; session: number; p0: number; hist_n: number; t: number[]; price: number[]; y: number[]
  params: { q: number; r: number; loglik: number; n: number; at_bound: { q: boolean; r: boolean }; from: number; to: number }
  filtered: { level: number[]; trend: number[]; p00: number[]; pred: number[]; pred_var: number[]; s: number[]; v: number[]; k0: number[]; k1: number[] }
  state: { x: [number, number]; p: [number, number, number] }
}
interface SymbolRow { symbol: string; name: string; group: string }

/** What the panels draw: one entry per observation (NaN where there is no innovation yet). */
interface View { level: number[]; trend: number[]; p00: number[]; pred: number[]; predVar: number[]; s: number[]; v: number[]; k0: number[] }
interface Run { y: number[]; ts: number[]; view: View; st: KState; q: number; r: number; k1: number }

const MINUS = '−'
const sig = (v: number) => {
  if (!Number.isFinite(v)) return '—'
  const a = Math.abs(v)
  return (v < 0 ? MINUS : '') + (a === 0 ? '0' : a >= 100 ? a.toFixed(0) : a >= 1 ? a.toFixed(2) : a.toPrecision(2))
}
const stime = (ts: number, daily: boolean) => {
  const d = new Date(ts * 1000)
  return daily ? d.toISOString().slice(0, 10) : d.toLocaleTimeString('en-GB', { hour12: false })
}
const isStr = (v: unknown): v is string => typeof v === 'string'
const W_MAIN = 240 // observations on the main chart
const W_SIDE = 120 // and on the three small ones

function fromPython(s: Series): Run {
  const f = s.filtered, n = s.hist_n
  const nan = (a: number[]) => a.map((x) => (x === null ? NaN : x)) // JSON null is NaN
  const st: KState = { x0: s.state.x[0], x1: s.state.x[1], p00: s.state.p[0], p01: s.state.p[1], p11: s.state.p[2] }
  return {
    y: s.y.slice(0, n), ts: s.t.slice(0, n), q: s.params.q, r: s.params.r, st, k1: f.k1[n - 1],
    view: { level: nan(f.level), trend: nan(f.trend), p00: nan(f.p00), pred: nan(f.pred), predVar: nan(f.pred_var), s: nan(f.s), v: nan(f.v), k0: nan(f.k0) },
  }
}

function refilter(run: Run, q: number, r: number): Run {
  const f = filterSeries(run.y, q, r)
  return { ...run, q, r, st: f.state, k1: f.k1[f.k1.length - 1], view: { level: f.level, trend: f.trend, p00: f.p00, pred: f.pred, predVar: f.predVar, s: f.s, v: f.v, k0: f.k0 } }
}

function pushObs(run: Run, y: number, ts: number): void {
  const k = step(run.st, y, run.q, run.r)
  const v = run.view
  run.y.push(y); run.ts.push(ts); run.st = k.state; run.k1 = k.k1
  v.level.push(k.state.x0); v.trend.push(k.state.x1); v.p00.push(k.state.p00)
  v.pred.push(k.pred); v.predVar.push(k.predVar); v.s.push(k.s); v.v.push(k.v); v.k0.push(k.k0)
}

// ── charts ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

const PAD = { l: 8, r: 66, t: 10, b: 22 }
const poly = (pts: [number, number][]) => pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ')

function MainChart({ run, p0, symbol, daily }: { run: Run; p0: number; symbol: string; daily: boolean }) {
  const [ref, w] = useWidth()
  const [at, setAt] = useState<number | null>(null)
  const n = run.y.length, i0 = Math.max(1, n - W_MAIN), v = run.view
  const fc = forecast(run.st, run.q, run.r, HORIZON)
  const idx = Array.from({ length: n - i0 }, (_, k) => i0 + k)
  const price = (y: number) => toPrice(p0, y)
  const lo = idx.map((i) => price(v.level[i] - 2 * Math.sqrt(v.p00[i])))
  const hi = idx.map((i) => price(v.level[i] + 2 * Math.sqrt(v.p00[i])))
  const fLo = fc.mean.map((m, k) => price(m - 2 * fc.sd[k])), fHi = fc.mean.map((m, k) => price(m + 2 * fc.sd[k]))
  const [y0, y1] = padded(extent([...idx.map((i) => price(run.y[i])), ...lo, ...hi, ...fLo, ...fHi]), 0.06)
  const h = 300
  const x = scale(i0, n - 1 + HORIZON, PAD.l, Math.max(PAD.l + 1, w - PAD.r)), y = scale(y0, y1, h - PAD.b, PAD.t)
  const last = n - 1
  const move = (e: PointerEvent<SVGSVGElement>) => {
    const px = e.clientX - e.currentTarget.getBoundingClientRect().left
    const i = Math.round(i0 + ((px - PAD.l) / Math.max(1, w - PAD.l - PAD.r)) * (n - 1 + HORIZON - i0))
    setAt(i >= i0 && i <= last ? i : null)
  }
  const band = [...idx.map((i, k) => [x(i), y(hi[k])] as [number, number]), ...idx.map((i, k) => [x(i), y(lo[k])] as [number, number]).reverse()]
  const cone = [...fc.mean.map((_, k) => [x(last + 1 + k), y(fHi[k])] as [number, number]), ...fc.mean.map((_, k) => [x(last + 1 + k), y(fLo[k])] as [number, number]).reverse()]
  const fLine: [number, number][] = [[x(last), y(price(v.level[last]))], ...fc.mean.map((m, k) => [x(last + 1 + k), y(price(m))] as [number, number])]
  const xt = [0, 0.33, 0.66, 1].map((f) => Math.round(i0 + f * (last - i0)))
  const num = (val: number) => fmtPrice(symbol, val)
  return (
    <>
      <Readout>{at === null
        ? <>{n} observations, the last at {stime(run.ts[last], daily)}. Dots are the ticks, the line the filtered price, the band ±2σ, the dashed line a {HORIZON}-step forecast.</>
        : <>{stime(run.ts[at], daily)}: observed <b>{num(price(run.y[at]))}</b> · estimate <b>{num(price(v.level[at]))}</b> ± {sig(price(v.level[at] + 2 * Math.sqrt(v.p00[at])) - price(v.level[at]))}</>}</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label="Observed price, filtered estimate, plus and minus two sigma band and forecast" onPointerMove={move} onPointerLeave={() => setAt(null)}>
            <g className="q-axis">
              {ticks(y0, y1, 5).map((t) => <g key={t}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(t)} y2={y(t)} /><text x={w - PAD.r + 6} y={y(t)} dy="0.32em">{num(t)}</text></g>)}
              {xt.map((i, k) => <text key={i} x={x(i)} y={h - 6} textAnchor={k === 0 ? 'start' : 'middle'}>{stime(run.ts[i], daily)}</text>)}
            </g>
            <polygon className="qm-kalman-band" points={poly(band)} />
            <polygon className="qm-kalman-cone" points={poly(cone)} />
            {idx.map((i) => <circle key={i} className="qm-kalman-obs" cx={x(i)} cy={y(price(run.y[i]))} r={1.9} />)}
            <polyline className="qm-kalman-level" points={poly(idx.map((i) => [x(i), y(price(v.level[i]))]))} />
            <polyline className="qm-kalman-fc" points={poly(fLine)} />
            {at !== null && <line className="q-cursor" x1={x(at)} x2={x(at)} y1={PAD.t} y2={h - PAD.b} />}
          </svg>)}
      </div>
    </>
  )
}

const SIDE = { l: 8, r: 52, t: 8, b: 20 }

function Residuals({ run, p0, daily }: { run: Run; p0: number; daily: boolean }) {
  const [ref, w] = useWidth()
  const n = run.y.length, i0 = Math.max(2, n - W_SIDE), v = run.view
  const idx = Array.from({ length: n - i0 }, (_, k) => i0 + k)
  const ppb = (i: number) => toPrice(p0, v.pred[i]) / 1e4 // price per basis point at that step
  const res = idx.map((i) => v.v[i] * ppb(i)), band = idx.map((i) => 2 * Math.sqrt(v.s[i]) * ppb(i))
  const m = Math.max(1e-12, ...res.map(Math.abs), ...band) * 1.08
  const h = 160
  const x = scale(i0, n - 1, SIDE.l, Math.max(SIDE.l + 1, w - SIDE.r)), y = scale(-m, m, h - SIDE.b, SIDE.t)
  const out = res.filter((e, k) => Math.abs(e) > band[k]).length
  return (
    <>
      <Readout>Last {sig(res[res.length - 1])} ({sig(v.v[n - 1] / Math.sqrt(v.s[n - 1]))}σ). {out} of {res.length} beyond ±2σ; a well-tuned filter has about {Math.round(res.length * 0.046)}.</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label="Innovation residuals with a plus and minus two sigma band">
            <g className="q-axis">
              {ticks(-m, m, 4).map((t) => <g key={t}><line className="q-gl" x1={SIDE.l} x2={w - SIDE.r} y1={y(t)} y2={y(t)} /><text x={w - SIDE.r + 6} y={y(t)} dy="0.32em">{sig(t)}</text></g>)}
              <text x={SIDE.l} y={h - 5}>{stime(run.ts[i0], daily)}</text><text x={w - SIDE.r} y={h - 5} textAnchor="end">{stime(run.ts[n - 1], daily)}</text>
            </g>
            <polygon className="qm-kalman-band" points={poly([...idx.map((i, k) => [x(i), y(band[k])] as [number, number]), ...idx.map((i, k) => [x(i), y(-band[k])] as [number, number]).reverse()])} />
            <line className="q-zero" x1={SIDE.l} x2={w - SIDE.r} y1={y(0)} y2={y(0)} />
            {idx.map((i, k) => <line key={`s${i}`} className="qm-kalman-stem" x1={x(i)} x2={x(i)} y1={y(0)} y2={y(res[k])} />)}
            {idx.map((i, k) => <circle key={i} className={Math.abs(res[k]) > band[k] ? 'qm-kalman-out' : 'qm-kalman-res'} cx={x(i)} cy={y(res[k])} r={Math.abs(res[k]) > band[k] ? 2.6 : 1.8} />)}
          </svg>)}
      </div>
    </>
  )
}

function Predictive({ run, p0, daily }: { run: Run; p0: number; daily: boolean }) {
  const [ref, w] = useWidth()
  const n = run.y.length, i0 = Math.max(2, n - W_SIDE), v = run.view
  const idx = Array.from({ length: n - i0 }, (_, k) => i0 + k)
  const mu = idx.map((i) => toPrice(p0, v.pred[i]))
  const sd = idx.map((i) => (Math.sqrt(v.s[i]) * toPrice(p0, v.pred[i])) / 1e4)
  const obs = idx.map((i) => toPrice(p0, run.y[i]))
  const [y0, y1] = padded(extent([...obs, ...mu.map((m, k) => m - 2.5 * sd[k]), ...mu.map((m, k) => m + 2.5 * sd[k])]), 0.03)
  const h = 160, rows = 28
  const x = scale(i0, n, SIDE.l, Math.max(SIDE.l + 1, w - SIDE.r)), y = scale(y0, y1, h - SIDE.b, SIDE.t)
  const colW = Math.max(1, (w - SIDE.l - SIDE.r) / Math.max(1, idx.length))
  const peak = Math.max(...sd.map((s) => 1 / s))
  const cells: { key: string; x: number; y: number; o: number }[] = []
  idx.forEach((i, k) => {
    for (let j = 0; j < rows; j++) {
      const c = y0 + ((j + 0.5) / rows) * (y1 - y0)
      const o = (normalPdf(c, mu[k], sd[k]) / peak) ** 0.7
      if (o > 0.03) cells.push({ key: `${i}:${j}`, x: x(i), y: y(c) - (h - SIDE.b - SIDE.t) / rows / 2, o })
    }
  })
  const inside = idx.filter((_, k) => Math.abs(obs[k] - mu[k]) <= 2 * sd[k]).length
  const ch = (h - SIDE.b - SIDE.t) / rows + 0.6
  return (
    <>
      <Readout>{Math.round((100 * inside) / idx.length)}% of the last {idx.length} ticks fell inside ±2σ of what the filter expected; a calibrated one gives about 95%.</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label="Predictive distribution of the next tick at each step, as a heat column, with the observed ticks">
            <g className="q-axis">
              {ticks(y0, y1, 4).map((t) => <text key={t} x={w - SIDE.r + 6} y={y(t)} dy="0.32em">{fmtNum(t, t >= 1000 ? 0 : t >= 10 ? 1 : 3)}</text>)}
              <text x={SIDE.l} y={h - 5}>{stime(run.ts[i0], daily)}</text><text x={w - SIDE.r} y={h - 5} textAnchor="end">{stime(run.ts[n - 1], daily)}</text>
            </g>
            {cells.map((c) => <rect key={c.key} className="qm-kalman-heat" x={c.x} y={c.y} width={colW + 0.5} height={ch} fillOpacity={c.o} />)}
            {idx.map((i, k) => <circle key={i} className="qm-kalman-obs is-on" cx={x(i) + colW / 2} cy={y(obs[k])} r={1.5} />)}
          </svg>)}
      </div>
    </>
  )
}

function Sawtooth({ run, daily }: { run: Run; daily: boolean }) {
  const [ref, w] = useWidth()
  const n = run.y.length, i0 = Math.max(3, n - 60), v = run.view
  const idx = Array.from({ length: n - i0 }, (_, k) => i0 + k)
  const pts: [number, number, number][] = [[i0 - 1, v.p00[i0 - 1], 0]]
  for (const i of idx) pts.push([i, v.predVar[i], 1], [i, v.p00[i], 2]) // up on predict, back down on update
  const ss = steadyGain(run.q, run.r)
  const [y0, y1] = padded(extent([...pts.map((p) => p[1]), ss.predVar]), 0.1)
  const h = 160
  const x = scale(i0 - 1, n - 1, SIDE.l, Math.max(SIDE.l + 1, w - SIDE.r)), y = scale(y0, y1, h - SIDE.b, SIDE.t)
  return (
    <>
      <Readout>Predict raises the variance to {sig(v.predVar[n - 1])} bp², the update lowers it to {sig(v.p00[n - 1])}. Settles at {sig(ss.predVar)} before the update.</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label="Variance of the level estimate: up at each predict step, down at each update">
            <g className="q-axis">
              {ticks(y0, y1, 4).map((t) => <g key={t}><line className="q-gl" x1={SIDE.l} x2={w - SIDE.r} y1={y(t)} y2={y(t)} /><text x={w - SIDE.r + 6} y={y(t)} dy="0.32em">{sig(t)}</text></g>)}
              <text x={SIDE.l} y={h - 5}>{stime(run.ts[i0], daily)}</text><text x={w - SIDE.r} y={h - 5} textAnchor="end">{stime(run.ts[n - 1], daily)}</text>
            </g>
            <line className="q-zero" x1={SIDE.l} x2={w - SIDE.r} y1={y(ss.predVar)} y2={y(ss.predVar)} />
            <polyline className="qm-kalman-saw" points={poly(pts.map((p) => [x(p[0]), y(p[1])] as [number, number]))} />
          </svg>)}
      </div>
    </>
  )
}

// ── the page ───────────────────────────────────────────────────────────────────────────────────────────────────────────

function Runner({ s, auto, paused, onManual }: { s: Series; auto: boolean; paused: boolean; onManual: () => void }) {
  const daily = s.tf === '1d'
  const runRef = useRef<Run>(fromPython(s))
  const p0 = useRef(s.p0).current // the run is in basis points of this price; a refetch slides the window and brings another
  const [, bump] = useReducer((c: number) => c + 1, 0)
  const base = useRef({ q: s.params.q, r: s.params.r })
  const [qr, setQr] = useState({ q: s.params.q, r: s.params.r })
  const [done, setDone] = useState(false)
  const cursor = useRef(s.hist_n)
  const latest = useRef<LiveTick | null>(null)
  const since = useRef(0)
  const sRef = useRef(s) // a refetch brings new tuned values (read below) but must not restart the one-second clock
  sRef.current = s

  // auto-tune on: the server's tuned values (it re-tunes a live series once a minute); off: the sliders
  useEffect(() => { if (auto) setQr({ q: s.params.q, r: s.params.r }) }, [auto, s.params.q, s.params.r])
  useEffect(() => {
    const run = runRef.current
    if (qr.q === run.q && qr.r === run.r) return
    runRef.current = refilter(run, qr.q, qr.r)
    bump()
  }, [qr])

  const onTick = useCallback((t: LiveTick) => { latest.current = t }, [])
  const feed = useLiveTicks(s.live ? [s.symbol] : [], onTick)
  const waiting = s.live && feed.status !== 'live' && feed.status !== 'polling'

  useEffect(() => {
    if (paused || waiting) return // while the feed is down the last price is not a new observation
    const id = window.setInterval(() => {
      const run = runRef.current, s = sRef.current
      if (s.live) { // one observation per bar length, from the newest tick
        since.current += 1
        if (since.current < s.step_s || !latest.current) return
        since.current = 0
        pushObs(run, toY(p0, latest.current.price), Math.floor(latest.current.t / 1000))
        bump()
      } else if (cursor.current < s.y.length) { // replay: the next bar of the session, one a second
        pushObs(run, s.y[cursor.current], s.t[cursor.current])
        cursor.current += 1
        bump()
      } else setDone(true)
    }, 1000)
    return () => window.clearInterval(id)
  }, [paused, waiting, p0])

  const run = runRef.current
  const n = run.y.length, v = run.view, last = n - 1
  const price = (y: number) => toPrice(p0, y)
  const k = v.k0[last], z = v.v[last] / Math.sqrt(v.s[last])
  const half = price(v.level[last] + 2 * Math.sqrt(v.p00[last])) - price(v.level[last])
  const innov = price(run.y[last]) - price(v.pred[last])
  const slider = (key: 'q' | 'r') => {
    const b = Math.log10(base.current[key])
    return (
      <input type="range" className="qm-kalman-range" min={b - 3} max={b + 3} step={0.02} value={Math.log10(qr[key])} aria-label={key === 'q' ? 'Process noise Q' : 'Measurement noise R'}
        onChange={(e) => { onManual(); setQr((o) => ({ ...o, [key]: 10 ** Number(e.target.value) })) }} />
    )
  }
  return (
    <>
      <div className="tiles">
        <div className="tile"><span>Kalman gain K</span><b className="num">{Number.isFinite(k) ? k.toFixed(3) : '—'}</b>
          <small>weight on the new tick; trend gain {Number.isFinite(run.k1) ? run.k1.toFixed(3) : '—'}</small></div>
        <div className="tile"><span>Innovation</span><b className="num">{sig(innov)}</b>
          <small>observed minus predicted, {Number.isFinite(z) ? sig(z) : '—'}σ</small></div>
        <div className="tile"><span>Estimate ±2σ</span><b className="num">{fmtPrice(s.symbol, price(v.level[last]))}</b>
          <small>± {sig(half)}, the true price is 95% likely inside</small></div>
        <div className="tile"><span>Process noise Q</span><b className="num">{qr.q.toPrecision(3)}</b>
          <small>how fast level and trend drift, bp² per step</small>{slider('q')}</div>
        <div className="tile"><span>Measurement noise R</span><b className="num">{qr.r.toPrecision(3)}</b>
          <small>tick noise, σ = {Math.sqrt(qr.r).toFixed(1)} bp ({(Math.sqrt(qr.r) / 100).toFixed(3)}%)</small>{slider('r')}</div>
      </div>
      <Panel title="Kalman filter" plain="A smoothed estimate of the price’s direction that updates with each new bar."
        aside={<span className="qm-kalman-note">{done ? 'Replay finished. New series starts another.' : waiting ? 'Waiting for the first tick.' : 'recursive denoiser: estimates the true price from noisy ticks'}</span>}
        info={<Info label="About the filter">The price is modelled as a hidden level and trend plus tick noise. Each step the filter predicts where the level goes next, then corrects it by K times the surprise. Units are basis points of log price from the first price of the window, so Q and R mean the same on a coin and a stock. Q and R were fitted by maximum likelihood on the {s.params.n} observations to {stime(s.params.to, daily)}{s.live ? '' : ', before the replay, so the replay is out of sample'}. The cone is the spread of the next ticks (level uncertainty plus R), assuming bell-shaped noise; real ticks have fatter tails. Nothing here predicts direction, and it does not remove lag: a filter that sees only past ticks trails a turn, and on 1-minute and 1-second prices this one trailed more than an exponential average of equal smoothness (measured, in the vault).</Info>}>
        <MainChart run={run} p0={p0} symbol={s.symbol} daily={daily} />
      </Panel>
      <div className="qm-kalman-trio">
        <Panel title="Innovation residuals" plain="How far each new price landed from what the filter expected." aside={<span className="qm-kalman-note">observed minus predicted</span>}><Residuals run={run} p0={p0} daily={daily} /></Panel>
        <Panel title="Predictive distribution" plain="The range the filter expects for the next price." aside={<span className="qm-kalman-note">where the next tick should land</span>}><Predictive run={run} p0={p0} daily={daily} /></Panel>
        <Panel title="Variance sawtooth" plain="How sure the filter is: less between prices, more when one arrives." aside={<span className="qm-kalman-note">predict raises, update lowers</span>}><Sawtooth run={run} daily={daily} /></Panel>
      </div>
    </>
  )
}

const status = (s: Series) => {
  const day = new Date(s.t[s.hist_n] * 1000)
  if (s.live) return `Live, ${s.source}, one ${s.step_s === 1 ? 'second' : `${s.step_s / 60} minute`} step`
  if (s.tf === '1d') return `Replay of daily bars from ${day.toISOString().slice(0, 10)}, one day a second, ${s.source}`
  return `Replay of ${day.toLocaleDateString('en-GB', { weekday: 'long' })}'s session (${day.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' })}), one ${s.tf} bar a second, ${s.source}`
}

export function Kalman() {
  const [init, save] = saved<string>('kalman-symbol', 'BINANCE:BTCUSDT', isStr)
  const [symbol, setSymbol] = useState(init)
  const [session, setSession] = useState(0)
  const [nonce, setNonce] = useState(0)
  const [auto, setAuto] = useState(true)
  const [paused, setPaused] = useState(false)
  const list = useQuery('lab:kalman:symbols', () => request<SymbolRow[]>('/api/lab/kalman/symbols'))
  const q = useQuery(`lab:kalman:${symbol}:${session}:${nonce}`, () => request<Series>(`/api/lab/kalman/series?symbol=${encodeURIComponent(symbol)}&session=${session}`), auto ? 60_000 : undefined)
  const options = useMemo(() => (list.data ?? [{ symbol, name: symbol, group: '' }]).map((r) => ({ value: r.symbol, label: r.name, hint: r.symbol.split(':')[1], group: r.group || undefined })), [list.data, symbol])
  const pick = (v: string) => { setSymbol(v); save(v); setSession(0); setNonce(0); setPaused(false) }
  const again = () => {
    const sessions = q.data?.sessions ?? 0
    if (q.data && !q.data.live && sessions > 1) setSession((cur) => { let nx = cur; while (nx === cur) nx = Math.floor(Math.random() * sessions); return nx })
    else setNonce((c) => c + 1)
    setPaused(false)
  }
  return (
    <div className="qm-kalman">
      <div className="q-tools qm-kalman-tools">
        <Select aria-label="Symbol" className="q-select" value={symbol} onChange={pick} options={options} />
        <button type="button" className="btn btn-quiet btn-sm" onClick={again}>New series</button>
        <button type="button" className="btn btn-quiet btn-sm" aria-pressed={auto} onClick={() => setAuto((a) => !a)}>Auto-tune: {auto ? 'on' : 'off'}</button>
        <button type="button" className="btn btn-quiet btn-sm" aria-pressed={paused} onClick={() => setPaused((p) => !p)}>{paused ? 'Resume' : 'Pause'}</button>
        {q.data && <span className="qm-kalman-status num" data-live={q.data.live}>{status(q.data)}</span>}
      </div>
      <Ready q={q} h={800} failed={`${symbol} did not load`} fallback={<PanelSkeletons n={2} blocks={[160, 160, 80]} />}>
        {(s) => <Runner key={`${s.symbol}:${s.session}:${nonce}`} s={s} auto={auto} paused={paused} onManual={() => setAuto(false)} />}
      </Ready>
      <More label="How it works">
        <p><b>Predict.</b> The state is a level and a trend. The previous estimate is projected one step forward (level plus trend), and its variance grows by the process noise Q: the filter is less sure than it was.</p>
        <p><b>Update.</b> The new tick is compared with the prediction. The surprise, the innovation, is added to the estimate after being multiplied by the Kalman gain K = predicted variance / (predicted variance + R). A noisy source (large R) gets a small K and the estimate moves little; a fast-moving price (large Q) gets a large K and the estimate follows.</p>
        <p><b>Q and R.</b> They set the balance. Drag either slider and Auto-tune turns off; turn it on again to return to the fitted values. Because the filter only ever uses ticks up to now, it never looks ahead, but it can still lag a fast turn and overshoot after one.</p>
      </More>
    </div>
  )
}
