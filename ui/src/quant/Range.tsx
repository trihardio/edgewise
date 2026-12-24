// Quant → Volatility: tomorrow's high-low range forecast and an interactive position-size table built on it.
// Forecast and out-of-sample record: src/lemma/quant/range.py (vault note "Range Forecast"). The sizes come from the
// server (lemma.portfolio.risk.range_size), which applies config/risk.yaml; this file only draws them. Nothing here
// sends an order.
import { useRef, useState } from 'react'
import { api, useQuery, type Market, type QuantRange, type RangeSize } from '../api'
import { Info, More } from '../components/ui'
import { fmtNum, typedNumber } from '../lib/format'
import { setState, useStore } from '../lib/store'
import { BarChart, Panel, Pick, Ready, Readout, useWidth } from './charts'
import { saved } from './format'

const ASSETS = [{ key: 'NQ', label: 'NQ' }, { key: 'NDX', label: 'NQ cash hours' }, { key: 'ES', label: 'ES' }, { key: 'SPX', label: 'ES cash hours' },
  { key: 'RTY', label: 'RTY' }, { key: 'GC', label: 'Gold' }, { key: 'CL', label: 'Oil' }, { key: 'BTC', label: 'BTC' }, { key: 'IHSG', label: 'IHSG' }] as const
type AssetKey = (typeof ASSETS)[number]['key']
const isAsset = (x: unknown): x is AssetKey => ASSETS.some((a) => a.key === x)
const MARKET: Record<AssetKey, Market> = { NQ: 'us', NDX: 'us', ES: 'us', SPX: 'us', RTY: 'us', GC: 'commodity', CL: 'commodity', BTC: 'crypto', IHSG: 'idx' }
const CUR: Record<Market, string> = { us: '$', commodity: '$', crypto: '$', idx: 'Rp ', forex: '' }
type ModelKey = keyof QuantRange['oos']['models']
// `label` sits under a bar and must stay short; `full` is the name in the readout
const MODELS: { key: ModelKey; label: string; full: string }[] = [
  { key: 'mean5', label: '5-day avg', full: '5-day average' }, { key: 'mean22', label: '22-day avg', full: '22-day average' },
  { key: 'har', label: 'Day/week/month', full: 'Day + week + month (HAR)' }, { key: 'iv', label: 'Vol index', full: 'Vol index only' },
  { key: 'har_iv', label: 'Both', full: 'Day + week + month + vol index' }]
const num = (v: string) => typedNumber(v) ?? (v.trim() ? NaN : 0)
const pctOf = (v: number) => `${fmtNum(v, v < 10 ? 2 : 1)}%`
/** Money without decimals; from 10 million up, compact (468M), so rupiah values fit a table cell. */
const money = (v: number) => (Math.abs(v) >= 1e7 ? v.toLocaleString('en-US', { notation: 'compact', maximumFractionDigits: 1 }) : fmtNum(v, 0))
const odds = (p: number) => (p >= 0.95 ? '>95%' : p <= 0.05 ? '<5%' : `${fmtNum(p * 100, 0)}%`)

/** The forecast as a strip: the 80% band, the median and today's range, in points. */
function Strip({ r }: { r: QuantRange }) {
  const [ref, w] = useWidth()
  const hi = Math.max(r.band80.high_points, r.today.points) * 1.06
  const x = (v: number) => 6 + (v / hi) * (w - 12)
  return (
    <div ref={ref} className="q-plot" style={{ height: 74 }}>
      {w > 0 && (
        <svg width={w} height={74} role="img" aria-label={`${r.name} range forecast in points`}>
          <rect className="q-bar is-s1" x={x(r.band80.low_points)} y={22} width={x(r.band80.high_points) - x(r.band80.low_points)} height={18} rx={3} />
          <line className="q-cursor" x1={x(r.median.points)} x2={x(r.median.points)} y1={16} y2={46} style={{ stroke: 'var(--text-1)', strokeDasharray: 'none', strokeWidth: 2 }} />
          <line className="q-cursor" x1={x(r.today.points)} x2={x(r.today.points)} y1={10} y2={52} />
          <text className="q-bar-mark" x={x(r.today.points)} y={8} textAnchor="middle">Last session</text>
          <text className="q-axis-x" x={x(r.median.points)} y={62} textAnchor="middle">median {fmtNum(r.median.points, 0)}</text>
          <text className="q-axis-x" x={x(r.band80.low_points)} y={36} textAnchor="end" dx={-4}>{fmtNum(r.band80.low_points, 0)}</text>
          <text className="q-axis-x" x={x(r.band80.high_points)} y={36} dx={4}>{fmtNum(r.band80.high_points, 0)}</text>
        </svg>
      )}
    </div>
  )
}

