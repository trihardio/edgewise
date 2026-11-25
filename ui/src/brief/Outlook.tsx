// Brief → Daily view: what is measurably predictable about the IHSG's next session and what is not
// (src/edgewise/brief/outlook.py; study: vault/40-Backtests/2026-11-25 IDX Brief outlook study.md). Every rate
// carries its sample size, and a "no edge" finding is shown as plainly as a number.
import type { Brief } from '../api'
import { fmtNum } from '../lib/format'
import { pct, rate } from './fmt'
import { Section, Tile } from './parts'

export function OutlookSection({ brief }: { brief: Brief }) {
  const o = brief.outlook
  if (!o) return null
  const r = o.range, m = o.morning, h = o.open_habit
  const n = (v: number) => fmtNum(v, 0)
  return (
    <Section title="Daily view" aside={`known at ${o.decision_time} · measured, no forecast beyond these odds`}>
      <p className="sa-do selectable">{o.verdict}</p>
      <ul className="rep-tiles">
        <Tile label="Next session, 80% range" value={`${fmtNum(r.low80, 0)} – ${fmtNum(r.high80, 0)}`}
          note={`held ${rate(r.held80.rate)} of the last ${n(r.held80.sessions)} sessions · ${fmtNum(r.width80_pct, 1)}% wide`} />
        <Tile label="Next session, 50% range" value={`${fmtNum(r.low50, 0)} – ${fmtNum(r.high50, 0)}`}
          note={`held ${rate(r.held50.rate)} of ${n(r.held50.sessions)}`} />
        <Tile label="Direction at the close" value={o.direction_at_close.edge ? 'Edge found' : 'No edge'}
          note={`closed up ${rate(o.direction_at_close.up_rate)} of ${n(o.direction_at_close.sessions)} sessions; nothing known at 16:30 beat that`} />
        <Tile label="S&P night's sign, at 08:45" value={rate(m.follow_night_close.hit_rate)}
          note={`called the close on ${n(m.follow_night_close.sessions)} sessions, but only ${rate(m.follow_night_open_to_close.hit_rate)} from the open (${n(m.follow_night_open_to_close.sessions)})`} />
        <Tile label="From the open" value={rate(h.open_to_close_up_rate)} tone="dn"
          note={`closed above its open, ${n(h.sessions)} sessions since ${h.since}; gapped up ${rate(h.gap_up_rate)}, then ${pct(h.avg_open_to_close_pct)} on average`} />
      </ul>
      <p className="selectable bf-fine"><b>Size of move:</b> {o.regime.line}</p>
      <p className="selectable bf-fine"><b>Morning:</b> {m.reading}</p>
      <table className="rep-table">
        <caption className="sr-only">The next session by kind of US night, with the opening gap and the move from the open</caption>
        <thead>
          <tr><th scope="col" className="bf-left">If, by 08:45</th><th scope="col">Sessions</th><th scope="col">Closed up</th><th scope="col">Avg close</th>
            <th scope="col">Avg gap</th><th scope="col">Up from the open</th><th scope="col">80% range then</th></tr>
        </thead>
        <tbody>
          {m.by_night.map((x, i) => {
            const band = m.range_by_night[i]
            return (
              <tr key={x.if}>
                <th scope="row" className="bf-left">{x.if}</th>
                <td className="num">{n(x.sessions)}</td>
                <td className="num">{rate(x.up_rate)}</td>
                <td className="num">{pct(x.avg_move_pct)}</td>
                <td className="num">{pct(x.avg_gap_pct)}{x.open_thin ? <span className="mute"> thin</span> : null}</td>
                <td className="num">{rate(x.open_to_close_up_rate)} <span className="mute">({n(x.open_sessions)})</span></td>
                <td className="num">{band ? `${fmtNum(band.low80, 0)} – ${fmtNum(band.high80, 0)}` : '—'}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
      <p className="mute bf-fine selectable">
        {r.finding} {o.direction_at_close.finding} {m.range_by_night_finding} Gap and open figures start in 2025: the
        exchange's opening auction covered few stocks before that. “thin” = under 100 sessions.
      </p>
      <details className="sa-sources"><summary>Shown as context only, not tested ({o.not_tested.length})</summary>
        <ul className="selectable">{o.not_tested.map((t) => <li key={t}>{t}</li>)}</ul>
      </details>
    </Section>
  )
}
