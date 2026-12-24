// Quant → Arbitrage (2026-12-05, round 9): the seven arbitrage slides Rassam sent, each with what Lemma measured.
// Pairs and cointegration on real closes, credit against equity (the link capital structure arbitrage trades), a
// convertible bond's payoff and hedge (a worked example, computed here), and the family table with the measured verdicts.
// Maths: src/lemma/quant/arb.py. Vault notes: "Cointegration and Pairs", "Statistical Arbitrage", "Capital Structure
// Arbitrage", "Convertible Arbitrage", "Merger Arbitrage", "Index Rebalancing Effect", "Volatility Arbitrage".
import { useMemo, useState } from 'react'
import { api, useQuery, type QuantCredit, type QuantPair } from '../api'
import { Select } from '../components/Select'
import { Info } from '../components/ui'
import { fmtNum } from '../lib/format'
import { BarChart, LineChart, Panel, PanelSkeletons, Pick, Ready, xAxis, type Line } from './charts'
import { fmtDay, pct, saved } from './format'

const PAIRS = [ // the same keys as quant/arb.py PAIRS
  { value: 'BBCA-BBRI', label: 'BBCA / BBRI', hint: 'IDX banks' }, { value: 'PTBA-ITMG', label: 'PTBA / ITMG', hint: 'IDX coal' },
  { value: 'EXCL-ISAT', label: 'EXCL / ISAT', hint: 'IDX telecoms' }, { value: 'XAU-XAG', label: 'Gold / Silver', hint: 'futures' },
  { value: 'NQ-ES', label: 'Nasdaq 100 / S&P 500', hint: 'indices' }, { value: 'BTC-ETH', label: 'Bitcoin / Ethereum', hint: 'crypto' },
]
const isPair = (v: unknown): v is string => PAIRS.some((p) => p.value === v)
const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))
const flat = (pts: [number, number][], v: number): [number, number][] => [[pts[0][0], v], [pts[pts.length - 1][0], v]]

// ── pairs ───────────────────────────────────────────────────────────────────

