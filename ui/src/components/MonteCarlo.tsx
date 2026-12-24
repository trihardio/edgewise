// Monte Carlo tab of the Strategy Tester: the backtest's trades reshuffled 2,000 times (GET /api/backtests/{id}/monte-carlo).
// Row 1: a fan of equity paths beside the drawdown-from-peak paths, with a recap of the trades and the share of runs
// that reach each drawdown limit in config/risk.yaml. Row 2: outcome histograms and a dot cloud.
// Plain SVG: the x axis is trade number, not time, which Lightweight Charts cannot draw. Styles live in views/tests.css.
import { useLayoutEffect, useMemo, useRef, useState, type PointerEvent, type ReactNode } from 'react'
import { api, useQuery, type Backtest, type McModel, type McOpts, type MonteCarlo as MC, type Trade } from '../api'
import { fmtDate, fmtNum, fmtPct, fmtSigned } from '../lib/format'
import { Info, More, Notice, Seal, Segmented, Skeleton, Term } from './ui'

type Data = Required<MC>
const SCOPES = ['Out-of-sample', 'All trades'] as const
const MODELS = ['Bootstrap', 'Streaks', 'Scenario'] as const
const STRONG = 3 // confluences a trade needs for "strong trades only"
const FAN = 60 // sample runs drawn in the equity fan; the drawdown panel draws every path the API sends
const PAD = { l: 8, r: 52, t: 10, b: 22 } // right-hand value axis, as on the chart
const pctU = (v: number, d = 1) => fmtNum(v, d) + '%' // drawdowns: unsigned
/** Axis label: whole numbers bare, 2.5 stays 2.5 (never rounded to a wrong tick). */
const tickPct = (v: number, signed = true) => {
  const d = Number.isInteger(v) ? 0 : Number.isInteger(v * 10) ? 1 : 2
  return signed ? fmtPct(v, d) : pctU(v, d)
}

/** [min, max] by loop: spreading 60,000 path values into Math.min can overflow the call stack. */
function extent(...lists: number[][]): [number, number] {
  let lo = Infinity, hi = -Infinity
  for (const vs of lists) for (const v of vs) { if (v < lo) lo = v; if (v > hi) hi = v }
  return [lo, hi]
}

