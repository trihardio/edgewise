// Quant · Positioning: the CFTC's weekly Commitments of Traders for one futures market. Facts only: who is long,
// who is short, how that changed in a week and where each group sits in its own history.
import { useState } from 'react'
import { api, useQuery, type CotDetail, type CotReport, type CotStats, type CotSummary, type QuantMeta } from '../api'
import { fmtSigned, tone } from '../lib/format'
import { Info, More, Skeleton } from '../components/ui'
import { LineChart, PAD, Panel, PanelSkeletons, Pick, RangeBar, Readout, Ready, padded, scale, tick, ticks, useWidth } from './charts'
import { fmtDay, fmtInt, fmtMonth, fmtSignedInt, pct, saved } from './format'

const LEAD: Record<string, string> = { legacy: 'noncomm', tff: 'lev_money', disagg: 'm_money' } // the speculative group of each report
const LINE_CLS = ['is-s1', 'is-s2', 'is-s3']
const isStr = (v: unknown): v is string => typeof v === 'string'

const third = (i: number | null) => (i === null ? '—' : i >= 200 / 3 ? 'Upper third' : i <= 100 / 3 ? 'Lower third' : 'Middle third')

/** One group's week in a sentence. States positions and changes; draws no conclusion from them. */
function sentence(g: CotStats & { label: string }, market: string): string {
  const side = g.net >= 0 ? 'long' : 'short'
  const share = g.pct_long === null ? '' : `, with ${pct(g.pct_long, 1)} of their open positions on the long side`
  let week = ''
  if (g.net_chg !== null && g.net_chg !== 0) {
    const before = g.net - g.net_chg
    week = Math.sign(before) !== Math.sign(g.net) && before !== 0
      ? ` Over the week they turned net ${side} from net ${before > 0 ? 'long' : 'short'} ${fmtInt(Math.abs(before))}.`
      : ` Over the week they ${Math.abs(g.net) > Math.abs(before) ? 'added' : 'cut'} ${fmtInt(Math.abs(g.net_chg))} contracts ${Math.abs(g.net) > Math.abs(before) ? 'to' : 'from'} that net ${side}.`
  }
  const idx = g.index_3y === null ? '' : ` Their 3-year COT index reads ${Math.round(g.index_3y)}, in the ${third(g.index_3y).toLowerCase()} of its range.`
  return `${g.label} are net ${side} ${fmtInt(Math.abs(g.net))} ${market} contracts${share}.${week}${idx}`
}

function Groups({ r }: { r: CotReport }) {
  return (
    <table className="table q-groups num">
      <thead>
        <tr>
          <th scope="col">Group</th><th scope="col" className="r">Long</th><th scope="col" className="r">Short</th><th scope="col" className="r">Net</th>
          <th scope="col" className="r">Week</th><th scope="col" className="r">% long</th><th scope="col" className="r">Net, % of OI</th>
          <th scope="col" className="r">Index 6m</th><th scope="col">Index 3y</th><th scope="col">In its 3y range</th>
        </tr>
      </thead>
      <tbody>
        {r.groups.map((g) => (
          <tr key={g.key}>
            <th scope="row"><b>{g.label}</b><span>{g.who}</span></th>
            <td className="r">{fmtInt(g.long)}</td><td className="r">{fmtInt(g.short)}</td>
            <td className={`r ${tone(g.net)}`}>{fmtSignedInt(g.net)}</td><td className={`r ${tone(g.net_chg)}`}>{fmtSignedInt(g.net_chg)}</td>
            <td className="r">{pct(g.pct_long, 1)}</td><td className="r">{pct(g.net_pct_oi, 1)}</td>
            <td className="r">{g.index_6m === null ? '—' : Math.round(g.index_6m)}</td>
            <td><span className="q-idx"><RangeBar pos={g.index_3y === null ? null : g.index_3y / 100} label={`${g.label}: 3-year COT index ${g.index_3y === null ? 'not available' : Math.round(g.index_3y)} of 100`} /><b>{g.index_3y === null ? '' : Math.round(g.index_3y)}</b></span></td>
            <td>{third(g.index_3y)}</td>
          </tr>))}
      </tbody>
    </table>
  )
}

