// Quant → Stochastic: models that treat price and volatility as random processes, each fitted to real data and each
// shown with a measured check, so a fit is never mistaken for a forecast. Heston on today's option quotes (the 3D
// density), GARCH(1,1) and Merton jumps on daily closes, Ornstein-Uhlenbeck on the VIX family.
// Maths and sources: src/edgewise/quant/stochastic.py; vault note "Stochastic Models".
import { useCallback, useState } from 'react'
import { api, useQuery, type QuantHeston, type QuantMeanRev, type QuantMeta, type QuantModels } from '../api'
import { Select } from '../components/Select'
import { Info, More } from '../components/ui'
import { fmtNum, fmtPct, fmtSigned } from '../lib/format'
import { LineChart, Panel, PanelSkeletons, Pick, Ready, xAxis, type Line } from './charts'
import { fmtCompact, fmtDay, fmtInt, pct, saved } from './format'
import { Surface3D } from './Surface3D'

const OPTION_KEYS = [{ key: 'BTC', label: 'BTC' }, { key: 'ETH', label: 'ETH' }, { key: 'NDX', label: 'NDX' }] as const
const INDEX_KEYS = [{ key: 'VIX', label: 'VIX' }, { key: 'VIX3M', label: 'VIX3M' }, { key: 'VVIX', label: 'VVIX' }, { key: 'VXN', label: 'VXN' }] as const
type OptionKey = (typeof OPTION_KEYS)[number]['key']
type IndexKey = (typeof INDEX_KEYS)[number]['key']
const oneOf = <T extends string>(list: readonly { key: T }[]) => (v: unknown): v is T => list.some((o) => o.key === v)
const isStr = (v: unknown): v is string => typeof v === 'string'
const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))
const DENSITY_RAMP = ['--ind-4', '--ind-3', '--up'] // low lilac, high green
const PARAM: Record<string, string> = { kappa: 'the pull-back speed', theta: 'the long-run level', sigma: 'the vol of vol', rho: 'the correlation', v0: "today's variance" }

// ── Heston ──────────────────────────────────────────────────────────────────