/** Inputs on top, one row per range scenario. Every number in the body is the server's. */
function Table({ r }: { r: QuantRange }) {
  const market = MARKET[r.key as AssetKey]
  const equityStr = useStore((s) => s.equity[market])
  const [riskStr, setRisk] = useState('')
  const [stopStr, setStop] = useState('50')
  const [ci, setCi] = useState(0)
  const equity = num(equityStr), stopPct = num(stopStr), riskPct = riskStr.trim() ? num(riskStr) : undefined
  const spec = r.contracts.length ? r.contracts[Math.min(ci, r.contracts.length - 1)] : undefined
  const ready = equity > 0 && stopPct > 0 && stopPct <= 500 && (riskPct === undefined || riskPct > 0)
  const q = useQuery(ready ? `q:rsize:${r.key}:${r.last_bar}:${equity}:${stopPct}:${riskPct ?? ''}:${spec?.symbol ?? ''}` : null,
    () => api.quant.rangeSize({ asset: r.key, equity, stop_pct: stopPct, risk_pct: riskPct, contract: spec?.symbol }))
  const last = useRef<RangeSize | undefined>(undefined)
  if (q.data) last.current = q.data
  // the previous answer stays up while the next one loads, but never another asset's or contract's, and not after a failure
  const kept = !q.error && last.current?.key === r.key && last.current.contract === (spec?.symbol ?? null) ? last.current : undefined
  const s = ready ? q.data ?? kept : undefined
  const cur = CUR[market]
  const dp = spec && spec.step < 1 ? 4 : 0
  const size = (qty: number) => (spec ? fmtNum(qty, dp) : `${cur}${money(qty * r.close)}`)
  const mid = s?.rows[1]
  return (
    <>
      <div className="q-inputs">
        <label>Account equity, {cur.trim() || 'currency'}
          <input className="input num" inputMode="decimal" value={equityStr} placeholder="10,000"
            onChange={(e) => setState((st) => ({ equity: { ...st.equity, [market]: e.target.value } }))} /></label>
        <label>Risk per trade, %
          <input className="input num" inputMode="decimal" value={riskStr} placeholder={s ? `${fmtNum(s.risk_per_trade_pct, 2)} (limit)` : 'limit'}
            onChange={(e) => setRisk(e.target.value)} /></label>
        <label>Stop distance, % of forecast range
          <input className="input num" inputMode="decimal" value={stopStr} onChange={(e) => setStop(e.target.value)} /></label>
        {r.contracts.length > 1 && <Pick options={r.contracts.map((c, i) => ({ key: i, label: c.symbol }))} value={ci} onChange={setCi} label="Contract" />}
      </div>
      {q.error && <p className="q-note" role="alert">{q.error.message} <button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button></p>}
      {s && s.risk_pct_asked > s.risk_pct_used && <p className="q-note" role="alert">{fmtNum(s.risk_pct_asked, 2)}% is above the {fmtNum(s.risk_per_trade_pct, 2)}% limit in
        config/risk.yaml, so the table uses {fmtNum(s.risk_pct_used, 2)}%.</p>}
      {s && mid && mid.qty === 0 && <p className="q-note" role="alert">{mid.qty_by_cap < mid.qty_by_risk
        ? `The ${fmtNum(s.max_position_pct, 0)}% position cap in config/risk.yaml allows ${cur}${fmtNum(s.equity * s.max_position_pct / 100, 0)}; one ${s.contract ?? 'unit'} is ${cur}${fmtNum(s.close * s.per_point, 0)} of exposure.`
        : `${cur}${fmtNum(s.risk_amount, 0)} of risk is less than one ${s.contract ?? 'unit'} at this stop (${cur}${fmtNum(mid.stop_points * s.per_point, 0)}).`}</p>}
      <div className="q-scroll-x">
        <table className="table q-handles num">
          <thead><tr>
            <th scope="col">Range scenario</th><th scope="col">Range</th><th scope="col">Stop</th><th scope="col">Range tops stop</th>
            <th scope="col">{spec ? `${spec.symbol} by risk` : 'Position by risk'}</th><th scope="col">Allowed</th><th scope="col">Risk</th><th scope="col">% of equity</th></tr></thead>
          <tbody>{s ? s.rows.map((row) => (
            <tr key={row.scenario}><th scope="row">{row.label}</th>
              <td>{fmtNum(row.range_points, 0)} pts</td>
              <td>{fmtNum(row.stop_points, row.stop_points < 10 ? 2 : 1)} pts · {pctOf(row.stop_pct_of_price)}</td>
              <td>{odds(row.range_exceeds_stop)}</td>
              <td>{size(row.qty_by_risk)}</td>
              <td className={row.qty < row.qty_by_risk ? 'dn' : ''} title={row.qty < row.qty_by_risk ? `The ${fmtNum(s.max_position_pct, 0)}% position cap in config/risk.yaml allows ${size(row.qty_by_cap)}` : undefined}>{size(row.qty)}</td>
              <td>{cur}{money(row.risk_amount)}</td><td>{fmtNum(row.position_pct, 1)}%</td></tr>))
            : <tr><td colSpan={8} className="mute">{ready ? (q.error && !q.loading ? 'Not sized' : 'Sizing…') : 'Enter equity and a stop % (up to 500) to size the trade'}</td></tr>}</tbody>
        </table>
      </div>
      <More label="How the sizes are worked out">
        <p>The stop % is your assumption, not a model output. Size = risk amount ÷ (stop points × {spec ? `${cur}${fmtNum(spec.per_point, 0)} a point` : 'value per point'}),
          rounded down, then cut to the position cap in config/risk.yaml (red). "Range tops stop" is how often the whole day's high-to-low is wider than the stop distance:
          it bounds the noise, not the exact odds of a stop-out. Margin, fees, open risk, bucket and correlation limits are not checked here.</p>
      </More>
    </>
  )
}

