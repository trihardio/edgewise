// Quant → Volatility: the option surface desk (VolDesk.tsx), the Cboe VIX family, what each VIX handle has meant for the S&P 500, the variance risk premium,
// the VIX / VIX3M term structure and dealer gamma exposure (GEX) by strike. Numbers come from src/edgewise/quant/vix.py
// and gex.py; the reasoning behind each panel is in the vault notes "VIX", "Gamma Exposure (GEX)" and "Itô's Lemma".
import { useState } from 'react'
import { api, useQuery, type QuantGex, type QuantVix } from '../api'
import { Info, More } from '../components/ui'
import { fmtNum, fmtSigned } from '../lib/format'
import { BarChart, LineChart, PAD, Panel, PanelSkeletons, Pick, Readout, Ready, scale, ticks, useWidth, type Line } from './charts'
import { fmtDay, pct, saved } from './format'
import { RangePanel } from './Range'
import { VolDesk } from './VolDesk'

const REFRESH = 15 * 60_000
const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))
const rate = (v: number) => `${fmtNum(v * 100, 0)}%`
const bn = (v: number | null | undefined) => (v === null || v === undefined ? '—' : `${fmtSigned(v / 1e9, 1)} bn`)

function xAxis(lines: Line[]) {
  const xs = lines.flatMap((l) => l.pts.map((p) => p[0]))
  const lo = Math.min(...xs), hi = Math.max(...xs)
  const span = hi - lo // ticks inset 10% so the first and last date labels are not cut at the panel edge
  return { xDomain: [lo, hi] as [number, number], xTicks: [0.1, 0.5, 0.9].map((f) => lo + f * span) }
}

