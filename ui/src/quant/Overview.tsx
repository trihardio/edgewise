// Quant · Overview: return distribution, implied volatility surface, US yield curve, COT positioning,
// rates and volatility, and the returns heatmap. Each panel has its own query, so one slow or failed source
// never blanks the others.
import { useCallback, useState } from 'react'
import { api, useQuery, type CotSummary, type QuantDistribution, type QuantMeta, type QuantRates, type QuantReturns, type QuantVol } from '../api'
import { bucketOf } from '../heatmap/scale'
import { fmtDate, fmtNum, fmtPct, fmtSigned, tone } from '../lib/format'
import { Select } from '../components/Select'
import { Info, Skeleton, Term } from '../components/ui'
import { PAD, Panel, RangeBar, Readout, Ready, scale, tick, ticks, useWidth } from './charts'
import { fmtDay, fmtInt, fmtMonth, fmtSignedInt, pct, saved } from './format'
import { Surface3D } from './Surface3D'

const REFRESH = 15 * 60_000
/** Width of one colour step per horizon, in %: a 1-year move is judged on a wider scale than a 1-day move. */
const HEAT_STEP: Record<string, number> = { '1D': 1, '1W': 2.5, '1M': 5, '3M': 8, YTD: 12, '1Y': 15 }
const isStr = (v: unknown): v is string => typeof v === 'string'

// ── return distribution ─────────────────────────────────────────────────────

function Histogram({ d }: { d: QuantDistribution }) {
  const [ref, w] = useWidth()
  const [at, setAt] = useState<number | null>(null)
  const h = 230, nb = d.counts.length
  const lo = d.edges[0], hi = d.edges[nb]
  const top = Math.max(...d.counts, ...d.normal)
  const x = scale(lo, hi, PAD.l, w - PAD.r), y = scale(0, top, h - PAD.b, PAD.t + 14)
  const bw = (w - PAD.l - PAD.r) / nb
  const curve = d.normal.map((v, i) => `${x((d.edges[i] + d.edges[i + 1]) / 2).toFixed(1)},${y(v).toFixed(1)}`).join(' ')
  return (
    <>
      <Readout>
        {at === null ? <>Hover a bar for its days</>
          : <>Daily move {fmtPct(d.edges[at], 1)} to {fmtPct(d.edges[at + 1], 1)} · actual <b>{d.counts[at]}</b> days · normal curve {fmtNum(d.normal[at], 1)} days</>}
      </Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" onPointerLeave={() => setAt(null)}
            aria-label={`Histogram of ${d.n} daily returns of ${d.name} against a normal curve. Standard deviation ${pct(d.sigma)}. ${pct(d.beyond2, 1)} of days moved more than two standard deviations, against ${pct(d.normal2, 1)} for a normal curve.`}>
            <g className="q-axis">
              {ticks(0, top, 4).map((v) => (
                <g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
                  <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{tick(v)}</text></g>))}
              {ticks(lo, hi, 6).map((v) => <text key={v} x={x(v)} y={h - 6} textAnchor="middle">{fmtPct(v, 1)}</text>)}
            </g>
            {d.counts.map((c, i) => (
              <g key={i} onPointerEnter={() => setAt(i)}>
                <rect className="q-hit" x={PAD.l + i * bw} y={PAD.t} width={bw} height={h - PAD.t - PAD.b} />
                <rect className="q-bar is-s1" data-on={at === i} x={PAD.l + i * bw + 0.5} width={Math.max(1, bw - 1)} y={y(c)} height={h - PAD.b - y(c)} />
              </g>))}
            <polyline className="q-line is-ink" points={curve} />
            <g className="q-mark">
              <line x1={x(d.last)} x2={x(d.last)} y1={PAD.t + 12} y2={h - PAD.b} />
              <text x={Math.max(PAD.l + 34, Math.min(w - PAD.r - 34, x(d.last)))} y={PAD.t + 6} textAnchor="middle">Last {fmtPct(d.last)}</text>
            </g>
          </svg>
        )}
      </div>
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-s1 is-box" />Actual days <i className="q-key is-ink" />Normal curve</p>
      <dl className="q-facts num">
        <div><dt>Days</dt><dd>{fmtInt(d.n)} <span className="mute">since {fmtDay(d.since)}</span></dd></div>
        <div><dt><Term k="sigma">σ, daily</Term></dt><dd>{pct(d.sigma)}</dd></div>
        <div><dt><Term k="skew">Skew</Term></dt><dd>{fmtSigned(d.skew)}</dd></div>
        <div><dt><Term k="kurtosis">Excess kurtosis</Term></dt><dd>{fmtNum(d.kurtosis, 1)}</dd></div>
        <div><dt>Beyond 2σ</dt><dd>{pct(d.beyond2, 1)} <span className="mute">normal {pct(d.normal2, 1)}</span></dd></div>
        <div><dt>Beyond 3σ</dt><dd>{pct(d.beyond3)} <span className="mute">normal {pct(d.normal3)}</span></dd></div>
      </dl>
    </>
  )
}