function Spread({ p }: { p: QuantPair }) {
  const { mean, sd } = p.band
  const lines: Line[] = [
    { key: 'spread', label: 'Spread', cls: 'is-ink', pts: p.spread },
    { key: 'hi', label: '+2 sd', cls: 'is-s1', pts: flat(p.spread, mean + 2 * sd) },
    { key: 'lo', label: '−2 sd', cls: 'is-s1', pts: flat(p.spread, mean - 2 * sd) },
    { key: 'mid', label: 'Mean', cls: 'is-s3', pts: flat(p.spread, mean) },
  ]
  return (
    <Panel title="The spread against its fitted band" plain="The gap between two linked prices. Outside the band it is unusually wide; that does not mean it must close." cls="is-wide"
      info={<Info label="About the spread">Spread = log {p.legs[0]} − {fmtNum(p.beta, 2)} × log {p.legs[1]}, with the ratio fitted on {fmtDay(p.fit.from)} to {fmtDay(p.fit.to)} and kept after. The band is that window's mean ± 2 sd. The IDX pairs test traded it at z ±2 (Time-series tests on IDX, 2026-11-27).</Info>}>
      <p className="q-lead"><b className="figure num">{pct((p.outside_after ?? 0) * 100, 0)}</b>
        <span>of sessions since 2024 sat outside the band, against {pct(p.outside_fit * 100, 0)} in the fit years: {(p.outside_after ?? 0) > 2 * Math.max(p.outside_fit, 0.05) ? 'the fitted link broke' : 'the fitted link held'}</span></p>
      <LineChart lines={lines} h={220} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label={`${p.label} log spread with its 2018-2023 band`}
        idle={<>Engle-Granger p {fmtNum(p.p_fit, 3)} in the fit years · {p.p_after === null ? '—' : fmtNum(p.p_after, 2)} since 2024 · z now {fmtNum(p.now.z, 1)}</>}
        tip={(x, ys) => <>{day(x)} · spread <b>{fmtNum(ys[0], 1)}</b></>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />Spread, log % <i className="q-key is-s3" />Fit mean <i className="q-key is-s1" />± 2 sd</p>
    </Panel>
  )
}

function Coint({ p }: { p: QuantPair }) {
  const lines: Line[] = [
    { key: 'p', label: 'Engle-Granger p', cls: 'is-s2', pts: p.p_roll },
    { key: 'cut', label: '0.05', cls: 'is-s1', pts: flat(p.p_roll, 0.05) },
  ]
  return (
    <Panel title="Cointegration comes and goes" plain="Whether the two prices stayed tied together over time. Below the line they looked linked."
      info={<Info label="About the rolling test">The Engle-Granger test on the {p.roll_sessions} sessions to each date, every fifth session. Below 0.05 the two looked tied in that window. Unlinked prices pass about 5% of the time by chance.</Info>}>
      <p className="q-lead"><b className="figure num">{pct(p.share_coint * 100, 0)}</b>
        <span>of two-year windows passed (p below 0.05); chance alone passes about 5%</span></p>
      <LineChart lines={lines} h={220} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 1)} label={`${p.label} rolling two-year Engle-Granger p-value`}
        idle={<>Two years to each date, to {fmtDay(p.asof)}</>} tip={(x, ys) => <>{day(x)} · p <b>{fmtNum(ys[0], 3)}</b></>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-s2" />p-value <i className="q-key is-s1" />0.05</p>
    </Panel>
  )
}

// ── credit against equity ───────────────────────────────────────────────────

function CreditLine({ c }: { c: QuantCredit }) {
  const lines: Line[] = [
    { key: 's', label: 'Baa spread', cls: 'is-s2', pts: c.spread },
    { key: 'm', label: 'Median', cls: 'is-s3', pts: flat(c.spread, c.median) },
  ]
  return (
    <Panel title="Credit spread since 1986" plain="The extra interest companies pay over the US government. A high line means lenders are worried." cls="is-wide"
      info={<Info label="About the credit spread">Moody's Baa corporate yield minus the 10-year Treasury, FRED BAA10Y, Friday values. The high-yield spread keeps only three years on FRED, so the longer Baa series stands in. Capital structure arbitrage trades a firm's bonds or CDS against its shares when the two disagree.</Info>}>
      <p className="q-lead"><b className="figure num">{fmtNum(c.now, 2)} pp</b>
        <span>now, wider than {pct(c.pct_now * 100, 0)} of days since {fmtDay(c.since)}: credit is priced for {c.pct_now < 0.5 ? 'calm' : 'trouble'} (median {fmtNum(c.median, 2)}, peak {fmtNum(c.peak.value, 2)} on {fmtDay(c.peak.date)})</span></p>
      <LineChart lines={lines} h={200} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 1)} label="Moody's Baa minus 10-year Treasury spread, weekly, since 1986"
        idle={<>To {fmtDay(c.asof)}</>} tip={(x, ys) => <>{day(x)} · <b>{fmtNum(ys[0], 2)} pp</b></>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-s2" />Baa − 10-year, pp <i className="q-key is-s3" />Median</p>
    </Panel>
  )
}

function LeadLag({ c }: { c: QuantCredit }) {
  const bars = c.lags.map((l) => ({
    label: l.k === 0 ? '0' : `${l.k > 0 ? '+' : '−'}${Math.abs(l.k)}w`, value: l.corr,
    cls: Math.abs(l.corr) <= c.band ? 'is-flat' : l.k < 0 ? 'is-s1' : l.k > 0 ? 'is-s2' : 'is-ink',
  }))
  const most = (side: number) => Math.max(...c.lags.filter((l) => Math.sign(l.k) === side).map((l) => Math.abs(l.corr)))
  const eq = most(-1), cr = most(1)
  const read = eq > cr + c.band ? 'The S&P 500 moved first; the spread followed' : cr > eq + c.band ? 'The spread moved first; the S&P 500 followed' : 'Neither moved first'
  return (
    <Panel title="Who moves first" plain="Whether the credit market or the share market tends to turn first."
      info={<Info label="About leads and lags">Correlation of the spread's weekly change (bp) with the S&P 500's weekly return k weeks later, {c.n} weeks. +k: the spread moved first. −k: the index moved first. Grey bars sit inside ±{fmtNum(c.band, 3)}, where a zero correlation lands 95% of the time.</Info>}>
      <p className="q-lead"><span>{read}: strongest lead of the spread {fmtNum(cr, 2)}, of the index {fmtNum(eq, 2)}</span></p>
      <BarChart bars={bars} h={200} fmt={(v) => fmtNum(v, 2)} label="Correlation of credit spread changes with S&P 500 returns at leads and lags"
        idle="Weeks: − the index moved first, + the spread did" tip={(i) => <>{bars[i].label} · r <b>{fmtNum(c.lags[i].corr, 3)}</b></>} />
    </Panel>
  )
}

// ── convertible: a worked example ───────────────────────────────────────────

