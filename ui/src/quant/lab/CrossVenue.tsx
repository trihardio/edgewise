// Quant > Models > Cross-venue: Polymarket's "largest company" odds beside a stock-side model of the same six companies.
// The model runs correlated market caps to the resolution close and gives each company's chance of being the largest;
// the edge is Polymarket's YES price minus that chance, de-meaned and z-scored on a rolling window.
// Data: /api/lab/crossvenue/* (src/edgewise/api/lab_crossvenue.py; maths in src/edgewise/quant/crossvenue.py). It claims no
// edge: the numbers ignore Polymarket's fees and spread and the model's own error, and the last panel measures what followed.
import { useState } from 'react'
import { api, request, useQuery } from '../../api'
import { Info, More, Notice } from '../../components/ui'
import { fmtNum, fmtSigned } from '../../lib/format'
import { LineChart, Panel, PanelSkeletons, Pick, Ready, xAxis, type Line } from '../charts'
import { fmtCompact, pct, saved } from '../format'
import './crossvenue.css'

const BASE = '/api/lab/crossvenue'
const TICKERS = ['NVDA', 'MSFT', 'AAPL', 'GOOGL', 'AMZN', 'TSLA'] as const
const DASHED = new Set(['GOOGL', 'AMZN', 'TSLA']) // a second cue beside colour: six lines on one chart
const DAYS = [{ key: 7, label: '7 days' }, { key: 30, label: '30 days' }, { key: 90, label: '90 days' }, { key: 0, label: 'Since it began' }] as const
type Days = (typeof DAYS)[number]['key']
const oneOf = <T extends string | number>(list: readonly { key: T }[]) => (v: unknown): v is T => list.some((o) => o.key === v)
const isTicker = (v: unknown): v is string => TICKERS.includes(v as (typeof TICKERS)[number])

interface Company {
  ticker: string; name: string; pm_yes: number; pm_bid: number | null; pm_ask: number | null; pm_volume24h: number | null
  model: number | null; edge_pp: number | null; demeaned_pp: number | null; z: number | null
  price: number | null; market_cap_bn: number | null; behind_leader_pct: number | null; vol_pct: number | null; shares_source: string | null
}
interface Summary {
  asof: number
  event: { slug: string; title: string; volume: number | null; end: number; resolves: number; url: string; note: string | null; rule: string }
  model: { drift: string; window_days: number; roll: number; z_threshold: number; sims: number; sims_series: number; seed: number
    trading_days: number | null; returns_to: string | null }
  companies: Company[]
  others: { name: string; pm_yes: number }[]
  pm_sum_six: number
  pm_sum_all: number
}
interface Series { pm: (number | null)[]; model: (number | null)[]; edge: (number | null)[]; demeaned: (number | null)[]; z: (number | null)[]; sd: (number | null)[] }
interface History { t: number[]; step_hours: number; series: Record<string, Series>; threshold: number; roll: number }
interface RevRow { hours: number; part: 'in' | 'out'; n: number; reverted: number | null; move_pp: number | null; up_share: number | null; move_se: number | null }
interface Reversion { thr: number; calm: number; min_sd: number; split: number | null; from?: number; to?: number; rows: RevRow[]; events: number }

const prob = (p: number | null | undefined) => (p === null || p === undefined ? '—' : p >= 0.1 ? pct(p * 100, 1) : pct(p * 100, 2))
const pp = (v: number | null | undefined, d = 2) => (v === null || v === undefined ? '—' : `${fmtSigned(v, d)} pp`)
const z1 = (z: number | null) => fmtNum(z !== null && Math.abs(z) < 0.05 ? 0 : z, 1) // never "−0.0"
const pts = (t: number[], ys: (number | null)[], f = (v: number) => v): [number, number][] =>
  t.flatMap((x, i) => (ys[i] === null || ys[i] === undefined ? [] : [[x, f(ys[i] as number)] as [number, number]]))
const lineClass = (tk: string, sel: string) => `qm-xv-${tk.toLowerCase()} ${DASHED.has(tk) ? 'is-s3' : ''} ${tk === sel ? 'is-sel' : 'qm-xv-l'}`

function Keys({ sel }: { sel: string }) {
  return (
    <p className="q-keyline" aria-hidden="true">
      {TICKERS.map((tk) => <span key={tk}><i className={`q-key qm-xv-${tk.toLowerCase()} ${DASHED.has(tk) ? 'is-s3' : ''}`} />{tk === sel ? <b>{tk}</b> : tk}{' '}</span>)}
    </p>
  )
}

