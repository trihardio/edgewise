// Quant → Models → Gamma scalping: one real session of a delta-hedged long straddle through ten expiries
// (api/lab_gamma.py, quant/gamma.py). Playback, the lane and the camera are local; band and IV ask the server again.
import { useEffect, useMemo, useRef, useState, type PointerEvent } from 'react'
import { request, useQuery } from '../../api'
import { Info, More, Notice } from '../../components/ui'
import { fmtNum } from '../../lib/format'
import { BarChart, LineChart, PAD, Panel, Pick, Placeholder, Readout, extent, grow, padded, scale, useWidth, type Line } from '../charts'
import { Cloud3D, type CloudLabel, type CloudLine, type CloudPoint } from '../Cloud3D'
import { fmtDay, pct, saved } from '../format'
import './gamma.css'

interface Bank { b: number; time: string; spot: number; banked: number; exact: number }
interface Lane {
  days: number; premium: number; rebalances: number; gamma: number; decay: number; net: number; band_pnl: number; approx: number
  exact: number; error: number; costs: number; exact_after_costs: number; shares_traded: number
  field: number[]; rebal: number[]; cum: { gamma: number[]; decay: number[]; exact: number[] }; banks: Bank[]
}
interface IvSource { iv: number; source: string; note: string; of_session: boolean }
interface Session {
  symbol: string; date: string; source: string; bar_seconds: number; steps: number; stride: number; strike: number
  iv: { value: number; sourced: IvSource | null; override: boolean }; band: { key: string; value: number }
  size: { contracts: number; shares_per_leg: number }; cost: { per_share: number; note: string }
  delivered: { breakeven: number; close_to_close: number | null; parkinson: number; intraday: number }
  times: string[]; spot: number[]; lanes: Lane[]
}
interface Sessions { symbol: string; symbols: string[]; source: string; sessions: string[]; latest: string }
interface Stat { n: number; win_rate: number | null; mean: number | null; median: number | null }
interface Split { all: Stat; in_sample: Stat; out_of_sample: Stat }
interface Study {
  daily: { iv_scale: number; hold: number; first: string; last: string; split: string; one_session: Split & { move_beat_breakeven: number }; to_expiry: Split }[]
  sessions: { sessions: number; first: string; last: string; split: string; realised_beat_iv: number; source: string; lanes: ({ days: number } & Split)[] }
}

const SYMBOLS = ['NVDA', 'SPY', 'QQQ', 'AAPL', 'TSLA', 'MSFT', 'AMZN', 'META'] as const
const BANDS = [{ key: 'tight', label: 'Tight ±0.02' }, { key: 'standard', label: 'Standard ±0.05' }, { key: 'wide', label: 'Wide ±0.10' }] as const
const SPEEDS = [{ key: 1, label: '1x' }, { key: 2, label: '2x' }, { key: 4, label: '4x' }, { key: 8, label: '8x' }] as const
const SESSION_SECONDS = 30 // one session plays in 30 s at 1x
type Sym = (typeof SYMBOLS)[number]
type BandKey = (typeof BANDS)[number]['key']
const isSym = (v: unknown): v is Sym => SYMBOLS.includes(v as Sym)
const isBand = (v: unknown): v is BandKey => BANDS.some((b) => b.key === v)

/** Dollars with a true minus: $421, −$327. */
const usd = (v: number | null | undefined, d = 0) => (v === null || v === undefined || !Number.isFinite(v) ? '—' : (v < 0 ? '−$' : '$') + fmtNum(Math.abs(v), d))
const signed = (v: number, d = 0) => (v > 0 ? '+' : '') + usd(v, d)
const tone = (v: number) => (v > 0 ? 'up' : v < 0 ? 'dn' : '')
const share = (v: number | null) => (v === null ? '—' : pct(v * 100, 1))
/** A mean or median in % with its sign: +1.0%, −19.4%. */
const spct = (v: number | null) => (v === null ? '—' : (v > 0 ? '+' : '') + pct(v, 1))