// Abramowitz-Stegun 7.1.26, |error| below 1.5e-7
function erf(x: number) {
  const s = Math.sign(x), a = Math.abs(x), t = 1 / (1 + 0.3275911 * a)
  return s * (1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-a * a))
}
const N = (x: number) => 0.5 * (1 + erf(x / Math.SQRT2))
const CB = { par: 100, coupon: 2, years: 5, yld: 0.06, conv: 50, rate: 0.04, spot: 40 } // the example bond
const RATIO = CB.par / CB.conv
const FLOOR = Array.from({ length: CB.years }, (_, i) => CB.coupon / (1 + CB.yld) ** (i + 1)).reduce((a, b) => a + b, 0) + CB.par / (1 + CB.yld) ** CB.years
const VOLS = [{ key: 20, label: 'σ 20%' }, { key: 35, label: 'σ 35%' }, { key: 50, label: 'σ 50%' }] as const
type Vol = (typeof VOLS)[number]['key']
const isVol = (v: unknown): v is Vol => VOLS.some((o) => o.key === v)

/** Bond floor plus RATIO calls struck at the conversion price (Black-Scholes, no dividends); delta in shares per bond. */
function convertible(s: number, vol: number) {
  const T = CB.years, sq = vol * Math.sqrt(T)
  const d1 = (Math.log(s / CB.conv) + (CB.rate + vol * vol / 2) * T) / sq
  const call = s * N(d1) - CB.conv * Math.exp(-CB.rate * T) * N(d1 - sq)
  return { value: FLOOR + RATIO * call, delta: RATIO * N(d1) }
}

function Convertible() {
  const [init, save] = saved<Vol>('cb-vol', 35, isVol)
  const [vol, setVol] = useState<Vol>(init)
  const curve = useMemo(() => Array.from({ length: 61 }, (_, i) => 5 + i * 1.5).map((s) => ({ s, ...convertible(s, vol / 100) })), [vol])
  const now = convertible(CB.spot, vol / 100)
  const lines: Line[] = [
    { key: 'cb', label: 'Convertible', cls: 'is-ink', pts: curve.map((c) => [c.s, c.value]) },
    { key: 'conv', label: 'Shares it converts into', cls: 'is-s1', pts: curve.map((c) => [c.s, RATIO * c.s]) },
    { key: 'floor', label: 'Bond floor', cls: 'is-s3', pts: curve.map((c) => [c.s, FLOOR]) },
  ]
  const hedge: Line[] = [{ key: 'd', label: 'Shares to short', cls: 'is-s2', pts: curve.map((c) => [c.s, c.delta]) }]
  const pick = <Pick options={VOLS} value={vol} onChange={(v) => { setVol(v); save(v) }} label="Volatility of the shares" />
  return (
    <>
      <Panel title="A convertible is a bond plus a call" plain="A made-up bond that can be swapped for shares, to show what it is worth at each share price." cls="is-wide" aside={pick}
        info={<Info label="About the example">A made-up bond: {CB.par} par, {CB.coupon}% coupon, {CB.years} years, converts into {RATIO} shares (at {CB.conv}). Bond floor at a {CB.yld * 100}% yield; the call by Black-Scholes at {CB.rate * 100}% with no dividends. Real convertibles also fall when the issuer may default; this one does not.</Info>}>
        <p className="q-lead"><b className="figure num">{fmtNum(now.value, 1)}</b>
          <span>with the shares at {CB.spot}: {fmtNum(FLOOR, 1)} as a bond plus {fmtNum(now.value - FLOOR, 1)} for {RATIO} calls; the arbitrage buys when the market prices it below that</span></p>
        <LineChart lines={lines} h={200} {...xAxis(lines)} xFmt={(x) => fmtNum(x, 0)} yFmt={(y) => fmtNum(y, 0)} label="Convertible bond value against the share price"
          idle="Share price along the bottom" tip={(x, ys) => <>Shares {fmtNum(x, 1)} · bond <b>{fmtNum(ys[0], 1)}</b> · shares {fmtNum(ys[1], 1)} · floor {fmtNum(ys[2], 1)}</>} />
        <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />Convertible <i className="q-key is-s1" />Shares it converts into <i className="q-key is-s3" />Bond floor</p>
      </Panel>
      <Panel title="The hedge: short delta shares" plain="How many shares would be sold against that bond so small price moves cancel out."
        info={<Info label="About the hedge">Delta = shares per bond that offset a small move. Re-hedging as the price moves buys low and sells high; it pays when the shares move more than the σ the bond was priced at.</Info>}>
        <p className="q-lead"><b className="figure num">{fmtNum(now.delta, 2)}</b>
          <span>shares short per bond at {CB.spot}, of the {RATIO} it converts into</span></p>
        <LineChart lines={hedge} h={200} {...xAxis(hedge)} xFmt={(x) => fmtNum(x, 0)} yFmt={(y) => fmtNum(y, 1)} label="Hedge ratio in shares per bond against the share price"
          idle="Share price along the bottom" tip={(x, ys) => <>Shares {fmtNum(x, 1)} · short <b>{fmtNum(ys[0], 2)}</b></>} />
      </Panel>
    </>
  )
}

