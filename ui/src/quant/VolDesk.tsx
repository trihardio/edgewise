// Quant → Volatility: the option surface as an options desk shows it. Five views of one surface (3D, table, term
// structure, skew, forwards) on either strike axis: Sigma (standard deviations from the forward, so every expiry
// shares one scale) or Strike (% of spot). Numbers come from src/edgewise/quant/vol.py: Deribit for BTC and ETH,
// Yahoo for the Nasdaq 100. Not built: local volatility, dividends and option prices (no free source for the last two).
import { useCallback, useState } from 'react'
import { api, useQuery, type QuantVol } from '../api'
import { Info } from '../components/ui'
import { fmtNum, fmtSigned } from '../lib/format'
import { LineChart, Panel, Pick, Ready, ticks, type Line } from './charts'
import { fmtDay, pct, saved } from './format'
import { Surface3D } from './Surface3D'

const ASSETS = [{ key: 'NDX', label: 'NDX' }, { key: 'BTC', label: 'BTC' }, { key: 'ETH', label: 'ETH' }] as const
const VIEWS = [{ key: 'surface', label: '3D surface' }, { key: 'table', label: 'Vol table' }, { key: 'term', label: 'Term' },
  { key: 'skew', label: 'Skew' }, { key: 'fwd', label: 'Forwards' }] as const
const AXES = [{ key: 'sigma', label: 'Sigma' }, { key: 'strike', label: 'Strike' }] as const
type Asset = (typeof ASSETS)[number]['key']
type View = (typeof VIEWS)[number]['key']
type Axis = (typeof AXES)[number]['key']
const oneOf = <T extends string>(list: readonly { key: T }[]) => (v: unknown): v is T => list.some((o) => o.key === v)
const RAMP = ['--up', '--ind-2', '--down'] // low volatility green, high red
const INKS = ['is-ink', 'is-s1', 'is-s2', 'is-s3']

/** Evenly spaced points along a line, so the chart's crosshair finds a value between two expiries or strikes. */
export function dense(pts: [number, number][], n = 80): [number, number][] {
  if (pts.length < 2) return pts
  const out: [number, number][] = [], x0 = pts[0][0], x1 = pts[pts.length - 1][0]
  for (let i = 0, j = 0; i <= n; i++) {
    const x = x0 + (x1 - x0) * i / n
    while (j < pts.length - 2 && pts[j + 1][0] < x) j++
    const [ax, ay] = pts[j], [bx, by] = pts[j + 1]
    out.push([x, ay + (by - ay) * (bx === ax ? 0 : (x - ax) / (bx - ax))])
  }
  return out
}