export function GammaScalp() {
  const [initSym, saveSym] = saved<Sym>('gamma.symbol', 'NVDA', isSym)
  const [initBand, saveBand] = saved<BandKey>('gamma.band', 'standard', isBand)
  const [symbol, setSymbol] = useState(initSym)
  const [band, setBand] = useState(initBand)
  const [day, setDay] = useState<string | null>(null)
  const [ivDraft, setIvDraft] = useState<number | null>(null) // slider position (annual fraction); null = the sourced IV
  const [ivAsk, setIvAsk] = useState<number | null>(null) // what the server is asked for, 300 ms behind the slider
  const [laneAt, setLaneAt] = useState(8) // 30d

  useEffect(() => { const id = window.setTimeout(() => setIvAsk(ivDraft), 300); return () => window.clearTimeout(id) }, [ivDraft])

  const list = useQuery(`gamma-sessions:${symbol}`, () => request<Sessions>(`/api/lab/gamma/sessions?symbol=${symbol}`))
  const date = list.data ? (day && list.data.sessions.includes(day) ? day : list.data.latest) : null
  const ask = date && `/api/lab/gamma/session?symbol=${symbol}&date=${date}&band=${band}${ivAsk === null ? '' : `&iv=${ivAsk.toFixed(4)}`}`
  const q = useQuery(ask || null, () => request<Session>(ask as string))
  const study = useQuery('gamma-study', () => request<Study>('/api/lab/gamma/study'))
  const last = useRef<Session | undefined>(undefined) // keep the last answer on screen while a new band or IV loads
  if (q.data) last.current = q.data
  const s = q.data ?? (last.current && last.current.symbol === symbol && last.current.date === date ? last.current : undefined)

  const pickSymbol = (v: Sym) => { setSymbol(v); saveSym(v); setDay(null); setIvDraft(null) }
  const pickBand = (v: BandKey) => { setBand(v); saveBand(v) }

  const failed = !list.data && list.error ? list : !s && q.error ? q : null
  return (
    <div className="qm-gamma">
      <p className="qm-gamma-lead">
        Each rebalance locks in half of gamma times the squared move, so a 6% day pays 36 times a 1% day. The position pays
        decay at the rate implied vol sets, and the stock has to move more than that rate for the scalps to win.
        <Info label="What the measured history says"><StudyNote q={study.data} failed={study.error?.message} /></Info>
      </p>
      <div className="qm-gamma-ctrl">
        <Pick options={SYMBOLS.map((k) => ({ key: k, label: k }))} value={symbol} onChange={pickSymbol} label="Stock" />
        <label>Session
          <select className="input" value={date ?? ''} disabled={!list.data} onChange={(e) => { setDay(e.target.value); setIvDraft(null) }}>
            {(list.data?.sessions ?? []).map((d) => <option key={d} value={d}>{fmtDay(d)}</option>)}
          </select>
        </label>
        <Pick options={BANDS} value={band} onChange={pickBand} label="Rebalance band, delta per straddle" />
        {/* also without a session: when no implied vol source answers, the slider can still set one */}
        {(s || q.error || ivDraft !== null) && <IvSlider s={s} draft={ivDraft} onDraft={setIvDraft} />}
      </div>
      {failed ? (
        <Notice title="This session did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={failed.refresh}>Try again</button>}>
          {failed.error!.message}
        </Notice>
      ) : !s ? (
        <><div className="tiles">{Array.from({ length: 6 }, (_, i) => <div key={i} className="tile"><Placeholder blocks={[24]} /></div>)}</div>
          <div className="qm-gamma-grid"><section className="panel q-panel"><Placeholder blocks={[160, 160, 64]} /></section>
            <div className="qm-gamma-side">{Array.from({ length: 4 }, (_, i) => <section key={i} className="panel q-panel"><Placeholder /></section>)}</div></div></>
      ) : (<>
        {!q.data && q.error && (
          <Notice title={`The new setting did not load; these figures are for ${pct(s.iv.value * 100, 1)} IV and a band of ±${s.band.value.toFixed(2)}`}
            action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>)}
        <Body key={`${s.symbol}|${s.date}`} s={s} laneAt={laneAt} setLaneAt={setLaneAt} loading={q.loading} />
      </>)}
    </div>
  )
}