function HestonBody({ h }: { h: QuantHeston }) {
  const fmt = useCallback((v: number) => pct(v, 1), [])
  const d = h.density
  const c30 = h.cone.find((c) => c.days === 30) ?? h.cone[0]
  const worst = h.fit.by_expiry.reduce((a, b) => ((b.rmse ?? 0) > (a.rmse ?? 0) ? b : a), h.fit.by_expiry[0])
  const read = new Date(h.fetched * 1000).toISOString().slice(0, 16).replace('T', ' ')
  return (
    <>
      <p className="q-lead"><b className="figure num">{fmtInt(c30.p5)} – {fmtInt(c30.p95)}</b>
        <span>{h.name} in {c30.days} days, 9 times in 10 (now {fmtNum(h.spot)}). Options price a 10% drop
          at <b>{pct(c30.down10, 0)}</b>, a 10% rise at <b>{pct(c30.up10, 0)}</b>; a bell curve says {pct(c30.down10_flat, 0)} and {pct(c30.up10_flat, 0)}{' '}
          <Info label="About the range">Where today's option prices put the price: the 5% to 95% range. The bell curve is a plain curve with the same volatility. Heights in the 3D chart are the chance of the price landing there; drag to rotate, pinch to zoom, double-click to reset.</Info></span></p>
      <Surface3D h={420} ramp={DENSITY_RAMP} z={d.z} cols={d.moneyness.map((m) => fmtCompact(m * h.spot))} rows={d.days.map((n) => `${n}d`)}
        colTitle="Price on that day" rowTitle="Days ahead" fmt={fmt}
        label={`Heston density of the ${h.name} price by days ahead, ${d.days[0]} to ${d.days[d.days.length - 1]} days: a narrow peak at the current price that spreads and leans as the horizon grows. ${h.cone.map((c) => `${c.days} days: 90% range ${fmtInt(c.p5)} to ${fmtInt(c.p95)}`).join('. ')}.`}
        idle="Height: chance of landing there · drag to rotate"
        tip={(r, c, v) => <>{d.days[r]} days ahead · {fmtInt(d.moneyness[c] * h.spot)} ({fmtPct((d.moneyness[c] - 1) * 100, 0)} from now) · <b>{pct(v, 2)}</b> chance per 1% of price</>} />
      <div className="q-scroll-x">
        <table className="table q-vt num">
          <thead><tr><th scope="col">Days ahead</th><th scope="col">5%</th><th scope="col">25%</th><th scope="col">Middle</th><th scope="col">75%</th><th scope="col">95%</th>
            <th scope="col">10% drop</th><th scope="col">bell curve</th><th scope="col">10% rise</th><th scope="col">bell curve</th></tr></thead>
          <tbody>{h.cone.map((c) => (
            <tr key={c.days}><th scope="row">{c.days}</th><td>{fmtInt(c.p5)}</td><td>{fmtInt(c.p25)}</td><td data-atm="true">{fmtInt(c.p50)}</td><td>{fmtInt(c.p75)}</td><td>{fmtInt(c.p95)}</td>
              <td className="dn">{pct(c.down10, 0)}</td><td>{pct(c.down10_flat, 0)}</td><td className="up">{pct(c.up10, 0)}</td><td>{pct(c.up10_flat, 0)}</td></tr>))}</tbody>
        </table>
      </div>
      <dl className="q-facts num">
        <div><dt>Volatility now (√v₀)</dt><dd>{pct(h.vol_now, 1)}</dd></div>
        <div><dt>Long-run volatility (√θ)</dt><dd>{pct(h.vol_long, 1)}</dd></div>
        <div><dt>Half-life of a vol shock (κ)</dt><dd>{fmtNum(h.half_life_days, 0)} days</dd></div>
        <div><dt>Vol of vol (σ)</dt><dd>{fmtNum(h.params.sigma, 2)}</dd></div>
        <div><dt>Price-volatility correlation (ρ)</dt><dd>{fmtSigned(h.params.rho, 2)}</dd></div>
        <div><dt>Fit error</dt><dd>{fmtNum(h.fit.rmse, 2)} pts<span className="mute">flat vol: {fmtNum(h.fit.flat_rmse, 2)}</span></dd></div>
        <div><dt>Quotes fitted</dt><dd>{fmtInt(h.fit.points)}<span className="mute">{h.fit.by_expiry.length} expiries</span></dd></div>
        <div><dt>Read</dt><dd>{read} UTC<span className="mute">{h.live ? 'live' : 'saved'}</span></dd></div>
      </dl>
      <More label="What this is, and is not">
              <p>Heston lets volatility move at random, pulls it back to a long-run level and ties it to
        the price: ρ {h.params.rho < 0 ? 'below zero means volatility rises when the price falls, which is why drops are priced above the bell curve' : 'at or above zero means no extra price for drops'}.
        The five numbers are fitted so the model reprices today's {h.source.startsWith('Deribit') ? 'Deribit' : 'Yahoo'} quotes; it misses them by {fmtNum(h.fit.rmse, 2)} volatility points
        (worst at {worst.dte} days: {fmtNum(worst.rmse, 2)}), against {fmtNum(h.fit.flat_rmse, 2)} for one flat volatility per expiry.
        {h.at_limit.length > 0 && <> {h.at_limit.map((k) => PARAM[k] ?? k).join(' and ')} rest{h.at_limit.length === 1 ? 's' : ''} on the allowed limit: the model strains at the short expiries, where real smiles need jumps.</>}
        {' '}These are <b>risk-neutral</b> odds: what buyers pay to insure, which overstates falls because crash insurance carries a premium. A map of priced risk, not a forecast of direction.</p>
      </More>
    </>
  )
}

function Heston() {
  const [init, save] = saved<OptionKey>('heston', 'BTC', oneOf(OPTION_KEYS))
  const [key, setKey] = useState(init)
  const q = useQuery(`q:heston:${key}`, () => api.quant.heston(key), 10 * 60_000)
  return (
    <Panel title="Heston stochastic volatility" plain="A model that lets nervousness itself change, fitted to option prices." cls="is-full"
      aside={<Pick options={OPTION_KEYS} value={key} onChange={(k) => { setKey(k); save(k) }} label="Option underlying" />}>
      <Ready q={q} h={640} failed="No option quotes to fit">{(h) => <HestonBody h={h} />}</Ready>
    </Panel>
  )
}

// ── GARCH and jumps (one asset) ─────────────────────────────────────────────

