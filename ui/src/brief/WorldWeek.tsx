// Brief → World week: "This week in world markets" (GET /api/brief/week, src/lemma/brief/week.py). Built by code from free
// data once a week, no AI in it. A lead block and next week's ranges come first (direction has almost no measured edge);
// then the week itself: the map of cross-market signals, each as "what happened / what it means" with what followed it before,
// one folded section per market, the scoreboard and the written thesis, which the World Desk bots write by themselves for the
// newest finished week (POST /api/brief/week/thesis). A lean with no measured edge says so.
import { Fragment, useEffect, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { api, invalidate, useQuery, type Thesis as ThesisNote, type ThesisState, type WeekAfter, type WeekCall, type WeekKind, type WeekSection, type WeekTheme, type WorldWeek } from '../api'
import { BotWait } from '../components/BotWait'
import { DeskMarkdown } from '../components/DeskMarkdown'
import { Select } from '../components/Select'
import { More, Notice, Stat } from '../components/ui'
import { Activity } from '../desk/Activity'
import { followLive, useDesk, useElapsed, type Run } from '../desk/runs'
import { fmtClock, fmtNum, tzAbbrev } from '../lib/format'
import { BarChart, LineChart, RangeBar, type Line } from '../quant/charts'
import { shortDate } from './fmt'
import { Answer, Chip, Section } from './parts'
import '../views/desk.css' // the .md rules DeskMarkdown needs
import '../views/quant.css'
import { CommodityPicks } from './CommodityPicks'
import { HorizonsGroup } from './Horizons'
import './worldweek.css'

const INK = ['is-ink', 'is-s1', 'is-s2', 'is-s3', 'is-s4']
const UNIT: Record<WeekKind, string> = { pct: '%', bp: ' bp', pts: ' pts' }
type Num = number | null | undefined
const ok = (v: Num): v is number => v !== null && v !== undefined && Number.isFinite(v)
/** A move with its sign and unit: +1.2%, −9 bp, +2.1 pts. */
const mv = (v: Num, kind: WeekKind = 'pct', d = kind === 'bp' ? 0 : 1) =>
  !ok(v) ? '—' : `${Math.abs(v) < 0.5 / 10 ** d ? '' : v > 0 ? '+' : '−'}${fmtNum(Math.abs(v), d)}${UNIT[kind]}` // a move that rounds to zero has no sign
const tone = (v: Num) => (!ok(v) || Math.abs(v) < 0.05 ? '' : v > 0 ? 'up' : 'dn')
// the calendar day of a UTC timestamp in the display timezone (02:19 GMT+8 on the 8th is still the 7th in UTC)
const dayIn = (tz: string, iso: string) => shortDate(new Intl.DateTimeFormat('en-CA', { timeZone: tz }).format(new Date(iso)))
const share = (v: Num, d = 0) => (ok(v) ? `${fmtNum(v * 100, d)}%` : '—')
const level = (v: number, kind: WeekKind) =>
  kind === 'bp' ? `${fmtNum(v, 2)}%` : fmtNum(v, v >= 1000 ? 0 : v >= 20 ? 2 : v >= 2 ? 3 : 4)
const day = (ms: number) => shortDate(new Date(ms).toISOString().slice(0, 10))
const span = (a: string, b: string) => (a === b ? `${shortDate(a)} ${a.slice(0, 4)}` : `${shortDate(a)} to ${shortDate(b)} ${b.slice(0, 4)}`)
const SOFAR = 'sofar' // the running week, in place of a saved Friday
/** The last day the report covers: the newest close most markets have in a running week, else the Friday. */
const through = (w: WorldWeek) => (w.week.sofar && w.week.asof ? w.week.asof : w.week.end)
const go = (id: string) => {
  const el = document.getElementById(`ww-${id}`)
  el?.querySelector<HTMLButtonElement>('.bf-fold[aria-expanded=false]')?.click() // a market is folded until asked for
  el?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
const SHORT: Record<string, string> = {
  'Basic Materials': 'Materials', 'Consumer Cyclicals': 'Cyclicals', 'Consumer Non-Cyclicals': 'Staples', Infrastructures: 'Infra',
  'Properties & Real Estate': 'Property', 'Transportation & Logistics': 'Transport', Technology: 'Tech', Healthcare: 'Health', Financials: 'Finance', Industrials: 'Industry',
}

/** What followed earlier weeks like this one, in one sentence. */
function afterText(a: WeekAfter, subject: string) {
  if (!ok(a.mean)) return `Only ${a.n} earlier weeks like this one: too few to measure what follows.`
  return `After the ${a.n} earlier weeks like this one since ${a.from?.slice(0, 4)}, ${subject} averaged ${mv(a.mean, a.kind, 2)} the next week `
    + `(all weeks ${mv(a.base_mean, a.kind, 2)}) and rose ${share(a.up)} of the time (all weeks ${share(a.base_up)}).`
}

/** A bar from a centre line: how many usual weeks this move was (capped at 3), with the move beside it. */
function ZBar({ z }: { z: Num }) {
  const w = ok(z) ? Math.min(3, Math.abs(z)) / 3 * 50 : 0
  return <span className="ww-z" aria-hidden="true"><i className={tone(z)} style={ok(z) && z < 0 ? { right: '50%', width: `${w}%` } : { left: '50%', width: `${w}%` }} /></span>
}

function Glance({ w }: { w: WorldWeek }) {
  const groups = w.sections.filter((s) => s.id !== 'sectors' && s.id !== 'indonesia')
  return (
    <Section title="The week at a glance" aside="bar: the move in units of that market's usual week"
      info={<p>Each bar is the week's move divided by the standard deviation of that market's 156 weeks before. One unit is an ordinary week; two or more is rare. This is what lets a 9 bp move in a yield sit beside a 24% move in Bitcoin.</p>}>
      <div className="ww-glance">
        {groups.map((s) => (
          <div key={s.id} className="ww-glance-group">
            <h3 className="label">{s.title}</h3>
            {s.rows.map((r) => (
              <button type="button" key={r.key} className="ww-glance-row" onClick={() => go(s.id)} title={`${r.name}: ${mv(r.wk, r.kind)} on the week, ${ok(r.z) ? fmtNum(Math.abs(r.z), 1) : '—'} usual weeks`}>
                <span>{r.name}</span><ZBar z={r.z} /><b className={`num ${tone(r.wk)}`}>{mv(r.wk, r.kind)}</b>
              </button>
            ))}
          </div>
        ))}
      </div>
    </Section>
  )
}

function Theme({ t, n }: { t: WeekTheme; n: number }) {
  return (
    <article className="ww-theme" id={`ww-theme-${t.id}`}>
      <p className="ww-kicker"><span className="num">{String(n).padStart(2, '0')}</span>{t.tag}</p>
      <h3 className="ww-theme-title">{t.title}</h3>
      <p><Chip tone={t.after.differs ? 'warn' : undefined}>{!ok(t.after.mean) ? 'Too few earlier weeks to measure' : t.after.differs ? 'The week after has differed from an ordinary week' : 'No measurable follow-through'}</Chip></p>
      <div className="ww-two">
        <div>
          <h4>What happened</h4>
          <ul className="ww-legs">
            {t.legs.map((l) => <li key={l.key}><span>{l.name}</span><ZBar z={l.z} /><b className={`num ${tone(l.move)}`}>{mv(l.move, l.kind)}</b></li>)}
          </ul>
          <p className="ww-small">Both moved at least half their usual week, which is what makes this a signal.</p>
        </div>
        <div>
          <h4>What it means</h4>
          <p className="selectable">{t.means}</p>
          <h4>What followed before</h4>
          <p className="selectable">{afterText(t.after, t.subject)}</p>
        </div>
      </div>
    </article>
  )
}

function Themes({ w }: { w: WorldWeek }) {
  return (
    <Section title="Cross-market signals" aside={`${w.themes.length} this week, strongest first`}
      info={<p>Thirteen pairs of markets are checked every week (stocks and yields, oil and gold, the dollar and emerging markets, and so on). A pair is shown when both sides moved at least half their usual week. The reading is the textbook meaning of that pairing; the last line is what actually followed every earlier week like it.</p>}>
      {w.themes.length ? w.themes.map((t, i) => <Theme key={t.id} t={t} n={i + 1} />)
        : <p className="mute">No pair of markets moved together or apart by half a usual week: a quiet week has no cross-market signal.</p>}
    </Section>
  )
}

function Regime({ w }: { w: WorldWeek }) {
  const r = w.regime
  return (
    <Section title="Risk gauges" aside={`${r.on} risk-on, ${r.off} risk-off, ${r.of - r.on - r.off} neutral`}
      info={<p>Nine gauges vote risk-on, risk-off or neutral when they moved at least half their usual week; the score is the sum. Measured since 2004, the S&P 500's next week does not depend on the score: this describes the week, it does not forecast the next one.</p>}>
      <div className="ww-two">
        <div>
          <p className="ww-score"><b className="figure num">{r.score > 0 ? '+' : r.score < 0 ? '−' : ''}{Math.abs(r.score)}</b><span>{r.label}</span></p>
          <ul className="ww-legs">
            {r.gauges.map((g) => (
              <li key={g.name}><span>{g.name}</span>
                <em data-vote={g.vote ?? 'none'}>{g.vote === 1 ? '▲ risk-on' : g.vote === -1 ? '▼ risk-off' : g.vote === 0 ? '– neutral' : 'no data'}</em>
                <b className={`num ${tone(g.move)}`}>{mv(g.move, g.kind)}</b></li>
            ))}
          </ul>
        </div>
        <div>
          <h4>The S&P 500 the week after, by score</h4>
          <table className="rep-table">
            <thead><tr><th scope="col">Score</th><th scope="col">Weeks</th><th scope="col">Mean next week</th><th scope="col">Rose</th></tr></thead>
            <tbody>
              {r.after.map((b) => (
                <tr key={b.bucket} data-now={b.now || undefined}>
                  <th scope="row">{b.bucket}{b.now ? <span className="bf-chip bf-chip-now">this week</span> : null}</th>
                  <td className="num">{b.n}</td><td className={`num ${tone(b.mean)}`}>{mv(b.mean, 'pct', 2)}</td><td className="num">{share(b.up)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="ww-small">No row differs from the others by more than chance.</p>
        </div>
      </div>
    </Section>
  )
}

function Lines({ s }: { s: WeekSection }) {
  const lines: Line[] = s.chart.lines.map((l, i) => ({ key: l.key, label: l.label, cls: INK[i % INK.length], pts: l.pts }))
  if (!lines.length) return null
  const xs = lines.flatMap((l) => [l.pts[0][0], l.pts[l.pts.length - 1][0]])
  const lo = Math.min(...xs), hi = Math.max(...xs), rebased = s.chart.mode === 'rebased'
  const val = (y: number) => fmtNum(y, rebased ? 0 : 2)
  return (
    <div className="ww-chart">
      <LineChart lines={lines} h={230} xDomain={[lo, hi]} xTicks={[0.06, 0.5, 0.94].map((f) => lo + f * (hi - lo))} xFmt={day} yFmt={val} zero={false}
        band={s.chart.week} label={`${s.title}, one year, daily${rebased ? ', rebased to 100' : ''}`}
        idle={rebased ? 'One year, each line starts at 100. The shaded strip is this week.' : 'One year. The shaded strip is this week.'}
        tip={(x, ys) => <>{day(x)}{lines.map((l, i) => <span key={l.key}> · {l.label} <b>{ys[i] === null ? '—' : val(ys[i] as number)}</b></span>)}</>} />
      <p className="q-keyline">{lines.map((l) => <span key={l.key}><i className={`q-key ${l.cls}`} />{l.label}</span>)}</p>
    </div>
  )
}

function Rows({ s }: { s: WeekSection }) {
  return (
    <div className="ww-scroll">
      <table className="rep-table ww-rows">
        <caption className="sr-only">{s.title}: last close and moves</caption>
        <thead><tr><th scope="col">Market</th><th scope="col">Last</th><th scope="col">Week</th><th scope="col">4 weeks</th><th scope="col">13 weeks</th><th scope="col">Year to date</th>
          <th scope="col" title="The week's move in units of this market's usual week">Usual weeks</th><th scope="col" title="Where the last close sits between the 52-week low and high">52-week range</th></tr></thead>
        <tbody>
          {s.rows.map((r) => (
            <tr key={r.key}>
              <th scope="row">{r.name}</th><td className="num">{level(r.last, r.kind)}</td>
              <td className={`num ${tone(r.wk)}`}>{mv(r.wk, r.kind)}</td><td className={`num ${tone(r.m1)}`}>{mv(r.m1, r.kind)}</td>
              <td className={`num ${tone(r.m3)}`}>{mv(r.m3, r.kind)}</td><td className={`num ${tone(r.ytd)}`}>{mv(r.ytd, r.kind)}</td>
              <td className="num">{ok(r.z) ? fmtNum(Math.abs(r.z), 1) : '—'}</td>
              <td><RangeBar pos={r.pos52} label={`${r.name} is ${ok(r.pos52) ? Math.round(r.pos52 * 100) : 0}% of the way from its 52-week low to its high`} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function Curve({ w }: { w: WorldWeek }) {
  const c = w.curve
  if (!c || !c.rows.length) return null
  const lines: Line[] = c.rows.map((r, i) => ({ key: r.label, label: `${r.label} (${shortDate(r.date)})`, cls: INK[i], pts: r.yields.flatMap((y, j) => (ok(y) ? [[j, y] as [number, number]] : [])) }))
  const last = c.maturities.length - 1
  return (
    <div className="ww-chart">
      <LineChart lines={lines} h={200} xDomain={[0, last]} xTicks={[0, Math.round(last / 3), Math.round(2 * last / 3), last]} xFmt={(x) => c.maturities[Math.round(x)] ?? ''}
        yFmt={(y) => `${fmtNum(y, 2)}%`} zero={false} label="US Treasury yield curve now and before" idle="US Treasury curve by maturity, now against 4 and 52 weeks before"
        tip={(x, ys) => <>{c.maturities[Math.round(x)]}{lines.map((l, i) => <span key={l.key}> · {c.rows[i].label} <b>{ys[i] === null ? '—' : `${fmtNum(ys[i] as number, 2)}%`}</b></span>)}</>} />
      <p className="q-keyline">{lines.map((l) => <span key={l.key}><i className={`q-key ${l.cls}`} />{l.label}</span>)}</p>
    </div>
  )
}

function Bars({ rows, label, idle }: { rows: { label: string; name: string; value: number }[]; label: string; idle: string }) {
  return (
    <div className="ww-chart">
      <BarChart bars={rows.map((r) => ({ label: r.label, value: r.value, cls: r.value > 0 ? 'is-up' : r.value < 0 ? 'is-dn' : 'is-flat' }))} h={200} fmt={(v) => `${fmtNum(v, 1)}%`}
        label={label} idle={idle} tip={(i) => <>{rows[i].name} · <b>{mv(rows[i].value)}</b></>} />
    </div>
  )
}

function Market({ s, w }: { s: WeekSection; w: WorldWeek }) {
  const idx = s.id === 'indonesia' ? w.idx : undefined
  return (
    <Section closed title={s.title} aside={s.rows.slice(0, 2).map((r) => `${r.name} ${mv(r.wk, r.kind)}`).join(', ')}>
      <div className="ww-two">
        <div><h4>What happened</h4><p className="selectable">{s.what}</p></div>
        <div><h4>What it means</h4><p className="selectable">{s.means || 'No reading this week.'}</p></div>
      </div>
      <div className="ww-split">
        {s.id === 'sectors'
          ? <Bars rows={s.rows.map((r) => ({ label: r.key, name: r.name, value: r.wk ?? 0 }))} label="US sectors, the week's move" idle="US sector funds, the week's move. Hover for the sector." />
          : <Lines s={s} />}
        <Rows s={s} />
      </div>
      {s.id === 'rates' ? <Curve w={w} /> : null}
      {idx ? (
        <div className="ww-split is-even">
          <Bars rows={idx.sectors.map((r) => ({ label: SHORT[r.name] ?? r.name, name: `${r.name} (${fmtNum(r.weight, 1)}% of the market)`, value: r.wk }))}
            label="IDX sectors, the week's move" idle="IDX sectors, the week's move, weighted by full market value (not the exchange's IDX-IC indexes). Hover for the weight." />
          {idx.foreign?.length ? (
            <div className="ww-chart">
              <BarChart bars={idx.foreign.map((f) => ({ label: f.date.slice(8), value: f.net / 1e9, cls: f.net > 0 ? 'is-up' : 'is-dn' }))} h={200} fmt={(v) => fmtNum(v, 0)}
                label="Foreign net buying on IDX by day, Rp billion" tip={(i) => <>{shortDate(idx.foreign![i].date)} · <b>Rp {fmtNum(idx.foreign![i].net / 1e9, 0)} bn</b></>}
                idle={<>Foreign net buying by day, Rp bn, four weeks. This week: <b className={tone(idx.foreign_week)}>Rp {fmtNum((idx.foreign_week ?? 0) / 1e9, 0)} bn</b> (an estimate, valued at closes)</>} />
            </div>
          ) : null}
        </div>
      ) : null}
    </Section>
  )
}

function Mood({ w }: { w: WorldWeek }) {
  const p = w.positioning, s = w.sentiment
  if (!p && !s) return null
  return (
    <div className="ww-split is-even">
      {p ? (
        <Section title="Positioning" aside={`CFTC, positions of ${shortDate(p.asof)}`}>
          <p className="selectable">{p.what} <span className="mute">{p.means}</span></p>
          <div className="ww-scroll">
            <table className="rep-table">
              <thead><tr><th scope="col">Futures market</th><th scope="col">Net, % of open interest</th><th scope="col">Change, contracts</th><th scope="col" title="0 = most short in 3 years, 100 = most long">3-year index</th><th scope="col"><span className="sr-only">3-year range</span></th></tr></thead>
              <tbody>{p.rows.map((r) => (
                <tr key={r.key}><th scope="row">{r.label}</th><td className={`num ${tone(r.net_pct_oi)}`}>{mv(r.net_pct_oi)}</td><td className={`num ${tone(r.net_chg)}`}>{ok(r.net_chg) ? `${r.net_chg > 0 ? '+' : '−'}${fmtNum(Math.abs(r.net_chg), 0)}` : '—'}</td>
                  <td className="num">{ok(r.index_3y) ? fmtNum(r.index_3y, 0) : '—'}</td><td><RangeBar pos={ok(r.index_3y) ? r.index_3y / 100 : null} label={`${r.label}: speculators at ${ok(r.index_3y) ? Math.round(r.index_3y) : 0} of 100 in their 3-year range`} /></td></tr>
              ))}</tbody>
            </table>
          </div>
        </Section>
      ) : null}
      {s ? (
        <Section title="Sentiment" aside="percentile since 2007, 100 = most risk-on">
          <p className="selectable">{s.what} <span className="mute">{s.means}</span></p>
          <div className="ww-scroll">
            <table className="rep-table">
              <thead><tr><th scope="col">Gauge</th><th scope="col">Value</th><th scope="col">Now</th><th scope="col">A month ago</th><th scope="col"><span className="sr-only">Percentile bar</span></th></tr></thead>
              <tbody>{s.rows.map((r) => (
                <tr key={r.key}><th scope="row">{r.name}</th><td className="num">{ok(r.value) ? fmtNum(r.value, 1) : '—'}</td><td className="num">{ok(r.pct_now) ? fmtNum(r.pct_now, 0) : '—'}</td><td className="num">{ok(r.pct_1m) ? fmtNum(r.pct_1m, 0) : '—'}</td>
                  <td><RangeBar pos={ok(r.pct_now) ? r.pct_now / 100 : null} label={`${r.name}: ${ok(r.pct_now) ? Math.round(r.pct_now) : 0}th percentile`} /></td></tr>
              ))}</tbody>
            </table>
          </div>
        </Section>
      ) : null}
    </div>
  )
}

const lean = (c: WeekCall) => (c.call === 'No call' ? 'No call' : `Lean ${c.call.toLowerCase()}`)
/** Has the week so far gone the lean's way? Null until a bar exists or when there is no call. */
const sofarHit = (c: WeekCall) => (!c.sofar || c.call === 'No call' || c.sofar.move === 0 ? null : (c.sofar.move > 0) === (c.side === 'up'))

function CallDetail({ c }: { c: WeekCall }) {
  const r = c.record, top = Math.max(...c.drivers.map((d) => Math.abs(d.push)), 0.01)
  const hits = c.past.filter((p) => p.hit).length
  return (
    <aside className="ww-detail" aria-live="polite">
      <h3>{c.name}</h3>
      <p className="ww-score"><b className={`figure num ${c.call === 'No call' ? '' : tone(c.side === 'up' ? 1 : -1)}`}>{share(c.p_up)}</b><span>chance of an up week · {lean(c).toLowerCase()}</span></p>
      <p className="selectable">
        {ok(r.hit) ? <>Out of sample since {r.from?.slice(0, 4)}: right <b>{share(r.hit, 1)}</b> of {r.n} weeks, against <b>{share(r.base, 1)}</b> for always saying the commoner side.{' '}
          {r.edge ? 'It passes the shuffle test' : 'No measured edge'} (p {ok(r.p_value) ? fmtNum(r.p_value, 2) : '—'}).
          {r.since ? <> Since 2020: {share(r.since.hit, 1)} of {r.since.n}.</> : null}
          {r.sure && ok(r.sure.hit) ? <> When the lean was 55% or surer: {share(r.sure.hit, 1)} of {r.sure.n}.</> : null}</> : 'Too few scored weeks for a record.'}
      </p>
      <h4>What pushed the lean</h4>
      <ul className="ww-push">
        {c.drivers.map((d) => (
          <li key={d.label}><span>{d.label}</span>
            <span className="ww-z" aria-hidden="true"><i className={tone(d.push)} style={d.push < 0 ? { right: '50%', width: `${Math.abs(d.push) / top * 50}%` } : { left: '50%', width: `${d.push / top * 50}%` }} /></span>
            <b className={tone(d.push)}>{d.push > 0 ? 'up' : 'down'}</b></li>
        ))}
      </ul>
      <h4>80% range for the week</h4>
      <p className="num selectable">{level(c.range.lo_level, c.kind)} to {level(c.range.hi_level, c.kind)} <span className="mute">({mv(c.range.lo, c.kind)} to {mv(c.range.hi, c.kind)} from {level(c.last, c.kind)})</span></p>
      <p className="ww-small">{ok(c.range.inside) ? `Built the same way, the range held ${share(c.range.inside, 1)} of ${c.range.n} past weeks.` : 'Too few weeks to check the range.'}</p>
      <h4>Last {c.past.length} weeks: {hits} right</h4>
      <p className="ww-dots" role="img" aria-label={`${hits} of ${c.past.length} leans right`}>
        {c.past.map((p) => <i key={p.week} data-hit={p.hit} title={`Week after ${shortDate(p.week)}: leaned ${p.p_up > 0.5 ? 'up' : 'down'} (${share(p.p_up)}), moved ${mv(p.move, c.kind)}`} />)}
      </p>
    </aside>
  )
}

function Calls({ w }: { w: WorldWeek }) {
  const [sel, setSel] = useState(w.calls[0]?.key)
  const groups = [...new Set(w.calls.map((c) => c.group))]
  const cur = w.calls.find((c) => c.key === sel) ?? w.calls[0]
  const sb = w.scoreboard
  if (!cur) return null
  return (
    <Section plain="For each market, the band the week's move usually stays inside. The up or down lean is mostly no better than chance." title={`${w.week.sofar ? 'This week' : 'Next week'}: ${span(w.week.next_start, w.week.next_end)}`} aside={`${w.calls.length} markets, from the close of ${shortDate(w.week.prior ?? w.week.end)}`}
      info={<><p>One walk-forward logistic model per market on {w.method.features.length} cross-market readings known at Friday's close, refitted every {w.method.refit} weeks on everything before. The feature list was fixed before any result was read.</p>
        <p>"Record" is every out-of-sample week; "base" is always saying the commoner side. An edge needs a hit rate above the base and a shuffle test under 5%. With {w.calls.length} markets about {sb.by_chance} passes by chance.</p></>}>
      <div className="ww-calls">
        <div className="ww-scroll">
          <table className="rep-table ww-calltable">
            <caption className="sr-only">{w.week.sofar ? 'This' : 'Next'} week's lean, record and range by market. Select a row for the detail.</caption>
            <thead><tr><th scope="col">Market</th><th scope="col">80% range</th><th scope="col" title="How often a range built this way held in past weeks">Range held</th><th scope="col">So far</th><th scope="col">Lean</th><th scope="col">Chance up</th><th scope="col">Record</th><th scope="col">Base</th><th scope="col">Edge</th></tr></thead>
            {groups.map((g) => (
              <tbody key={g}>
                <tr className="ww-group"><th scope="rowgroup" colSpan={9}>{g}</th></tr>
                {w.calls.filter((c) => c.group === g).map((c) => {
                  const hit = sofarHit(c)
                  return (
                    <tr key={c.key} data-on={c.key === cur.key || undefined} onClick={() => setSel(c.key)}>
                      <th scope="row"><button type="button" aria-pressed={c.key === cur.key} onClick={() => setSel(c.key)}>{c.name}</button></th>
                      <td className="num">{mv(c.range.lo, c.kind)} to {mv(c.range.hi, c.kind)}</td>
                      <td className="num">{share(c.range.inside)}</td>
                      <td className={`num ${tone(c.sofar?.move)}`} title={c.sofar ? `To the close of ${shortDate(c.sofar.asof)}` : 'No bar yet this week'}>
                        {c.sofar ? mv(c.sofar.move, c.kind) : '—'}{hit === null ? '' : hit ? ' ✓' : ' ✗'}</td>
                      <td><Chip tone={c.call === 'Up' ? 'up' : c.call === 'Down' ? 'dn' : undefined}>{lean(c)}</Chip></td>
                      <td className="num">{share(c.p_up)}</td><td className="num">{share(c.record.hit, 1)}</td><td className="num mute">{share(c.record.base, 1)}</td>
                      <td>{c.record.edge ? <Chip tone="up">Measured</Chip> : <span className="mute">None</span>}</td>
                    </tr>
                  )
                })}
              </tbody>
            ))}
          </table>
        </div>
        <CallDetail c={cur} />
      </div>
    </Section>
  )
}

function Scoreboard({ w }: { w: WorldWeek }) {
  const sb = w.scoreboard
  if (!sb.weeks.length) return null
  return (
    <Section title="How the leans played out" aside={`${sb.weeks.length} weeks to ${shortDate(sb.weeks[sb.weeks.length - 1])}`}
      info={<p>Every week's lean (the side above 50%) against the move of the week after, from the same walk-forward model that makes this week's leans. Filled is right, hollow is wrong. Honest bookkeeping: it is often near or below 50%.</p>}>
      <p className="ww-verdict selectable"><b>{share(sb.hit)} of {sb.n} leans were right</b> over these {sb.weeks.length} weeks, all markets together. A coin flip is 50%.</p>
      <div className="ww-scroll">
        <table className="rep-table ww-board">
          <thead><tr><th scope="col">Market</th>{sb.weeks.map((d) => <th scope="col" key={d}>{shortDate(d)}</th>)}<th scope="col">Right</th></tr></thead>
          <tbody>
            {w.calls.map((c) => {
              const by = new Map(c.past.map((p) => [p.week, p]))
              return (
                <tr key={c.key}><th scope="row">{c.name}</th>
                  {sb.weeks.map((d) => { const p = by.get(d); return <td key={d}>{p ? <i className="ww-mark" data-hit={p.hit} title={`Leaned ${p.p_up > 0.5 ? 'up' : 'down'}, moved ${mv(p.move, c.kind)}`}><span className="sr-only">{p.hit ? 'right' : 'wrong'}</span></i> : null}</td> })}
                  <td className="num">{sb.weeks.filter((d) => by.get(d)?.hit).length}/{sb.weeks.filter((d) => by.has(d)).length}</td></tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </Section>
  )
}

function Calendar({ w, tz }: { w: WorldWeek; tz: string }) {
  const ev = w.calendar?.events ?? []
  if (!ev.length) return null
  const fmt = new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false, timeZone: tz })
  return (
    <Section title="What can move it" aside={`high-impact releases, ${tzAbbrev(tz, new Date())}`}>
      <ul className="ww-cal">
        {ev.map((e, i) => (
          <li key={i}><span className="num">{fmt.format(new Date(e.time * 1000))}</span><em>{e.currency}</em><b>{e.title}</b>
            <span className="num mute">{e.forecast ? `forecast ${e.forecast}` : ''}{e.forecast && e.previous ? ' · ' : ''}{e.previous ? `previous ${e.previous}` : ''}</span></li>
        ))}
      </ul>
      <p className="ww-small">{w.calendar?.source}.</p>
    </Section>
  )
}

interface Writing { week: string; thesis: ThesisNote | null; run: Run | undefined; asking: boolean; problem: string | null; write: (how?: 'retry' | 'again') => void }

/** The newest finished week's thesis, which writes itself: the page asks once when it opens, the backend starts the World Desk
 * if nobody wrote it yet, and a run going on is taken up here (also after a reload). `newest`: the newest week on file, which it is written from; a new week asks again. */
function useThesis(newest: string | undefined): Writing {
  const [got, setGot] = useState<ThesisState | null>(null)
  const [asking, setAsking] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const run = useDesk().runs.find((r) => r.live === got?.key && got?.key)
  const write = async (how?: 'retry' | 'again', ended?: Run) => {
    setAsking(true)
    setProblem(null)
    try {
      const s = await api.weekThesis(how)
      if (s.key) await followLive(s.key)
      setGot(s)
      const saved = !!s.thesis && !!ended && Date.parse(s.thesis.saved_at) > ended.started // it wrote the note before it broke off
      setProblem(s.problem ?? (saved ? null : ended?.error ?? null))
    } catch (e) {
      setProblem(e instanceof Error ? e.message : String(e))
    }
    setAsking(false)
  }
  useEffect(() => { if (newest) void write() }, [newest])
  const end = run?.status
  useEffect(() => {
    if (end === 'done' || end === 'error') void write(undefined, run) // reads what was saved, or why nothing was
  }, [end]) // eslint-disable-line react-hooks/exhaustive-deps
  return { week: got?.week ?? '', thesis: got?.thesis ?? null, run: run?.status === 'running' ? run : undefined, asking, problem, write: (how) => void write(how) }
}

/** `writing`: the newest finished week's thesis, live; undefined for an older week, which keeps what was saved for it. */
function Thesis({ w, tz, writing }: { w: WorldWeek; tz: string; writing?: Writing }) {
  const bots = useQuery(writing?.run ? 'bots' : null, api.bots)
  const thesis = (writing?.week === (w.week.sofar ? w.week.prior : w.week.end) ? writing?.thesis : null) ?? w.thesis // never last week's under this week's numbers
  return (
    <Section title="Written thesis" aside={writing?.run ? (thesis ? 'a new one is being written' : 'being written now') : thesis ? `World Desk, ${w.week.sofar && writing?.week ? `on the week to ${shortDate(writing.week)}, ` : ''}saved ${dayIn(tz, thesis.saved_at)}` : 'not written for this week'}
      info={<p>The World Desk's ten bots read this report, search for what caused each move, argue it out and write a thesis with views for the week after and calls to score. It is opinion with sources. It starts by itself when a finished week has none, and again when you press Rebuild; each run takes about a quarter of an hour of your Claude plan.</p>}>
      {writing?.run ? <Activity run={writing.run} bot={bots.data?.bots.find((b) => b.id === 'world')} />
        : writing?.problem ? <Notice title={thesis ? 'No new thesis was written' : 'The thesis was not written'} action={<button type="button" className="btn btn-quiet btn-sm" disabled={writing.asking} onClick={() => writing.write('retry')}>Try again</button>}>{writing.problem}</Notice>
        : writing?.asking && !thesis ? <div className="skeleton ww-thesis-wait" role="status" aria-label="Asking the World Desk" /> : null}
      {thesis ? <DeskMarkdown source={thesis.markdown} />
        : writing ? null : <p className="mute">No thesis was saved for {w.week.iso}. The World Desk writes one for the newest finished week only: for an older week it would already know what happened next.</p>}
    </Section>
  )
}

/** On top of the page while the thesis is being written: it lands at the bottom, where nobody would look for it. */
function ThesisStrip({ run }: { run: Run }) {
  const elapsed = useElapsed(run.started)
  return (
    <button type="button" className="ww-writing" onClick={() => go('thesis')}>
      <i className="sa-ai-dot" aria-hidden="true" /><b>The World Desk is writing the thesis</b><span className="num mute">{elapsed}</span><span className="mute">Usually about a quarter of an hour.</span><span className="ak-link">Watch it work</span>
    </button>
  )
}

/** `now`: the newest week is on screen, the only one the price forecast belongs to. */
function Body({ w, tz, now, writing }: { w: WorldWeek; tz: string; now: boolean; writing: Writing }) {
  const by = new Map(w.sections.flatMap((s) => s.rows.map((r) => [r.key, r] as const)))
  const calls = new Map(w.calls.map((c) => [c.key, c]))
  const sf = !!w.week.sofar, behind = w.week.behind ?? []
  const tiles = ['ES', 'US10Y', 'DXY', 'XAU', 'WTI', 'BTC', 'IHSG'].flatMap((k) => (by.get(k) ? [by.get(k)!] : []))
  const nav: [string, string][] = [...(now ? [['forecast', 'Price forecast'] as [string, string]] : []), ['calls', sf ? 'This week\'s ranges' : 'Next week\'s ranges'], ['glance', 'The week at a glance'], ['themes', 'Cross-market signals'], ['regime', 'Risk gauges'],
    ...w.sections.flatMap((s) => [[s.id, s.title], ...(now && s.id === 'commodities' ? [['picks', 'Commodity picks']] : [])] as [string, string][]), ['mood', 'Positioning and sentiment'],
    ['calendar', 'What can move it'], ['score', 'How the leans played out'], ['thesis', 'Written thesis']]
  return (
    <>
      <Answer
        say={w.headline.split(/(?<=[.!?]) (?=[A-Z0-9])/)[0]}
        sub={<>{w.headline.split(/(?<=[.!?]) (?=[A-Z0-9])/).slice(1).join(' ')} Read the ranges, not the direction. Direction has a measured edge in {w.scoreboard.edge_markets.length} of {w.calls.length} markets; the 80% range held about 8 weeks in 10.</>}
        figs={[
          { label: sf ? 'Week so far' : 'Week', value: <span className="bf-say-word">{span(w.week.start, through(w))}</span>, note: sf ? 'Friday close to the newest finished close' : 'Friday close to Friday close' },
          { label: 'Risk gauges', value: <span className="bf-say-word">{w.regime.label}</span>, note: `${w.regime.on} risk-on, ${w.regime.off} risk-off of ${w.regime.of}` },
          { label: 'Direction edge', value: `${w.scoreboard.edge_markets.length} of ${w.calls.length}`, note: `about ${w.scoreboard.by_chance} would pass by chance` },
        ]}>
        <Chip tone="warn">Research, not a trade</Chip>
        <More label="Sources and method" wide>
          <p>Tables, charts and readings describe the week from free data. The {sf ? 'leans for this week' : 'next-week leans'} carry their measured record; most have no edge. Nothing here places or sizes an order.</p>
          <ul>{w.sources.map((s) => <li key={s}>{s}</li>)}</ul>
          <p>Model: logistic regression per market, penalty {w.method.ridge}, first forecast after {w.method.min_train} weeks, refit every {w.method.refit}. Readings: {w.method.features.join('; ')}.</p>
          <p>{w.sections.length} market sections, {w.themes.length} cross-market signals, {w.calls.length} leans for {span(w.week.next_start, w.week.next_end)}.</p>
          {sf ? <p>A part week: signals and gauges weigh the move so far against full weeks, so they can change by Friday. The leans are the ones made at last Friday's close. A bar counts once its session had closed when the prices were fetched; futures, currencies and crypto close their day at midnight.</p> : null}
        </More>
      </Answer>

      {now && writing.run ? <ThesisStrip run={writing.run} /> : null}
      {now ? <div id="ww-forecast"><HorizonsGroup group="world" /></div> : null}
      <div id="ww-calls"><Calls key={w.week.end} w={w} /></div>

      <div className="tiles bf-tiles">
        <button type="button" className="tile" onClick={() => go('regime')}><span>Risk gauges</span><b className="ww-word">{w.regime.label}</b><small>{w.regime.on} risk-on, {w.regime.off} risk-off of {w.regime.of}</small></button>
        {tiles.map((r) => { const c = calls.get(r.key); return (
          <button type="button" className="tile" key={r.key} onClick={() => go('calls')}><span>{r.name}</span><b className={`num ${tone(r.wk)}`}>{mv(r.wk, r.kind)}</b>
            <small>{c ? `${sf ? 'This week' : 'Next week'}: ${lean(c).toLowerCase()} ${share(c.p_up)}, ${c.record.edge ? 'measured edge' : 'no edge'}` : level(r.last, r.kind)}</small></button>
        ) })}
      </div>

      {sf ? (
        <Notice title="A part week">
          Moves run from the close of {shortDate(w.week.prior ?? w.week.start)} to each market's newest finished close, {shortDate(through(w))} for most
          {behind.length ? `; not there yet: ${behind.length > 6 ? `${behind.length} markets` : behind.join(', ')}` : ''}.
        </Notice>
      ) : null}
      {w.missing.length ? <Notice title="Some data did not load this week">{w.missing.join(' · ')}</Notice> : null}

      <div className="ww-layout">
        <nav className="ww-nav" aria-label="In this report">
          <h3 className="label">In this report</h3>
          <ol>{nav.map(([id, title], i) => <li key={id}><button type="button" onClick={() => go(id)}><span className="num">{String(i + 1).padStart(2, '0')}</span>{title}</button></li>)}</ol>
          <p className="ww-small">Built {fmtClock(tz, new Date(w.built_at))} {tzAbbrev(tz, new Date(w.built_at))}, {dayIn(tz, w.built_at)}.</p>
        </nav>
        <div className="ww-main">
          {w.themes.length ? (
            <ul className="ww-map" aria-label="The week's signals">
              {w.themes.map((t) => <li key={t.id}><button type="button" onClick={() => document.getElementById(`ww-theme-${t.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })}><span>{t.tag}</span><b>{t.title}</b></button></li>)}
            </ul>
          ) : null}
          <div id="ww-glance"><Glance w={w} /></div>
          <div id="ww-themes"><Themes w={w} /></div>
          <div id="ww-regime"><Regime w={w} /></div>
          {w.sections.map((s) => (
            <Fragment key={s.id}>
              <div id={`ww-${s.id}`}><Market s={s} w={w} /></div>
              {now && s.id === 'commodities' ? <div id="ww-picks"><CommodityPicks /></div> : null}
            </Fragment>
          ))}
          <div id="ww-mood"><Mood w={w} /></div>
          <div id="ww-calendar"><Calendar w={w} tz={tz} /></div>
          <div id="ww-score"><Scoreboard w={w} /></div>
          <div id="ww-thesis"><Thesis w={w} tz={tz} writing={now ? writing : undefined} /></div>
        </div>
      </div>
    </>
  )
}

export function WorldWeekTab({ tz, stats, controls }: { tz: string; stats: HTMLElement | null; controls: HTMLElement | null }) {
  const [date, setDate] = useState<string | undefined>() // undefined: the last finished week; SOFAR: the running week
  const [fresh, setFresh] = useState<WorldWeek | null>(null)
  const [busy, setBusy] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const q = useQuery<WorldWeek>(`world-week:${date ?? 'latest'}`, () => api.worldWeek(date))
  const w = (date === undefined || date === SOFAR) && fresh ? fresh : q.data
  const writing = useThesis(date === undefined || date === SOFAR ? w?.dates[0] : undefined)
  const dates = useRef<string[]>([]) // kept so the week can still be changed when the running week is not ready
  if (w) dates.current = w.dates

  const rebuild = async () => {
    setBusy(true)
    setProblem(null)
    try {
      const b = await api.worldWeek(date === SOFAR ? SOFAR : undefined, true) // fetches the newest closes and rebuilds the week shown (a saved older week: the last finished one): up to a minute
      invalidate('world-week:')
      setFresh(b)
      setDate(date === SOFAR ? SOFAR : undefined)
      writing.write(date === SOFAR ? undefined : 'again') // the running week's rebuild does not touch the finished week, so neither its thesis
    } catch (e) {
      setProblem(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  let body: ReactNode
  if (!w && (q.loading || busy)) {
    body = <BotWait bot="world" move="crawl" title="Going round the markets">The first build of a week takes up to a minute.</BotWait>
  } else if (!w) {
    body = <Notice title={date === SOFAR ? 'The week so far is not ready' : 'The weekly report did not load'} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error?.message}</Notice>
  } else {
    body = (
      <>
        {busy ? <BotWait bot="world" move="crawl" title="Going round the markets again" tight>Fetching the newest closes. Up to a minute; the numbers below are the ones from before.</BotWait> : null}
        <Body w={w} tz={tz} now={date === undefined || date === SOFAR} writing={writing} />
      </>
    )
  }
  return (
    <div className="ww" aria-busy={busy || undefined}>
      {stats && w ? createPortal(<><Stat label={w.week.sofar ? 'Week so far' : 'Week'}>{span(w.week.start, through(w))}</Stat><Stat label="Risk gauges">{w.regime.label}</Stat></>, stats) : null}
      {controls ? createPortal(
        <>
          {dates.current.length ? <Select className="bf-date num" aria-label="Week" value={date === SOFAR ? SOFAR : w?.week.end ?? dates.current[0]} disabled={busy}
            options={[{ value: SOFAR, label: 'This week so far' }, ...dates.current.map((d) => ({ value: d, label: `Week to ${shortDate(d)}` }))]}
            onChange={(d) => { setFresh(null); setDate(d === SOFAR ? SOFAR : d === dates.current[0] ? undefined : d) }} /> : null}
          <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={rebuild} title={`Fetches the newest closes and rebuilds the ${date === SOFAR ? 'week so far' : 'last finished week'}, up to a minute.${date === SOFAR ? '' : ' Then the World Desk writes the thesis again, about a quarter of an hour.'}`}>{busy ? 'Rebuilding…' : 'Rebuild'}</button>
        </>, controls) : null}
      {problem ? <p className="bf-problem" role="alert">The weekly report could not be rebuilt: {problem}</p> : null}
      {body}
    </div>
  )
}