function IvSlider({ s, draft, onDraft }: { s: Session | undefined; draft: number | null; onDraft: (v: number | null) => void }) {
  const src = s?.iv.sourced
  const v = draft ?? s?.iv.value ?? 0.5
  return (
    <div className="qm-gamma-iv">
      <label>IV
        <input type="range" min={5} max={150} step={0.1} value={+(v * 100).toFixed(1)} aria-valuetext={pct(v * 100, 1)}
          onChange={(e) => onDraft(+e.target.value / 100)} />
      </label>
      <b className="num">{pct(v * 100, 1)}</b>
      {src && (draft !== null && Math.abs(draft - src.iv) > 1e-6
        ? <button type="button" className="btn btn-quiet btn-sm" onClick={() => onDraft(null)}>Back to {pct(src.iv * 100, 1)}</button>
        : <small title={src.note}>{src.source}{src.of_session ? '' : ', today’s, not that session’s'}</small>)}
    </div>
  )
}

function Body({ s, laneAt, setLaneAt, loading }: { s: Session; laneAt: number; setLaneAt: (i: number) => void; loading: boolean }) {
  const m = s.lanes[0].field.length // buckets; points run 0..m
  const [cursor, setCursor] = useState(m)
  const [playing, setPlaying] = useState(false)
  const [speed, setSpeed] = useState<1 | 2 | 4 | 8>(1)
  const [orbit, setOrbit] = useState(false)
  const [view, setView] = useState(0) // bumping it remounts the cloud at its home camera

  useEffect(() => {
    if (!playing) return
    let raf = 0, prev = performance.now()
    const tick = (now: number) => {
      const dt = (now - prev) / 1000
      prev = now
      setCursor((c) => Math.min(m, c + (m / SESSION_SECONDS) * speed * dt))
      raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [playing, speed, m])
  useEffect(() => { if (playing && cursor >= m) setPlaying(false) }, [playing, cursor, m])

  const at = Math.floor(cursor)
  const lane = s.lanes[laneAt]
  const step = s.bar_seconds * s.stride
  const stepWord = step % 60 === 0 ? `${step / 60} min` : `${step} s`
  const play = () => { if (!playing && cursor >= m) setCursor(0); setPlaying(!playing) }
  return (
    <>
      <div className="tiles" aria-busy={loading}>
        <div className="tile"><span>Rebalances, {lane.days}d lane</span><b className="num">{lane.rebalances}</b><small className="num">{fmtNum(lane.shares_traded, 0)} shares traded</small></div>
        <div className="tile"><span>Gamma P&amp;L, ½ΓΔS²</span><b className="num up">{usd(lane.gamma)}</b><small className="num">summed over {s.steps} steps</small></div>
        <div className="tile"><span>Decay, ΘΔt</span><b className="num dn">{usd(lane.decay)}</b><small className="num">premium {usd(lane.premium)}</small></div>
        <div className="tile"><span>Net, gamma less decay</span><b className={`num ${tone(lane.net)}`}>{signed(lane.net)}</b><small className="num">band left open {signed(lane.band_pnl)}</small></div>
        <div className="tile"><span>Exact, full repricing</span><b className={`num ${tone(lane.exact)}`}>{signed(lane.exact)}</b><small className="num">approximation off by {usd(lane.error, 2)}</small></div>
        <div className="tile"><span>After hedge costs</span><b className={`num ${tone(lane.exact_after_costs)}`}>{signed(lane.exact_after_costs)}</b><small className="num">costs {usd(lane.costs)} at {usd(s.cost.per_share, 3)}/share</small></div>
      </div>
      <div className="qm-gamma-grid">
        <Panel title="Gamma field: one session through ten expiries" plain="A simulated trading day, showing how fast an option’s sensitivity changes." cls="qm-gamma-field"
          info={<Info label="How this is built"><Method s={s} /></Info>}
          aside={<>
            <button type="button" className="btn btn-quiet btn-sm" aria-pressed={orbit} onClick={() => setOrbit(!orbit)}>Orbit</button>
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => setView(view + 1)}>Reset view</button>
          </>}>
          <Field key={view} s={s} upto={at} orbit={orbit} stepWord={stepWord} />
          <div className="qm-gamma-play">
            <button type="button" className="btn btn-quiet btn-sm" onClick={play}>{playing ? 'Pause' : cursor >= m ? 'Replay' : 'Play'}</button>
            <input type="range" min={0} max={m} step={1} value={at} aria-label="Playback" aria-valuetext={s.times[at]}
              onChange={(e) => { setPlaying(false); setCursor(+e.target.value) }} />
            <span className="num qm-gamma-clock">{s.times[at]}</span>
            <Pick options={SPEEDS} value={speed} onChange={(v) => setSpeed(v)} label="Playback speed" />
          </div>
        </Panel>
        <div className="qm-gamma-side">
          <Panel title="Gamma P&L vs decay" plain="What price swings earn against what the option loses as time passes." aside={<LanePick s={s} at={laneAt} onPick={setLaneAt} />}>
            <PnlChart s={s} lane={lane} upto={at} />
          </Panel>
          <Panel title="Spot" plain="The simulated price and each point where the position was rebalanced.">
            <SpotChart s={s} upto={at} />
          </Panel>
          <Panel title="Banked per rebalance" plain="The gain locked in at each rebalance." aside={<span className="mute">{lane.days}d lane, log $</span>}>
            <BankChart s={s} lane={lane} upto={at} />
          </Panel>
          <Panel title="Breakeven move per day vs move delivered" plain="How far the price had to move to pay for the option, and how far it did.">
            <MoveChart s={s} />
          </Panel>
        </div>
      </div>
      <More label="Every lane">
        <table className="table">
          <thead><tr><th>Lane</th><th className="r">Rebalances</th><th className="r">Premium</th><th className="r">Gamma P&amp;L</th><th className="r">Decay</th>
            <th className="r">Net</th><th className="r">Band left open</th><th className="r">Exact</th><th className="r">Error</th><th className="r">Costs</th><th className="r">After costs</th></tr></thead>
          <tbody>{s.lanes.map((l, i) => (
            <tr key={l.days} aria-selected={i === laneAt} onClick={() => setLaneAt(i)}>
              <td>{l.days}d</td><td className="r num">{l.rebalances}</td><td className="r num">{usd(l.premium)}</td><td className="r num up">{usd(l.gamma)}</td>
              <td className="r num dn">{usd(l.decay)}</td><td className={`r num ${tone(l.net)}`}>{signed(l.net)}</td><td className="r num">{signed(l.band_pnl)}</td>
              <td className={`r num ${tone(l.exact)}`}>{signed(l.exact)}</td><td className="r num">{usd(l.error, 2)}</td><td className="r num">{usd(l.costs)}</td>
              <td className={`r num ${tone(l.exact_after_costs)}`}>{signed(l.exact_after_costs)}</td>
            </tr>))}</tbody>
        </table>
      </More>
    </>
  )
}

function LanePick({ s, at, onPick }: { s: Session; at: number; onPick: (i: number) => void }) {
  return (
    <select className="input qm-gamma-lane" aria-label="Expiry lane" value={at} onChange={(e) => onPick(+e.target.value)}>
      {s.lanes.map((l, i) => <option key={l.days} value={i}>{l.days}d lane</option>)}
    </select>
  )
}

/** Lanes on x, time on y, log gamma P&L per step on z; rebalances drawn large; the spot path runs behind the last lane. */
function Field({ s, upto, orbit, stepWord }: { s: Session; upto: number; orbit: boolean; stepWord: string }) {
  const m = s.lanes[0].field.length
  const all = useMemo(() => {
    const z = (g: number) => Math.log10(Math.max(g, 0.01)) // a step that did not move sits on the $0.01 floor
    const zs = s.lanes.flatMap((l) => l.field.map(z))
    const [lo, hi] = extent(zs)
    const pts: (CloudPoint & { lane: number; b: number; g: number; reb: boolean })[] = []
    for (let b = 0; b < m; b++) s.lanes.forEach((l, li) => { // time first: playback only appends, so a hovered index stays put
      const g = l.field[b], reb = l.rebal[b] === 1
      pts.push({ x: li, y: b + 1, z: z(g), t: (z(g) - lo) / (hi - lo || 1), r: reb ? 4.4 : 1.7, lane: li, b, g, reb })
    })
    const [s0, s1] = extent(s.spot)
    const back = s.lanes.length - 0.2
    const spotZ = (v: number) => lo + (v - s0) / (s1 - s0 || 1) * (hi - lo)
    const labels: CloudLabel[] = [
      ...s.lanes.map((l, li) => ({ at: [li, -m * 0.05, lo] as [number, number, number], text: `${l.days}d` })),
      { at: [-0.9, 0, lo], text: s.times[0].slice(0, 5) }, { at: [-0.9, m, lo], text: s.times[m].slice(0, 5) },
      { at: [back, m, hi], text: '' }, // pins the cube to the whole session while it plays
    ]
    return { pts, back, spotZ, labels }
  }, [s, m])
  const pts = useMemo(() => all.pts.filter((p) => p.b < upto), [all, upto])
  const lines = useMemo<CloudLine[]>(() => [{
    color: '--text-2', width: 1.5,
    pts: s.spot.slice(0, upto + 1).map((v, i) => [all.back, i, all.spotZ(v)] as [number, number, number]),
  }], [s, all, upto])
  const labels = useMemo(() => [...all.labels, ...(upto > 0 ? [{ at: [all.back, 0, all.spotZ(s.spot[0])] as [number, number, number], text: 'spot' }] : [])], [all, s, upto])
  const iv = pct(s.iv.value * 100, 1)
  return (
    <Cloud3D points={pts} lines={lines} labels={labels} titles={['expiry lane', 'time', 'gamma P&L per step, log $']} h={430} orbit={orbit}
      label={`Gamma P&L per step for ten expiry lanes through the ${fmtDay(s.date)} session`}
      idle={<>{s.symbol} {fmtDay(s.date)} · {s.steps} steps of {stepWord} · 10 lanes 1d to 45d · struck at {usd(s.strike, 2)} · IV {iv}</>}
      tip={(i) => { const p = pts[i]; if (!p) return null; return <><b>{s.lanes[p.lane].days}d</b> {s.times[p.b + 1]} · gamma {usd(p.g, 2)}{p.reb ? ' · rebalanced' : ''}</> }} />
  )
}

function PnlChart({ s, lane, upto }: { s: Session; lane: Lane; upto: number }) {
  const m = lane.field.length
  const pts = (a: number[]) => a.slice(0, upto + 1).map((v, i) => [i, v] as [number, number])
  const lines: Line[] = [
    { key: 'g', label: 'Gamma', cls: 'qm-gamma-up', pts: pts(lane.cum.gamma) },
    { key: 'd', label: 'Decay', cls: 'qm-gamma-dn', pts: pts(lane.cum.decay) },
    { key: 'e', label: 'Exact', cls: 'is-ink', pts: pts(lane.cum.exact) },
  ]
  return (
    <LineChart lines={lines} h={150} xDomain={[0, m]} xTicks={[0.1, 0.5, 0.9].map((f) => Math.round(f * m))} xFmt={(x) => s.times[Math.round(x)].slice(0, 5)}
      yFmt={(y) => usd(y)} label={`Running gamma P&L, decay and repriced P&L of the ${lane.days}d lane`}
      idle={<><span className="up">gamma {usd(lane.cum.gamma[upto])}</span> · <span className="dn">decay {usd(lane.cum.decay[upto])}</span> · exact {signed(lane.cum.exact[upto])}</>}
      tip={(x, ys) => <>{s.times[Math.round(x)].slice(0, 5)} · gamma {usd(ys[0])} · decay {usd(ys[1])} · exact {ys[2] === null ? '—' : signed(ys[2])}</>} />
  )
}

function SpotChart({ s, upto }: { s: Session; upto: number }) {
  const m = s.spot.length - 1
  const lines: Line[] = [
    { key: 'k', label: 'Strike', cls: 'is-s3', pts: [[0, s.strike], [m, s.strike]] },
    { key: 's', label: 'Spot', cls: 'is-ink', pts: s.spot.slice(0, upto + 1).map((v, i) => [i, v] as [number, number]) },
  ]
  return (
    <LineChart lines={lines} h={150} xDomain={[0, m]} xTicks={[0.1, 0.5, 0.9].map((f) => Math.round(f * m))} xFmt={(x) => s.times[Math.round(x)].slice(0, 5)}
      yFmt={(y) => fmtNum(y, 2)} zero={false} label={`${s.symbol} price through the session, with the strike`}
      idle={<>{s.times[upto].slice(0, 5)} · {usd(s.spot[upto], 2)} · strike {usd(s.strike, 2)}</>}
      tip={(x, ys) => <>{s.times[Math.round(x)].slice(0, 5)} · {ys[1] === null ? '—' : usd(ys[1], 2)}</>} />
  )
}

/** One dot per rebalance on a log dollar axis: what each hedge trade locked in, ½Γ × (move since the last one)². */
function BankChart({ s, lane, upto }: { s: Session; lane: Lane; upto: number }) {
  const [ref, w, bh] = useWidth()
  const h = Math.max(150, bh)
  const [hover, setHover] = useState<number | null>(null)
  const m = lane.field.length
  const ly = lane.banks.map((b) => Math.log10(Math.max(b.banked, 0.001)))
  const [y0, y1] = padded(extent(ly), 0.12)
  const x = scale(0, m, PAD.l, w - PAD.r), y = scale(y0, y1, h - PAD.b, PAD.t)
  const decades = Array.from({ length: Math.floor(y1) - Math.ceil(y0) + 1 }, (_, i) => Math.ceil(y0) + i)
  const shown = lane.banks.filter((b) => b.b <= upto)
  const total = shown.reduce((a, b) => a + b.banked, 0)
  const move = (e: PointerEvent<SVGSVGElement>) => {
    const px = e.clientX - e.currentTarget.getBoundingClientRect().left
    let best: number | null = null
    shown.forEach((b, i) => { if (best === null || Math.abs(x(b.b) - px) < Math.abs(x(shown[best].b) - px)) best = i })
    setHover(best)
  }
  const hb = hover !== null ? shown[hover] : undefined
  return (
    <>
      <Readout>{!lane.banks.length ? 'No rebalance in this session at this band.'
        : hb ? <>{hb.time.slice(0, 5)} · at {usd(hb.spot, 2)} · banked {usd(hb.banked, 2)} · repriced {signed(hb.exact, 2)}</>
        : <>{shown.length} of {lane.banks.length} rebalances · banked {usd(total)}</>}</Readout>
      <div ref={ref} className="q-plot is-grow" style={grow(150)}>
        {w > 0 && lane.banks.length > 0 && (
          <svg width={w} height={h} role="img" aria-label={`Dollars banked at each rebalance of the ${lane.days}d lane, log scale`}
            onPointerMove={move} onPointerLeave={() => setHover(null)}>
            <g className="q-axis">
              {decades.map((d) => (
                <g key={d}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(d)} y2={y(d)} />
                  <text x={w - PAD.r + 6} y={y(d)} dy="0.32em">{usd(10 ** d, d < 0 ? -d : 0)}</text></g>))}
              {[0.1, 0.5, 0.9].map((f) => { const b = Math.round(f * m); return <text key={f} x={x(b)} y={h - 6} textAnchor="middle">{s.times[b].slice(0, 5)}</text> })}
            </g>
            {shown.map((b, i) => (
              <circle key={b.b} className="qm-gamma-dot" data-on={hover === i} cx={x(b.b)} cy={y(Math.log10(Math.max(b.banked, 0.001)))} r={hover === i ? 5 : 3.5} />))}
          </svg>
        )}
      </div>
    </>
  )
}

