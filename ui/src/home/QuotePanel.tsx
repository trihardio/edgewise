// Home's right column: Stockbit's quote panel rebuilt on free data (GET /api/snapshot, daily bars only).
// Where Stockbit shows its order book there is a ladder of key levels; where it shows the running trade,
// the recent sessions. Foreign flow and trade counts need a paid feed, so their cells hold gap, range and ATR.
// Nothing here places an order: live execution is off, and the one action opens the trade planner.
import type { ReactNode } from 'react'
import { api, useQuery, type IdxLimits, type Level, type Meta, type Snapshot } from '../api'
import { venueOf } from '../chart/state'
import { DoNotHold } from '../components/DoNotHold'
import { Notice, Skeleton, Term } from '../components/ui'
import { fmtNum, fmtPct, fmtPrice, fmtSigned, priceDecimals, tickerOf, tone } from '../lib/format'
import { setState } from '../lib/store'

const NF = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 })
const ok = (v: number | null | undefined): v is number => v !== null && v !== undefined && Number.isFinite(v)
const compact = (v: number | null | undefined) => (ok(v) ? NF.format(v) : '—')
const times = (v: number | null | undefined) => (ok(v) ? fmtNum(v, 2) + '×' : '—')
const pct = (a: number, b: number) => (b ? (100 * a) / b : null)
// daily bars are stamped 00:00 UTC on their own date: read the date in UTC, or New York shows the day before
const DAY = new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', day: '2-digit', month: 'short' })
const DAY_Y = new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', day: '2-digit', month: 'short', year: 'numeric' })

function Stat({ label, title, value, cls = '' }: { label: ReactNode; title: string; value: string; cls?: string }) {
  return (
    <div className="qp-stat" title={title}>
      <dt>{label}</dt>
      <dd className={'num ' + cls}>{value}</dd>
    </div>
  )
}

function Stats({ s, lot }: { s: Snapshot; lot: number }) {
  const st = s.stats, p = (v: number | null) => fmtPrice(s.symbol, v)
  const vsPrev = (v: number) => tone(v - st.prev_close)
  const idx = s.market === 'idx'
  const fx = s.market === 'forex' // FX has no volume: show a dash, never 0
  return (
    <dl className="qp-stats">
      <Stat label="Open" title="Open of the last daily bar" value={p(st.open)} cls={vsPrev(st.open)} />
      <Stat label="High" title="High of the last daily bar" value={p(st.high)} cls={vsPrev(st.high)} />
      <Stat label="Low" title="Low of the last daily bar" value={p(st.low)} cls={vsPrev(st.low)} />
      <Stat label="Prev" title="Previous close" value={p(st.prev_close)} />
      <Stat label="Gap" title="Open against the previous close" value={fmtPct(pct(st.open - st.prev_close, st.prev_close))} cls={tone(st.open - st.prev_close)} />
      <Stat label="Range" title="High minus low, as % of the previous close" value={fmtPct(pct(st.high - st.low, st.prev_close)).replace('+', '')} />
      <Stat label={<Term k="atr">ATR</Term>} title="Average true range, 14 days" value={p(st.atr_14)} />
      <Stat label="ATR %" title="ATR as % of the last price: a normal day's move" value={fmtPct(st.atr_pct).replace('+', '')} />
      <Stat label={idx ? 'Lot' : 'Vol'} title={idx ? `Volume in lots of ${lot} shares` : 'Volume'} value={fx ? '—' : compact(idx ? st.lots : st.volume)} />
      <Stat label="Val ≈" title="Estimated value traded: volume × typical price. The exact figure needs the exchange's trade feed." value={fx ? '—' : compact(st.value_est)} />
      <Stat label={idx ? 'Avg lot' : 'Avg vol'} title="Average daily volume over the 20 sessions before this one" value={fx ? '—' : compact(ok(st.avg_volume_20) && idx ? st.avg_volume_20 / lot : st.avg_volume_20)} />
      <Stat label={<Term k="rvol">RVOL</Term>} title="Relative volume: this bar's volume against the 20-session average. Below 1× while a session is still trading is normal." value={fx ? '—' : times(st.rel_volume)} />
    </dl>
  )
}

function Limits({ s, l, today }: { s: Snapshot; l: IdxLimits; today: boolean }) {
  return (
    <div className="qp-block qp-limits">
      <div className="qp-head">
        <h3 className="label">Price limits</h3>
        <span className="home-note">{today ? 'Today, from the previous close' : 'Next session, from the last close'}</span>
      </div>
      <div className="qp-lim">
        <span title="Auto rejection atas: the highest price the exchange accepts this session">
          ARA <b className="num up">{fmtPrice(s.symbol, l.ara)}</b> <small className="num">{fmtPct(pct(l.ara - s.last, s.last))}</small>
        </span>
        <span title="Auto rejection bawah: the lowest price the exchange accepts this session">
          ARB <b className="num dn">{fmtPrice(s.symbol, l.arb)}</b> <small className="num">{fmtPct(pct(l.arb - s.last, s.last))}</small>
        </span>
        <span title="Fraksi harga: the price step at the reference price">Tick <b className="num">{fmtNum(l.tick, 0)}</b></span>
        {l.provisional && <span className="qp-prov" title="These limits are provisional: BEI has not confirmed this rule set yet. Check the exchange's notice before relying on them.">provisional</span>}
      </div>
      {l.stale && <p className="qp-warn">These BEI bands were set to expire on {l.valid_until}. Update them in config/markets.yaml.</p>}
    </div>
  )
}