type Mkt = CotSummary['markets'][number]

/** The week's change in net position as points of open interest. The summary gives net, net % of OI and the change in
 *  contracts, so OI = net / (net % of OI) and the change in points of OI = change × (net % of OI) / net. Null when net is 0. */
const weekPts = (m: Mkt) => (m.net_chg === null || m.net_pct_oi === null || m.net === 0 ? null : (m.net_chg * m.net_pct_oi) / m.net)
const signed = (v: number | null, d = 1) => (v === null ? '—' : fmtSigned(v, d))

/** Crowding (3-year index) across, the week's change up: one dot per market, click to open it. */
function Crowding({ ms, sel, onPick }: { ms: Mkt[]; sel: string; onPick: (k: string) => void }) {
  const [ref, w] = useWidth()
  const [at, setAt] = useState<string | null>(null)
  const h = 390
  const pts = ms.flatMap((m) => { const y = weekPts(m); return m.index_3y === null || y === null ? [] : [{ m, x: m.index_3y, y }] })
  const lim = Math.max(...pts.map((p) => Math.abs(p.y)), 0.5)
  const [y0, y1] = padded([-lim, lim], 0.12)
  const x = scale(0, 100, PAD.l, w - PAD.r), y = scale(y0, y1, h - PAD.b, PAD.t)
  const on = pts.find((p) => p.m.key === (at ?? sel))
  return (
    <>
      <Readout>{on ? <>{on.m.label} · 3-year index <b>{Math.round(on.x)}</b> · week <b className={tone(on.y)}>{signed(on.y)}</b> pts of OI</> : 'Hover a dot'}</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="group" aria-label="Each market: 3-year COT index across, the week's change in net position up" onPointerLeave={() => setAt(null)}>
            <g className="q-axis">
              {ticks(y0, y1, 4).map((v) => <g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} /><text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{v > 0 ? '+' : ''}{tick(v)}</text></g>)}
              {[0, 50, 100].map((v) => <text key={v} x={x(v)} y={h - 6} textAnchor={v === 0 ? 'start' : v === 100 ? 'end' : 'middle'}>{v === 0 ? '0 most short' : v === 100 ? '100 most long' : '50'}</text>)}
              <text x={w - PAD.r - 6} y={PAD.t + 10} textAnchor="end">High, still rising</text>
              <text x={w - PAD.r - 6} y={h - PAD.b - 6} textAnchor="end">High, falling</text>
              <text x={PAD.l + 6} y={PAD.t + 10}>Low, rising</text>
              <text x={PAD.l + 6} y={h - PAD.b - 6}>Low, still falling</text>
            </g>
            <line className="q-zero" x1={x(50)} x2={x(50)} y1={PAD.t} y2={h - PAD.b} />
            <line className="q-zero" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />
            {pts.map(({ m, x: px, y: py }) => (
              <g key={m.key} className="q-dotbtn" data-on={m.key === sel} role="button" tabIndex={0} aria-label={`${m.label}: 3-year index ${Math.round(px)}, week ${signed(py)} points of open interest`}
                onPointerEnter={() => setAt(m.key)} onFocus={() => setAt(m.key)} onBlur={() => setAt(null)} onClick={() => onPick(m.key)}
                onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onPick(m.key) } }}>
                <circle cx={x(px)} cy={y(py)} r={14} className="q-hit" />
                <circle cx={x(px)} cy={y(py)} r={m.key === sel ? 6 : 4.5} />
                <text x={x(px) + 9} y={y(py)} dy="0.32em">{m.key}</text>
              </g>))}
          </svg>
        )}
      </div>
    </>
  )
}

/** This week's change in net, sorted: the biggest buyers first, the biggest sellers last. */
function Flows({ ms, sel, onPick }: { ms: Mkt[]; sel: string; onPick: (k: string) => void }) {
  const rows = ms.flatMap((m) => { const v = weekPts(m); return v === null ? [] : [{ m, v }] }).sort((a, b) => b.v - a.v)
  const max = Math.max(...rows.map((r) => Math.abs(r.v)), 0.01)
  return (
    <ul className="q-flow">
      {rows.map(({ m, v }) => (
        <li key={m.key}>
          <button type="button" aria-pressed={m.key === sel} onClick={() => onPick(m.key)} aria-label={`${m.label}, ${signed(v)} points of open interest`}>
            <span className="q-flow-name">{m.label}</span>
            <span className="q-flow-track"><i className={v >= 0 ? 'is-up' : 'is-dn'} style={{ width: `${(Math.abs(v) / max) * 50}%` }} /></span>
            <b className={`num ${tone(v)}`}>{signed(v)}</b>
          </button>
        </li>))}
    </ul>
  )
}