function Desk({ v, view, axis, flat }: { v: QuantVol; view: View; axis: Axis; flat: boolean }) {
  const fmt = useCallback((x: number) => pct(x, 0), [])
  const sig = axis === 'sigma'
  const cols = sig ? v.sigma : v.moneyness
  const colText = (x: number) => (sig ? fmtSigned(x, 2) : `${Math.round(x * 100)}%`)
  const colName = sig ? 'standard deviations from the forward' : '% of spot'
  const z = v.expiries.map((e) => (sig ? e.sig : e.iv))
  const at = (target: number) => cols.reduce((b, x, i) => (Math.abs(x - target) < Math.abs(cols[b] - target) ? i : b), 0)
  const [putI, atmI, callI] = sig ? [at(-1), at(0), at(1)] : [at(0.9), at(1), at(1.1)]

  if (view === 'surface') return (
    <Surface3D h={520} walls flat={flat} ramp={RAMP} colStep={sig ? 4 : undefined} z={z} cols={cols.map(colText)} rows={v.expiries.map((e) => fmtDay(e.date))}
      colTitle={sig ? 'Sigma' : 'Strike, % of spot'} rowTitle="Term" fmt={fmt}
      label={`Implied volatility of ${v.name} options by strike (${colName}) and expiry, ${v.expiries.length} expiries from ${fmtDay(v.expiries[0].date)} to ${fmtDay(v.expiries[v.expiries.length - 1].date)}.`}
      idle="Drag to rotate · double-click to reset"
      tip={(r, c, iv) => <>{fmtDay(v.expiries[r].date)} ({v.expiries[r].dte} days) · {colText(cols[c])} {sig ? 'sd' : 'of spot'} · <b>{pct(iv, 1)}</b></>} />
  )

  if (view === 'table') return (
    <div className="q-scroll-x">
      <table className="table q-vt num">
        <thead><tr><th scope="col">Expiry</th><th scope="col">Days</th>
          {cols.map((x, i) => <th key={x} scope="col" data-atm={i === atmI}>{colText(x)}</th>)}</tr></thead>
        <tbody>{v.expiries.map((e, r) => (
          <tr key={e.date}><th scope="row">{fmtDay(e.date)}</th><td>{e.dte}</td>
            {z[r].map((iv, i) => <td key={cols[i]} data-atm={i === atmI} className={iv === null ? 'is-empty' : undefined}>{iv === null ? '·' : fmtNum(iv, 1)}</td>)}</tr>))}</tbody>
      </table>
    </div>
  )

  if (view === 'fwd') return (
    <table className="table q-vt num">
      <thead><tr><th scope="col">Expiry</th><th scope="col">Days</th><th scope="col">Forward</th><th scope="col">vs spot</th><th scope="col">Carry a year</th></tr></thead>
      <tbody>{v.expiries.map((e) => (
        <tr key={e.date}><th scope="row">{fmtDay(e.date)}</th><td>{e.dte}</td><td>{fmtNum(e.fwd, 2)}</td>
          <td>{fmtSigned((e.fwd / v.spot - 1) * 100, 2)}%</td><td>{fmtSigned(Math.log(e.fwd / v.spot) / e.t * 100, 2)}%</td></tr>))}</tbody>
    </table>
  )

  const line = (key: string, label: string, cls: string, pts: [number, number][]): Line => ({ key, label, cls, pts: dense(pts) })
  if (view === 'term') {
    const col = (i: number) => v.expiries.flatMap((e, r) => (z[r][i] === null ? [] : [[e.dte, z[r][i] as number] as [number, number]]))
    const names = sig ? ['−1 sd (puts)', 'At the money', '+1 sd (calls)'] : ['90% strike', 'At the money', '110% strike']
    const lines = [line('put', names[0], 'is-s1', col(putI)), line('atm', names[1], 'is-ink', col(atmI)), line('call', names[2], 'is-s2', col(callI))]
    const lo = v.expiries[0].dte, hi = v.expiries[v.expiries.length - 1].dte
    return (
      <>
        <LineChart lines={lines} h={320} xDomain={[lo, hi]} xTicks={ticks(lo, hi, 6).filter((d) => d > lo && d < hi)} xFmt={(d) => `${fmtNum(d, 0)}d`} yFmt={(y) => fmtNum(y, 0)}
          zero={false} label={`Implied volatility of ${v.name} by days to expiry`} idle="Implied volatility by days to expiry"
          tip={(x, ys) => <>{fmtNum(x, 0)} days · {names[0]} <b>{pct(ys[0], 1)}</b> · {names[1]} <b>{pct(ys[1], 1)}</b> · {names[2]} <b>{pct(ys[2], 1)}</b></>} />
        <p className="q-keyline" aria-hidden="true"><i className="q-key is-s1" />{names[0]} <i className="q-key is-ink" />{names[1]} <i className="q-key is-s2" />{names[2]}</p>
      </>
    )
  }

  // skew: one smile per expiry, for up to four expiries spread across the listed terms
  const chosen = [...new Set([7, 30, 90, 180].map((d) => v.expiries.reduce((b, e, i) => (Math.abs(e.dte - d) < Math.abs(v.expiries[b].dte - d) ? i : b), 0)))]
  const xOf = (x: number) => (sig ? x : x * 100)
  const lines = chosen.map((r, n) => line(String(r), `${v.expiries[r].dte}d`, INKS[n],
    cols.flatMap((x, i) => (z[r][i] === null ? [] : [[xOf(x), z[r][i] as number] as [number, number]]))))
  const lo = xOf(cols[0]), hi = xOf(cols[cols.length - 1])
  return (
    <>
      <LineChart lines={lines} h={320} xDomain={[lo, hi]} xTicks={ticks(lo, hi, 4).filter((x) => x > lo && x < hi)} xFmt={(x) => (sig ? fmtSigned(x, 1) : `${fmtNum(x, 0)}%`)} yFmt={(y) => fmtNum(y, 0)}
        zero={false} label={`Implied volatility smile of ${v.name} for ${chosen.length} expiries`} idle={`Implied volatility by strike, ${colName}`}
        tip={(x, ys) => <>{sig ? `${fmtSigned(x, 2)} sd` : `${fmtNum(x, 0)}% of spot`}{chosen.map((r, n) => <span key={r}> · {v.expiries[r].dte}d <b>{pct(ys[n], 1)}</b></span>)}</>} />
      <p className="q-keyline" aria-hidden="true">{chosen.map((r, n) => <span key={r}><i className={`q-key ${INKS[n]}`} />{fmtDay(v.expiries[r].date)}</span>)}</p>
    </>
  )
}

