// Brief → Stock analysis: pick any IDX stock and read it top-down (GET /api/stock/analysis, free data, no AI at
// runtime). The verdict and key insights come first; the detail sits in tabs named after a broker app's stock page
// (Market data, Technical, Company, Ownership, Financials, Corporate action), so every panel has a home. A panel with
// no free source says so and why; it is never left blank or filled with a guess. The Research Analyst bot is a button:
// it runs on Rassam's Claude plan, so the forecast is shown first and the click is the go.
import { useEffect, useMemo, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { api, useQuery, type Bot, type StockAction, type StockAnalysis, type StockSection, type StockTable } from '../api'
import { DoNotHold } from '../components/DoNotHold'
import { Info, More, Notice, Segmented, Stat, usePresence } from '../components/ui'
import { BarChart, VerdictChip } from '../desk/ReportVisuals'
import { Waiting } from './Waiting'
import { fmtNum } from '../lib/format'
import { Flow, ResearchPackView } from '../research/ResearchPack'
import { HorizonsPanel } from './Horizons'
import { AnalystCard } from './AnalystCard'
import { AverageDown, ConceptsSection } from './Knowledge'
import { dir, KIND_LABEL, pct, rupiah, shortDate, TIER_LABEL } from './fmt'
import { FileTile } from '../research/FileTile'
import { Lead, Section, Tile, Answer } from './parts'
import { PickCard } from './Picks'
import { takeHandoff } from '../lib/handoff'
import { getState, setState } from '../lib/store'

const TABS = ['Summary', 'Market data', 'Technical', 'Concepts', 'Average down', 'Company', 'Ownership', 'Financials', 'Corporate action'] as const
type Tab = (typeof TABS)[number]
const px = (v: number | null | undefined) => (v == null ? '—' : fmtNum(v, Number.isInteger(v) ? 0 : 2))

// ── picker ──────────────────────────────────────────────────────────────────
function Picker({ value, onPick }: { value: string; onPick: (t: string) => void }) {
  const list = useQuery('stock-list', api.stockList)
  const [text, setText] = useState(value)
  const [open, setOpen] = useState(false)
  const q = text.trim().toUpperCase()
  const hits = useMemo(() => {
    const all = list.data?.stocks ?? []
    if (!q) return []
    const starts = all.filter((s) => s.ticker.startsWith(q))
    const names = all.filter((s) => !s.ticker.startsWith(q) && s.name.toUpperCase().includes(q))
    return [...starts, ...names].slice(0, 8)
  }, [list.data, q])
  const go = (t: string) => { setText(t); setOpen(false); onPick(t) }
  const shown = usePresence(open && hits.length > 0)
  const kept = useRef(hits) // the matches stay while the list shrinks away
  if (hits.length) kept.current = hits
  return (
    <form className="sa-pick" role="search" onSubmit={(e) => { e.preventDefault(); if (hits[0] || q) go(hits[0]?.ticker ?? q) }}>
      <label className="sr-only" htmlFor="sa-sym">IDX stock code or company name</label>
      <input id="sa-sym" className="input num" placeholder="IDX code or name, e.g. BBRI" autoComplete="off" spellCheck={false}
        value={text} onChange={(e) => { setText(e.target.value); setOpen(true) }} onFocus={() => setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 120)} aria-controls="sa-hits" aria-expanded={open && hits.length > 0} />
      <button type="submit" className="btn btn-quiet btn-sm">Analyse</button>
      {shown && (
        <ul id="sa-hits" className="sa-hits float-in" data-leaving={shown === 'leaving' || undefined} role="listbox" aria-label="Matching stocks">
          {kept.current.map((s) => (
            <li key={s.ticker} role="option" aria-selected={s.ticker === value}>
              <button type="button" onMouseDown={(e) => e.preventDefault()} onClick={() => go(s.ticker)}>
                <b className="num">{s.ticker}</b><span className="mute bf-ellipsis">{s.name}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </form>
  )
}

// ── shared pieces ───────────────────────────────────────────────────────────
function Table({ t, prose = t.prose }: { t: StockTable; prose?: boolean }) {
  return (
    <section className="rep-card" aria-label={t.title}>
      <header className="rep-card-head"><h3>{t.title}{t.note && t.note.length > 40 ? <Info label={`About ${t.title}`}>{t.note}</Info> : null}</h3>{t.note && t.note.length <= 40 ? <span className="mute">{t.note}</span> : null}</header>
      <div className="sa-scroll">
        <table className="rep-table sa-table">
          <thead><tr>{t.columns.map((c, i) => <th key={c + i} scope="col" className={i && !prose ? undefined : 'bf-left'}>{c}</th>)}</tr></thead>
          <tbody>
            {t.rows.map((r, i) => (
              <tr key={i}>
                {r.map((c, j) => j === 0
                  ? <th key={j} scope="row" className="bf-left">{c ?? '—'}</th>
                  : <td key={j} className={prose ? 'bf-left' : typeof c === 'number' ? `num ${c < 0 ? 'dn' : ''}` : 'num'}>{c == null ? '—' : typeof c === 'number' ? fmtNum(c, Number.isInteger(c) ? 0 : 2) : c}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

/** A section the backend laid out (company, ownership, financials). Missing = say so, with the reason when known. */
function Laid({ s, name, errors }: { s: StockSection | null; name: string; errors: string[] }) {
  if (!s) {
    const why = errors.find((e) => e.toLowerCase().includes(name.toLowerCase())) ?? errors.find((e) => e.startsWith('Company data'))
    return <Notice title={`${name} is not available for this stock`}>{why ?? 'The exchange\'s public pages returned nothing for it.'}</Notice>
  }
  return (
    <>
      {s.headline ? <Lead className="sa-lead selectable" text={s.headline} prefix={<><VerdictChip verdict={name} tone={s.tone ?? 'neutral'} />{' '}</>} /> : null}
      {s.flags?.length ? (
        <Section title="What's wrong">
          <ul className="sa-list selectable">{s.flags.map((f) => <li key={f}>{f}</li>)}</ul>
        </Section>
      ) : null}
      {s.about ? <Section title="About"><Lead className="selectable sa-prose" text={s.about} /></Section> : null}
      {s.tiles?.length ? <ul className="rep-tiles">{s.tiles.map((t) => <Tile key={t.label} label={t.label} value={t.value} note={t.note && t.note.length > 70 ? undefined : t.note} info={t.note && t.note.length > 70 ? t.note : undefined} />)}</ul> : null}
      {s.tables?.map((t) => <Table key={t.title} t={t} />)}
      {s.notes?.length ? <More label={`Notes (${s.notes.length})`}><ul className="bf-notes selectable">{s.notes.map((n) => <li key={n}>{n}</li>)}</ul></More> : null}
      {s.as_of ? <p className="mute bf-fine">As of {s.as_of}.</p> : null}
    </>
  )
}

// ── Summary ─────────────────────────────────────────────────────────────────
function Summary({ a, bots }: { a: StockAnalysis; bots: Bot[] | undefined }) {
  const s = a.summary
  const fired = a.setups.strategies.filter((x) => x.fired).length
  return (
    <>
      <Answer say={<>{a.ticker} reads <span className={s.tone === 'good' ? 'up' : s.tone === 'bad' ? 'dn' : ''}>{s.bias.toLowerCase()}</span>.</>}
        figs={[
          ...(s.score != null && s.max != null ? [{ label: 'Score', value: `${fmtNum(s.score, 1)} of ${fmtNum(s.max, 0)}` }] : []),
          { label: 'Strategies fired', value: `${fired} of ${a.setups.strategies.length}`, note: 'on the last close' },
          { label: 'Paper plans', value: `${a.setups.plans.length}`, note: a.setups.plans.length ? 'see Trade plan below' : 'none today' },
            ...(a.setups.brief ? [{ label: 'Liquidity group', value: <span className="bf-say-word">{TIER_LABEL[a.setups.brief.tier]}</span>, note: a.setups.brief.flow_label }] : [{ label: 'Liquidity', value: <span className="bf-say-word">Below the floor</span> }]),
        ]}>
        <Lead text={s.do} prefix={<b>What to do: </b>} />
      </Answer>
      <HorizonsPanel h={a.horizons} name={a.ticker} />
      <AnalystCard a={a} bots={bots} />
      <div className="bf-two">
        <Section title="Key insights" info="The five facts that carry the read.">
          <ul className="sa-insights">
            {s.insights.map((k) => (
              <li key={k.title} data-tone={k.tone}><b>{k.title}.</b> <span className="selectable">{k.text}</span></li>
            ))}
            {s.insights.length === 0 ? <li className="mute">Nothing measurable to report yet.</li> : null}
          </ul>
        </Section>
        <div className="bf-stack-col">
          <Section title="What's wrong">
            {s.wrong.length ? <ul className="sa-list selectable">{s.wrong.map((w) => <li key={w}>{w}</li>)}</ul>
              : <p className="mute">No red flag in the data on this page. <Info label="Not a clean bill">That is not a clean bill: see “What free data cannot show” below.</Info></p>}
          </Section>
          <Section title="What to watch">
            <ul className="sa-list selectable">{s.watch.map((w) => <li key={w}>{w}</li>)}</ul>
          </Section>
        </div>
      </div>
      {s.scenarios.length ? (
        <Section title="Scenarios" aside="conditions, not forecasts" bare>
          <div className="sa-scen">
            {s.scenarios.map((c) => (
              <article key={c.name} className="rep-card" data-tone={c.tone}>
                <h3>{c.name}</h3>
                <dl className="sa-kv selectable">
                  <dt>Trigger</dt><dd>{c.trigger}</dd><dt>Route</dt><dd>{c.route}</dd><dt>Risk</dt><dd>{c.risk}</dd>
                </dl>
              </article>
            ))}
          </div>
        </Section>
      ) : null}
      <Section title="Trade plan" aside={`grade ${a.setups.min_grade} or better · paper only`} info={`A plan needs a strategy graded ${a.setups.min_grade} or better. Paper only.`} bare>
        {a.setups.plans.length ? <div className="bf-picks">{a.setups.plans.map((p) => <PickCard key={p.strategy?.spec ?? p.symbol} p={p} />)}</div>
          : <p className="mute selectable">No plan today. <Info label="Why no plan">{a.setups.note}</Info></p>}
        <details className="rep-card sa-more">
          <summary>Strategies checked on the last close <span className="mute num">{a.setups.strategies.length} checked · {fired} fired</span></summary>
          <table className="rep-table sa-table">
            <thead><tr><th scope="col" className="bf-left">Strategy</th><th scope="col">Grade</th><th scope="col">Kind</th><th scope="col">Fired?</th><th scope="col" className="bf-left">Note</th></tr></thead>
            <tbody>
              {a.setups.strategies.map((x) => (
                <tr key={x.spec}>
                  <th scope="row" className="bf-left">{x.name}</th>
                  <td className="num">{x.grade ?? 'none'}</td>
                  <td>{KIND_LABEL[x.kind]}</td>
                  <td>{x.fired == null ? <span className="mute">not checked</span> : x.fired ? <b className="up">Yes</b> : 'No'}</td>
                  <td className="bf-left mute selectable">{x.error ?? (x.eligible ? 'May make a pick' : x.why)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      </Section>
      <details className="rep-card sa-more">
        <summary>What free data cannot show <span className="mute num">{a.unavailable.length} panels</span></summary>
        <table className="rep-table sa-table">
          <thead><tr><th scope="col" className="bf-left">Panel</th><th scope="col" className="bf-left">Why, and what is shown instead</th><th scope="col" className="bf-left">Needs</th></tr></thead>
          <tbody>{a.unavailable.map((u) => <tr key={u.panel}><th scope="row" className="bf-left">{u.panel}</th><td className="bf-left selectable">{u.why}</td><td className="bf-left">{u.needs}</td></tr>)}</tbody>
        </table>
      </details>
    </>
  )
}

// ── Market data ─────────────────────────────────────────────────────────────
const MARKET = ['Session', 'Price performance', 'Foreign flow', 'Order book', 'Broker analysis', 'Buy / sell pressure'] as const

/** What the panel stands in for, and why the real one is not here: one line above each substitute. */
function Instead({ a, i }: { a: StockAnalysis; i: number }) {
  const u = a.unavailable[i]
  return u ? <p className="bf-status sa-instead" role="note"><b>{u.panel.split(' (')[0]}:</b> <span className="bf-status-note">free substitute shown</span><Info label={`Why ${u.panel.split(' (')[0]} is a substitute`}>{u.why} Needs {u.needs}.</Info></p> : null
}
const lotsFmt = (v: number) => (v >= 1e6 ? `${fmtNum(v / 1e6, 2)}M` : v >= 1e4 ? `${fmtNum(v / 1e3, 1)}K` : fmtNum(v, 0))

function Queue({ a }: { a: StockAnalysis }) {
  const q = a.queue
  if (!q?.rows.length) return <Notice title="No closing queue for this stock yet">The exchange's daily file carries it from 28 Oct 2026 in the cache; this stock has no session there, or the analysis was built before it was added. Refresh.</Notice>
  const r = q.rows[0]
  const avg = q.rows.filter((x) => x.bid_share_pct != null).map((x) => x.bid_share_pct!)
  const mean = avg.length ? avg.reduce((x, y) => x + y, 0) / avg.length : null
  return (
    <Section title="Closing queue" aside={`last ${q.rows.length} sessions`} info="Best bid and offer left in the queue at each close." bare>
      <ul className="rep-tiles">
        <Tile label={`Best bid, ${shortDate(r.date)}`} value={r.bid ? px(r.bid) : 'None'} note={r.bid ? `${lotsFmt(r.bid_lots)} lots waiting` : 'no buyer left in the queue'} tone={r.bid ? '' : 'dn'} />
        <Tile label="Best offer" value={r.offer ? px(r.offer) : 'None'} note={r.offer ? `${lotsFmt(r.offer_lots)} lots waiting` : 'no seller left in the queue'} tone={r.offer ? '' : 'up'} />
        <Tile label="Bid share at the close" value={r.bid_share_pct == null ? '—' : `${fmtNum(r.bid_share_pct, 0)}%`}
          note={mean == null ? undefined : `${fmtNum(mean, 0)}% on average over ${avg.length} sessions`} tone={r.bid_share_pct == null ? '' : r.bid_share_pct >= 60 ? 'up' : r.bid_share_pct <= 40 ? 'dn' : ''} />
        <Tile label="Spread" value={r.spread_ticks == null ? '—' : `${r.spread_ticks} tick${r.spread_ticks === 1 ? '' : 's'}`} note={`close ${px(r.close)}`} />
      </ul>
      <section className="rep-card" aria-label="Closing queue by session">
        <div className="sa-scroll sa-tall">
          <table className="rep-table sa-table">
            <thead><tr><th scope="col" className="bf-left">Date</th><th scope="col">Close</th><th scope="col">Bid lots</th><th scope="col">Bid</th>
              <th scope="col">Offer</th><th scope="col">Offer lots</th><th scope="col" className="bf-left sa-rangecol">Bid share</th></tr></thead>
            <tbody>
              {q.rows.map((x) => (
                <tr key={x.date}>
                  <th scope="row" className="bf-left num">{shortDate(x.date)}</th>
                  <td className="num">{px(x.close)}</td>
                  <td className="num">{x.bid ? lotsFmt(x.bid_lots) : '—'}</td>
                  <td className="num up">{x.bid ? px(x.bid) : <span className="mute">none</span>}</td>
                  <td className="num dn">{x.offer ? px(x.offer) : <span className="mute">none</span>}</td>
                  <td className="num">{x.offer ? lotsFmt(x.offer_lots) : '—'}</td>
                  <td className="sa-rangecol">
                    {x.bid_share_pct == null ? <span className="mute">—</span> : (
                      <span className="sa-split" role="img" aria-label={`Bid share ${fmtNum(x.bid_share_pct, 0)}%`}>
                        <i style={{ width: `${x.bid_share_pct}%` }} /><span className="num">{fmtNum(x.bid_share_pct, 0)}%</span>
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <More label="About the closing queue"><p>{q.note}</p></More>
    </Section>
  )
}

function Brokers({ a }: { a: StockAnalysis }) {
  const f = a.foreign
  const b = a.brokers
  const keys = ['1D', '1W', '1M'].filter((k) => f?.periods[k])
  return (
    <>
      {keys.length ? (
        <Section cols={5} title="Foreign vs domestic, this stock" aside="≈ rupiah" info="The exchange's foreign buy and sell for this stock. Session by session in Market data → Foreign flow." bare>
          <ul className="rep-tiles">
            {keys.map((k) => {
              const p = f!.periods[k]
              return <Tile key={k} label={`Foreign net, ${k}`} value={p.flat ? 'About flat' : rupiah(p.net, { sign: true, approx: true })}
                tone={p.flat ? '' : dir(p.net) as 'up' | 'dn' | ''}
                note={p.foreign_share_pct == null ? undefined : `foreign ${fmtNum(p.foreign_share_pct, 0)}% / domestic ${fmtNum(100 - p.foreign_share_pct, 0)}% of turnover`} />
            })}
          </ul>
        </Section>
      ) : null}
      {b?.rows.length ? (
        <Section cols={7} title="Most active brokers, whole market" aside={`session ${shortDate(b.date)}`} info="All stocks together, not this stock alone." bare>
          <section className="rep-card" aria-label="Most active brokers">
            <table className="rep-table sa-table">
              <thead><tr><th scope="col" className="bf-left">Code</th><th scope="col" className="bf-left">Broker</th><th scope="col">Value</th><th scope="col">Share</th><th scope="col">Trades</th></tr></thead>
              <tbody>
                {b.rows.map((r) => (
                  <tr key={r.code}>
                    <th scope="row" className="bf-left num">{r.code}</th><td className="bf-left">{r.name}</td>
                    <td className="num">{rupiah(r.value)}</td><td className="num">{fmtNum(r.share_pct, 1)}%</td><td className="num">{r.freq == null ? '—' : fmtNum(r.freq, 0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
          <More label="About broker activity"><p>{b.note}</p></More>
        </Section>
      ) : <Notice title="Broker activity is not loaded for this session">“Rebuild with latest data” on the IDX brief fetches it.</Notice>}
    </>
  )
}

function Pressure({ a }: { a: StockAnalysis }) {
  const d = a.pressure
  const chart = d ? d.rows.slice().reverse() : []
  return (
    <>
      {a.pack?.flow ? <Flow p={a.pack} /> : <Notice title="No 1-minute flow estimate">Yahoo's 1-minute bars were not available for this stock. The daily estimate below still works.</Notice>}
      {d ? (
        <Section title="Daily pressure" aside="estimate" info="Where each close sits in its day's range × value traded." bare>
          <ul className="rep-tiles">
            <Tile label="Last 5 sessions" value={rupiah(d.net_5, { sign: true, approx: true })} tone={dir(d.net_5) as 'up' | 'dn' | ''} />
            <Tile label={`Last ${d.rows.length} sessions`} value={rupiah(d.net_20, { sign: true, approx: true })} tone={dir(d.net_20) as 'up' | 'dn' | ''}
              note={`${fmtNum((100 * d.net_20) / (d.value_20 || 1), 0)}% of the value traded`} />
            <Tile label="Sessions closing in the upper half" value={`${d.positive} of ${d.rows.length}`} />
          </ul>
          <BarChart bars={{ title: `Daily pressure estimate, last ${chart.length} sessions (Rp billion, ≈)`, unit: 'bn',
            items: chart.map((r) => ({ label: shortDate(r.date), value: r.net / 1e9 })) }} />
          <More label="About this estimate"><p>{d.note}</p></More>
        </Section>
      ) : null}
    </>
  )
}

function Session({ a }: { a: StockAnalysis }) {
  const s = a.snapshot
  const lim = (l: StockAnalysis['snapshot']['limits_next']) => `${px(l.arb)} to ${px(l.ara)}`
  return (
    <>
      <ul className="rep-tiles bf-t4">
        <Tile label="Close" value={px(s.close)} tone={dir(s.change_pct) as 'up' | 'dn' | ''} note={`${pct(s.change_pct)} · previous ${px(s.prev)}`} />
        <Tile label="Open" value={px(s.open)} note={s.open == null ? 'not published for this session' : `${s.prev ? pct(((s.open - s.prev) / s.prev) * 100, 1) : ''} vs previous`} />
        <Tile label="High" value={px(s.high)} note={s.high != null ? `${pct(((s.high - s.close) / s.close) * 100, 1)} from the close` : undefined} />
        <Tile label="Low" value={px(s.low)} note={s.low != null ? `${pct(((s.low - s.close) / s.close) * 100, 1)} from the close` : undefined} />
        <Tile label="Average price" value={px(s.avg_price == null ? null : Math.round(s.avg_price * 100) / 100)} note="value ÷ volume" />
        <Tile label="Value traded" value={rupiah(s.value)} note={`${fmtNum(s.lots, 0)} lots · ${s.freq == null ? '—' : fmtNum(s.freq, 0)} trades`} />
        <Tile label="Market value" value={rupiah(s.market_cap)} note={s.listed_shares == null ? undefined : `${fmtNum(s.listed_shares / 1e9, 2)}B listed shares`} />
        <Tile label="Price limits, next session" value={lim(s.limits_next)}
          note={`ARB ${pct(s.limits_next.arb_pct, 0)} / ARA ${pct(s.limits_next.ara_pct, 0)} · tick ${px(s.limits_next.tick)}`} />
      </ul>
      <More label={`Source and price-limit rules · session ${s.date}`}>
        <p>{s.source}, session {s.date}. {s.limits_next.note} Limit rules are valid until {s.limits_next.valid_until || 'further notice'}.
          {s.limits_today ? ` That session's own limits were ${lim(s.limits_today)}.` : ''}</p>
      </More>
    </>
  )
}

function Performance({ a }: { a: StockAnalysis }) {
  const p = a.performance
  const lo = Math.min(...p.rows.map((r) => r.low)), hi = Math.max(...p.rows.map((r) => r.high))
  const at = (v: number) => `${((v - lo) / (hi - lo || 1)) * 100}%`
  return (
    <Section cols={7} title="Price performance" aside="calendar periods" info="Change from the last close before each period.">
      <div className="sa-scroll">
        <table className="rep-table sa-table">
          <thead><tr><th scope="col" className="bf-left">Period</th><th scope="col">Change</th><th scope="col">Low</th><th scope="col" className="bf-left sa-rangecol">Range (one scale)</th><th scope="col">High</th></tr></thead>
          <tbody>
            {p.rows.map((r) => (
              <tr key={r.period}>
                <th scope="row" className="bf-left">{r.period}</th>
                <td className={`num ${dir(r.change_pct)}`}>{pct(r.change_pct, 1)}</td>
                <td className="num">{px(r.low)} <span className="mute">{shortDate(r.low_date)}</span></td>
                <td className="sa-rangecol">
                  <span className="sa-range" role="img" aria-label={`${r.period}: ${px(r.low)} to ${px(r.high)}, now ${px(p.last)}`}>
                    <i style={{ left: at(r.low), width: `calc(${at(r.high)} - ${at(r.low)})` }} />
                    <b style={{ left: at(p.last) }} />
                  </span>
                </td>
                <td className="num">{px(r.high)} <span className="mute">{shortDate(r.high_date)}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <ul className="rep-tiles">
        <Tile label="From the 52-week high" value={pct(p.from_52w_high_pct, 1)} tone="dn" />
        <Tile label="Above the 52-week low" value={pct(p.from_52w_low_pct, 1)} tone="up" />
      </ul>
      <More label="About these figures"><p>{p.note}</p></More>
    </Section>
  )
}

function Foreign({ a }: { a: StockAnalysis }) {
  const f = a.foreign
  const keys = Object.keys(f?.periods ?? {})
  const [k, setK] = useState('1M')
  const [unit, setUnit] = useState<'Value' | 'Share'>('Value')
  if (!f || !keys.length) return <Notice title="Foreign flow is not loaded">The exchange's daily files are not in the cache for this stock.</Notice>
  const key = keys.includes(k) ? k : keys[keys.length - 1]
  const p = f.periods[key]
  const rows = f.rows.slice(0, Math.max(p.sessions, 1))
  const chart = rows.slice(0, 30).reverse()
  const dom = p.foreign_share_pct == null ? null : 100 - p.foreign_share_pct
  return (
    <Section title="Foreign flow" aside="≈ estimate" info="Exchange foreign shares × the day's average price." bare>
      <div className="sa-ctl">
        <Segmented options={keys} value={key} onChange={setK} label="Period" />
        <Segmented options={['Value', 'Share'] as const} value={unit} onChange={setUnit} label="Table columns" />
      </div>
      <ul className="rep-tiles">
        <Tile label={`Net, ${key}`} value={p.flat ? 'About flat' : rupiah(p.net, { sign: true, approx: true })} tone={p.flat ? '' : dir(p.net) as 'up' | 'dn' | ''}
          note={p.flat ? `${rupiah(p.net, { sign: true })}: inside the estimate's error` : `${p.net_buy_sessions} of ${p.sessions} sessions net bought`} />
        <Tile label="Foreign buy" value={rupiah(p.buy, { approx: true })} />
        <Tile label="Foreign sell" value={rupiah(p.sell, { approx: true })} />
        <Tile label="Foreign vs domestic" value={p.foreign_share_pct == null ? '—' : `${fmtNum(p.foreign_share_pct, 1)}% / ${fmtNum(dom ?? 0, 1)}%`} note="share of both sides of turnover" />
        <Tile label="Price over the period" value={pct(p.price_change_pct, 1)} tone={dir(p.price_change_pct) as 'up' | 'dn' | ''} note={`since ${shortDate(p.from)} · average ${px(p.avg_price == null ? null : Math.round(p.avg_price))}`} />
      </ul>
      <div className="bf-two">
        <BarChart bars={{ title: `Daily net foreign value, last ${chart.length} sessions (Rp billion, ≈)`, unit: 'bn',
          items: chart.map((r) => ({ label: shortDate(r.date), value: r.net / 1e9 })) }} />
        <section className="rep-card" aria-label="Foreign flow by session">
          <div className="sa-scroll sa-tall">
            <table className="rep-table sa-table">
              <thead><tr><th scope="col" className="bf-left">Date</th><th scope="col">Net</th><th scope="col">Chg</th><th scope="col">Last</th>
                <th scope="col">{unit === 'Value' ? 'Buy' : 'Buy %'}</th><th scope="col">{unit === 'Value' ? 'Sell' : 'Sell %'}</th></tr></thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r.date}>
                    <th scope="row" className="bf-left num">{shortDate(r.date)}</th>
                    <td className={`num ${dir(r.net)}`}>{rupiah(r.net, { sign: true })}</td>
                    <td className={`num ${dir(r.chg_pct)}`}>{pct(r.chg_pct, 1)}</td>
                    <td className="num">{px(r.close)}</td>
                    <td className="num">{unit === 'Value' ? rupiah(r.buy) : r.buy_share_pct == null ? '—' : `${fmtNum(r.buy_share_pct, 0)}%`}</td>
                    <td className="num">{unit === 'Value' ? rupiah(r.sell) : r.sell_share_pct == null ? '—' : `${fmtNum(r.sell_share_pct, 0)}%`}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
      <More label="About foreign flow"><p>{f.note}</p></More>
    </Section>
  )
}

/** How the stock has moved with the index: read it beside the IHSG call on the IDX brief tab. */
function IhsgLink({ a }: { a: StockAnalysis }) {
  const k = a.market_link
  if (!k) return null
  const dn = k.ihsg_down, up = k.ihsg_up
  return (
    <Section cols={5} title="Link to the IHSG" aside={`last ${fmtNum(k.sessions, 0)} sessions`} info="Past co-movement with the index, not a forecast.">
      <Lead text={`When the IHSG moves 1%, ${a.ticker} has moved ${fmtNum(Math.abs(k.per_1pct), 2)}% ${k.per_1pct >= 0 ? 'the same way' : 'the other way'} on average. The index explains ${fmtNum(k.r2 * 100, 0)}% of its daily moves; the rest is the stock's own (about ±${fmtNum(k.own_noise_pct, 1)}% a day).${k.r2 < 0.15 ? ' The IHSG call says little about this stock.' : k.r2 > 0.4 ? ' The IHSG call matters for this stock.' : ''}`} />
      <ul className="rep-tiles">
        <Tile label="Beta to the IHSG" value={fmtNum(k.beta, 2)} note={`correlation ${fmtNum(k.corr, 2)}`} />
        {dn ? <Tile label="IHSG falls of 1%+" value={pct(dn.stock_avg_pct)} tone={dir(dn.stock_avg_pct) || undefined}
          note={`${fmtNum(dn.days, 0)} days · fell on ${fmtNum(dn.same_way * 100, 0)}%`}
          info={`${fmtNum(dn.days, 0)} days, index ${pct(dn.ihsg_avg_pct)} on average; the stock fell on ${fmtNum(dn.same_way * 100, 0)}% of them.`} /> : null}
        {up ? <Tile label="IHSG rises of 1%+" value={pct(up.stock_avg_pct)} tone={dir(up.stock_avg_pct) || undefined}
          note={`${fmtNum(up.days, 0)} days · rose on ${fmtNum(up.same_way * 100, 0)}%`}
          info={`${fmtNum(up.days, 0)} days, index ${pct(up.ihsg_avg_pct)} on average; the stock rose on ${fmtNum(up.same_way * 100, 0)}% of them.`} /> : null}
      </ul>
    </Section>
  )
}

/** Time-series tests on the symbol's own closes (quant/diagnostics.py): which kind of strategy its price suits.
 *  The coin analysis uses it too (no `fits` line there: no crypto family has a running strategy to point at). */
export function Behaviour({ s, name }: { s: StockAnalysis['statistics']; name: string }) {
  if (!s) return null
  const p = (x: number) => (x < 0.001 ? '<0.001' : fmtNum(x, 3))
  return (
    <Section title="How the price behaves" aside={`last ${fmtNum(s.sessions, 0)} sessions`} info={`Time-series tests on its own closes, from ${shortDate(s.from)}.`}>
      <Lead text={`${name} reads as a ${s.regime} on its own closes${s.fits ? `; that suits ${s.fits}` : ''}.${s.stale_warning ? ` ${fmtNum(s.flat_share * 100, 0)}% of its sessions closed unchanged, which fakes reversal in these tests: read them loosely.` : ''}`} />
      <ul className="rep-tiles">
        <Tile label="Regime" value={s.regime} note={s.hurst !== null ? `Hurst ${fmtNum(s.hurst, 2)}` : undefined} info={`Variance ratio ${s.vr.map((v) => `${v.q}d ${fmtNum(v.vr, 2)}`).join(' · ')}${s.hurst !== null ? ` · Hurst ${fmtNum(s.hurst, 2)}` : ''}`} />
        <Tile label="Moves predict moves?" value={s.lb_returns.structure ? 'Yes' : 'No'} note={`p ${p(s.lb_returns.p)}`} info={`Ljung-Box p ${p(s.lb_returns.p)}, ${s.lb_returns.lags} lags, volatility-scaled.`} />
        <Tile label="Volatility clusters?" value={s.lb_squared.structure ? 'Yes' : 'No'} note={`p ${p(s.lb_squared.p)}${s.lb_squared.structure ? ' · size stops from ATR' : ''}`} info={`Squared returns p ${p(s.lb_squared.p)}${s.lb_squared.structure ? ': size stops from current ATR' : ''}.`} />
        <Tile label="Fat tails" value={fmtNum(s.jb.excess_kurtosis, 1)} note={`skew ${fmtNum(s.jb.skew, 2)}`} info={`Excess kurtosis (normal 0), skew ${fmtNum(s.jb.skew, 2)}.`} />
      </ul>
      <More label="What each test says"><ul className="sa-list selectable">{s.readings.map((r) => <li key={r.test}><b>{r.test}</b> ({r.result}): {r.meaning}</li>)}</ul></More>
    </Section>
  )
}

function Market({ a }: { a: StockAnalysis }) {
  const [sub, setSub] = useState<(typeof MARKET)[number]>('Session')
  return (
    <>
      <Segmented options={MARKET} value={sub} onChange={setSub} label="Market data" />
      {sub === 'Session' && <Session a={a} />}
      {sub === 'Price performance' && <><Performance a={a} /><IhsgLink a={a} /><Behaviour s={a.statistics} name={a.ticker} /></>}
      {sub === 'Foreign flow' && <Foreign a={a} />}
      {sub === 'Order book' && <><Instead a={a} i={0} /><Queue a={a} /></>}
      {sub === 'Broker analysis' && <><Instead a={a} i={1} /><Brokers a={a} /></>}
      {sub === 'Buy / sell pressure' && <><Instead a={a} i={2} /><Pressure a={a} /></>}
    </>
  )
}

// ── Corporate action ────────────────────────────────────────────────────────
function Actions({ a }: { a: StockAnalysis }) {
  const [kind, setKind] = useState('All')
  const [scope, setScope] = useState<'Upcoming' | 'All'>('All')
  const s = a.actions
  if (!s) return <Laid s={null} name="Corporate action" errors={a.errors} />
  const all: StockAction[] = scope === 'Upcoming' ? s.upcoming : [...s.upcoming, ...s.history]
  const rows = all.filter((r) => kind === 'All' || r.kind === kind)
  return (
    <>
      <div className="sa-ctl">
        <Segmented options={['All', ...s.kinds]} value={kind} onChange={setKind} label="Kind of corporate action" />
        <Segmented options={['Upcoming', 'All'] as const} value={scope} onChange={setScope} label="Which events" />
      </div>
      {rows.length ? (
        <table className="rep-table sa-table">
          <thead><tr><th scope="col" className="bf-left">Date</th><th scope="col" className="bf-left">Kind</th><th scope="col" className="bf-left">Event</th><th scope="col">Value</th></tr></thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={r.date + r.title + i}>
                <th scope="row" className="bf-left num">{r.date}</th><td className="bf-left">{r.kind}</td>
                <td className="bf-left selectable">{r.title}{r.note ? <span className="mute"> · {r.note}</span> : null}</td><td className="num">{r.value ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : <p className="mute">No {kind === 'All' ? '' : `${kind} `}event{scope === 'Upcoming' ? ' ahead' : ''} in the exchange's calendar.</p>}
      <Laid s={{ ...s, headline: undefined }} name="Corporate action" errors={a.errors} />
    </>
  )
}

// ── the tab ─────────────────────────────────────────────────────────────────
/** `stats` and `controls` are slots in the screen's title strip (BriefView): the numbers and the picker go up there. */
export function StockAnalysisTab({ stats, controls }: { stats: HTMLElement | null; controls: HTMLElement | null }) {
  const [ticker, setTicker] = useState(() => takeHandoff('stock-ticker') ?? getState().briefStock)
  const [tab, setTab] = useState<Tab>(() => TABS.find((t) => t === takeHandoff('stock-tab')) ?? 'Summary')
  useEffect(() => setState({ briefStock: ticker }), [ticker])
  const rebuild = useRef(false) // Refresh: the server builds it again instead of handing back its 5-minute copy
  const q = useQuery<StockAnalysis>(`stock:${ticker}`, () => api.stockAnalysis(`IDX:${ticker}`, rebuild.current))
  const refresh = () => { rebuild.current = true; q.refresh(); rebuild.current = false }
  const bots = useQuery('bots', api.bots)
  const a = q.data && q.data.ticker === ticker ? q.data : undefined
  return (
    <>
      {stats && a ? createPortal(<><Stat label="Stock">{a.ticker} · {a.name}</Stat><Stat label="Read">{a.summary.bias}</Stat><Stat label="Session">{a.as_of}</Stat></>, stats) : null}
      {controls ? createPortal(
        <>
          <Picker value={ticker} onPick={(t) => { if (t.toUpperCase() === ticker && q.error) q.refresh(); setTicker(t.toUpperCase()); setTab('Summary') }} />
          <button type="button" className="btn btn-quiet btn-sm" disabled={q.loading} onClick={refresh}>{q.loading ? 'Loading…' : 'Refresh'}</button>
        </>, controls) : null}
      <p className="bf-intro">Type an IDX stock code or company name above. You get a verdict, what is wrong, what to watch and, when a tested strategy fires, a paper plan.</p>
      {!a && q.loading ? <Waiting key={ticker} symbol={`IDX:${ticker}`} name={ticker} usual="5 to 30 seconds" />
        : !a ? <Notice title={`No analysis for ${ticker}`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error?.message ?? 'Pick an IDX stock code.'}</Notice>
        : (
          <>
            {a.stale ? <p className="bf-status" data-tone="warn" role="note">This stock did not trade on the newest session in the cache; figures are from {a.as_of}.</p> : null}
            {a.avoid ? <DoNotHold d={a.avoid} /> : null}
            <FileTile key={ticker} ticker={ticker} name={a.name} />
            <nav className="sa-tabs" role="tablist" aria-label="Stock analysis sections">
              {TABS.map((t) => <button key={t} type="button" role="tab" aria-selected={tab === t} onClick={() => setTab(t)}>{t}</button>)}
            </nav>
            <div key={tab} className="sa-body" role="tabpanel" aria-label={tab}>
              {tab === 'Summary' && <Summary a={a} bots={bots.data?.bots} />}
              {tab === 'Market data' && <Market a={a} />}
              {tab === 'Technical' && <>{a.bands ? <Table t={a.bands} prose /> : null}<ResearchPackView symbol={a.symbol} /></>}
              {tab === 'Concepts' && <ConceptsSection c={a.concepts} />}
              {tab === 'Average down' && <AverageDown symbol={a.symbol} unit="lots" />}
              {tab === 'Company' && <Laid s={a.company} name="Company" errors={a.errors} />}
              {tab === 'Ownership' && <Laid s={a.ownership} name="Ownership" errors={a.errors} />}
              {tab === 'Financials' && <>{a.quality ? <Laid s={a.quality} name="Earnings quality" errors={a.errors} /> : null}<Laid s={a.financials} name="Financials" errors={a.errors} /></>}
              {tab === 'Corporate action' && <Actions a={a} />}
            </div>
            {a.errors.length ? <More label={`Not loaded (${a.errors.length})`}><ul className="bf-notes selectable">{a.errors.map((e) => <li key={e}>{e}</li>)}</ul></More> : null}
            <details className="sa-sources"><summary>Sources ({a.sources.length})</summary>
              <ol className="selectable">{a.sources.map((s, i) => <li key={s + i}>{s}</li>)}</ol>
            </details>
          </>
        )}
    </>
  )
}