function Distribution({ meta }: { meta: QuantMeta }) {
  const [init, save] = saved('dist', 'NQ', isStr)
  const [asset, setAsset] = useState(meta.assets.some((a) => a.key === init) ? init : meta.assets[0].key)
  const q = useQuery(`q:dist:${asset}`, () => api.quant.distribution(asset), REFRESH)
  return (
    <Panel title="Return distribution" plain="How big this market’s daily moves usually are. Tall bars in the middle are ordinary days." cls="is-c6" info={<Info label="About the distribution">Daily returns of the chosen asset against a normal curve with the same standard deviation. Hover a bar for its days against the curve.</Info>}
      aside={<Select aria-label="Asset" className="q-select" value={asset} onChange={(k) => { setAsset(k); save(k) }}
        options={meta.assets.map((a) => ({ value: a.key, label: a.name, hint: a.key }))} />}>
      <Ready q={q} h={330}>{(d) => (
        <>
          <p className="q-lead"><b className={`figure num ${tone(d.last)}`}>{fmtPct(d.last)}</b>
            <span>{d.name}, last daily bar ({fmtDay(d.asof)}): a larger move up than {pct(d.last_pct, 1)} of {fmtInt(d.n)} days</span></p>
          <Histogram d={d} />
        </>)}</Ready>
    </Panel>
  )
}

// ── implied volatility surface ──────────────────────────────────────────────

function VolSurface({ meta, tz }: { meta: QuantMeta; tz: string }) {
  // BTC first: Deribit quotes around the clock, Yahoo's Nasdaq 100 quotes only while the US market is open
  const [init, save] = saved('vol', 'BTC', isStr)
  const [asset, setAsset] = useState(meta.vol.some((a) => a.key === init) ? init : meta.vol[0].key)
  const q = useQuery(`q:vol:${asset}`, () => api.quant.vol(asset), 10 * 60_000)
  const fmt = useCallback((v: number) => pct(v, 0), [])
  return (
    <Panel title="Implied volatility surface" plain="How big a swing option prices expect, for different dates and price levels. Higher means more nervous." cls="is-c6" info={<Info label="About the surface">Implied volatility by strike and expiry. Drag to rotate, pinch to zoom, double-click to reset.</Info>}
      aside={<Select aria-label="Option underlying" className="q-select" value={asset} onChange={(k) => { setAsset(k); save(k) }}
        options={meta.vol.map((a) => ({ value: a.key, label: a.name, hint: a.key }))} />}>
      <Ready q={q} h={330} failed="No option quotes right now">{(v: QuantVol) => {
        const m30 = v.atm.reduce((a, b) => (Math.abs(b.dte - 30) < Math.abs(a.dte - 30) ? b : a), v.atm[0])
        return (
          <>
            {m30 && <p className="q-lead"><b className="figure num">{pct(m30.iv, 1)}</b>
              <span>At-the-money, {m30.dte} days out · {v.key} {fmtNum(v.spot)}
                {!v.live && <> · <b>saved {fmtDate(v.fetched, tz, true)}</b></>}{' '}
                <Info label="Quotes">Source: {v.source}.{!v.live && ' Saved: these are the last quotes published.'}</Info></span></p>}
            <Surface3D h={250} z={v.expiries.map((e) => e.iv)} cols={v.moneyness.map((m) => `${Math.round(m * 100)}%`)} rows={v.expiries.map((e) => `${e.dte}d`)}
              colTitle="Strike, % of spot" rowTitle="Days to expiry" fmt={fmt}
              label={`Implied volatility of ${v.name} options by strike and expiry, ${v.expiries.length} expiries from ${v.expiries[0].dte} to ${v.expiries[v.expiries.length - 1].dte} days. At the money: ${v.atm.map((a) => `${a.dte} days ${pct(a.iv, 1)}`).join(', ')}.`}
              idle="Drag to rotate · double-click to reset"
              tip={(r, c, iv) => <>{v.expiries[r].dte} days ({fmtDay(v.expiries[r].date)}) · strike {Math.round(v.moneyness[c] * 100)}% of spot · <b>{pct(iv, 1)}</b></>} />
            <dl className="q-facts num">
              {v.atm.map((a) => <div key={a.dte}><dt>At the money, {a.dte}d</dt><dd>{pct(a.iv, 1)}</dd></div>)}
              {v.skew && <div><dt>{v.skew.dte}d skew, {100 - v.skew.pct}% put − {100 + v.skew.pct}% call</dt><dd>{fmtSigned(v.skew.pts, 1)} pts</dd></div>}
            </dl>
          </>
        )
      }}</Ready>
    </Panel>
  )
}