export function VolDesk() {
  const [a0, saveA] = saved<Asset>('desk.asset', 'NDX', oneOf(ASSETS))
  const [v0, saveV] = saved<View>('desk.view', 'surface', oneOf(VIEWS))
  const [x0, saveX] = saved<Axis>('desk.axis', 'sigma', oneOf(AXES))
  const [asset, setAsset] = useState(a0)
  const [view, setView] = useState(v0)
  const [axis, setAxis] = useState(x0)
  const [flat, setFlat] = useState(false)
  const q = useQuery(`q:vol:${asset}`, () => api.quant.vol(asset), 10 * 60_000)
  return (
    <Panel title="Volatility surface" plain="How big a swing option traders are paying for, by date and price level." cls="is-full"
      aside={<Pick options={ASSETS} value={asset} onChange={(k) => { setAsset(k); saveA(k) }} label="Option underlying" />}>
      <Ready q={q} h={520} failed="No option quotes right now">{(v) => {
        const m30 = v.atm.reduce((a, b) => (Math.abs(b.dte - 30) < Math.abs(a.dte - 30) ? b : a), v.atm[0])
        const read = new Date(v.fetched * 1000).toISOString().slice(0, 16).replace('T', ' ')
        return (
          <>
            {m30 && <p className="q-lead"><b className="figure num">{pct(m30.iv, 1)}</b>
              <span>{v.name} {fmtNum(v.spot)} · at-the-money, {m30.dte} days out
                {v.skew && <> · {v.skew.dte}-day skew {fmtSigned(v.skew.pts, 1)} pts ({100 - v.skew.pct}% put over {100 + v.skew.pct}% call)</>}
                {!v.live && <> · <b>saved</b>, the venue has no quotes now</>}{' '}
                <Info label="Quotes and method">Implied volatility from mid quotes. Source: {v.source}. As of {read} UTC.<br />
                  Sigma puts every expiry on one scale: a strike's distance from the forward in standard deviations,
                  ln(K / F) ÷ (at-the-money volatility × √T). The left side is puts (protection), the right side calls. Volatility is solved here
                  from bid/ask midpoints, listed expiries only, {v.expiries[0].dte} to {v.expiries[v.expiries.length - 1].dte} days out; an empty cell
                  has no two-sided quote. Forwards come from {v.source.startsWith('Deribit') ? "Deribit's own futures curve" : 'put-call parity, so they carry the rate and the dividends the options price'}.</Info></span></p>}
            <div className="q-row">
              <Pick options={VIEWS} value={view} onChange={(k) => { setView(k); saveV(k) }} label="View" />
              {view !== 'fwd' && <Pick options={AXES} value={axis} onChange={(k) => { setAxis(k); saveX(k) }} label="Strike axis" />}
              {view === 'surface' && <button type="button" className="btn btn-quiet btn-sm" aria-pressed={flat} onClick={() => setFlat(!flat)}>Flat</button>}
            </div>
            <Desk v={v} view={view} axis={axis} flat={flat} />
          </>
        )
      }}</Ready>
    </Panel>
  )
}