function VolForecast({ m }: { m: QuantModels }) {
  const g = m.garch, o = g.oos
  const f21 = g.term.find((t) => t.days === 21) ?? g.term[g.term.length - 1]
  const lines: Line[] = [
    { key: 'garch', label: 'GARCH', cls: 'is-s1', pts: g.series.garch },
    { key: 'real', label: 'Realised 21d', cls: 'is-ink', pts: g.series.realised },
  ]
  return (
    <Panel title="Volatility forecast (GARCH)" plain="A forecast of how big the swings will be, not which way." info={<Info label="About the GARCH forecast">{m.name}, annualised %, since {m.since.slice(0, 4)}. Forecasts drift to the long-run {pct(g.vol_long, 1)},
      closing half the gap every {fmtNum(g.half_life_days, 0)} sessions. The line is the volatility the model expected for each day; the grey line is what the last 21 sessions delivered.</Info>}>
      <p className="q-lead"><b className="figure num">{pct(f21.vol, 1)}</b>
        <span>Expected over the next {f21.days} sessions · the last 21 ran at {pct(g.realised_21, 1)}
          {g.implied !== null && <> · options ({m.implied_name}) price {pct(g.implied, 1)}</>}</span></p>
      <LineChart lines={lines} h={200} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} zero={false} label={`GARCH volatility and realised volatility of ${m.name}`}
        idle="Hover for a date"
        tip={(x, ys) => <>{day(x)} · GARCH <b>{pct(ys[0], 1)}</b> · realised <b>{pct(ys[1], 1)}</b></>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-s1" />GARCH, next day <i className="q-key is-ink" />Realised, last 21 sessions</p>
      <dl className="q-facts num">
        {g.term.map((t) => <div key={t.days}><dt>Next {t.days} session{t.days > 1 ? 's' : ''}</dt><dd>{pct(t.vol, 1)}</dd></div>)}
        <div><dt>Shock weight (α)</dt><dd>{fmtNum(g.alpha, 3)}</dd></div>
        <div><dt>Memory (β)</dt><dd>{fmtNum(g.beta, 3)}</dd></div>
      </dl>
      <More label={`Checked out-of-sample: ${o.garch < o.naive * 0.97 ? 'GARCH was closer' : o.garch > o.naive * 1.03 ? 'the simple rule was closer' : 'no real difference'}`}>
              <p> Fitted on the first 70% of the history, then tested on {o.n} separate 21-session windows:
        GARCH missed the volatility that came by <b>{fmtNum(o.garch, 1)}</b> points, "the last 21 sessions repeat" by <b>{fmtNum(o.naive, 1)}</b>
        {o.implied !== null && <>, {m.implied_name} by <b>{fmtNum(o.implied, 1)}</b></>}.
        {' '}{o.garch < o.naive * 0.97 ? 'GARCH was the closer one here.' : o.garch > o.naive * 1.03 ? 'The simple rule was closer: do not prefer GARCH for this asset.' : 'No real difference: GARCH adds nothing over the simple rule here.'}
        {' '}Use it to size positions and stops, never for direction.</p>
      </More>
    </Panel>
  )
}

