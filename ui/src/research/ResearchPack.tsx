// The research pack in the Research Analyst's report window: Rassam's CreepyStocks report rebuilt in English from
// free data (src/lemma/research/pack.py). Sections in the report's order: summary and bias, price map and levels,
// flow by size tier, cost distribution, scenarios, evidence matrix, then what is missing and the sources.
// The numbers come from code, not from the bot, so the bot's written answer below can cite them.
import { RefreshCw } from 'lucide-react'
import { useRef } from 'react'
import { api, useQuery, type PackLevel, type ResearchPack } from '../api'
import { BotWait } from '../components/BotWait'
import { DoNotHold } from '../components/DoNotHold'
import { Info, More, Notice } from '../components/ui'
import { BarChart, LevelsChart, MetricTiles, VerdictChip } from '../desk/ReportVisuals'
import { fmtNum, fmtPct, fmtPrice } from '../lib/format'
import { Lead } from '../brief/parts'
import './research.css'

const TIER_LABEL = { large: 'Large', medium: 'Medium', small: 'Small' } as const

function money(v: number, currency: string): string {
  const cur = currency === 'IDR' ? 'Rp' : currency === 'USD' || currency.startsWith('USD') ? '$' : ''
  const a = Math.abs(v)
  const [div, unit] = a >= 1e12 ? [1e12, 'T'] : a >= 1e9 ? [1e9, 'B'] : a >= 1e6 ? [1e6, 'M'] : a >= 1e3 ? [1e3, 'K'] : [1, '']
  return `${v < 0 ? '−' : ''}${cur}${(a / div).toFixed(2)}${unit}`
}
const compact = (v: number) => money(v, '')
/** Flow amounts: money for stocks and crypto; contracts for futures, whose contract size the free data does not give. */
const amount = (p: ResearchPack) => (v: number) =>
  p.flow?.unit === 'contracts' ? `${Math.abs(v) >= 1e3 ? compact(v) : `${v < 0 ? '−' : ''}${Math.round(Math.abs(v))}`} contracts` : money(v, p.currency)
const day =(iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })
const signed = (v: number, d = 2) => fmtPct(v, d) // fmtPct carries the sign