// ── yield curve ─────────────────────────────────────────────────────────────

function YieldCurve({ q }: { q: ReturnType<typeof useQuery<QuantRates>> }) {
  const fmt = useCallback((v: number) => pct(v, 1), [])
  return (
    <Panel title="US yield curve" plain="What the US government pays to borrow, from one month to thirty years." cls="is-c6" info={<Info label="About the yield curve">US Treasury, 1 month to 30 years, weekly for 2 years. Drag to rotate, pinch to zoom, double-click to reset.</Info>}>
      <Ready q={q} h={330}>{(r) => {
        const y10 = r.stats.find((s) => s.label === '10Y')
        const spread = (k: string) => r.table.find((t) => t.key === k)
        return (
          <>
            {y10 && <p className="q-lead"><b className="figure num">{pct(y10.last)}</b>
              <span>10-year yield on {fmtDay(r.asof)}{y10.chg_1y_bp !== null && <>, {fmtSignedInt(y10.chg_1y_bp)} bp over one year</>}</span></p>}
            <Surface3D h={250} z={r.curve.z} cols={r.curve.maturities} rows={r.curve.dates.map(fmtMonth)} colTitle="Maturity" rowTitle="Week" fmt={fmt}
              label={`US Treasury par yield curve by week from ${fmtDay(r.curve.dates[0])} to ${fmtDay(r.curve.dates[r.curve.dates.length - 1])}. Latest: ${r.stats.map((s) => `${s.label} ${pct(s.last)}`).join(', ')}.`}
              idle="Drag to rotate · double-click to reset"
              tip={(row, col, v) => <>Week of {fmtDay(r.curve.dates[row])} · {r.curve.maturities[col]} · <b>{pct(v)}</b></>} />
            <dl className="q-facts num">
              {r.stats.map((s) => (
                <div key={s.label}><dt>{s.label}</dt><dd>{pct(s.last)} <span className={tone(s.chg_1y_bp)}>{s.chg_1y_bp === null ? '' : `${fmtSignedInt(s.chg_1y_bp)} bp 1y`}</span></dd></div>))}
              {(['2s10s', '3m10s'] as const).map((k) => spread(k) && (
                <div key={k}><dt>{spread(k)!.label}</dt><dd>{fmtSignedInt(spread(k)!.last * 100)} bp</dd></div>))}
            </dl>
          </>
        )
      }}</Ready>
    </Panel>
  )
}

// ── COT positioning ─────────────────────────────────────────────────────────