// ── the charts ──────────────────────────────────────────────────────────────────────────────────

function Charts({ h, sel, fmtX, days }: { h: History; sel: string; fmtX: (x: number) => string; days: Days }) {
  const s = h.series[sel]
  const edge: Line[] = [
    ...TICKERS.map((tk) => ({ key: tk, label: tk, cls: lineClass(tk, sel), pts: pts(h.t, h.series[tk].demeaned) })),
    { key: 'hi', label: `+${h.threshold} sd`, cls: 'qm-xv-band', pts: pts(h.t, s.sd, (v) => v * h.threshold) },
    { key: 'lo', label: `−${h.threshold} sd`, cls: 'qm-xv-band', pts: pts(h.t, s.sd, (v) => -v * h.threshold) },
  ]
  const yes: Line[] = TICKERS.map((tk) => ({ key: tk, label: tk, cls: lineClass(tk, sel), pts: pts(h.t, h.series[tk].pm) }))
  const vs: Line[] = [
    { key: 'pm', label: 'Polymarket', cls: `qm-xv-${sel.toLowerCase()} is-sel`, pts: pts(h.t, s.pm) },
    { key: 'model', label: 'Model', cls: 'is-ink is-s3', pts: pts(h.t, s.model) },
  ]
  const list = (ys: (number | null)[], f: (v: number) => string) => TICKERS.map((tk, i) => (ys[i] === null ? null : <span key={tk} className={tk === sel ? 'qm-xv-tipsel' : ''}>{tk} {f(ys[i] as number)}{' '}</span>))
  const hasEdge = edge[0].pts.length > 1
  return (
    <>
      <Panel title="Edge, de-meaned" plain="Where a betting market and a price model disagree more than they usually do." cls="is-full" aside={<span className="q-src">Polymarket minus model, in points, less its {h.roll}-hour mean</span>}
        info={<Info label="About the edge">Edge is Polymarket's YES price minus the model's chance that the company is the largest at the close, in percentage points. Each line has its own rolling {h.roll}-hour mean taken off, so zero is that company's usual gap. The dotted band is plus and minus {h.threshold} standard deviations of the picked company's edge over the same window: a line outside it is a signal by this rule (z beyond {h.threshold}). The edge ignores Polymarket's fees and spread and the model's own error.</Info>}>
        {hasEdge
          ? <>
            <LineChart lines={edge} h={260} {...xAxis(edge)} xFmt={fmtX} yFmt={(y) => fmtNum(y, 1)} label={`De-meaned edge of the six companies over the last ${days || 'all'} days`}
              idle={<>Pick a company above to see its band. Hover for each company's edge in points.</>}
              tip={(x, ys) => <>{fmtX(x)} · {list(ys.slice(0, 6), (v) => fmtSigned(v, 2))}<span className="mute">pp</span></>} />
            <Keys sel={sel} />
          </>
          : <Notice title="Not enough history yet">The rolling window needs {h.roll} hourly points.</Notice>}
      </Panel>
      <Panel title="Polymarket: chance of being the largest" plain="What bettors pay for each company ending up the largest." aside={<span className="q-src">YES price, %</span>}
        info={<Info label="About the Polymarket chart">The YES price of each company's market in the event, hourly. Prices on a prediction market are read as probabilities; the six should add to about 100%.</Info>}>
        <LineChart lines={yes} h={230} {...xAxis(yes)} xFmt={fmtX} yFmt={(y) => `${fmtNum(y, 0)}%`} zero={false} label="Polymarket YES price of each company over time"
          idle={<>Hover for each company's YES price.</>} tip={(x, ys) => <>{fmtX(x)} · {list(ys, (v) => `${fmtNum(v, v >= 10 ? 1 : 2)}%`)}</>} />
        <Keys sel={sel} />
      </Panel>
      <Panel title={`${sel}: Polymarket against the model`} aside={<span className="q-src">chance of being the largest, %</span>}
        info={<Info label="About this chart">The two lines the edge is made from. The model line steps when a new price or close arrives and is computed only from data known at that moment.</Info>}>
        <LineChart lines={vs} h={230} {...xAxis(vs)} xFmt={fmtX} yFmt={(y) => `${fmtNum(y, 0)}%`} zero={false} label={`${sel}: Polymarket YES price and the model's chance`}
          idle={<>Hover for the two values and their gap.</>}
          tip={(x, ys) => <>{fmtX(x)} · Polymarket <b>{ys[0] === null ? '—' : `${fmtNum(ys[0], 2)}%`}</b> · model <b>{ys[1] === null ? '—' : `${fmtNum(ys[1], 2)}%`}</b>{ys[0] !== null && ys[1] !== null && <> · gap {fmtSigned(ys[0] - ys[1], 2)} pp</>}</>} />
        <p className="q-keyline" aria-hidden="true"><i className={`q-key qm-xv-${sel.toLowerCase()}`} />Polymarket <i className="q-key is-ink is-s3" />Model</p>
      </Panel>
    </>
  )
}

// ── the measurement ─────────────────────────────────────────────────────────────────────────────

function Measured({ r, tz }: { r: Reversion; tz: string }) {
  const date = (t: number | undefined) => (t ? new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: tz }).format(t * 1000) : '—')
  const out24 = r.rows.find((x) => x.hours === 24 && x.part === 'out')
  const verdict = !out24 || out24.n < 20 || out24.move_pp === null || out24.move_se === null
    ? 'Too few out-of-sample events to say anything.'
    : Math.abs(out24.move_pp) < 2 * out24.move_se
      ? `Out of sample, 24 hours after a signal Polymarket moved ${pp(out24.move_pp)} toward the model (give or take ${fmtNum(out24.move_se, 2)}): not distinguishable from zero.`
      : `Out of sample, 24 hours after a signal Polymarket moved ${pp(out24.move_pp)} ${out24.move_pp > 0 ? 'toward' : 'away from'} the model (give or take ${fmtNum(out24.move_se, 2)}), before fees and spread.`
  return (
    <Panel title="Did the big gaps close?" plain="What happened after earlier large disagreements." cls="is-full" aside={<span className="q-src">{r.events} first crossings of |z| above {r.thr}, split by date</span>}
      info={<Info label="How this was measured">Each time a company's |z| first rose above {r.thr}, the next hours were checked. "Back under {r.calm}σ" is how often |z| fell under {r.calm} within the window; with a rolling z-score that happens easily, because the window re-centres. "Polymarket moved toward the model" is the change in the YES price, signed so that a gain means the price moved the way the gap pointed, in points and before fees and spread: this is the column that counts. In-sample runs to {date(r.split ?? undefined)}, out-of-sample from then, by date. Events where the edge's own rolling spread is under {r.min_sd} points are skipped: that is price-tick noise on prices near zero. Events overlap in time and across companies, so the true uncertainty is wider than the ± shown. An event whose window runs past the last data point is left out.</Info>}>
      <p className="q-lead"><span>{verdict}</span></p>
      <div className="q-scroll-x">
        <table className="table num qm-xv-table">
          <thead><tr><th scope="col">Within</th><th scope="col">Sample</th><th scope="col" className="r">Events</th><th scope="col" className="r">Back under {r.calm}σ</th><th scope="col" className="r">Polymarket moved toward the model</th><th scope="col" className="r">Moved the right way</th></tr></thead>
          <tbody>{r.rows.map((x) => (
            <tr key={`${x.hours}-${x.part}`}><th scope="row">{x.hours} hours</th><td>{x.part === 'in' ? `In-sample, to ${date(r.split ?? undefined)}` : `Out-of-sample, from ${date(r.split ?? undefined)}`}</td>
              <td className="r">{x.n}</td><td className="r">{x.reverted === null ? '—' : pct(x.reverted * 100, 0)}</td>
              <td className="r">{pp(x.move_pp)}{x.move_se !== null && <span className="mute"> ±{fmtNum(x.move_se, 2)}</span>}</td>
              <td className="r">{x.up_share === null ? '—' : pct(x.up_share * 100, 0)}</td></tr>))}</tbody>
        </table>
      </div>
    </Panel>
  )
}

// ── the page ────────────────────────────────────────────────────────────────────────────────────

function Body({ s, tz, sel, setSel }: { s: Summary; tz: string; sel: string; setSel: (t: string) => void }) {
  const [dInit, saveD] = saved<Days>('xv-days', 30, oneOf(DAYS))
  const [days, setDays] = useState(dInit)
  const hist = useQuery(`lab:xv:history:${days}`, () => request<History>(`${BASE}/history?days=${days}`), 60_000)
  const rev = useQuery('lab:xv:reversion', () => request<Reversion>(`${BASE}/reversion`), 10 * 60_000)
  const fmt = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', ...(days === 7 ? { hour: '2-digit', minute: '2-digit', hour12: false } : {}), timeZone: tz })
  const fmtX = (x: number) => fmt.format(x * 1000)
  const day = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'America/New_York' }) // the resolution is the New York close
  const cs = s.companies
  const top = (k: 'pm_yes' | 'model') => [...cs].sort((a, b) => (b[k] ?? 0) - (a[k] ?? 0))
  const pmTop = top('pm_yes'), mdTop = top('model')
  const gap = [...cs].sort((a, b) => Math.abs(b.edge_pp ?? 0) - Math.abs(a.edge_pp ?? 0))[0]
  const hot = cs.filter((c) => c.z !== null && Math.abs(c.z) >= s.model.z_threshold)
  const left = Math.max(0, (s.event.resolves - s.asof) / 86400)
  const leader = cs.reduce((a, b) => ((b.market_cap_bn ?? 0) > (a.market_cap_bn ?? 0) ? b : a), cs[0])
  return (
    <div className="qm-xv">
      <p className="qm-xv-event">
        <b>{s.event.title}</b> · Polymarket volume {s.event.volume === null ? '—' : `$${fmtCompact(s.event.volume)}`} · resolves {day.format(s.event.resolves * 1000)} at the US close{' '}
        <a className="qm-xv-link" href={s.event.url} target="_blank" rel="noreferrer">open on Polymarket</a>
      </p>
      {s.event.note && <Notice title="Nearest event">{s.event.note}</Notice>}
      <div className="tiles">
        <div className="tile"><span>Polymarket's favourite</span><b className="num">{pmTop[0].name} {prob(pmTop[0].pm_yes)}</b><small className="num">then {pmTop[1].name} {prob(pmTop[1].pm_yes)}</small></div>
        <div className="tile"><span>The model's favourite</span><b className="num">{mdTop[0].name} {prob(mdTop[0].model)}</b><small className="num">{fmtCompact(s.model.sims)} paths, {fmtNum(s.model.trading_days, 0)} trading days left</small></div>
        <div className="tile"><span>Largest gap now</span><b className="num">{pp(gap.edge_pp)}</b><small>{gap.name}: Polymarket {gap.edge_pp !== null && gap.edge_pp < 0 ? 'below' : 'above'} the model</small></div>
        <div className="tile"><span>Beyond {s.model.z_threshold}σ now</span><b className="num">{hot.length} of {cs.length}</b><small>{hot.length ? hot.map((c) => c.ticker).join(', ') : 'every edge is inside its usual range'}</small></div>
        <div className="tile"><span>Resolves in</span><b className="num">{fmtNum(left, 0)} days</b><small>{day.format(s.event.resolves * 1000)}, US close</small></div>
      </div>
      <div className="tiles qm-xv-co" role="group" aria-label="Pick a company">
        {cs.map((c) => (
          <button key={c.ticker} type="button" className="tile" aria-pressed={c.ticker === sel} onClick={() => setSel(c.ticker)}>
            <span>{c.name} · {c.ticker}</span><b className="num">{prob(c.pm_yes)}</b>
            <small className="num">model {prob(c.model)} · {pp(c.edge_pp)} · z {z1(c.z)}</small>
          </button>))}
      </div>
      <div className="qm-xv-days"><Pick options={DAYS} value={days} onChange={(d) => { setDays(d); saveD(d) }} label="History shown" /></div>
      <div className="q-grid is-two">
        <Ready q={hist} h={700} failed="The history did not load" fallback={<PanelSkeletons n={3} blocks={[40, 160, 60]} />}>
          {(h) => <Charts h={h} sel={sel} fmtX={fmtX} days={days} />}
        </Ready>
        <Panel title="What the model sees" plain="The prices and figures the model works from." cls="is-full" aside={<span className="q-src">edge ignores Polymarket fees and spread</span>}
          info={<Info label="About these numbers">Price and market cap are Yahoo's, market cap is price times shares outstanding. Vol is the standard deviation of the last {s.model.window_days} daily log returns, annualised. "Behind the leader" is the market cap against the largest company now. The spread is the best ask minus the best bid on Polymarket's YES book: buying at the ask and selling at the bid costs it, which the edge does not include.</Info>}>
          <div className="q-scroll-x">
            <table className="table num qm-xv-table">
              <thead><tr><th scope="col">Company</th><th scope="col" className="r">Price</th><th scope="col" className="r">Market cap</th><th scope="col" className="r">Behind the leader</th><th scope="col" className="r">Volatility, {s.model.window_days} days</th>
                <th scope="col" className="r">Polymarket bid and ask</th><th scope="col" className="r">Spread</th><th scope="col" className="r">24-hour volume</th></tr></thead>
              <tbody>{cs.map((c) => (
                <tr key={c.ticker} aria-selected={c.ticker === sel}><th scope="row">{c.name}</th><td className="r">{fmtNum(c.price, 2)}</td><td className="r">{c.market_cap_bn === null ? '—' : `$${fmtNum(c.market_cap_bn, 0)}bn`}</td>
                  <td className="r">{c === leader ? 'leader' : `${fmtNum(c.behind_leader_pct, 1)}%`}</td><td className="r">{c.vol_pct === null ? '—' : pct(c.vol_pct, 0)}</td>
                  <td className="r">{prob(c.pm_bid)} to {prob(c.pm_ask)}</td><td className="r">{c.pm_bid !== null && c.pm_ask !== null ? `${fmtNum((c.pm_ask - c.pm_bid) * 100, 1)} pp` : '—'}</td>
                  <td className="r">{c.pm_volume24h === null ? '—' : `$${fmtCompact(c.pm_volume24h)}`}</td></tr>))}</tbody>
              <tfoot><tr><th scope="row">The six together</th><td colSpan={5} className="r">Polymarket adds to {prob(s.pm_sum_six)}; with {s.others.map((o) => o.name).join(', ') || 'the others'} {prob(s.pm_sum_all)}</td><td colSpan={2} /></tr></tfoot>
            </table>
          </div>
        </Panel>
        <Ready q={rev} h={300} failed="The measurement did not load" fallback={<PanelSkeletons n={1} blocks={[40, 120]} />}>
          {(r) => <Measured r={r} tz={tz} />}
        </Ready>
      </div>
      <More label="Method, and what this cannot say">
        <p>The model draws {fmtCompact(s.model.sims)} paths of the six companies' market caps to the resolution close (geometric Brownian motion, correlated), and counts how often each is the largest. Drift: {s.model.drift}, so it takes no view on who wins. Volatility and correlation come from the last {s.model.window_days} daily returns that were closed at the time{s.model.returns_to ? ` (now to ${s.model.returns_to})` : ''}; the price is the last hourly bar known; shares outstanding are Yahoo's dated figure on or before that moment (the single current figure where Yahoo has no dated history). The chart's history reruns the model at each hour with the same rules and {fmtCompact(s.model.sims_series)} paths each time, on the same random numbers, so a line does not jitter.</p>
        <p>The event covers more companies than these six ({s.others.map((o) => o.name).join(', ')} and others); their Polymarket prices are tiny and the model leaves them out, so the model's chances add to 100% over the six while Polymarket's add to {prob(s.pm_sum_all)}. The market resolves on "a consensus of credible reporting" of market cap at the close, not on Yahoo's figure.</p>
        <p>The edge ignores Polymarket's fees and spread and the model's own error: a gap of a point or two can be the spread or a bad volatility estimate, not a mispricing. A lognormal model misses fat tails, jumps and news, so it can give a trailing company a smaller chance than a market that allows for surprises. The measurement above is the only evidence here on whether big gaps close, and it makes no claim that they do.</p>
      </More>
    </div>
  )
}

export function CrossVenue() {
  const [selInit, saveSel] = saved<string>('xv-company', 'AAPL', isTicker)
  const [sel, setSel] = useState(selInit)
  const meta = useQuery('meta', api.meta)
  const q = useQuery('lab:xv:summary', () => request<Summary>(`${BASE}/summary`), 60_000)
  return (
    <Ready q={q} h={700} failed="Polymarket or the stock data did not load" fallback={<PanelSkeletons n={4} blocks={[40, 160, 60]} />}>
      {(s) => <Body s={s} tz={meta.data?.display_timezone ?? 'UTC'} sel={sel} setSel={(t) => { setSel(t); saveSel(t) }} />}
    </Ready>
  )
}