function Regime({ v }: { v: QuantVix }) {
  const lines: Line[] = [
    { key: 'vix', label: 'VIX', cls: 'is-ink', pts: v.series.VIX },
    { key: 'vix3m', label: 'VIX3M', cls: 'is-s1', pts: v.series.VIX3M },
    { key: 'rv', label: 'S&P 500 realised 21d', cls: 'is-s3', pts: v.series.RV21 },
  ]
  const n = v.now
  return (
    <Panel title="VIX regime" plain="The market’s fear gauge for US shares. Higher means bigger swings are expected." info={<Info label="About the VIX regime">Two years of daily closes. Source: {v.source}. The 1-day moves are what options price for tomorrow. Hover the chart for a date.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(n.VIX.value, 2)}</b>
        <span>{v.handle} handle, {v.mood}</span></p>
      <LineChart lines={lines} h={220} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label="VIX, VIX3M and S&P 500 realised volatility"
        idle={<>VIX {fmtNum(n.VIX.value, 2)} on {fmtDay(n.VIX.date)}</>}
        tip={(x, ys) => <>{day(x)} · VIX <b>{fmtNum(ys[0], 1)}</b> · VIX3M <b>{fmtNum(ys[1], 1)}</b> · realised <b>{fmtNum(ys[2], 1)}</b></>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />VIX <i className="q-key is-s1" />VIX3M <i className="q-key is-s3" />S&amp;P 500 realised, last 21 sessions</p>
      <dl className="q-facts num">
        {(['VIX9D', 'VIX1D', 'VVIX', 'VXN', 'SKEW'] as const).map((k) => n[k] && (
          <div key={k}><dt>{k}</dt><dd>{fmtNum(n[k].value, 2)}<span className={n[k].change >= 0 ? 'up' : 'dn'}>{fmtSigned(n[k].change, 2)}</span></dd></div>))}
        <div><dt>Realised 21d</dt><dd>{fmtNum(v.rv21, 1)}</dd></div>
        <div><dt>1-day move, S&amp;P 500</dt><dd>±{fmtNum(v.implied_move.spx, 0)} pts<span>{pct(v.implied_move.spx_pct)}</span></dd></div>
        <div><dt>1-day move, Nasdaq 100</dt><dd>±{fmtNum(v.implied_move.ndx, 0)} pts<span>{pct(v.implied_move.ndx_pct)}</span></dd></div>
      </dl>
    </Panel>
  )
}

function Handles({ v }: { v: QuantVix }) {
  const rows = v.stats.handles
  const cur = rows.find((r) => r.handle === v.handle)
  return (
    <Panel title="What each VIX handle meant" plain="What followed, historically, when the fear gauge was at each level." info={<Info label="About the VIX handles">S&amp;P 500, next 21 sessions, since {v.stats.since.slice(0, 4)}. Bars: realised volatility that followed, annualised %.<br />Higher handles bring bigger swings both ways: the worst 5% of months deepen, yet the median month is
        better, because the VIX mean-reverts. Windows overlap, so day counts overstate independent samples.</Info>}>
      {cur && <p className="q-lead"><b className="figure num">{fmtNum(cur.rv_next, 0)}</b>
        <span>realised volatility followed the {v.handle} handle, over {fmtNum(cur.days, 0)} days</span></p>}
      <BarChart h={190} fmt={(x) => fmtNum(x, 0)} label="S&P 500 realised volatility over the next 21 sessions by VIX handle"
        bars={rows.map((r) => ({ label: r.handle, value: r.rv_next, cls: 'is-s1', mark: r.handle === v.handle ? 'Now' : undefined }))}
        idle="Hover a bar for its handle"
        tip={(i) => <>{rows[i].handle} ({rows[i].mood}) · {fmtNum(rows[i].days, 0)} days · realised <b>{fmtNum(rows[i].rv_next, 1)}</b> · VIX then moved {fmtSigned(rows[i].vix_change, 1)}</>} />
      <table className="table q-handles num">
        <thead><tr><th scope="col">Handle</th><th scope="col">Days</th><th scope="col">Median 21d</th><th scope="col">Down</th><th scope="col">Worst 5%</th></tr></thead>
        <tbody>{rows.map((r) => (
          <tr key={r.handle} aria-current={r.handle === v.handle ? 'true' : undefined}>
            <th scope="row">{r.handle}</th><td>{fmtNum(r.days, 0)}</td>
            <td className={r.ret_median >= 0 ? 'up' : 'dn'}>{fmtSigned(r.ret_median, 1)}%</td><td>{rate(r.p_down)}</td>
            <td className="dn">{fmtSigned(r.ret_p5, 1)}%</td></tr>))}</tbody>
      </table>
    </Panel>
  )
}

function Premium({ v }: { v: QuantVix }) {
  const s = v.stats
  const lines: Line[] = [{ key: 'vrp', label: 'VIX minus realised', cls: 'is-s1', pts: s.vrp_series.slice(-504) }]
  return (
    <Panel title="Variance risk premium" plain="Whether the fear gauge expected more movement than actually arrived." info={<Info label="About the premium">The VIX minus the S&amp;P 500's next 21-session realised volatility. Inside 1σ and 2σ: the share of daily moves within the VIX-implied daily range (VIX/√252) and twice it. Below zero, the market moved more than options had priced. The line ends 21 sessions ago: the realised side needs the month to finish.</Info>}>
      <p className="q-lead"><b className="figure num">{rate(s.vix_above_rv)}</b>
        <span>of days since {s.since.slice(0, 4)} the VIX priced more movement than came, by {fmtNum(s.vrp_mean, 1)} points on average</span></p>
      <LineChart lines={lines} h={190} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label="VIX minus later realised volatility"
        idle="Line ends 21 sessions ago"
        tip={(x, ys) => <>{day(x)} · premium <b>{fmtSigned(ys[0], 1)}</b> pts</>} />
      <dl className="q-facts num">
        <div><dt>Inside 1σ</dt><dd>{rate(s.inside_1sd)}<span className="mute">normal: 68%</span></dd></div>
        <div><dt>Inside 2σ</dt><dd>{rate(s.inside_2sd)}<span className="mute">normal: 95%</span></dd></div>
        <div><dt>Corr., next month</dt><dd>{fmtNum(s.corr_future_rv, 2)}</dd></div>
        <div><dt>Corr., last month</dt><dd>{fmtNum(s.corr_past_rv, 2)}</dd></div>
        <div><dt>VIX, S&amp;P same way</dt><dd>{rate(s.same_direction)}<span className="mute">of days</span></dd></div>
      </dl>
    </Panel>
  )
}

function Term({ v }: { v: QuantVix }) {
  const lines: Line[] = [{ key: 'ts', label: 'VIX / VIX3M − 1', cls: 'is-ink', pts: v.series.TERM.map(([t, r]) => [t, (r - 1) * 100]) }]
  const now = (v.term_ratio - 1) * 100
  return (
    <Panel title="Term structure" plain="Whether worry is higher for this month or for the next three." info={<Info label="About the term structure">VIX ÷ VIX3M, 2 years. {now > 0 ? 'Backwardation: 1-month fear is above 3-month, as in a sell-off.' : 'Contango: the calm, normal shape.'}</Info>}>
      <p className="q-lead"><b className={`figure num ${now > 0 ? 'dn' : ''}`}>{fmtSigned(now, 1)}%</b>
        <span>{now > 0 ? 'Backwardation' : 'Contango'} today; backwardation on {rate(v.term_backwardation_share)} of days since 2006</span></p>
      <LineChart lines={lines} h={190} {...xAxis(lines)} xFmt={day} yFmt={(y) => `${fmtNum(y, 0)}%`} label="VIX over VIX3M"
        idle="Above zero: backwardation" tip={(x, ys) => <>{day(x)} · <b>{fmtSigned(ys[0], 1)}%</b></>} />
    </Panel>
  )
}

const GEX_KEYS = [{ key: 'NDX', label: 'NDX' }, { key: 'QQQ', label: 'QQQ' }, { key: 'SPX', label: 'SPX' }] as const
type GexKey = (typeof GEX_KEYS)[number]['key']
const isGex = (x: unknown): x is GexKey => GEX_KEYS.some((g) => g.key === x)

function GexChart({ g, h }: { g: QuantGex; h: number }) {
  const [ref, w] = useWidth()
  const [at, setAt] = useState<number | null>(null)
  const ks = g.strikes.map((s) => s.k)
  const lo = Math.min(...ks), hi = Math.max(...ks)
  const nets = g.strikes.map((s) => s.call + s.put)
  // one giant strike (SPX 7000 had 4x the next) would flatten every other bar: cap the axis and label the capped bar
  const mags = nets.map(Math.abs).sort((a, b) => b - a)
  const top = Math.max(1, mags[0] > 3 * (mags[1] ?? 0) ? mags[1] * 1.5 : mags[0])
  const x = scale(lo, hi, PAD.l, w - PAD.r), y = scale(-top * 1.1, top * 1.1, h - PAD.b, PAD.t)
  const bw = Math.max(1, (w - PAD.l - PAD.r) / Math.max(1, g.strikes.length) - 1)
  const marks = [
    { v: g.spot, cls: 'is-ink', t: 'Spot' }, { v: g.zero_gamma, cls: 'is-s3', t: 'Flip' },
    { v: g.call_wall, cls: 'is-up', t: 'Call wall' }, { v: g.put_wall, cls: 'is-dn', t: 'Put wall' },
  ].filter((m) => m.v !== null && m.v >= lo && m.v <= hi) as { v: number; cls: string; t: string }[]
  const s = at === null ? null : g.strikes[at]
  return (
    <>
      <Readout>{s ? <>Strike {fmtNum(s.k, 0)} · net <b>{bn(s.call + s.put)}</b> per 1% · calls {bn(s.call)} · puts {bn(s.put)} · OI {fmtNum(s.oi_call, 0)} C / {fmtNum(s.oi_put, 0)} P</>
        : <>Net dealer gamma by strike, $ per 1% move · spot {fmtNum(g.spot, 2)}</>}</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label={`${g.name} gamma exposure by strike`} onPointerLeave={() => setAt(null)}>
            <g className="q-axis">
              {ticks(-top, top, 4).map((v) => (<g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
                <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{fmtNum(v / 1e9, 1)}</text></g>))}
              {ticks(lo, hi, 5).map((v) => <text key={v} x={x(v)} y={h - 6} textAnchor="middle">{fmtNum(v, 0)}</text>)}
            </g>
            {g.strikes.map((st, i) => {
              const raw = st.call + st.put, v = Math.max(-top * 1.08, Math.min(top * 1.08, raw))
              return (
                <g key={st.k} onPointerEnter={() => setAt(i)}>
                  <rect className="q-hit" x={x(st.k) - bw / 2 - 0.5} y={PAD.t} width={bw + 1} height={h - PAD.t - PAD.b} />
                  <rect className={`q-bar ${v >= 0 ? 'is-up' : 'is-dn'}`} data-on={at === i} x={x(st.k) - bw / 2} width={bw}
                    y={Math.min(y(v), y(0))} height={Math.max(1, Math.abs(y(v) - y(0)))} />
                  {v !== raw && <text className="q-bar-val" x={x(st.k) + bw / 2 + 4} y={raw > 0 ? y(v) + 10 : y(v) - 4} textAnchor="start">{bn(raw)} (axis capped)</text>}
                </g>
              )
            })}
            <line className="q-zero is-base" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />
            {marks.map((m, i) => (
              <g key={m.t} className={`q-gex-mark ${m.cls}`}>
                <line x1={x(m.v)} x2={x(m.v)} y1={PAD.t} y2={h - PAD.b} />
                <text className="q-bar-mark" x={x(m.v)} y={PAD.t + 10 + i * 12} textAnchor="middle">{m.t}</text>
              </g>))}
          </svg>
        )}
      </div>
    </>
  )
}