export function RangePanel() {
  const [init, save] = saved<AssetKey>('range', 'NQ', isAsset)
  const [key, setKey] = useState<AssetKey>(init)
  const q = useQuery(`q:range:${key}`, () => api.quant.range(key), 15 * 60_000)
  return (
    <Panel title="Tomorrow's range & position size" plain="How far the price is likely to travel next session, and what that means for trade size." cls="is-full"
      aside={<Pick options={ASSETS} value={key} onChange={(k) => { setKey(k); save(k) }} label="Asset" />}>
      <Ready q={q} h={420} failed="The range forecast did not load">{(r) => {
        const shown = MODELS.filter((m) => r.oos.models[m.key])
        const stat = (k: ModelKey) => r.oos.models[k]!
        const best = stat(r.model as ModelKey)
        return (
          <div className="q-forecast">
            <div>
              <p className="q-lead"><b className="figure num">{fmtNum(r.median.points, 0)} pts</b>
                <span>{r.name}, {r.key === 'BTC' ? `session ${r.for_date}` : 'next session'}: median range {pctOf(r.median.pct)}; 80% band {fmtNum(r.band80.low_points, 0)} to {fmtNum(r.band80.high_points, 0)} pts
                  ({pctOf(r.band80.low_pct)}–{pctOf(r.band80.high_pct)}){' '}
                  <Info label="Last session and method">Last finished session {r.last_bar} ranged {fmtNum(r.today.points, 0)} pts ({pctOf(r.today.pct)})
                    {r.iv ? `; ${r.iv.symbol.replace('^', '')} ${fmtNum(r.iv.value, 1)}` : ''}.<br />Direction is nearly unforecastable; size is not, because volatility clusters.
                    Every forecast uses only bars closed at the time; the model is refit on past data only.<br />{r.source}; {fmtNum(r.sessions, 0)} sessions since {r.since}.</Info></span></p>
              <Strip r={r} />
              <Table r={r} />
            </div>
            <div>
              <Readout>Better than "tomorrow = today", on {fmtNum(r.oos.n_oos, 0)} unseen sessions since {r.oos.first}</Readout>
              <BarChart h={190} fmt={(v) => `${fmtNum(v, 0)}%`} label="Reduction in average range error versus the naive forecast"
                bars={shown.map((m) => ({ label: m.label, value: 100 * stat(m.key).gain, cls: m.key === r.model ? 'is-up' : 'is-s1' }))}
                idle="Hover a bar for its error against copying today's range" tip={(i) => {
                  const m = shown[i], st = stat(m.key)
                  return <>{m.full}: {fmtNum(100 * st.gain, 1)}% lower error · last 5 years {fmtNum(100 * st.gain_5y, 1)}%{st.coverage ? ` · 80% band held ${fmtNum(100 * st.coverage, 1)}% (5y ${fmtNum(100 * (st.coverage_5y ?? 0), 1)}%)` : ''}</>
                }} />
              <dl className="q-facts num">
                <div><dt>Today vs tomorrow, returns</dt><dd>{fmtNum(r.clustering.ret, 2)}<span>explains {fmtNum(100 * r.clustering.ret_r2, 1)}%</span></dd></div>
                <div><dt>Today vs tomorrow, range</dt><dd>{fmtNum(r.clustering.range, 2)}<span>explains {fmtNum(100 * r.clustering.range_r2, 0)}%</span></dd></div>
                <div><dt>80% band held</dt><dd>{best.coverage ? `${fmtNum(100 * best.coverage, 1)}%` : '—'}<span>5y {best.coverage_5y ? `${fmtNum(100 * best.coverage_5y, 1)}%` : '—'}</span></dd></div>
                <div><dt>Error vs naive</dt><dd>−{fmtNum(100 * best.gain, 1)}%<span>t {fmtNum(best.t ?? 0, 0)}</span></dd></div>
              </dl>
            </div>
          </div>
        )
      }}</Ready>
    </Panel>
  )
}