function Positioning({ q, onOpen }: { q: ReturnType<typeof useQuery<CotSummary>>; onOpen: (key: string) => void }) {
  const [at, setAt] = useState<string | null>(null)
  return (
    <Panel title="COT positioning" plain="How heavily large traders lean one way in futures. The far ends mean a crowded trade." cls="is-c6 is-fill" info={<Info label="About COT positioning">CFTC, speculators, 3-year index: where their net position sits in its own 3-year range. Green is the upper third, red the lower third, grey the middle. An extreme is 90 or more, or 10 or less.</Info>}>
      <Ready q={q} h={300}>{(c) => {
        const m = c.markets.find((x) => x.key === at)
        const crowded = c.markets.filter((x) => x.index_3y !== null && (x.index_3y >= 90 || x.index_3y <= 10))
        return (
          <>
            <Readout>
              {m ? <>{m.label} · net <b>{fmtSignedInt(m.net)}</b> contracts · {fmtSignedInt(m.net_chg)} on the week · {pct(m.pct_long, 0)} of their positions long</>
                : <>Counted {fmtDay(c.asof)} · select a market for detail</>}
            </Readout>
            <ul className="q-cot" onPointerLeave={() => setAt(null)}>
              {c.markets.map((x) => (
                <li key={x.key}>
                  <button type="button" onPointerEnter={() => setAt(x.key)} onFocus={() => setAt(x.key)} onBlur={() => setAt(null)} onClick={() => onOpen(x.key)}
                    aria-label={`${x.label}: COT index ${x.index_3y === null ? 'not available' : Math.round(x.index_3y)} of 100. Open positioning detail.`}>
                    <span className="q-cot-name">{x.label}</span>
                    <span className="q-cot-track">{x.index_3y !== null && <i className={x.index_3y >= 200 / 3 ? 'is-long' : x.index_3y <= 100 / 3 ? 'is-short' : 'is-mid'} style={{ width: `${Math.max(1, x.index_3y)}%` }} />}</span>
                    <b className="num">{x.index_3y === null ? '—' : Math.round(x.index_3y)}</b>
                  </button>
                </li>))}
            </ul>
            <p className="q-cot-scale num" aria-hidden="true"><span>0 most short</span><span>50</span><span>100 most long</span></p>
            <p className="q-note">
              {crowded.length ? <>At an extreme: {crowded.map((x, i) => (
                <span key={x.key}>{i > 0 && ', '}<b>{x.label}</b> {x.index_3y! >= 90 ? 'long' : 'short'}</span>))}.</>
                : <>No market is at an extreme (90 or more, 10 or less).</>}
            </p>
          </>
        )
      }}</Ready>
    </Panel>
  )
}

// ── rates and volatility ────────────────────────────────────────────────────

const rateVal = (v: number, unit: string) => (unit === '%' ? pct(v) : unit === 'pp' ? `${fmtNum(v)} pp` : fmtNum(v))

function Rates({ q }: { q: ReturnType<typeof useQuery<QuantRates>> }) {
  return (
    <Panel title="Rates and volatility" plain="Nervousness and interest-rate gauges, with where each sits in its past year." cls="is-fill is-c5" info={<Info label="Sources">US Treasury and Yahoo.</Info>}>
      <Ready q={q} h={300}>{(r) => (
        <table className="table q-rates">
          <thead><tr><th scope="col">Indicator</th><th scope="col" className="r">Last</th><th scope="col" className="r">1 month</th><th scope="col">1-year range</th></tr></thead>
          <tbody>
            {r.table.map((t) => (
              <tr key={t.key} title={t.note || undefined}>
                <th scope="row">{t.label}</th>
                <td className="r num">{rateVal(t.last, t.unit)}</td>
                <td className={`r num ${tone(t.chg_1m)}`}>{fmtSigned(t.chg_1m)}</td>
                <td><RangeBar pos={t.pos} label={`${t.label} is ${t.pos === null ? 'at an unknown point' : `${Math.round(t.pos * 100)}% of the way`} from its 1-year low of ${fmtNum(t.lo)} to its high of ${fmtNum(t.hi)}`} /></td>
              </tr>))}
          </tbody>
        </table>)}</Ready>
    </Panel>
  )
}

// ── returns heatmap ─────────────────────────────────────────────────────────