function Gex() {
  const [init, save] = saved<GexKey>('gex', 'NDX', isGex)
  const [key, setKey] = useState<GexKey>(init)
  const q = useQuery(`q:gex:${key}`, () => api.quant.gex(key), 10 * 60_000)
  return (
    <Panel title="Dealer gamma (GEX)" plain="Where option sellers’ hedging may calm or speed up price moves." cls="is-wide"
      aside={<Pick options={GEX_KEYS} value={key} onChange={(k) => { setKey(k); save(k) }} label="GEX underlying" />}>
      <Ready q={q} h={300} failed="No open interest to read">{(g) => (
        <>
          <p className="q-lead"><b className={`figure num ${g.total >= 0 ? 'up' : 'dn'}`}>{bn(g.total)}</b>
            <span>{g.total >= 0 ? 'Positive: dealers lean against moves' : 'Negative: dealers chase moves, ranges widen'}
              {g.zero_gamma ? <> · flip near {fmtNum(g.zero_gamma, 0)}, spot {g.spot >= g.zero_gamma ? 'above' : 'below'} it</> : ' · no flip within ±10% of spot'}</span></p>
          <GexChart g={g} h={260} />
          <dl className="q-facts num">
            <div><dt>Call wall</dt><dd>{fmtNum(g.call_wall, 0)}</dd></div>
            <div><dt>Put wall</dt><dd>{fmtNum(g.put_wall, 0)}</dd></div>
            <div><dt>Zero gamma</dt><dd>{fmtNum(g.zero_gamma, 0)}</dd></div>
            <div><dt>Largest OI strikes</dt><dd>{g.top_oi.slice(0, 3).map((k) => fmtNum(k, 0)).join(' · ')}</dd></div>
            <div><dt>Read</dt><dd>{new Date(g.fetched * 1000).toISOString().slice(0, 16).replace('T', ' ')} UTC<span className="mute">{g.live ? 'live' : 'saved'}</span></dd></div>
          </dl>
          <More label="Estimate: method and limits">
            <p>Open interest does not show who is long or short: GEX assumes dealers are long calls and short puts
              (SqueezeMetrics). {g.expiries} expiries out to 60 days, {fmtNum(g.contracts, 0)} contracts. Source: {g.source}.</p>
            <p>{g.total >= 0 ? 'Positive: dealer hedging leans against moves (sells rallies, buys dips).' : 'Negative: dealer hedging chases moves, which tends to widen ranges.'} Walls and flip are levels to watch, not signals: no free data exists to backtest them (historical open interest is paid).</p>
          </More>
        </>)}</Ready>
    </Panel>
  )
}

export function Volatility() {
  const q = useQuery('q:vix', api.quant.vix, REFRESH)
  return (
    <div className="q-grid">
      <RangePanel />
      <VolDesk />
      <Ready q={q} h={420} failed="The VIX family did not load" fallback={<PanelSkeletons n={4} blocks={[160, 40]} />}>{(v) => (
        <>
          <Regime v={v} />
          <Handles v={v} />
          <Premium v={v} />
          <Term v={v} />
        </>)}</Ready>
      <Gex />
    </div>
  )
}