// ── the family, with what Lemma measured ────────────────────────────────────

const FAMILY: [string, string, string, string][] = [
  ['Merger arbitrage', 'Buys a takeover target below the offer price and earns the gap if the deal closes.', 'IDX tender offers 2018-26: 29 bought below the offer. Tendering won 29 of 29 but the median was +1.6% over 42 days, and 3 deals made most of the mean; selling in the market instead had a median of −1.4%.', 'Vault note only'],
  ['Pairs trading', 'Buys the cheap leg and shorts the rich one of two linked prices.', 'IDX: 4 of 18 pairs passed on 2018-23, all 4 broke in 2024-26, and IDX has no short leg. Crypto perps, round 9: 265 trades, 48% won, −0.47% a trade after costs.', 'The two pair panels'],
  ['Statistical arbitrage', 'Many small bets that the part of a move a factor model cannot explain reverts.', 'Crypto perps on a BTC and ETH model, round 9: 1,855 trades, 57% won, −1.20% a trade; the leftovers kept trending.', 'Vault note only'],
  ['Convertible arbitrage', 'Buys a convertible and shorts delta shares, earning a cheap option and the coupon.', 'No IDX or crypto convertibles in free data; not tested.', 'The convertible panels'],
  ['Index rebalancing', 'Trades stocks joining or leaving an index around the change.', 'LQ45 additions gained on the first day only, 3 to 6 a year (round 8); dropped.', 'Vault note only'],
  ['Volatility arbitrage', 'Sells option volatility when it is priced above what the market then moves.', 'Lemma does not trade options; the premium is measured on the S&P 500.', 'Volatility → Variance risk premium'],
  ['Capital structure arbitrage', "Trades a firm's credit against its shares when the two disagree.", 'Weekly since 1986: the S&P 500 moves first and the credit spread follows.', 'The credit panels'],
]

function Family() {
  return (
    <Panel title="The arbitrage family" plain="Kinds of trade that try to earn from a price gap, and what testing here found for each." cls="is-full" info={<Info label="About the family">What each one trades, what Lemma measured, and where it is drawn. Round 9 note: 2026-12-05 Quant concepts round 9.</Info>}>
      <table className="table q-family">
        <thead><tr><th scope="col">Arbitrage</th><th scope="col">What it trades</th><th scope="col">Measured in Lemma</th><th scope="col">Here</th></tr></thead>
        <tbody>{FAMILY.map(([name, does, found, here]) => <tr key={name}><th scope="row">{name}</th><td>{does}</td><td>{found}</td><td>{here}</td></tr>)}</tbody>
      </table>
    </Panel>
  )
}

// ── page ────────────────────────────────────────────────────────────────────

export function Arbitrage() {
  const [init, save] = saved('pair', 'BBCA-BBRI', isPair)
  const [key, setKey] = useState(init)
  const pq = useQuery(`q:pair:${key}`, () => api.quant.pair(key), 15 * 60_000)
  const cq = useQuery('q:credit', api.quant.credit, 60 * 60_000)
  return (
    <>
      <div className="q-tools">
        <span className="q-tools-name">Pair</span>
        <Select aria-label="Pair" className="q-select" value={key} onChange={(k) => { setKey(k); save(k) }} options={PAIRS} />
      </div>
      <div className="q-grid">
        <Ready q={pq} h={300} failed="The pair could not be fitted" fallback={<><PanelSkeletons n={1} blocks={[220]} cls="is-wide" /><PanelSkeletons n={1} blocks={[220]} /></>}>
          {(p) => <><Spread p={p} /><Coint p={p} /></>}
        </Ready>
        <Ready q={cq} h={300} failed="The credit spread did not load" fallback={<><PanelSkeletons n={1} blocks={[200]} cls="is-wide" /><PanelSkeletons n={1} blocks={[200]} /></>}>
          {(c) => <><CreditLine c={c} /><LeadLag c={c} /></>}
        </Ready>
        <Convertible />
        <Family />
      </div>
    </>
  )
}
