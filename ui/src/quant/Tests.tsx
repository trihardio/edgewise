// Quant · Tests: is there structure in an asset's price a strategy could use? ADF, Ljung-Box, Jarque-Bera and
// variance ratios on its daily closes (quant/diagnostics.py), then Johansen cointegration for a basket of symbols.
import { useState, type FormEvent } from 'react'
import { api, useQuery, type QuantCoint, type QuantDiagnostics, type QuantMeta } from '../api'
import { Info, More } from '../components/ui'
import { fmtNum } from '../lib/format'
import { BarChart, Panel, Placeholder, PanelSkeletons, Pick, Ready } from './charts'
import { fmtDay, saved } from './format'

const isStr = (v: unknown): v is string => typeof v === 'string'
const YEARS = [3, 5, 8, 10] as const
const BASKET = 'IDX:BBCA,IDX:BBRI,IDX:BMRI,IDX:BBNI'
const p3 = (p: number | null) => (p === null ? '–' : p < 0.001 ? '<0.001' : fmtNum(p, 3))

function Tiles({ d }: { d: QuantDiagnostics }) {
  const k = d.jb.excess_kurtosis
  return (
    <div className="q-tiles">
      <Panel title="Regime"><p className="figure">{d.regime}</p><p className="q-tile-sub">Variance ratios at 2–20 days{d.hurst !== null && <>, Hurst {fmtNum(d.hurst, 2)}</>}</p></Panel>
      <Panel title="Returns predict returns?"><p className="figure">{d.lb_returns.structure ? 'Yes' : 'No'}</p><p className="q-tile-sub num">Ljung-Box p {p3(d.lb_returns.p)}, {d.lb_returns.lags} lags, volatility-scaled</p></Panel>
      <Panel title="Volatility clusters?"><p className="figure">{d.lb_squared.structure ? 'Yes' : 'No'}</p><p className="q-tile-sub num">Ljung-Box on squared returns p {p3(d.lb_squared.p)}</p></Panel>
      <Panel title="Fat tails"><p className="figure num">{fmtNum(k, 1)}</p><p className="q-tile-sub num">Excess kurtosis (normal = 0), skew {fmtNum(d.jb.skew, 2)}</p></Panel>
    </div>
  )
}

function Body({ d }: { d: QuantDiagnostics }) {
  return (
    <>
      <Tiles d={d} />
      <div className="q-grid is-two">
        <Panel title="Variance ratio by horizon" plain="Whether a move tends to carry on or reverse over a few days." info={<Info label="About the variance ratio">A ratio of 1 is a random walk. Above 1 moves persist, below 1 they reverse. Coloured bars are significant at 5%.</Info>}>
          <BarChart h={240} fmt={(v) => fmtNum(v, 2)} label={`Variance ratio minus 1 of ${d.name} at ${d.vr.map((v) => `${v.q} days ${fmtNum(v.vr, 2)}`).join(', ')}. Above 0 = moves persist, below 0 = they reverse.`}
            bars={d.vr.map((v) => ({ label: `${v.q}d`, value: v.vr - 1, cls: v.p < 0.05 ? (v.vr > 1 ? 'is-up' : 'is-dn') : 'is-flat' }))}
            idle="Hover a horizon"
            tip={(i) => <>{d.vr[i].q}-day returns · VR <b>{fmtNum(d.vr[i].vr, 2)}</b> · z {fmtNum(d.vr[i].z, 2)} · p {p3(d.vr[i].p)}</>} />
        </Panel>
        <Panel title="What each test says" plain="Each statistical check, in words." cls="q-readings" info={<Info label="About these tests">{d.n} daily returns, {fmtDay(d.since)} to {fmtDay(d.asof)}.</Info>}>
          <table className="table">
            <tbody>
              {d.readings.map((r) => (
                <tr key={r.test}><th scope="row">{r.test}<br /><span className="mute num">{r.result}</span></th><td className="selectable">{r.meaning}</td></tr>))}
            </tbody>
          </table>
        </Panel>
      </div>
    </>
  )
}

