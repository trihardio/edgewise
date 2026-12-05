// Brief section 10: the scorecard (measured record of the range bands, the direction call and the picks, in sample
// against out of sample) and the notes. Filled in by the backtest; until then a short line says so.
import type { Brief, BriefCost, BriefKind, BriefPeriod, BriefScorecard, BriefTradeStats } from '../api'
import { Info, More } from '../components/ui'
import { Checklist } from '../desk/ReportVisuals'
import { fmtNum, GATE_LABELS } from '../lib/format'
import { COST_LABEL, gateWords, KIND_LABEL, pct, rate } from './fmt'
import { Chip, Section } from './parts'

const BANDS = ['50', '80'] as const
const HELD = [['low_held', 'low held'], ['high_held', 'high held'], ['both_held', 'both held']] as const

function Calibration({ sc }: { sc: BriefScorecard }) {
  const a = sc.in_sample, b = sc.out_of_sample
  const both = (f: (p: BriefPeriod) => string): [string, string] => [f(a), f(b)]
  const rows: [string, [string, string]][] = [
    ['Sessions', both((p) => fmtNum(p.sessions, 0))],
    ['Period', both((p) => (p.from && p.to ? `${p.from} to ${p.to}` : '—'))],
    ...BANDS.flatMap((k) => HELD.map(([f, word]): [string, [string, string]] => [`${k}% band: ${word}`, both((p) => rate(p.range?.[k]?.[f], 1))])),
    ['IHSG closed up', both((p) => rate(p.direction?.up_rate, 1))],
    ['“Follow the US night” accuracy', both((p) => {
      const f = p.direction?.follow_us_night
      return f ? `${rate(f.accuracy, 1)} (${fmtNum(f.sessions, 0)} sessions)` : '—'
    })],
  ]
  return (
    <section className="rep-card bf-narrow" aria-label="Range and direction record">
      <header className="rep-card-head"><h3>Range and direction</h3></header>
      <table className="rep-table bf-score">
        <thead><tr><th scope="col">Measure</th><th scope="col">In sample</th><th scope="col">Out of sample</th></tr></thead>
        <tbody>
          {rows.map(([k, v]) => <tr key={k}><th scope="row">{k}</th><td className="num">{v[0]}</td><td className="num">{v[1]}</td></tr>)}
        </tbody>
      </table>
    </section>
  )
}

const KINDS: BriefKind[] = ['intraday', 'swing']
const COSTS: BriefCost[] = ['base', 'fees_only', 'double']
const STAT_COLS = ['Trades', 'Win rate', 'Avg return', 'Expectancy', 'Profit factor', 'Median days'] as const

const statCells = (s?: BriefTradeStats): string[] =>
  !s || s.trades == null
    ? STAT_COLS.map(() => '—')
    : [
        fmtNum(s.trades, 0), rate(s.win_rate, 1), pct(s.avg_ret_pct, 2),
        s.expectancy_r == null ? '—' : `${fmtNum(s.expectancy_r, 2)}R`,
        s.profit_factor == null ? '—' : fmtNum(s.profit_factor, 2),
        s.median_days == null ? '—' : fmtNum(s.median_days, Number.isInteger(s.median_days) ? 0 : 1),
      ]