export function ResearchPackView({ symbol }: { symbol: string }) {
  const rebuild = useRef(false)
  const q = useQuery<ResearchPack>(`research-pack:${symbol}`, () => api.researchPack(symbol, rebuild.current))
  const p = q.data

  if (!p) {
    return q.error
      ? <Notice title={`No research pack for ${symbol}`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
      : <BotWait bot="research" move="read" title="Reading up on it">Prices, patterns and the notes that go with them.</BotWait>
  }
  // prices print as the market does (IDX whole ticks, FX 5 decimals); a stock's cost (391.72) keeps its decimals
  const stock = p.market === 'idx' || p.market === 'us'
  const px = (v: number | null | undefined) => (v == null || Number.isInteger(v) || !stock ? fmtPrice(p.symbol, v) : fmtNum(v, 2))
  const amt = amount(p)
  const lots = p.price.lot_size > 1
  const vol = (v: number) => `${compact(v / p.price.lot_size)}${lots ? ' lots' : ''}`
  const v = p.verdict

  return (
    <section className="rp" aria-label={`Research pack for ${p.symbol}`}>
      <header className="rp-head">
        <div>
          <p className="label">Research pack <Info label="How the pack is built">Built by code from free data, no AI.</Info></p>
          <h3>{p.name || p.symbol} <span className="mute">{p.symbol}</span></h3>
          <p className="mute rp-meta">Daily data to {day(p.as_of)}{p.cost && ` · cost distribution to ${day(p.cost.as_of)}`} · built {new Date(p.built_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</p>
        </div>
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => { rebuild.current = true; q.refresh(); rebuild.current = false }} disabled={q.loading}>
          <RefreshCw size={14} strokeWidth={1.6} aria-hidden="true" />{q.loading ? 'Rebuilding…' : 'Rebuild with latest data'}
        </button>
      </header>

      {q.error ? <Notice title="The pack was not rebuilt; this is the one from before">{q.error.message}</Notice> : null}

      {p.avoid ? <DoNotHold d={p.avoid} /> : null}

      {/* 1 · summary */}
      <MetricTiles metrics={[
        { label: 'Last', value: px(p.price.close), note: `${signed(p.price.change_pct)} on the day`, tone: p.price.change_pct >= 0 ? 'good' : 'bad' },
        // no tile for a market without volume (Yahoo's currency bars); the notes say why
        ...(p.price.rvol != null ? [{ label: 'Relative volume', value: p.price.rvol, unit: 'x', note: `${vol(p.price.volume)} vs ${vol(p.price.avg_volume_20)} avg` }] : []),
        ...(p.flow ? [{ label: `Large-tier flow, ${p.flow.sessions.length} sessions`, value: amt(p.flow.large_net_5d),
          note: `${p.flow.positive_sessions} of ${p.flow.sessions.length} sessions positive`, tone: (p.flow.large_net_5d > 0 ? 'good' : 'bad') as 'good' | 'bad' }] : []),
        ...(p.cost ? [{ label: 'Average cost', value: px(p.cost.average), note: `Price ${signed(p.cost.pct_above)} vs cost`, tone: (p.cost.pct_above >= 0 ? 'good' : 'bad') as 'good' | 'bad' }] : []),
      ]} />
      <div className="rp-bias rep-card">
        <div>
          <span className="label">Current bias</span>
          <VerdictChip verdict={v.bias.toUpperCase()} tone={v.tone} />
          <p className="rp-score"><b className="num">{v.score}</b><span className="mute">/{v.max} checklist score, from {v.matrix.length} factor{v.matrix.length === 1 ? '' : 's'}</span></p>
        </div>
        <div>
          <span className="label">Confirmation needed</span>
          <ul className="rp-list">{v.confirm.map((c) => <li key={c}>{c}</li>)}</ul>
        </div>
        <div className="rp-wide"><Lead text={v.conclusion} className="" /></div>
      </div>

      {/* 2 · price map */}
      <LevelsChart symbol={p.chart.symbol} tf={p.chart.tf} levels={p.chart.levels} structure />
      <section className="rep-card" aria-label="Key levels">
        <header className="rep-card-head"><h3>Key levels
          <Info label="How the levels are set">Breakout = high of the {p.range.sessions} sessions before today. Targets = 1.272 and 1.618 extensions of that range ({px(p.range.low)}–{px(p.range.high)}).
            MA20 {px(p.price.ma20)} ({signed(p.price.vs_ma20_pct)}), MA50 {px(p.price.ma50)} ({signed(p.price.vs_ma50_pct)}).</Info></h3><span className="mute">% from the last price</span></header>
        <table className="rep-table">
          <thead><tr><th scope="col">Level</th><th scope="col">Price</th><th scope="col">Distance</th></tr></thead>
          <tbody>{p.levels.map((l) => <LevelRow key={l.key} l={l} px={px} />)}</tbody>
        </table>
      </section>

      {/* 3 · flow */}
      {p.flow && <Flow p={p} />}

      {/* 4 · cost distribution */}
      {p.cost && <CostProfile p={p} px={px} />}

      {/* 5 · scenarios */}
      <section className="rp-scen-wrap" aria-label="Scenario map">
        <div className="rp-scen">
          {p.scenarios.map((s) => (
            <article key={s.name} className="rep-card rp-scen-card" data-tone={s.tone}>
              <h3>{s.name}</h3>
              <dl>
                <dt className="label">Trigger</dt><dd>{s.trigger}</dd>
                <dt className="label">Route</dt><dd>{s.route}</dd>
                <dt className="label">Risk</dt><dd>{s.risk}</dd>
              </dl>
            </article>
          ))}
        </div>
        <p className="rp-wide rp-rule"><span className="label">Execution rule</span>{v.rule}</p>
      </section>

      {/* 6 · verdict */}
      <section className="rep-card" aria-label="Evidence matrix">
        <header className="rep-card-head"><h3>Evidence matrix</h3><span className="mute">Decision level {px(v.decision_level)} · risk line {px(v.risk_line)}</span></header>
        <table className="rep-table rp-matrix">
          <thead><tr><th scope="col">Factor</th><th scope="col">Evidence</th><th scope="col">Reading</th><th scope="col">Points</th></tr></thead>
          <tbody>
            {v.matrix.map((r) => (
              <tr key={r.factor}>
                <th scope="row">{r.factor}</th><td>{r.evidence}</td>
                <td><span className="rp-reading" data-tone={r.tone}>{r.reading}</span></td>
                <td className="num">{r.points === null ? '—' : `${r.points}/2`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {(p.notes.length > 0 || p.sources.length > 0) && (
        <More label={`Notes and sources (${p.notes.length + p.sources.length})`}>
          {p.notes.map((n) => <p key={n}>{n}</p>)}
          <p>Sources: {p.sources.join('; ')}.</p>
        </More>
      )}
    </section>
  )
}

function LevelRow({ l, px }: { l: PackLevel; px: (v: number) => string }) {
  return (
    <tr data-kind={l.kind}>
      <th scope="row">{l.label}</th>
      <td className="num">{l.low != null ? `${px(l.low)}–${px(l.price)}` : px(l.price)}</td>
      <td className="num">{l.key === 'last' ? '—' : signed(l.pct)}</td>
    </tr>
  )
}

export function Flow({ p }: { p: ResearchPack }) {
  const f = p.flow!
  const last = f.sessions[f.sessions.length - 1]
  const tiers = (['large', 'medium', 'small'] as const).map((k) => ({ k, ...last.tiers[k] }))
  const inflow = tiers.reduce((s, t) => s + t.in, 0), outflow = tiers.reduce((s, t) => s + t.out, 0)
  const top = Math.max(...tiers.flatMap((t) => [t.in, t.out]), 1)
  const amt = amount(p)
  const contracts = f.unit === 'contracts'
  const cell = (v: number) => amt(v).replace(' contracts', '') // the table names the unit once, in its header
  const peak = Math.max(...f.sessions.map((s) => Math.abs(s.large_net)), 1)
  const div = contracts ? (peak >= 1e3 ? 1e3 : 1) : peak >= 1e9 ? 1e9 : 1e6
  const unit = contracts ? (div === 1e3 ? 'thousand contracts' : 'contracts') : `${p.currency === 'IDR' ? 'Rp' : '$'} ${div === 1e9 ? 'billions' : 'millions'}`
  const how = f.method === 'taker'
    ? 'Each 1-minute bar is split by Binance\'s taker-buy volume (aggressive buying vs selling).'
    : 'Each 1-minute bar counts as one trade: closing up on the minute before = inflow, down = outflow (tick rule).'
  return (
    <div className="rp-two">
      <section className="rep-card" aria-label="Order flow by size tier">
        <header className="rep-card-head"><h3>Order flow, {day(last.date)}{contracts && ' (contracts)'}
          <Info label="How this flow is estimated">
            Gross {amt(inflow + outflow)}: inflow is {outflow ? (inflow / outflow).toFixed(2) : '—'}x outflow.
            {f.coverage_pct != null && ` The 1-minute bars hold ${f.coverage_pct.toFixed(0)}% of the day's volume (the closing auction is not in them).`}{' '}
            Free stand-in for "big money": real trade sizes need the paid running-trade feed. {how} Large = the top 10% of minutes by {contracts ? 'contracts traded' : 'traded value'}{' '}
            (≥ {amt(f.large_min)}), medium = the next 40%, small = the rest.</Info></h3><span className="mute">net {amt(inflow - outflow)}</span></header>
        <table className="rep-table rp-flow">
          <thead><tr><th scope="col">Tier</th><th scope="col">Inflow</th><th scope="col" aria-label="Inflow and outflow bars" /><th scope="col">Outflow</th><th scope="col">Net</th></tr></thead>
          <tbody>
            {tiers.map((t) => (
              <tr key={t.k}>
                <th scope="row">{TIER_LABEL[t.k]}</th>
                <td className="num">{cell(t.in)}</td>
                <td className="rp-mirror" aria-hidden="true">
                  <span className="rp-in" style={{ width: `${(50 * t.in) / top}%` }} />
                  <span className="rp-out" style={{ width: `${(50 * t.out) / top}%` }} />
                </td>
                <td className="num">{cell(t.out)}</td>
                <td className="num" data-tone={t.in >= t.out ? 'good' : 'bad'}>{cell(t.in - t.out)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <div className="rp-stack">
        <BarChart bars={{ title: `Large-tier net flow per session (${unit})`, items: f.sessions.map((s) => ({ label: day(s.date), value: Math.round((s.large_net / div) * 100) / 100 })) }} />
      </div>
    </div>
  )
}

function CostProfile({ p, px }: { p: ResearchPack; px: (v: number) => string }) {
  const c = p.cost!
  const last = p.price.close
  const rows = c.rows
  const max = Math.max(...rows.map((r) => r.shares), 1)
  const total = rows.reduce((s, r) => s + r.shares, 0) || 1
  const lo = rows[0].price, hi = rows[rows.length - 1].price
  const H = 300, rowH = H / rows.length
  const y = (price: number) => H - ((price - lo) / (hi - lo || 1)) * (H - rowH) - rowH / 2
  const mark = (price: number) => Math.min(H, Math.max(0, y(price)))
  return (
    <div className="rp-two">
      <section className="rep-card" aria-label="Position cost distribution">
        <header className="rep-card-head"><h3>Position cost distribution
          <Info label="How the cost distribution is estimated">Estimated from volume, not holder records: all {compact(c.shares)} shares start at the first bar's prices, then each session
            hands over volume ÷ shares of every row to that session's high–low range (AlphaViz's Position Cost Distribution, TradingView).
            In profit: share of holdings bought at or below the last price. Cost range: lowest and highest price still holding shares.</Info></h3><span className="mute">{c.window} sessions</span></header>
        <svg className="rp-profile" viewBox={`0 0 400 ${H}`} preserveAspectRatio="none" role="img"
          aria-label={`Holdings by purchase price from ${px(c.low)} to ${px(c.high)}. Average cost ${px(c.average)}; ${c.profit_ratio.toFixed(1)}% bought at or below the last price ${px(last)}.`}>
          {rows.map((r) => (
            <rect key={r.price} x={0} y={y(r.price) - rowH / 2} height={Math.max(rowH - 0.5, 0.5)} width={(380 * r.shares) / max}
              className={r.price <= last ? 'rp-held-up' : 'rp-held-down'}>
              <title>{`${px(r.price)}: ${((100 * r.shares) / total).toFixed(2)}% of shares`}</title>
            </rect>
          ))}
          <line className="rp-mark-last" x1={0} x2={400} y1={mark(last)} y2={mark(last)} />
          <line className="rp-mark-cost" x1={0} x2={400} y1={mark(c.average)} y2={mark(c.average)} />
        </svg>
        <p className="rp-legend mute">
          <span><i className="rp-key rp-held-up" />Bought at or below the last price</span>
          <span><i className="rp-key rp-held-down" />Bought above it</span>
          <span><i className="rp-key-line rp-key-last" />Last {px(last)}</span>
          <span><i className="rp-key-line rp-key-cost" />Average cost {px(c.average)}</span>
        </p>
      </section>
      <div className="rp-stack">
        <MetricTiles metrics={[
          { label: 'Average cost', value: px(c.average), note: `${signed(-((1 - c.average / last) * 100))} from the last price` },
          { label: 'Above cost', value: Math.round(c.pct_above * 100) / 100, unit: '%', tone: c.pct_above >= 0 ? 'good' : 'bad', note: `${px(last - c.average)} per share` },
          { label: 'In profit', value: Math.round(c.profit_ratio * 10) / 10, unit: '%', note: 'bought at or below last' },
          { label: 'Cost range', value: `${px(c.low)}–${px(c.high)}`, note: 'lowest to highest held' },
        ]} />
      </div>
    </div>
  )
}
