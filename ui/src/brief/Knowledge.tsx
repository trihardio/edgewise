// The app's knowledge on an analysis page (stock or coin): the concept library read on the last closed bar beside what
// was measured for each idea (GET /api/stock/analysis and /api/coin/analysis → `concepts`), and the Average-Down Desk's
// maths for a position the trader types in (GET /api/avgdown). Code only, no AI; nothing here places or saves an order.
import { useState, type FormEvent } from 'react'
import { api, useQuery, type AvgDown, type AvgDownAsk, type ConceptRow, type ConceptTable, type MeasuredRow } from '../api'
import { Info, More, Notice, Segmented, Skeleton } from '../components/ui'
import { VerdictChip } from '../desk/ReportVisuals'
import { fmtNum } from '../lib/format'
import { Lead, Section, Tile } from './parts'

const SHOW = ['In play', 'All'] as const
const VERDICT = { holds: 'holds', fails: 'fails', mixed: 'mixed', untested: 'not tested' } as const
const TONE = { holds: 'up', fails: 'dn', mixed: '', untested: 'mute' } as const
const num = (v: number | null | undefined) => (v == null ? '—' : fmtNum(v, Math.abs(v) >= 100 ? (Number.isInteger(v) ? 0 : 2) : Math.abs(v) >= 1 ? 3 : 6))

function Measured({ r }: { r: ConceptRow }) {
  if (!r.evidence) return <span className="mute">no note result</span>
  return <span className={TONE[r.evidence.verdict]}>{VERDICT[r.evidence.verdict]} <Info label={`What the vault says about ${r.name}`}>{(r.evidence.rows ?? [r.evidence]).map((e) => `${VERDICT[e.verdict]}: “${e.quote}” (${where(e)})`).join(' · ')}</Info></span>
}

const where = (e: MeasuredRow) => `vault: ${e.source}${e.basis === 'literature' ? ', published work, not run here' : ''}`
const ORDER = ['holds', 'fails', 'mixed', 'untested'] as const

/** Results the vault states for this market that are about no library idea: anomalies, macro, exits, sizing. */
function AlsoMeasured({ rows }: { rows: MeasuredRow[] }) {
  if (!rows.length) return null
  const n = (v: MeasuredRow['verdict']) => rows.filter((e) => e.verdict === v).length
  const sorted = [...rows].sort((a, b) => ORDER.indexOf(a.verdict) - ORDER.indexOf(b.verdict) || a.note.localeCompare(b.note))
  return (
    <More wide label={`Also measured in this market: ${n('holds')} hold, ${n('fails')} fail, ${n('mixed')} mixed, ${n('untested')} not tested`}>
      <table className="rep-table sa-table">
        <thead><tr><th scope="col" className="bf-left">Idea</th><th scope="col">Result</th><th scope="col" className="bf-left">What the note says</th></tr></thead>
        <tbody>
          {sorted.map((e) => (
            <tr key={`${e.note}|${e.quote}`}>
              <th scope="row" className="bf-left">{e.note}</th>
              <td className={TONE[e.verdict]}>{VERDICT[e.verdict]}</td>
              <td className="bf-left selectable">“{e.quote}” <span className="mute">({where(e)})</span></td>
            </tr>
          ))}
        </tbody>
      </table>
    </More>
  )
}

function Uses({ r }: { r: ConceptRow }) {
  if (!r.strategies.length) return <span className="mute">none</span>
  const fired = r.strategies.filter((s) => s.fired).length
  return (
    <span>
      {r.live ? <>{r.live} running{r.best_grade ? <>, best <b className="num">{r.best_grade}</b></> : ', ungraded'}</> : <span className="mute">none running</span>}
      {r.dropped ? <span className="mute"> · {r.dropped} dropped</span> : null}
      {fired ? <b className="up"> · {fired} fired</b> : null}{' '}
      <Info label={`Strategies that use ${r.name}`}>
        {r.strategies.map((s) => `${s.name} (${s.status}${s.grade ? `, grade ${s.grade}` : ''}${s.fired ? ', fired on the last bar' : ''})`).join(' · ')}
      </Info>
    </span>
  )
}

