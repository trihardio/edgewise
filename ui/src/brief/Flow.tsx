// Brief sections about money: foreign flow (a proxy, filled in later) and market breadth.
import type { Brief } from '../api'
import { Info, More } from '../components/ui'
import { BarChart } from '../desk/ReportVisuals'
import { fmtNum } from '../lib/format'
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
    </Section>
  )
}