function useWidth() {
  const ref = useRef<HTMLDivElement>(null)
  const [w, setW] = useState(0)
  useLayoutEffect(() => {
    const el = ref.current
    if (!el) return
    const ro = new ResizeObserver(([e]) => setW(Math.floor(e.contentRect.width)))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  return [ref, w] as const
}

/** Round-number ticks between lo and hi. */
function ticks(lo: number, hi: number, count = 5): number[] {
  const raw = (hi - lo) / count || 1
  const mag = 10 ** Math.floor(Math.log10(raw))
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= raw)!
  const out: number[] = []
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(+v.toFixed(10))
  return out
}

function scale(d0: number, d1: number, r0: number, r1: number) {
  const k = d1 === d0 ? 0 : (r1 - r0) / (d1 - d0)
  return (v: number) => r0 + (v - d0) * k
}

function padded(lo: number, hi: number, f = 0.06): [number, number] {
  const span = hi - lo || Math.abs(hi) || 1
  return [lo - span * f, hi + span * f]
}

/** Drawdown from the running peak, in % (0 or negative). The start counts as a peak, as in the gate. */
function underwater(path: number[]): number[] {
  let peak = 1
  return path.map((v) => { const e = 1 + v / 100; if (e > peak) peak = e; return (e / peak - 1) * 100 })
}

function Fig({ title, readout, h, cls, foot, children }: {
  title: ReactNode; readout?: ReactNode; h: number; cls: string; foot?: ReactNode; children: (w: number) => ReactNode
}) {
  const [ref, w] = useWidth()
  return (
    <figure className={`mc-fig ${cls}`}>
      <figcaption>
        <span className="mc-title">{title}</span>
        <span className="mc-readout num">{readout}</span>
      </figcaption>
      <div ref={ref} className="mc-plot" style={{ height: h }}>{w > 0 && children(w)}</div>
      {foot}
    </figure>
  )
}

function YAxis({ y, values, w, fmt }: { y: (v: number) => number; values: number[]; w: number; fmt: (v: number) => string }) {
  return <g className="mc-axis">{values.map((v) => (
    <g key={v}><line className="mc-gridline" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
      <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{fmt(v)}</text></g>))}</g>
}

function TradeAxis({ x, n, w, h }: { x: (v: number) => number; n: number; w: number; h: number }) {
  return <g className="mc-axis">{ticks(0, n, 6).filter(Number.isInteger).map((t) => (
    <text key={t} x={x(t)} y={h - 6} textAnchor="middle">{t}</text>))}
    <text x={w - PAD.r + 6} y={h - 6}>Trade #</text></g>
}

const polyline = (vs: number[], x: (v: number) => number, y: (v: number) => number) =>
  vs.map((v, k) => `${x(k).toFixed(1)},${y(v).toFixed(1)}`).join(' ')

// ── 1a. equity paths ────────────────────────────────────────────────────────

function Paths({ mc }: { mc: Data }) {
  const [at, setAt] = useState<number | null>(null)
  const n = mc.bands.p50.length - 1, h = 300, b = mc.bands
  const rp = (k: number) => mc.real.path[Math.min(k, mc.real.path.length - 1)] // the real run stops at its last trade
  const fan = mc.paths.slice(0, FAN)
  const [lo, hi] = padded(...extent(b.p5, b.p95, mc.real.path, ...fan))
  const i = at ?? n
  const readout = <>{at === null ? 'End' : `Trade ${at}`} · median <b>{fmtPct(b.p50[i])}</b> · 90%: {fmtPct(b.p5[i])} to {fmtPct(b.p95[i])} · real <b className="mc-real-ink">{fmtPct(rp(i))}</b></>
  return (
    <Fig cls="mc-half" h={h} title={`Equity paths · ${fan.length} of ${mc.runs.toLocaleString()} runs`} readout={readout}>
      {(w) => {
        const x = scale(0, n, PAD.l, w - PAD.r), y = scale(lo, hi, h - PAD.b, PAD.t)
        const area = (top: number[], bot: number[]) => polyline(top, x, y) + ' ' + bot.map((v, k) => `${x(k).toFixed(1)},${y(v).toFixed(1)}`).reverse().join(' ')
        const move = (e: PointerEvent<SVGSVGElement>) => {
          const px = e.clientX - e.currentTarget.getBoundingClientRect().left
          setAt(Math.max(0, Math.min(n, Math.round((px - PAD.l) / (w - PAD.l - PAD.r) * n))))
        }
        return (
          <svg width={w} height={h} role="img" onPointerMove={move} onPointerLeave={() => setAt(null)}
            aria-label={`${mc.runs} reshuffled equity paths over ${n} trades. Median ends ${fmtPct(mc.final.p50)}, 90% end between ${fmtPct(mc.final.p5)} and ${fmtPct(mc.final.p95)}. The real trade order ends ${fmtPct(mc.real.final)}.`}>
            <YAxis y={y} values={ticks(lo, hi, 7)} w={w} fmt={(v) => tickPct(v)} />
            <line className="mc-zero" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />
            <polygon className="mc-band-90" points={area(b.p95, b.p5)} />
            <polygon className="mc-band-50" points={area(b.p75, b.p25)} />
            {fan.map((p, k) => <polyline key={k} className={`mc-path mc-c${k % 4}`} points={polyline(p, x, y)} />)}
            <polyline className="mc-median" points={polyline(b.p50, x, y)} />
            <polyline className="mc-real" points={polyline(mc.real.path, x, y)} />
            <TradeAxis x={x} n={n} w={w} h={h} />
            {at !== null && <line className="mc-cursor" x1={x(at)} x2={x(at)} y1={PAD.t} y2={h - PAD.b} />}
          </svg>
        )
      }}
    </Fig>
  )
}

// ── 1b. drawdown from peak, with the recap and the limit tiles ──────────────

/** The trades that were reshuffled, in the order they happened. */
function recap(trades: Pick<Trade, 'r'>[]) {
  const r = trades.map((t) => t.r).filter((v) => Number.isFinite(v))
  const wins = r.filter((v) => v > 0), losses = r.filter((v) => v <= 0)
  const mean = (vs: number[]) => (vs.length ? vs.reduce((a, b) => a + b, 0) / vs.length : null)
  let run = 0, streak = 0
  for (const v of r) { run = v <= 0 ? run + 1 : 0; if (run > streak) streak = run }
  const [worst, best] = extent(r)
  return { n: r.length, winRate: r.length ? (wins.length / r.length) * 100 : null, avgWin: mean(wins), avgLoss: mean(losses),
    best: r.length ? best : null, worst: r.length ? worst : null, streak }
}

function Drawdown({ mc, bt, tz }: { mc: Data; bt: McSubject; tz: string }) {
  const h = 300, n = mc.bands.p50.length - 1
  const runs = useMemo(() => mc.paths.map(underwater), [mc])
  const real = useMemo(() => underwater(mc.real.path), [mc])
  const deepest = useMemo(() => runs.reduce((k, p, j) => (Math.min(...p) < Math.min(...runs[k]) ? j : k), 0), [runs])
  const [lo] = extent(real, ...runs)
  const floor = Math.min(lo * 1.12, -0.5)
  const offScale = mc.levels.filter((l) => -l.pct < floor)
  const scoped = mc.scope === 'oos' ? bt.trades.filter((t) => bt.cut !== null && t.entry_time >= bt.cut) : bt.trades
  const trades = mc.min_score && mc.filter_available ? scoped.filter((t) => (t.score ?? 0) >= mc.min_score!) : scoped
  const rc = recap([...trades].sort((a, b) => a.entry_time - b.entry_time))
  const end = bt.period.split('→')[1]?.trim() ?? ''
  const from = mc.scope === 'oos' && bt.cut !== null ? fmtDate(bt.cut, tz) : bt.period.split('→')[0]?.trim()
  const c = bt.costs
  const sub = <p className="mc-sub">
    <span>{bt.name} · {bt.symbol} {bt.tf} · {from} → {end} · {mc.scope === 'oos' ? 'out-of-sample' : 'all trades'}</span>
    <span>fees {fmtNum(c.buy_fee_pct, 2)}% / {fmtNum(c.sell_fee_pct, 2)}% · slippage {c.slippage_ticks ? `${fmtNum(c.slippage_ticks, 0)} tick` : `${fmtNum(c.slippage_bps, 1)} bps`} · {fmtNum(mc.risk_pct, 2)}% risk per R · drawn with replacement</span>
  </p>
  const foot = <>
    {sub}
    <dl className="mc-recap num" aria-label="The reshuffled trades">
      <div><dt>Win rate</dt><dd>{rc.winRate === null ? '—' : pctU(rc.winRate, 0)}</dd></div>
      <div><dt>Avg win</dt><dd className="up">{rc.avgWin === null ? '—' : fmtSigned(rc.avgWin, 2) + 'R'}</dd></div>
      <div><dt>Avg loss</dt><dd className="dn">{rc.avgLoss === null ? '—' : fmtSigned(rc.avgLoss, 2) + 'R'}</dd></div>
      <div><dt>Best / worst</dt><dd>{rc.best === null ? '—' : `${fmtSigned(rc.best, 1)} / ${fmtSigned(rc.worst!, 1)}R`}</dd></div>
      <div><dt>Losing streak</dt><dd>{rc.streak}</dd></div>
    </dl>
    <div className="mc-tiles">
      {mc.levels.map((l) => {
        const fails = l.pct === mc.dd.limit && !mc.dd.pass // the gate's own limit
        return (
          <div key={l.label} className="mc-tile">
            <b className={`num ${fails ? 'dn' : l.hit_pct === 0 ? 'up' : ''}`}>{tickPct(+l.hit_pct.toFixed(1), false)}</b>
            <span>{l.label} · {pctU(l.pct, 0)}</span>
          </div>
        )
      })}
    </div>
    <p className="mc-tiles-note">of all {mc.runs.toLocaleString()} reshuffled runs reach each drawdown limit in <code>config/risk.yaml</code></p>
  </>
  return (
    <Fig cls="mc-half" h={h} foot={foot}
      title={`${mc.runs.toLocaleString()} reshuffles · ${mc.trades} trades · drawdown from peak`}
      readout={<>{runs.length} of {mc.runs.toLocaleString()} runs drawn · <b className="dn">deepest drawn</b>{offScale.length ? ` · limits ${offScale.map((l) => pctU(l.pct, 0)).join(', ')} below scale` : ''}</>}>
      {(w) => {
        const x = scale(0, n, PAD.l, w - PAD.r), y = scale(floor, 0, h - PAD.b, PAD.t)
        return (
          <svg width={w} height={h} role="img"
            aria-label={`Drawdown from peak for ${runs.length} reshuffled runs. ${mc.levels.map((l) => `${fmtNum(l.hit_pct, 1)}% of runs reach the ${l.label} at ${l.pct}%`).join('. ')}.`}>
            <YAxis y={y} values={ticks(floor, 0, 5)} w={w} fmt={(v) => tickPct(v)} />
            {runs.map((p, k) => <polyline key={k} className={k === deepest ? 'mc-uw is-deepest' : 'mc-uw'} points={polyline(p, x, y)} />)}
            <polyline className="mc-real" points={polyline(real, x, y)} />
            {mc.levels.filter((l) => -l.pct >= floor).map((l) => (
              <g key={l.label} className="mc-level">
                <line x1={PAD.l} x2={w - PAD.r} y1={y(-l.pct)} y2={y(-l.pct)} />
                <text x={w - PAD.r - 4} y={y(-l.pct) - 5} textAnchor="end">{l.label} {pctU(l.pct, 0)}</text>
              </g>))}
            <TradeAxis x={x} n={n} w={w} h={h} />
          </svg>
        )
      }}
    </Fig>
  )
}

// ── 2. histograms ───────────────────────────────────────────────────────────

type Marker = { v: number; label: string; cls: string }

function Histogram({ title, values, fmt, signedAxis, barCls, markers, shade, offScale, describe }: {
  title: string; signedAxis: boolean; values: number[]; fmt: (v: number) => string; barCls: (x0: number, x1: number) => string
  markers: Marker[]; shade?: [number, number]; offScale?: string; describe: string
}) {
  const [at, setAt] = useState<number | null>(null)
  const h = 210, nb = 32
  const [lo, hi] = extent(values)
  const width = (hi - lo) / nb || 1
  const counts = new Array<number>(nb).fill(0)
  for (const v of values) counts[Math.min(nb - 1, Math.floor((v - lo) / width))]++
  const top = extent(counts)[1]
  const share = (c: number) => fmtNum(c / values.length * 100, 1) + '%'
  const readout = at === null ? offScale
    : <>{fmt(lo + at * width)} to {fmt(lo + (at + 1) * width)} · <b>{counts[at]}</b> runs ({share(counts[at])})</>
  const shown = markers.filter((m) => m.v >= lo && m.v <= hi)
  return (
    <Fig cls="mc-third" title={title} h={h} readout={readout}>
      {(w) => {
        const x = scale(lo, hi, PAD.l, w - PAD.r), y = scale(0, top, h - PAD.b, PAD.t + 12 * shown.length + 4)
        const bw = (w - PAD.l - PAD.r) / nb
        return (
          <svg width={w} height={h} role="img" aria-label={describe} onPointerLeave={() => setAt(null)}>
            {shade && <rect className="mc-shade" x={x(shade[0])} width={Math.max(0, x(shade[1]) - x(shade[0]))} y={PAD.t} height={h - PAD.b - PAD.t} />}
            {counts.map((c, k) => (
              <rect key={k} className={`mc-bar ${barCls(lo + k * width, lo + (k + 1) * width)}`} data-on={at === k}
                x={PAD.l + k * bw + 0.5} width={Math.max(1, bw - 1)} y={y(c)} height={h - PAD.b - y(c)}
                onPointerEnter={() => setAt(k)} />))}
            <line className="mc-zero" x1={PAD.l} x2={w - PAD.r} y1={h - PAD.b} y2={h - PAD.b} />
            {shown.map((m, k) => (
              <g key={m.label} className={m.cls}>
                <line x1={x(m.v)} x2={x(m.v)} y1={PAD.t + 10 + k * 12} y2={h - PAD.b} />
                <text x={x(m.v)} y={PAD.t + 4 + k * 12} textAnchor="middle">{m.label}</text>
              </g>))}
            <g className="mc-axis">{ticks(lo, hi, 4).map((t) => <text key={t} x={x(t)} y={h - 6} textAnchor="middle">{tickPct(t, signedAxis)}</text>)}
              <text x={w - PAD.r + 6} y={y(top)} dy="0.32em">{top}</text><text x={w - PAD.r + 6} y={h - PAD.b}>0</text></g>
          </svg>
        )
      }}
    </Fig>
  )
}

// ── 3. return vs drawdown cloud ─────────────────────────────────────────────

function Cloud({ mc }: { mc: Data }) {
  const h = 210, pts = mc.points
  const finals = pts.map((p) => p[0]), dds = pts.map((p) => p[1])
  const [x0, x1] = padded(0, extent(dds, [mc.real.dd])[1], 0.04)
  const [y0, y1] = padded(...extent(finals))
  const over = dds.filter((d) => d >= mc.dd.limit).length
  return (
    <Fig cls="mc-third" title="Return vs drawdown, one dot per run" h={h}
      readout={<>{over ? <b className="dn">{over} runs at or past the limit</b> : 'No run reached the drawdown limit'}</>}>
      {(w) => {
        const x = scale(Math.max(0, x0), x1, PAD.l, w - PAD.r), y = scale(y0, y1, h - PAD.b, PAD.t)
        return (
          <svg width={w} height={h} role="img"
            aria-label={`${pts.length} runs: final return against max drawdown. ${over} runs reach the ${pctU(mc.dd.limit, 0)} drawdown limit. The real trade order is ringed.`}>
            <YAxis y={y} values={ticks(y0, y1, 4)} w={w} fmt={(v) => tickPct(v)} />
            <line className="mc-zero" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />
            {mc.dd.limit <= x1 && <line className="mc-limit" x1={x(mc.dd.limit)} x2={x(mc.dd.limit)} y1={PAD.t} y2={h - PAD.b} />}
            <g>{pts.map(([f, d], k) => (
              <circle key={k} className={d >= mc.dd.limit ? 'mc-dot is-over' : f < 0 ? 'mc-dot is-down' : `mc-dot mc-c${k % 4}`}
                cx={x(d)} cy={y(f)} r={1.9} />))}</g>
            <circle className="mc-real-dot" cx={x(mc.real.dd)} cy={y(mc.real.final)} r={5} />
            <g className="mc-axis">{ticks(Math.max(0, x0), x1, 4).map((t) => <text key={t} x={x(t)} y={h - 6} textAnchor="middle">{tickPct(t, false)}</text>)}
              <text x={w - PAD.r + 6} y={h - 6}>max DD</text></g>
          </svg>
        )
      }}
    </Fig>
  )
}

// ── the tab ─────────────────────────────────────────────────────────────────

function Figures({ mc }: { mc: Data }) {
  const cells: [string, ReactNode, string?][] = [
    ['95th-pct drawdown', <><Seal on={mc.dd.pass} />{pctU(mc.dd.p95)} <span className="mute">/ {pctU(mc.dd.limit, 0)} limit</span></>],
    ['Median drawdown', pctU(mc.dd.p50)],
    ['Ends below start', pctU(mc.p_loss_pct), mc.p_loss_pct > 0 ? 'dn' : ''],
    ['Median return', fmtPct(mc.final.p50), mc.final.p50 >= 0 ? 'up' : 'dn'],
    ['90% of runs end', `${fmtPct(mc.final.p5, 1)} to ${fmtPct(mc.final.p95, 1)}`],
  ]
  return (
    <section className="tests-strip mc-strip" aria-label="Monte Carlo figures">
      <dl>{cells.map(([k, v, cls]) => <div key={k}><dt>{k}</dt><dd className={`num ${cls ?? ''}`}>{v}</dd></div>)}</dl>
      <span className="sr-only">{mc.dd.pass ? 'Monte Carlo drawdown gate passed.' : 'Monte Carlo drawdown gate failed.'}</span>
    </section>
  )
}

/** What the Monte Carlo reads from a result: a single backtest, or a stocks batch shaped like one (its pooled trades;
 * `cut` is the earliest out-of-sample entry and in-sample trades sit before it). */
export type McSubject = Pick<Backtest, 'id' | 'ran_at' | 'name' | 'symbol' | 'tf' | 'period' | 'cut' | 'costs'> & {
  trades: (Pick<Trade, 'r' | 'entry_time'> & { score?: number | null })[]
}

/** One short line per uncertain input of the scenario model, in plain words. */
function Inputs({ mc }: { mc: Data }) {
  const i = mc.inputs
  if (!i?.win_rate || !i.trades || !i.cost) return null
  const { win_rate: w, trades: t, cost: c } = i
  return <>
    <p className="mc-note mute"><b>Win rate</b> is not known exactly: each run draws one between {fmtNum(w.p5, 0)}% and {fmtNum(w.p95, 0)}% (Beta distribution, from the {w.a - 1} wins and {w.b - 1} losses seen).</p>
    <p className="mc-note mute"><b>Number of trades</b> is not fixed: each run has {fmtNum(t.p5, 0)} to {fmtNum(t.p95, 0)} trades instead of exactly {t.mean} (Poisson distribution); a run that has fewer stays flat after its last trade.</p>
    <p className="mc-note mute"><b>Costs</b> may be higher than assumed: each run draws fees and slippage between 1x and 2x today's (triangular, most likely 1x){c.applied ? <>, which takes up to {fmtNum(c.cost_r, 2)}R off every trade</> : <>; this run did not save the cost per trade, so it is not applied</>}. It can only make results worse.</p>
    <p className="mc-note mute"><b>Each trade</b> is a win or a loss by that win rate, its size copied at random from this strategy's own winning or losing trades. Trades are treated as independent: streaks and market regimes are not modelled. Ranges show uncertainty, they are not tuned to look better.</p>
  </>
}

export function MonteCarlo({ bt, tz, load }: { bt: McSubject; tz: string; load?: (o: McOpts) => Promise<MC> }) {
  const [scope, setScope] = useState<(typeof SCOPES)[number]>('Out-of-sample')
  const [mod, setMod] = useState<(typeof MODELS)[number]>('Bootstrap')
  const [strong, setStrong] = useState(false)
  const [seed, setSeed] = useState<number | undefined>(undefined) // undefined: the gate's fixed seed
  const s = scope === 'Out-of-sample' ? 'oos' : 'all'
  const model: McModel = mod === 'Scenario' ? 'scenario' : mod === 'Streaks' ? 'block' : 'bootstrap'
  const opts: McOpts = { scope: s, model, minScore: strong ? STRONG : 0, seed }
  const q = useQuery<MC>(`mc:${bt.id}:${bt.ran_at}:${s}:${model}:${opts.minScore}:${seed ?? 'gate'}`, () => (load ? load(opts) : api.monteCarlo(bt.id, opts)))
  const mc = q.data
  const filtered = !!mc && !!mc.min_score && !!mc.filter_available
  let body: ReactNode
  if (q.error && !mc) body = <Notice title="Monte Carlo did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
  else if (!mc) body = <div className="tests-skel"><Skeleton h={56} /><Skeleton h={300} /><Skeleton h={210} /></div>
  else if (!mc.runs && filtered) body = <Notice title={mc.trades_kept ? `Only ${mc.trades_kept} trade matched ${STRONG} or more confluences` : `No trade matched ${STRONG} or more confluences`}>{mc.trades_total} {mc.trades_total === 1 ? 'trade was' : 'trades were'} tested; a Monte Carlo needs at least 2 that qualify. Turn off "Strong trades only" to see them all.</Notice>
  else if (!mc.runs) body = <Notice title="Too few trades to reshuffle">This set has {mc.trades} {mc.trades === 1 ? 'trade' : 'trades'}; a Monte Carlo needs at least 2. Try All trades, or a longer test.</Notice>
  else {
    const m = mc as Data
    const scen = m.model === 'scenario'
    body = <>
      <Figures mc={m} />
      <div className="mc-grid">
        <Paths mc={m} />
        <Drawdown mc={m} bt={bt} tz={tz} />
        <Histogram title="Final return" values={m.points.map((p) => p[0])} fmt={(v) => fmtPct(v, 1)} signedAxis
          barCls={(a, b) => ((a + b) / 2 >= 0 ? 'is-up' : 'is-down')} shade={[m.final.p5, m.final.p95]}
          markers={[{ v: m.final.p50, label: 'median', cls: 'mc-mark' }, { v: m.real.final, label: 'real', cls: 'mc-mark is-real' }]}
          describe={`Histogram of final return across ${m.runs} runs. The shaded band holds the middle 90%, from ${fmtPct(m.final.p5)} to ${fmtPct(m.final.p95)}.`} />
        <Histogram title="Max drawdown" values={m.points.map((p) => p[1])} fmt={(v) => pctU(v)} signedAxis={false}
          barCls={(a) => (a >= m.dd.limit ? 'is-over' : a >= m.dd.p95 ? 'is-tail' : '')}
          markers={[{ v: m.dd.p95, label: '95th', cls: 'mc-mark' }, { v: m.real.dd, label: 'real', cls: 'mc-mark is-real' },
            { v: m.dd.limit, label: 'limit', cls: 'mc-mark is-limit' }]}
          offScale={extent(m.points.map((p) => p[1]))[1] < m.dd.limit ? `Limit ${pctU(m.dd.limit, 0)}: no run reached it` : undefined}
          describe={`Histogram of max drawdown across ${m.runs} runs. 95th percentile ${pctU(m.dd.p95)} against a ${pctU(m.dd.limit, 0)} limit.`} />
        <Cloud mc={m} />
      </div>
      {m.independence && <p className="mc-note mute"><b>Are trades independent?</b> {m.independence.note}{!m.independence.independent && m.model !== 'block' ? ' Switch to Streaks.' : ''}
        <Info label="Independence test details">Ljung-Box p {fmtNum(m.independence.lb.p, 3)} over {m.independence.lb.lags} lags. Tails: excess kurtosis {fmtNum(m.independence.jb.excess_kurtosis, 1)}, skew {fmtNum(m.independence.jb.skew, 2)}{m.independence.jb.excess_kurtosis > 3 ? ': a few outsized trades carry the result' : ''}.</Info></p>}
      <More label="How this was run">
      <p className="mc-note mute">
        {m.runs.toLocaleString()} {scen ? 'simulated futures' : 'reshuffles'} of the {m.trades}{s === 'oos' ? ' out-of-sample' : ''} trades{scen ? '' : m.model === 'block' ? ', drawn in blocks with replacement' : ', drawn with replacement'},
        risking {fmtNum(m.risk_pct, 2)}% per 1R and compounding{m.risk_from ? <> (risk from <code>{m.risk_from}</code>)</> : <>; the strategy file could not be read, so 1% is assumed</>}.
        {!scen && seed === undefined && !filtered && ' Same method and seed as the Monte Carlo gate.'}{seed !== undefined && ` Random seed ${m.seed}.`} The real trade order had a deeper drawdown than {fmtNum(m.real.dd_rank_pct, 0)}% of runs
        {m.real.dd_rank_pct >= 80 ? ', so it was an unlucky sequence' : m.real.dd_rank_pct <= 20 ? ', so it was a lucky sequence: expect worse' : ''}.
        Position caps are ignored here, so drawdowns may read slightly high.{mc.synthetic && <b> Synthetic data.</b>}
      </p>
      {m.model === 'block' && <p className="mc-note mute"><b>Streaks kept:</b> trades are copied in runs of {m.inputs?.block} in their real order instead of one at a time, so winning and losing streaks survive the reshuffle.</p>}
      {scen && <Inputs mc={m} />}
      </More>
    </>
  }
  const kept = filtered && mc!.runs ? <p className="mc-note mute">Strong trades only: kept {mc!.trades_kept} of {mc!.trades_total} trades ({STRONG}+ confluences matched at entry).{mc!.filter_note ? ' ' + mc!.filter_note : ''}</p> : null
  const hint = mc && mc.filter_available === false ? mc.filter_note ?? undefined : undefined
  return (
    <div className="mc">
      <p className="plain mc-plain"><Term k="montecarlo">Monte Carlo</Term> shuffles the trades many times, to show how differently the same results could have gone.</p>
      <div className="mc-bar-top">
        <div className="mc-ctl">
          <Segmented options={SCOPES} value={scope} onChange={setScope} label="Trades to reshuffle" />
          <Segmented options={MODELS} value={mod} onChange={setMod} label="Simulation model" />
          <label className="mc-toggle" title={hint}>
            <input type="checkbox" checked={strong} disabled={!!hint} onChange={(e) => setStrong(e.target.checked)} />
            Strong trades only ({STRONG}+ confluences)
          </label>
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setSeed(Math.floor(Math.random() * 2 ** 31))}>Re-run</button>
        </div>
        <span className="mc-legend mute" aria-hidden="true">
          <i className="mc-key is-real" />Real order <i className="mc-key is-median" />Median <i className="mc-key is-band" />5–95% <i className="mc-key is-paths" />Sample runs
        </span>
      </div>
      {hint && <p className="mc-note mute">{hint}</p>}
      <div className="mc-body arrive-fade" key={mc ? 'data' : 'wait'}>{body}</div>
      {kept}
    </div>
  )
}
