// Brief sections about money: foreign flow (a proxy, filled in later) and market breadth.
import type { Brief } from '../api'
import { Info, More } from '../components/ui'
import { BarChart } from '../desk/ReportVisuals'
import { fmtNum } from '../lib/format'
import { LineChart, xAxis, type Line } from '../quant/charts'
import { dir, rupiah, shortDate } from './fmt'
import { Section, Tile } from './parts'

// ── 5. foreign flow ─────────────────────────────────────────────────────────
function Ranking({ title, rows }: { title: string; rows: { ticker: string; net: number }[] }) {
  return (
    <section className="rep-card" aria-label={title}>
      <header className="rep-card-head"><h3>{title}</h3></header>
      {rows.length ? (
        <table className="rep-table">
          <thead><tr><th scope="col">Ticker</th><th scope="col">Net</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.ticker}>
                <th scope="row">{r.ticker}</th>
                <td className={`num ${dir(r.net)}`}>{rupiah(r.net, { sign: true, approx: true })}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : <p className="mute">None.</p>}
    </section>
  )
}

const BROKER_TYPE: Record<string, string> = { foreign: 'Foreign', domestic: 'Domestic', bumn: 'State-owned' }

/** Top brokers of the day. The exchange publishes one total per broker, so buys and sells cannot be shown apart. */
function Brokers({ b }: { b: NonNullable<NonNullable<Brief['foreign']>['brokers']> }) {
  return (
    <section className="rep-card" aria-label="Most active brokers">
      <header className="rep-card-head">
        <h3>Most active brokers
          <Info label="What this table is">Not top buys and top sells: the exchange's public file gives each broker one total, buys and sells together.
            Which side a broker was on, and broker flow per stock, need a broker login or a paid feed.</Info></h3>
        <span className="mute">whole market · {fmtNum(b.firms, 0)} firms</span>
      </header>
      <table className="rep-table">
        <thead>
          <tr><th scope="col">Code</th><th scope="col" className="bf-left">Broker</th><th scope="col" className="bf-left">Type</th>
            <th scope="col">Value traded</th><th scope="col">Share</th><th scope="col">Trades</th></tr>
        </thead>
        <tbody>
          {b.rows.map((r) => (
            <tr key={r.code}>
              <th scope="row">{r.code}</th>
              <td className="bf-left">{r.name}</td>
              <td className="bf-left">{r.type ? BROKER_TYPE[r.type] ?? r.type : <span className="mute">—</span>}</td>
              <td className="num">{rupiah(r.value)}</td>
              <td className="num">{fmtNum(r.share_pct, 1)}%</td>
              <td className="num">{fmtNum(r.freq, 0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export function ForeignSection({ brief }: { brief: Brief }) {
  const f = brief.foreign
  if (!f) {
    return (
      <Section cols={7} title="Foreign flow">
        <p className="mute selectable">{brief.notes[0] ?? 'Foreign flow is not loaded.'}</p>
      </Section>
    )
  }
  // newest first, ten sessions: one row per session, so more would push the lists far down the page
  const recent = [...f.history].sort((a, b) => b.date.localeCompare(a.date)).slice(0, 10)
  const money = (v: number) => rupiah(v, { sign: true, approx: true })
  return (
    <Section cols={7} title="Foreign flow" aside="≈ proxy" info="Foreign flow is a proxy: foreign shares × close, not broker-reported value." bare>
      <ul className="rep-tiles">
        <Tile label="Buy" value={rupiah(f.buy, { approx: true })} />
        <Tile label="Sell" value={rupiah(f.sell, { approx: true })} />
        <Tile label="Net" value={money(f.net)} tone={dir(f.net) as 'up' | 'dn' | ''} />
        <Tile label="Net 5 sessions" value={money(f.net_5d)} tone={dir(f.net_5d) as 'up' | 'dn' | ''} />
        <Tile label="Net 20 sessions" value={money(f.net_20d)} tone={dir(f.net_20d) as 'up' | 'dn' | ''} />
      </ul>
      <BarChart bars={{
        title: `Net foreign flow, last ${recent.length} sessions (Rp billion, ≈)`, unit: 'bn',
        items: recent.map((h) => ({ label: shortDate(h.date), value: h.net / 1e9 })),
      }} />
      <div className="bf-two">
        <Ranking title="Top net buy" rows={f.top_buy} />
        <Ranking title="Top net sell" rows={f.top_sell} />
      </div>
      {f.brokers ? <More label={`Most active brokers, whole market · ${fmtNum(f.brokers.firms, 0)} firms`}><Brokers b={f.brokers} /></More> : (
        <p className="mute bf-fine selectable">Broker activity is not loaded for this session. “Rebuild with latest data” fetches it for recent sessions.</p>
      )}
    </Section>
  )
}

// ── 6. breadth ──────────────────────────────────────────────────────────────
/** `wide`: no column width of its own (the screen puts it in a stack or on a row alone). */
const unix = (d: string) => Date.parse(d) / 1000

/** How many stocks have been in an uptrend, session by session: a market where few are is the one the IDX strategies lost in. */
function BreadthHistory({ rows }: { rows: NonNullable<Brief['breadth']['history']> }) {
  const lines: Line[] = [
    { key: 'a50', label: 'Above their 50-day average', cls: 'is-s1', pts: rows.map((r) => [unix(r.date), r.above50]) },
    { key: 'a20', label: 'Above their 20-day average', cls: 'is-s3', pts: rows.map((r) => [unix(r.date), r.above20]) },
  ]
  const day = (t: number) => shortDate(new Date(t * 1000).toISOString().slice(0, 10))
  const now = rows[rows.length - 1].above50, ago = rows.at(-21)
  const low = Math.min(...rows.map((r) => r.above50)), high = Math.max(...rows.map((r) => r.above50))
  return (
    <div className="bf-breadth">
      <h3 className="bf-sub">Stocks in an uptrend, last {rows.length} sessions</h3>
      <LineChart lines={lines} h={400} {...xAxis(lines)} xFmt={day} yFmt={(y) => `${fmtNum(y, 0)}%`} label="Share of all IDX stocks above their own 50-day and 20-day average, by session"
        idle={<>{lines.map((l) => <span key={l.key}><i className={`q-key ${l.cls}`} aria-hidden="true" />{l.label} </span>)}</>}
        tip={(x, ys) => <>{day(x)} · 50-day <b>{fmtNum(ys[0], 1)}%</b> · 20-day <b>{fmtNum(ys[1], 1)}%</b></>} />
      <p className="bf-lead selectable">
        <b>{fmtNum(now, 1)}% of all IDX stocks, the small ones included, are above their 50-day average</b>{ago ? <>, against {fmtNum(ago.above50, 1)}% twenty sessions ago</> : null}. The range here is {fmtNum(low, 0)}% to {fmtNum(high, 0)}%.{' '}
        {now < 40 ? 'Under 40%, buying breakouts lost money in our IDX tests: most of them fail when few stocks are rising.'
          : now < 50 ? 'Between 40% and 50% is the middle ground: most of our IDX strategies wait for more than half.'
            : 'Above 50% is the market most of our IDX strategies need before they buy.'}
      </p>
    </div>
  )
}

export function BreadthSection({ brief, wide }: { brief: Brief; wide?: boolean }) {
  const b = brief.breadth
  const total = b.advancers + b.decliners + b.unchanged || 1
  const share = (n: number) => `${fmtNum((n / total) * 100, 0)}%`
  const parts = [
    { k: 'up', word: 'Advancers', n: b.advancers },
    { k: 'down', word: 'Decliners', n: b.decliners },
    { k: 'flat', word: 'Unchanged', n: b.unchanged },
  ] as const
  const rel = b.value_vs_20d
  return (
    <Section cols={wide ? undefined : 5} title="Breadth" aside={`${fmtNum(b.stocks, 0)} stocks`}>
      <div className="bf-stack" role="img" aria-label={parts.map((p) => `${p.n} ${p.word.toLowerCase()}`).join(', ')}>
        {parts.map((p) => <span key={p.k} data-k={p.k} style={{ flexGrow: p.n }} />)}
      </div>
      <ul className="bf-stack-legend">
        {parts.map((p) => (
          <li key={p.k}><i data-k={p.k} aria-hidden="true" />{p.word} <b className="num">{fmtNum(p.n, 0)}</b> <span className="mute num">{share(p.n)}</span></li>
        ))}
      </ul>
      <ul className="rep-tiles">
        <Tile label="Above MA20" value={`${fmtNum(b.above_ma20_pct, 1)}%`} note={`of ${fmtNum(b.stocks, 0)} stocks`} />
        <Tile label="Above MA50" value={`${fmtNum(b.above_ma50_pct, 1)}%`} note={`of ${fmtNum(b.stocks, 0)} stocks`} />
        <Tile label="Value traded" value={rupiah(b.value)}
          note={`${fmtNum(rel, 2)}× its 20-session average (${rel < 1 ? 'below' : 'above'} average)`} />
        <Tile label="Accumulation vs distribution" value={`${fmtNum(b.accumulation, 0)} vs ${fmtNum(b.distribution, 0)}`}
          info="Stocks by money-flow label, estimated from daily bars." />
      </ul>
      {b.history && b.history.length > 1 ? <BreadthHistory rows={b.history} /> : null}
    </Section>
  )
}