function MoveChart({ s }: { s: Session }) {
  const d = s.delivered
  const bars = [
    { label: 'Breakeven', value: d.breakeven * 100, cls: 'is-flat' },
    // short labels: four bars share a ~270px panel; the hover line names each measure in full
    { label: 'Close', value: d.close_to_close === null ? null : d.close_to_close * 100, cls: 'qm-gamma-data' },
    { label: 'High-low', value: d.parkinson * 100, cls: 'qm-gamma-data' },
    { label: 'Steps', value: d.intraday * 100, cls: 'qm-gamma-data' },
  ]
  const words = ['IV ÷ √252, what the decay asks for', 'close to close: last close to this close, overnight gap included', 'Parkinson: from the session high and low', `scalped steps: √Σ of the ${s.steps} step moves, what the hedge saw`]
  return (
    <BarChart bars={bars} h={150} fmt={(v) => pct(v, 2)} label="Breakeven daily move against three measures of the move delivered"
      idle={<>Breakeven {pct(d.breakeven * 100, 2)} a day at IV {pct(s.iv.value * 100, 1)}</>}
      tip={(i) => <><b>{bars[i].label}</b> {bars[i].value === null ? '—' : pct(bars[i].value as number, 2)} · {words[i]}</>} />
  )
}

function Method({ s }: { s: Session }) {
  return (
    <>
      Long {s.size.contracts} at-the-money straddles ({s.size.shares_per_leg.toLocaleString('en-US')} shares a leg) struck at the session’s first
      price, a theoretical strike. Black-Scholes with r = q = 0; time in trading years (a session is 1/252, lanes are trading days to expiry
      at the open; the 1d lane expires at the close). Each step: gamma P&amp;L ½ΓΔS², decay ΘΔt, and the delta left open inside the band
      (Δ − Δ hedged)ΔS. Exact = the straddle repriced at every step plus the hedge’s P&amp;L; its gap to the three terms is the approximation
      error. The hedge rebalances when |Δ − Δ hedged| &gt; {s.band.value} per straddle; the close is a mark, not a trade. Banked = ½Γ at the
      previous rebalance × (move since)². Costs: {s.cost.note}; the option’s own bid/ask is not charged and is usually larger. The whole day’s
      decay is charged to the session and the overnight gap is never scalped. One IV for every lane; real expiries each have their own.
      Bars: {s.source}{s.stride > 1 ? `, summed in buckets of ${s.stride}` : ''}. Implied vol: {s.iv.override ? 'set on the slider' : s.iv.sourced?.source}
      {s.iv.sourced && !s.iv.sourced.of_session ? ' (today’s implied vol, not that session’s)' : ''}.
    </>
  )
}