function PickRecords({ sc }: { sc: BriefScorecard }) {
  return (
    <section className="rep-card" aria-label="Pick records by cost model">
      <header className="rep-card-head"><h3>Pick records
        <Info label="About these pick records">The pick records and gates belong to the retired ranking rules (weak closers with inflow, the priority tier).
          They failed, which is why picks now come only from graded strategies; each pick shows its own strategy's record.</Info></h3><span className="mute">by cost model</span></header>
      <div className="bf-scroll">
        <table className="rep-table bf-score bf-score-wide">
          <thead>
            <tr>
              <th scope="col" rowSpan={2}>Picks</th>
              <th scope="colgroup" colSpan={STAT_COLS.length} className="bf-group-col">In sample</th>
              <th scope="colgroup" colSpan={STAT_COLS.length} className="bf-group-col">Out of sample</th>
            </tr>
            <tr>
              {[0, 1].flatMap((g) => STAT_COLS.map((c) => <th key={`${g}${c}`} scope="col">{c}</th>))}
            </tr>
          </thead>
          <tbody>
            {KINDS.flatMap((kind) => COSTS.map((cost) => {
              const a = statCells(sc.in_sample.picks[kind]?.[cost]), b = statCells(sc.out_of_sample.picks[kind]?.[cost])
              return (
                <tr key={`${kind}${cost}`}>
                  <th scope="row">{KIND_LABEL[kind]} · {COST_LABEL[cost]}</th>
                  {[...a, ...b].map((v, i) => <td key={i} className="num">{v}</td>)}
                </tr>
              )
            }))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function Gates({ sc }: { sc: BriefScorecard }) {
  return (
    <div className="bf-two">
      {KINDS.map((kind) => {
        const gates = sc.gates[kind] ?? {}
        const passed = sc.gates_passed_by_kind?.[kind]
        return (
          <div key={kind} className="bf-gates" role="group" aria-label={`${KIND_LABEL[kind]} gates`}>
            <div className="bf-gates-head">
              <h3>{KIND_LABEL[kind]} gates</h3>
              <Chip tone={passed ? 'up' : 'dn'}>{passed ? 'All gates passed' : 'Gates not passed'}</Chip>
            </div>
            <Checklist checks={Object.entries(gates).map(([k, g]) => {
              const unit = k.endsWith('_pct') ? '%' : k.endsWith('_r') || k === 'must_survive_2x_costs' ? 'R' : ''
              const dec = k === 'min_trades' ? 0 : 2
              const value = g.value == null ? '—' : `${fmtNum(g.value, dec)}${unit}`
              const limit = typeof g.threshold === 'number' ? `${fmtNum(g.threshold, dec)}${unit}` : String(g.threshold)
              return { label: GATE_LABELS[k] ?? gateWords(k), pass: g.pass, note: `${value} vs ${limit}` }
            })} />
          </div>
        )
      })}
    </div>
  )
}

// The forward test: picks from briefs written before the next open, scored once the later bars exist. This is the
// record that counts for config/risk.yaml → forward_test_gates (30 days and 30 trades before anything goes live).
function Forward({ live }: { live: Brief['live'] }) {
  if (!live) {
    return (
      <section className="rep-card" aria-label="Forward test">
        <header className="rep-card-head"><h3>Forward test
          <Info label="How the forward test works">Each brief written before the next open is scored here once its sessions have traded.</Info></h3></header>
        <p className="mute">No brief has been scored yet.</p>
      </section>
    )
  }
  return (
    <section className="rep-card" aria-label="Forward test">
      <header className="rep-card-head"><h3>Forward test</h3><span className="mute">{live.briefs} brief{live.briefs === 1 ? '' : 's'} · {live.resolved} of {live.picks} picks scored</span></header>
      <table className="rep-table">
        <thead><tr><th scope="col">Kind</th><th scope="col">Trades</th><th scope="col">Win rate</th><th scope="col">Avg return</th><th scope="col">Expectancy</th></tr></thead>
        <tbody>
          {(['intraday', 'swing'] as BriefKind[]).map((k) => {
            const t = live.by_kind[k]
            return (
              <tr key={k}>
                <th scope="row">{KIND_LABEL[k]}</th><td className="num">{fmtNum(t?.trades ?? 0, 0)}</td>
                <td className="num">{rate(t?.win_rate, 1)}</td><td className="num">{pct(t?.avg_ret_pct)}</td>
                <td className="num">{t?.expectancy_r == null ? '—' : `${fmtNum(t.expectancy_r, 2)}R`}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
      {live.rows.length > 0 && (
        <table className="rep-table">
          <thead><tr><th scope="col">Brief</th><th scope="col">Kind</th><th scope="col">Stock</th><th scope="col">Outcome</th><th scope="col">Return</th><th scope="col">R</th></tr></thead>
          <tbody>
            {live.rows.slice(-15).reverse().map((r, i) => (
              <tr key={i}>
                <th scope="row" className="num">{r.date}</th><td>{KIND_LABEL[r.kind]}</td><td>{r.ticker}</td>
                <td>{!r.resolved ? 'waiting for bars' : !r.filled ? 'not filled' : r.why === 'time' ? 'held to the end' : r.why}</td>
                <td className="num">{pct(r.ret_pct)}</td><td className="num">{r.r == null ? '—' : fmtNum(r.r, 2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}

export function ScorecardSection({ brief }: { brief: Brief }) {
  const sc = brief.scorecard
  const notes = brief.notes.length ? (
    <More label={`Notes (${brief.notes.length})`}><ul className="bf-notes selectable">{brief.notes.map((n) => <li key={n}>{n}</li>)}</ul></More>
  ) : null
  if (!sc) {
    return (
      <Section title="Scorecard">
        <p className="mute">No scorecard yet. The range bands, the direction call and the picks have no measured record.</p>
        {notes}
      </Section>
    )
  }
  return (
    <Section title="Scorecard" aside={`built ${sc.built_at.slice(0, 10)}`} bare>
      <div className="bf-two">
        <Calibration sc={sc} />
        <Forward live={brief.live} />
      </div>
      <Gates sc={sc} />
      <More label="Pick records by cost model"><PickRecords sc={sc} /></More>
      {notes}
      <p className="mute bf-fine">Data: {sc.data.source}, {sc.data.first} to {sc.data.last}, {fmtNum(sc.data.stocks, 0)} stocks.</p>
    </Section>
  )
}