function Returns({ q }: { q: ReturnType<typeof useQuery<QuantReturns>> }) {
  return (
    <Panel title="Returns heatmap" plain="How much each market rose or fell. Green is up, red is down, stronger colour is a bigger move." cls="is-c7" info={<Info label="About the returns heatmap">Yahoo daily closes. Change to each asset's own last close, up to the date shown; hover a row for its date. Colour deepens in three steps whose width grows with the horizon: 1% for 1D, 15% for 1Y.</Info>}>
      <Ready q={q} h={300}>{(d: QuantReturns) => {
        const newest = d.rows.reduce((a, r) => (r.asof && r.asof > a ? r.asof : a), '')
        // markets close on different days, so a day or two apart is normal; only a real gap is flagged in the row
        const stale = (asof: string) => Date.parse(newest) - Date.parse(asof) > 3 * 86_400_000
        return (
          <>
            <table className="table q-heat is-assets num">
              <thead><tr><th scope="col" />{d.horizons.map((hz) => <th key={hz} scope="col" className="r">{hz}</th>)}</tr></thead>
              <tbody>
                {d.rows.map((row) => (
                  <tr key={row.key} title={row.asof ? `${row.name}: last close ${fmtDay(row.asof)}` : `${row.name}: no prices from Yahoo`}>
                    <th scope="row"><b>{row.key}</b><span>{row.name}</span>{row.asof && stale(row.asof) && <span>to {fmtDay(row.asof).slice(0, -5)}</span>}</th>
                    {d.horizons.map((hz) => {
                      const v = row.returns?.[hz] ?? null
                      return <td key={hz} className="r" data-b={v === null ? undefined : bucketOf(v, HEAT_STEP[hz] ?? 5)}>{fmtPct(v, 1)}</td>
                    })}
                  </tr>))}
              </tbody>
            </table>
            <p className="q-note">Changes to each asset's own last close, up to {fmtDay(newest)}.</p>
          </>
        )
      }}</Ready>
    </Panel>
  )
}

// ── the state of the market, read first ─────────────────────────────────────

const HEADLINE: [key: string, name: string][] = [['ES', 'S&P 500'], ['NQ', 'Nasdaq 100'], ['IHSG', 'IHSG'], ['BTC', 'Bitcoin']]

/** Six figures the panels below already hold (returns heatmap, rates table), set large. Nothing new is computed. */
function Now({ returns, rates }: { returns: ReturnType<typeof useQuery<QuantReturns>>; rates: ReturnType<typeof useQuery<QuantRates>> }) {
  // each source fills its own tiles; one that failed is reported by its panel below, with the retry
  if (!returns.data && !rates.data && returns.error && rates.error) return null
  const empty = (label: string, failed: boolean) => failed
    ? <div key={label} className="tile"><span>{label}</span><b className="num">—</b><small>Did not load</small></div>
    : <Skeleton key={label} h={96} />
  return (
    <div className="tiles q-now">
      {HEADLINE.map(([key, name]) => {
        if (!returns.data) return empty(name, !!returns.error)
        const row = returns.data.rows.find((r) => r.key === key)
        if (!row) return null
        const day = row.returns?.['1D'] ?? null, month = row.returns?.['1M'] ?? null
        return (
          <div key={key} className="tile">
            <span>{key === 'IHSG' ? <Term k="ihsg">{name}</Term> : name}</span>
            <b className={`num ${tone(day)}`}>{fmtPct(day, 1)}</b>
            <small>{row.asof ? `On ${fmtDay(row.asof).slice(0, -5)}` : 'No prices'}</small>
            <small className="num">1 month {fmtPct(month, 1)}</small>
          </div>)
      })}
      {['VIX', 'US 10-year'].map((label) => {
        if (!rates.data) return empty(label === 'VIX' ? 'VIX fear gauge' : 'US 10-year yield', !!rates.error)
        const t = rates.data.table.find((x) => x.label === label)
        if (!t) return null
        return (
          <div key={label} className="tile">
            <span>{label === 'VIX' ? <Term k="vix">VIX fear gauge</Term> : 'US 10-year yield'}</span>
            <b className="num">{rateVal(t.last, t.unit)}</b>
            <small>Last close</small>
            <small className="num">1 month {fmtSigned(t.chg_1m)}</small>
          </div>)
      })}
    </div>
  )
}

export function Overview({ meta, tz, onOpenCot }: { meta: QuantMeta; tz: string; onOpenCot: (key: string) => void }) {
  const rates = useQuery('q:rates', api.quant.rates, 60 * 60_000)
  const cot = useQuery('q:cot', api.quant.cot, 60 * 60_000)
  const returns = useQuery('q:returns', api.quant.returns, REFRESH)
  return (
    <>
      <Now returns={returns} rates={rates} />
      <div className="q-pos">
        <Returns q={returns} />
        <Rates q={rates} />
        <Distribution meta={meta} />
        <Positioning q={cot} onOpen={onOpenCot} />
        <VolSurface meta={meta} tz={tz} />
        <YieldCurve q={rates} />
      </div>
    </>
  )
}