/** One row per idea: what it reads now, on which side, what was measured for it in this market, and who uses it. */
export function ConceptsSection({ c }: { c: ConceptTable | null | undefined }) {
  const [show, setShow] = useState<(typeof SHOW)[number]>('In play')
  if (!c) return <Notice title="Concepts are not loaded">Refresh rebuilds the analysis with the concept library.</Notice>
  const rows = show === 'All' ? c.rows : c.rows.filter((r) => r.active.length)
  return (
    <Section title="Concepts on the last closed bar" aside={`${c.counts.active} in play`} info={c.note} bare>
      {c.headline ? <Lead text={c.headline} /> : null}
      <Segmented options={SHOW} value={show} onChange={setShow} label="Which ideas to list" />
      {rows.length ? (
        <table className="rep-table sa-table">
          <thead><tr><th scope="col" className="bf-left">Idea</th><th scope="col" className="bf-left">Reading now</th><th scope="col">Side</th><th scope="col">Measured here</th><th scope="col" className="bf-left">Strategies using it</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <th scope="row" className="bf-left">{r.name}</th>
                <td className="bf-left selectable">{r.active.length ? r.active.join('; ') : <span className="mute">{r.states.length ? 'not now' : 'no reading on daily bars'}</span>}</td>
                <td>{r.sides.length ? r.sides.join(' and ') : <span className="mute">{r.active.length ? 'none' : '—'}</span>}</td>
                <td><Measured r={r} /></td>
                <td className="bf-left"><Uses r={r} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : <p className="mute">No idea in the library reads true on the last closed bar.</p>}
      <AlsoMeasured rows={c.also ?? []} />
    </Section>
  )
}

const MOVE_TONE: Record<string, 'good' | 'bad' | 'warn' | 'neutral'> = { add: 'good', cut: 'bad', trim: 'warn', wait: 'warn', hold: 'neutral' }
const numOf = (s: string) => { const v = Number(s.replace(/,/g, '')); return s.trim() !== '' && Number.isFinite(v) && v > 0 ? v : undefined }

function AvgDownResult({ d }: { d: AvgDown }) {
  const p = d.position
  return (
    <>
      <section className="rep-card sa-verdict" aria-label="Move">
        <div className="sa-verdict-head"><VerdictChip verdict={d.move.charAt(0).toUpperCase() + d.move.slice(1)} tone={MOVE_TONE[d.move] ?? 'neutral'} /><span className="mute">last closed bar {d.bar.date}, close <span className="num">{num(d.bar.close)}</span></span></div>
        <Lead text={d.why.join(' ')} prefix={<b>Why: </b>} />
      </section>
      <ul className="rep-tiles">
        <Tile label="Profit and loss" value={`${fmtNum(p.pnl_pct, 1)}%`} tone={p.pnl < 0 ? 'dn' : 'up'} note={`${num(p.pnl)} ${d.currency}`} />
        <Tile label="Gain needed to get back" value={`+${fmtNum(p.rebound_to_breakeven_pct, 1)}%`} note={`break-even ${num(p.breakeven)} after fees`} info="A loss needs a bigger gain to undo it: -20% needs +25%." />
        <Tile label="Loss at the cancel level" value={p.loss_at_cancel == null ? 'not set' : num(p.loss_at_cancel)} note={p.loss_at_cancel_pct_equity == null ? (p.cancel == null ? 'give a cancel level' : `cancel ${num(p.cancel)}`) : `${fmtNum(p.loss_at_cancel_pct_equity, 2)}% of the account`} />
        <Tile label="Odds of break-even first" value={p.breakeven_odds_no_edge == null ? '—' : `${fmtNum(p.breakeven_odds_no_edge * 100, 0)}%`} note="if the price has no edge" info="Chance of touching break-even before the cancel level for a price with no edge: (price − cancel) ÷ (break-even − cancel). Gaps ignored." />
      </ul>
      {d.stages.length ? (
        <table className="rep-table sa-table">
          <thead><tr><th scope="col" className="bf-left">Stage</th><th scope="col" className="bf-left">Trigger</th><th scope="col">State</th><th scope="col">Size</th><th scope="col">Average after</th><th scope="col">Loss at cancel after</th><th scope="col">Reward : risk</th><th scope="col">Hit rate it needs</th></tr></thead>
          <tbody>
            {d.stages.map((s) => (
              <tr key={s.n}>
                <th scope="row" className="bf-left">{s.n} · {fmtNum(s.pct, 0)}%</th><td className="bf-left">{s.trigger}</td><td>{s.state}</td>
                <td className="num">{d.market === 'idx' ? `${fmtNum(s.lots, 0)} lots` : num(s.shares)}</td><td className="num">{num(s.avg_after)}</td>
                <td className="num">{num(s.loss_at_cancel_after)}</td>
                <td className="num">{s.tranche?.reward_risk == null ? '—' : fmtNum(s.tranche.reward_risk, 2)}</td>
                <td className="num">{s.tranche?.needs_hit_rate == null ? '—' : `${fmtNum(s.tranche.needs_hit_rate * 100, 0)}%`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
      <More label={`Checks (${d.checks.filter((c) => c.pass === false).length} failed of ${d.checks.length})`}>
        <ul className="sa-list selectable">
          {d.checks.map((c) => <li key={c.id}><b className={c.pass === false ? 'dn' : c.pass ? 'up' : 'mute'}>{c.pass === false ? 'Fail' : c.pass ? 'Pass' : 'Not read'}</b> {c.label}{c.value != null ? `: ${typeof c.value === 'number' ? num(c.value) : c.value}` : ''}{c.limit != null ? ` (limit ${typeof c.limit === 'number' ? num(c.limit) : c.limit})` : ''}</li>)}
          {d.not_checked.length ? <li className="mute">Not checked: {d.not_checked.join(', ')}</li> : null}
        </ul>
      </More>
    </>
  )
}

/** The Average-Down Desk on the analysis page. The position is typed in: Edgewise never guesses an average price or a size. */
export function AverageDown({ symbol, unit }: { symbol: string; unit: 'lots' | 'coins' }) {
  const [f, setF] = useState({ avg: '', size: '', cancel: '', equity: '', stages: '', targets: '' })
  const [ask, setAsk] = useState<AvgDownAsk | null>(null)
  const [bad, setBad] = useState<string | null>(null)
  const q = useQuery<AvgDown>(ask ? `avgdown:${symbol}:${JSON.stringify(ask)}` : null, () => api.avgdown(symbol, ask!))
  const set = (k: keyof typeof f) => (e: { target: { value: string } }) => setF((x) => ({ ...x, [k]: e.target.value }))
  const submit = (e: FormEvent) => {
    e.preventDefault()
    const avg = numOf(f.avg), size = numOf(f.size)
    if (!avg || !size) { setBad(`Enter your average price and your ${unit}: both must be numbers above zero.`); return }
    setBad(null)
    setAsk({ avg, size, unit: unit === 'lots' ? 'lots' : 'shares', cancel: numOf(f.cancel), equity: numOf(f.equity),
      stages: f.stages.split(/\s+/).filter(Boolean), targets: f.targets.split(/[\s,]+/).map(numOf).filter((x): x is number => x != null) })
  }
  const field = (k: keyof typeof f, label: string, placeholder: string, wide = false) => (
    <label className="kn-field" data-wide={wide || undefined}><span className="label">{label}</span>
      <input className="input num" inputMode={k === 'stages' ? 'text' : 'decimal'} autoComplete="off" spellCheck={false} placeholder={placeholder} value={f[k]} onChange={set(k)} /></label>
  )
  return (
    <Section title={`Average down on ${symbol}`} aside="advice only · nothing is ordered" bare
      info="The market does not know your cost. An add is a new trade, judged on its own fill, cancel level and target. Edgewise measured no add rule with an edge on IDX (vault: Averaging Down, 2026-12-04 Averaging down on IDX).">
      <form className="kn-form" onSubmit={submit}>
        {field('avg', 'Your average price', 'e.g. 4,250')}
        {field('size', unit === 'lots' ? 'Lots held' : 'Coins held', unit === 'lots' ? 'e.g. 50' : 'e.g. 12.5')}
        {field('cancel', 'Cancel level (optional)', 'price where you are wrong')}
        {field('targets', 'Targets (optional)', 'e.g. 4,600 5,000')}
        {field('stages', 'Add plan (optional)', '% @ price, e.g. 30@3900 30@3700', true)}
        {field('equity', 'Account size (optional)', 'for the risk checks')}
        <button type="submit" className="btn btn-sm" disabled={q.loading}>{q.loading ? 'Checking…' : 'Check'}</button>
      </form>
      {bad ? <p className="bf-status" data-tone="warn" role="alert">{bad}</p> : null}
      {!ask ? <p className="mute">Type the position as it stands. The check uses the last closed daily bar and <b>never guesses</b> a price or a size.</p>
        : q.loading && !q.data ? <Skeleton h={120} />
        : q.error ? <Notice title="The check could not run" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
        : q.data ? <AvgDownResult d={q.data} /> : null}
    </Section>
  )
}