function Range52({ s }: { s: Snapshot }) {
  const { high_52w: hi, low_52w: lo } = s.stats
  const at = hi > lo ? Math.min(1, Math.max(0, (s.last - lo) / (hi - lo))) : 0.5
  return (
    <div className="qp-block">
      <div className="qp-head">
        <h3 className="label">52-week range</h3>
        <span className="home-note num">{fmtPct(pct(s.last - hi, hi))} from the high</span>
      </div>
      <div className="qp-range" role="img" aria-label={`Last price sits ${Math.round(at * 100)}% of the way from the 52-week low to the high`}>
        <span className="num">{fmtPrice(s.symbol, lo)}</span>
        <span className="qp-track"><i style={{ left: `${at * 100}%` }} /></span>
        <span className="num">{fmtPrice(s.symbol, hi)}</span>
      </div>
    </div>
  )
}

function Ladder({ s }: { s: Snapshot }) {
  const row = (l: Level) => (
    <li key={l.price} className="qp-lv">
      <span className="num">{fmtPrice(s.symbol, l.price)}</span>
      <span className="num qp-lv-dist">{fmtPct(l.dist_pct)}</span>
      <span className="qp-lv-label" title={l.label}>{l.label}</span>
    </li>
  )
  return (
    <section className="qp-block" aria-label="Key levels">
      <div className="qp-head">
        <h3 className="label">Key levels</h3>
        <span className="home-note"><Term k="support">Resistance above, support below</Term></span>
      </div>
      <p className="plain">Earlier highs and lows, with how far each is from the last price.</p>
      <ol className="qp-ladder">
        {s.levels.above.map(row)}
        <li className="qp-lv qp-lv-last" aria-label="Last price">
          <b className="num">{fmtPrice(s.symbol, s.last)}</b><span className="qp-lv-dist">Last</span><span />
        </li>
        {s.levels.below.map(row)}
      </ol>
    </section>
  )
}

function Sessions({ s, lot }: { s: Snapshot; lot: number }) {
  const idx = s.market === 'idx'
  return (
    <section className="qp-block" aria-label="Recent sessions">
      <div className="qp-head"><h3 className="label">Recent sessions</h3></div>
      <table className="qp-hist">
        <thead>
          <tr><th scope="col">Date</th><th scope="col">Close</th><th scope="col">Chg</th><th scope="col">{idx ? 'Lot' : 'Vol'}</th><th scope="col" title="Relative volume against the 20 sessions before">RVOL</th></tr>
        </thead>
        <tbody className="num">
          {s.history.map((h) => (
            <tr key={h.t}>
              <td>{DAY.format(h.t * 1000)}</td>
              <td>{fmtPrice(s.symbol, h.c)}</td>
              <td className={tone(h.chg_pct)}>{fmtPct(h.chg_pct)}</td>
              <td>{s.market === 'forex' ? '—' : compact(idx ? h.v / lot : h.v)}</td>
              <td>{s.market === 'forex' ? '—' : times(h.rel_volume)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export default function QuotePanel({ meta, symbol, idxOpen }: { meta: Meta; symbol: string; idxOpen: boolean }) {
  const q = useQuery('snapshot:' + symbol, () => api.snapshot(symbol), 60_000)
  const s = q.data
  const lot = meta.markets.idx.lot_size || 100

  let body
  if (!s && q.loading) body = <div className="home-skel">{[48, 120, 30, 200].map((h, i) => <Skeleton key={i} h={h} />)}</div>
  else if (!s) body = (
    <Notice title={`${tickerOf(symbol)} did not load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
      {q.error?.message ?? 'No data.'}
    </Notice>
  )
  else body = (
    <>
      <header className="qp-top">
        <h2><b>{tickerOf(symbol)}</b><span>{venueOf(symbol, meta)}</span></h2>
        <span className="figure num">{fmtPrice(symbol, s.last)}</span>
        <span className={'qp-chg num ' + tone(s.change)}>{fmtSigned(s.change, priceDecimals(symbol, s.last))} ({fmtPct(s.change_pct)})</span>
        <span className="qp-asof">Daily bar of {DAY_Y.format(s.t * 1000)}{q.error ? ' · not refreshed: ' + q.error.message : ''}</span>
      </header>
      {s.avoid && <DoNotHold d={s.avoid} />}
      <Stats s={s} lot={lot} />
      {s.limits && <Limits s={s} l={idxOpen ? s.limits.session : s.limits.next} today={idxOpen} />}
      <Range52 s={s} />
      <Ladder s={s} />
      <Sessions s={s} lot={lot} />
    </>
  )

  return (
    <aside className="panel home-pane qp" aria-label={`${tickerOf(symbol)} quote`}>
      <div className="qp-scroll"><div className="arrive-fade" key={`${symbol}:${s ? 'ready' : 'wait'}`}>{body}</div></div>
      <div className="qp-foot">
        <button type="button" className="btn btn-primary" onClick={() => setState({ view: 'plan' })}>Plan this trade</button>
        <span>Paper only: Lemma sends no orders.</span>
      </div>
    </aside>
  )
}