function Jumps({ m }: { m: QuantModels }) {
  const j = m.jumps
  const far = j.tails[j.tails.length - 1]
  const per = (v: number) => (v >= 0.67 ? `${fmtNum(v, 1)} a year` : v > 1e-6 ? `1 in ${fmtInt(1 / v)} years` : 'never')
  return (
    <Panel title="Jumps (Merton)" plain="How often sudden large moves happen, on top of ordinary ones." cls="is-fill" info={<Info label="About the jump model">{m.name}, {fmtInt(m.n)} days to {fmtDay(m.asof)}. Each jump adds a move of typically ±{pct(j.sd, 1)} (average {fmtPct(j.mean, 2)}).
      Without jumps the asset runs at {pct(j.vol_diffusive, 1)} a year.</Info>}>
      <p className="q-lead"><b className="figure num">{pct(j.share_of_variance, 0)}</b>
        <span>of the variance comes from jump days: about {fmtNum(j.per_year, 0)} a year</span></p>
      <table className="table q-vt num">
        <thead><tr><th scope="col">Daily move beyond</th><th scope="col">Seen</th><th scope="col">Jump model</th><th scope="col">Bell curve</th></tr></thead>
        <tbody>{j.tails.map((t) => (
          <tr key={t.sd}><th scope="row">±{pct(t.move, 1)} ({t.sd}σ)</th><td data-atm="true">{per(t.seen)}</td><td>{per(t.jump)}</td><td>{per(t.normal)}</td></tr>))}</tbody>
      </table>
      <dl className="q-facts num">
        <div><dt>Worst day</dt><dd className="dn">{fmtPct(j.worst, 1)}<span className="mute">{fmtDay(j.worst_date)}</span></dd></div>
        <div><dt>Daily σ</dt><dd>{pct(m.sigma_daily, 2)}</dd></div>
      </dl>
      <More label="How to read the tails">
              <p> By the bell curve a {far.sd}σ day comes {per(far.normal)}; the market delivered {per(far.seen)}. Adding jumps fixes most of the gap
        up to 4σ. {far.seen > far.jump * 1.5 ? `Beyond ${far.sd}σ even the jump model sees too few: the largest days arrive in clusters, which is what GARCH and Heston add.` : `It also matches the ${far.sd}σ days.`}
        {' '}On daily bars the fit counts every stormy day as a jump, not only gaps. Stops and size must survive these days: they are part of the asset, not accidents.</p>
      </More>
    </Panel>
  )
}

// ── mean reversion ──────────────────────────────────────────────────────────

function MeanRevBody({ r }: { r: QuantMeanRev }) {
  const f = r.forecast, o = r.oos
  const lines: Line[] = [
    { key: 'level', label: r.key, cls: 'is-ink', pts: r.series },
    { key: 'mid', label: 'Expected path', cls: 'is-s1', pts: f.mid },
    { key: 'lo', label: 'Low band', cls: 'is-s3', pts: f.lo },
    { key: 'hi', label: 'High band', cls: 'is-s3', pts: f.hi },
  ]
  const at21 = Math.min(20, f.mid.length - 1)
  return (
    <>
      <p className="q-lead"><b className="figure num">{fmtNum(r.last, 1)} → {fmtNum(r.in_21, 1)}</b>
        <span>{fmtNum(Math.abs(r.z), 1)}σ {r.z >= 0 ? 'above' : 'below'} its long-run {fmtNum(r.mean, 1)} · 8 in 10 in 21 sessions: {fmtNum(f.lo[at21][1], 1)} to {fmtNum(f.hi[at21][1], 1)}{' '}
          <Info label="About the pull to the mean">Half of any gap has closed after {fmtNum(r.half_life_days, 0)} sessions on average, which points to {fmtNum(r.in_21, 1)} in 21 sessions. The path to the right is the model's, not data.</Info></span></p>
      <LineChart lines={lines} h={220} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} zero={false} label={`${r.key} with the path its mean reversion implies for the next 63 sessions`}
        idle={<>{r.key} {fmtNum(r.last, 2)} on {fmtDay(r.asof)}</>}
        tip={(x, ys) => (ys[0] !== null ? <>{day(x)} · {r.key} <b>{fmtNum(ys[0], 1)}</b></>
          : <>{day(x)} · expected <b>{fmtNum(ys[1], 1)}</b> · band {fmtNum(ys[2], 1)} to {fmtNum(ys[3], 1)}</>)} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />{r.key} <i className="q-key is-s1" />Expected path <i className="q-key is-s3" />8-in-10 band</p>
      <More label={`Checked out-of-sample: ${o.ou < o.stay * 0.97 ? 'the pull is real' : o.ou > o.stay * 1.03 ? 'the pull did not help' : 'no real difference'}`}>
              <p> Fitted on the first 70% of the history since {r.since.slice(0, 4)}, tested on {o.n} separate 21-session steps:
        the pull to the mean missed by <b>{fmtNum(o.ou, 1)}</b> points, "it stays where it is" by <b>{fmtNum(o.stay, 1)}</b>.
        {' '}{o.ou < o.stay * 0.97 ? `The pull is real for ${r.key}: a spike tends to fade.` : o.ou > o.stay * 1.03 ? `For ${r.key} the pull did not help: treat the path as a sketch.` : 'No real difference.'}
        {' '}It says nothing about when the fade starts, and a second shock resets the clock.</p>
      </More>
    </>
  )
}