/** The summary's panels: a tile per market, then the markets compared, crowding against the week's change, the week's flows. */
function Summary({ s, sel, onPick }: { s: CotSummary; sel: string; onPick: (k: string) => void }) {
  return (
    <>
      <div className="tiles q-cot-tiles" role="group" aria-label="Pick a market">
        {s.markets.map((m) => (
          <button key={m.key} type="button" className="tile" aria-pressed={m.key === sel} onClick={() => onPick(m.key)}>
            <span>{m.label}</span>
            <b className={tone(m.net_pct_oi)}>{m.net_pct_oi === null ? '—' : fmtSigned(m.net_pct_oi, 1)}</b>
            <small className="num">week {signed(weekPts(m))} pts</small>
            <span className="q-tile-range q-idx"><RangeBar pos={m.index_3y === null ? null : m.index_3y / 100} label={`${m.label}: 3-year COT index ${m.index_3y === null ? 'not available' : Math.round(m.index_3y)} of 100`} /><b>{m.index_3y === null ? '' : Math.round(m.index_3y)}</b></span>
          </button>))}
      </div>
      <Panel title="Markets compared" plain="Who is betting on a rise or a fall in each market. Pick a row to see it in detail." cls="is-c7 q-scroll-x" aside={<span className="q-src">counted {fmtDay(s.asof)} · futures only</span>}
        info={<Info label="About these columns">Large speculators' (legacy non-commercial) net position. Net % of OI is net divided by open interest. The 3-year index is 0 where they were most short in three years and 100 where they were most long.</Info>}>
        <table className="table q-econ num">
          <thead><tr><th scope="col">Market</th><th scope="col" className="r">Net</th><th scope="col" className="r">Net, % of OI</th><th scope="col" className="r">Week</th><th scope="col" className="r">% long</th><th scope="col">Index 3y</th></tr></thead>
          <tbody>
            {s.markets.map((m) => (
              <tr key={m.key} aria-selected={m.key === sel} onClick={() => onPick(m.key)}>
                <th scope="row"><button type="button" onClick={() => onPick(m.key)}>{m.label}</button></th>
                <td className={`r ${tone(m.net)}`}>{fmtSignedInt(m.net)}</td><td className={`r ${tone(m.net_pct_oi)}`}>{pct(m.net_pct_oi, 1)}</td>
                <td className={`r ${tone(m.net_chg)}`}>{fmtSignedInt(m.net_chg)}</td><td className="r">{pct(m.pct_long, 1)}</td>
                <td><span className="q-idx"><RangeBar pos={m.index_3y === null ? null : m.index_3y / 100} label={`${m.label}: 3-year COT index ${m.index_3y === null ? 'not available' : Math.round(m.index_3y)} of 100`} /><b>{m.index_3y === null ? '' : Math.round(m.index_3y)}</b></span></td>
              </tr>))}
          </tbody>
        </table>
      </Panel>
      <Panel title="Crowding against the week" plain="Markets to the right are crowded with buyers; markets higher up gained buyers this week." cls="is-c5" aside={<span className="q-src">across: 3-year index · up: week's change</span>}
        info={<Info label="About this chart">Across is where speculators sit in their own 3-year range; up is this week's change in their net position as points of open interest (derived from the net, net % of OI and change in contracts the CFTC table gives).</Info>}>
        <Crowding ms={s.markets} sel={sel} onPick={onPick} />
      </Panel>
      <Panel title="The week's flows" plain="Where large traders added or cut their bets since last week." cls="is-c4" aside={<span className="q-src">change in net, points of OI</span>}>
        <Flows ms={s.markets} sel={sel} onPick={onPick} />
      </Panel>
    </>
  )
}

function Body({ d }: { d: CotDetail }) {
  const [which, setWhich] = useState(0)
  const r = d.reports[Math.min(which, d.reports.length - 1)]
  const lead = r.groups.find((g) => g.key === LEAD[r.report]) ?? r.groups[0]
  const n = d.history.dates.length
  const xTicks = Array.from({ length: 6 }, (_, i) => Math.round((i * (n - 1)) / 5))
  return (
    <>
      <Panel title={`${d.label} · ${r.name} report`} cls="is-c8"
        aside={d.reports.length > 1 ? <Pick label="Report" value={which} onChange={setWhich} options={d.reports.map((x, i) => ({ key: i, label: x.name }))} /> : undefined}
        info={<Info label="About this chart">Legacy report, in contracts: long minus short.</Info>}>
        <p className="q-lead"><b className={`figure num ${tone(lead.net)}`}>{fmtSignedInt(lead.net)}</b>
          <span>{lead.label}' net position, in contracts · counted {fmtDay(r.asof)} · open interest {fmtInt(r.open_interest)}{' '}
          <Info label="In plain words">{sentence(lead, d.label)}</Info></span></p>
        <LineChart h={230} xDomain={[0, n - 1]} xTicks={xTicks} xFmt={(i) => fmtMonth(d.history.dates[i])} yFmt={(v) => `${Math.round(v / 1000)}k`}
          lines={d.history.series.map((s, i) => ({ key: s.key, label: s.label, cls: LINE_CLS[i], pts: s.net.map((v, k): [number, number] => [k, v]) }))}
          label={`Net positions of ${d.history.series.map((s) => s.label.toLowerCase()).join(', ')} in ${d.label} futures over ${n} weekly reports.`}
          idle={<>Net position, {n} weekly reports to {fmtDay(d.history.dates[n - 1])}</>}
          tip={(x, ys) => <>{fmtDay(d.history.dates[Math.round(x)])}{d.history.series.map((s, i) => <span key={s.key}> · {s.label} <b>{fmtSignedInt(ys[i])}</b></span>)}</>} />
        <p className="q-keyline" aria-hidden="true">{d.history.series.map((s, i) => <span key={s.key}><i className={`q-key ${LINE_CLS[i]}`} />{s.label} </span>)}</p>
      </Panel>
      <Panel title="Positioning by trader group" plain="The same market split by who holds it." cls="is-c12 q-scroll-x"
        info={<Info label="About the index">Index: 0 = most short in the window, 100 = most long.</Info>}>
        <Groups r={r} />
      </Panel>
    </>
  )
}

export function Positioning({ meta, market, onMarket }: { meta: QuantMeta; market: string | null; onMarket: (k: string) => void }) {
  const [init, save] = saved('cot.market', 'NQ', isStr)
  const want = market ?? init
  const key = meta.cot.some((m) => m.key === want) ? want : meta.cot[0].key
  const pick = (k: string) => { save(k); onMarket(k) }
  const sum = useQuery('q:cot', api.quant.cot, 60 * 60_000)
  const q = useQuery(`q:cot:${key}`, () => api.quant.cotDetail(key), 60 * 60_000)
  return (
    <div className="q-pos">
      <Ready q={sum} h={420} failed="The market list did not load"
        fallback={<><div className="q-span"><Skeleton h={92} /></div><PanelSkeletons n={3} cls="is-c4" blocks={[140, 100]} /></>}>
        {(s) => <Summary s={s} sel={key} onPick={pick} />}</Ready>
      {sum.error && !sum.data && <Pick label="Market" value={key} onChange={pick} options={meta.cot.map((m) => ({ key: m.key, label: m.label }))} />}
      <Ready q={q} h={420} fallback={<PanelSkeletons n={2} cls="is-c6" blocks={[100, 100]} />}>{(d) => <Body key={d.key} d={d} />}</Ready>
      <div className="q-foot"><More label="Source and method">
        <p>Futures only, from the CFTC's public reporting site. Positions are counted each Tuesday and published the following Friday, so this is always several days old. Net is long minus short; spread positions are left out.</p>
      </More></div>
    </div>
  )
}