function StudyNote({ q, failed }: { q: Study | undefined; failed?: string }) {
  if (!q) return <>{failed ? `The study did not load: ${failed}` : 'Measuring…'}</>
  const [base, , low] = q.daily
  const e = base.to_expiry, o = base.one_session, ss = q.sessions, l30 = ss.lanes.find((l) => l.days === 30)
  const p = (st: Stat) => `${share(st.win_rate)} won, mean ${spct(st.mean)}, median ${spct(st.median)} of premium`
  return (
    <>
      <b>Measured, not a promise.</b> SPY {base.first.slice(0, 4)}–{base.last.slice(0, 4)}, VIX close as the implied vol (an S&amp;P 500 proxy that
      sits above at-the-money IV by the skew). A {base.hold}-day straddle hedged at every close to expiry: {p(e.all)}
      ({e.all.n.toLocaleString('en-US')} overlapping starts); before {base.split.slice(0, 4)} {share(e.in_sample.win_rate)}, from {base.split.slice(0, 4)} on {share(e.out_of_sample.win_rate)}.
      One session at a time: {p(o.all)}; the day’s move beat IV/√252 on {share(o.move_beat_breakeven)} of days.
      Priced at 0.8 × VIX instead, the straddle to expiry won {share(low.to_expiry.all.win_rate)} (mean {spct(low.to_expiry.all.mean)}): the answer
      hangs on the implied vol paid. Intraday, {ss.sessions} SPY sessions of {ss.source} ({fmtDay(ss.first)} to {fmtDay(ss.last)}), hedged every
      step: realised beat the VIX on {share(ss.realised_beat_iv)} of them{l30 ? `; the 30d lane ${p(l30.all)}` : ''}. Few sessions: read it as a sign, not a rate.
    </>
  )
}