function MeanRev() {
  const [init, save] = saved<IndexKey>('meanrev', 'VIX', oneOf(INDEX_KEYS))
  const [key, setKey] = useState(init)
  const q = useQuery(`q:meanrev:${key}`, () => api.quant.meanrev(key), 15 * 60_000)
  return (
    <Panel title="Mean reversion" plain="Fear gauges tend to drift back to their usual level. This shows the pull." info={<Info label="About mean reversion">The Ornstein-Uhlenbeck model: a level pulled back to its long-run mean, with a half-life.</Info>}
      aside={<Pick options={INDEX_KEYS} value={key} onChange={(k) => { setKey(k); save(k) }} label="Volatility index" />}>
      <Ready q={q} h={420}>{(r) => <MeanRevBody r={r} />}</Ready>
    </Panel>
  )
}

// ── the family ──────────────────────────────────────────────────────────────

const FAMILY: [string, string, string][] = [
  ['Geometric Brownian motion', 'Constant volatility, bell-curve returns. The baseline every panel here is compared with.', 'Baseline'],
  ['Heston (1993)', 'Volatility is random, mean-reverting and tied to the price: gives the skew and a term structure.', 'Fitted to options, above'],
  ['GARCH(1,1) (1986)', 'Volatility clusters: big days follow big days. A forecast from prices alone.', 'Fitted per asset'],
  ['Merton jump diffusion (1976)', 'Sudden moves on top of the usual noise: gives fat tails.', 'Fitted per asset'],
  ['Ornstein-Uhlenbeck / Vasicek', 'A level pulled back to its mean, with a half-life. Volatility, spreads, rates.', 'Fitted to the VIX family'],
  ['Cox-Ingersoll-Ross (1985)', 'Mean reversion that cannot go below zero. It is the variance process inside Heston.', 'Inside Heston'],
  ['Bates (1996)', 'Heston plus jumps: repairs the short expiries Heston misses.', 'Not built: more parameters than the free quotes can pin down'],
  ['SABR (2002)', 'A smile model per expiry, standard for rates and FX options.', 'Not built: no free rates or FX option quotes'],
  ['Local volatility (Dupire 1994)', 'One volatility per price and date that reprices every option exactly.', 'Not built: needs a smooth, arbitrage-free surface'],
  ['Rough volatility (2018)', 'Volatility paths are rougher than Brownian motion; fits short smiles with few parameters.', 'Not built: needs intraday data'],
  ['Hawkes process', 'Events that raise the odds of more events: liquidation cascades, trade bursts.', 'Not built: needs tick data'],
]

function Family() {
  return (
    <Panel title="The model family" plain="The main models of how prices move, and which ones are built here." cls="is-full" info={<Info label="About the model family">What each model adds to the random walk, and what Lemma fits.</Info>}>
      <table className="table q-family">
        <thead><tr><th scope="col">Model</th><th scope="col">What it adds</th><th scope="col">Here</th></tr></thead>
        <tbody>{FAMILY.map(([name, adds, here]) => <tr key={name}><th scope="row">{name}</th><td>{adds}</td><td>{here}</td></tr>)}</tbody>
      </table>
    </Panel>
  )
}

export function Stochastic({ meta }: { meta: QuantMeta }) {
  const [init, save] = saved('models', 'ES', isStr)
  const [asset, setAsset] = useState(meta.assets.some((a) => a.key === init) ? init : meta.assets[0].key)
  const q = useQuery(`q:models:${asset}`, () => api.quant.models(asset), 15 * 60_000)
  return (
    <>
      <div className="q-grid"><Heston /></div>
      <div className="q-tools">
        <span className="q-tools-name">Volatility forecast and jumps for</span>
        <Select aria-label="Asset" className="q-select" value={asset} onChange={(k) => { setAsset(k); save(k) }}
          options={meta.assets.map((a) => ({ value: a.key, label: a.name, hint: a.key }))} />
      </div>
      <div className="q-grid">
        <Ready q={q} h={420} failed="The models could not be fitted" fallback={<PanelSkeletons n={2} blocks={[40, 160, 60]} />}>{(m) => <><VolForecast m={m} /><Jumps m={m} /></>}</Ready>
        <MeanRev />
        <Family />
      </div>
    </>
  )
}