function Basket() {
  const [s0, saveSyms] = saved('tests.basket', BASKET, isStr)
  const [text, setText] = useState(s0)
  const [syms, setSyms] = useState(s0)
  const [years, setYears] = useState<(typeof YEARS)[number]>(5)
  const q = useQuery(`q:coint:${syms}:${years}`, () => api.quant.coint(syms, years), 15 * 60_000)
  const submit = (e: FormEvent) => { e.preventDefault(); const v = text.replace(/\s+/g, '').toUpperCase(); setSyms(v); saveSyms(v) }
  return (
    <Panel title="Cointegration (Johansen)" plain="Checks whether a group of stocks tends to stay together. Edit the list and press Test." info={<Info label="About cointegration">Does a basket's spread pull back toward its mean? Johansen needs a lot of data and is sensitive to the lag length.</Info>}>
      <form className="q-tools" onSubmit={submit} aria-label="Basket to test">
        <input className="input q-basket-in" aria-label="Symbols, comma separated" value={text} onChange={(e) => setText(e.target.value)} />
        <Pick label="Years" value={years} onChange={setYears} options={YEARS.map((y) => ({ key: y, label: `${y}y` }))} />
        <button type="submit" className="btn btn-quiet btn-sm">Test</button>
      </form>
      <Ready q={q} h={160} failed="The basket did not load" fallback={<Placeholder blocks={[60, 100]} />}>{(c) => <Coint c={c} />}</Ready>
    </Panel>
  )
}

function Coint({ c }: { c: QuantCoint }) {
  const lags = Object.entries(c.rank_by_lags).map(([k, v]) => `${v} at ${k} lag${k === '1' ? '' : 's'}`).join(', ')
  const eg = c.engle_granger
  return (
    <>
      <p className="q-note"><b>{c.rank === 0 ? 'No stable long-run relation' : `${c.rank} cointegrating relation${c.rank > 1 ? 's' : ''}`}</b> among {c.assets.join(', ')} over {c.n} common days. Rank by lag length: {lags}{new Set(Object.values(c.rank_by_lags)).size > 1 ? ' — it changes with the lag, so treat it as fragile' : ''}.
        {c.rank > 0 && c.half_life !== null && <> The spread's half-life is {fmtNum(c.half_life, 0)} days and it sits {fmtNum(c.spread_z, 1)} standard deviations from its mean.</>}
        {' '}<Info label="Dates and rank">{fmtDay(c.since)} to {fmtDay(c.asof)}.{c.rank === 0 && ' Rank zero means there is nothing to trade as a spread.'}</Info></p>
      <table className="table num">
        <thead><tr><th scope="col">Relations at most</th><th scope="col" className="r">Trace</th><th scope="col" className="r">95% critical</th><th scope="col" className="r">Max eigen</th><th scope="col" className="r">95% critical</th></tr></thead>
        <tbody>{c.trace.map((t, i) => (
          <tr key={t.r}><th scope="row">{t.r}</th><td className="r">{fmtNum(t.stat, 1)}</td><td className="r mute">{fmtNum(t.crit95, 1)}</td><td className="r">{fmtNum(c.max_eig[i].stat, 1)}</td><td className="r mute">{fmtNum(c.max_eig[i].crit95, 1)}</td></tr>))}</tbody>
      </table>
      {eg && <p className="q-note">Engle-Granger: p {p3(eg.y_on_x.p)} regressing {c.assets[0]} on {c.assets[1]}, p {p3(eg.x_on_y.p)} the other way round. The answer depends on the direction; Johansen does not.</p>}
      <More label="Caveats">
        <p>IDX has no short selling for a retail account, so a pair trade's short leg is not available there: only the long leg (buy the cheap side when the spread is stretched) can be taken. Johansen needs a lot of data and is sensitive to the lag length.</p>
      </More>
    </>
  )
}

export function Tests({ meta }: { meta: QuantMeta }) {
  const [a0, saveAsset] = saved('tests.asset', 'IHSG', isStr)
  const [asset, setAsset] = useState(meta.assets.some((a) => a.key === a0) ? a0 : meta.assets[0].key)
  const q = useQuery(`q:diag:${asset}`, () => api.quant.diagnostics(asset), 15 * 60_000)
  const group = meta.assets.find((a) => a.key === asset)?.group ?? meta.groups[0]
  const pick = (k: string) => { setAsset(k); saveAsset(k) }
  return (
    <>
      <div className="q-tools" role="toolbar" aria-label="Tests controls">
        <Pick label="Market group" value={group} onChange={(g) => pick(meta.assets.find((a) => a.group === g)!.key)} options={meta.groups.map((g) => ({ key: g, label: g }))} />
        <Pick label="Asset" value={asset} onChange={pick} options={meta.assets.filter((a) => a.group === group).map((a) => ({ key: a.key, label: a.key }))} />
        <span className="q-tools-name">{meta.assets.find((a) => a.key === asset)?.name}</span>
      </div>
      <Ready q={q} h={420} fallback={<><div className="q-tiles"><PanelSkeletons n={4} blocks={[40]} /></div><div className="q-grid is-two"><PanelSkeletons n={2} blocks={[160]} /></div></>}>{(d) => <Body d={d} />}</Ready>
      <div className="q-grid is-one"><Basket /></div>
      <div className="q-foot"><More label="Sources and caveats">
        <p>Daily closes from Yahoo; the last bar may still be forming. A p value under 0.05 rejects the test's null. Large samples reject normality almost always, so read the size of the excess kurtosis, not only its p value. Vault: Time-Series Tests for Trading.</p>
      </More></div>
    </>
  )
}
