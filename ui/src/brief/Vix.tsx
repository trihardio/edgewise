// Brief → US volatility: the VIX as known at the decision time and how the IHSG's next session went at each VIX handle.
// The table comes from sessions before this brief only (src/edgewise/brief/build.py: vix_view). Reasoning and the
// 26-year check of the spike row are in the vault note "VIX".
import type { CSSProperties } from 'react'
import type { Brief, BriefVixRow } from '../api'
import { BarChart, LineChart, type Line } from '../quant/charts'
import { More } from '../components/ui'
import { fmtNum } from '../lib/format'
import { dir, longDate, pct, rate, shortDate } from './fmt'
import { Section, Tile } from './parts'
import '../views/quant.css'

const unix = (iso: string) => Date.parse(iso + 'T00:00:00Z') / 1000

export function VixSection({ brief, wide }: { brief: Brief; wide?: boolean }) {
  const v = brief.vix
  if (!v) return null
  const rows: BriefVixRow[] = [...v.by_handle, v.after_spike, v.all]
  const line: Line[] = [{ key: 'vix', label: 'VIX', cls: 'is-ink', pts: v.series.map(([d, c]) => [unix(d), c]) }]
  const x0 = line[0].pts[0]?.[0] ?? 0, x1 = line[0].pts.at(-1)?.[0] ?? 1
  const day = (t: number) => shortDate(new Date(t * 1000).toISOString().slice(0, 10))
  return (
    <Section cols={wide ? undefined : 5} title="US volatility (VIX)" aside="known at 16:30" info="The VIX as known at the decision time, and how the IHSG's next session went at each VIX handle. The table uses sessions before this brief only.">
      <ul className="rep-tiles bf-mkts" style={{ '--cols': 3 } as CSSProperties}>
        <Tile label="VIX" value={fmtNum(v.close, 2)} note={<span><b className={`num ${dir(v.change_pct)}`}>{pct(v.change_pct)}</b> · <span className="num">{shortDate(v.bar_date)}</span></span>} />
        <Tile label="Handle" value={v.handle} note={v.mood} />
        <Tile label="Last US session" value={v.spike ? 'Spike' : 'No spike'} tone={v.spike ? 'dn' : ''} note="VIX up 15%+ in a day" />
      </ul>
      <div className="bf-vix">
        <div>
          <BarChart h={180} fmt={(x) => `${fmtNum(x, 0)}%`} label="Share of next IHSG sessions that closed up, by VIX handle"
            bars={v.by_handle.map((r) => ({ label: r.if, value: r.up_rate === null ? null : r.up_rate * 100, cls: 'is-s1',
              mark: r.if === v.handle ? 'Now' : undefined }))}
            idle="IHSG next session closed up, by VIX handle"
            tip={(i) => <>{v.by_handle[i].if}: {fmtNum(v.by_handle[i].sessions, 0)} sessions · up {rate(v.by_handle[i].up_rate)} · average {pct(v.by_handle[i].avg_move_pct)}</>} />
        </div>
        <div>
          <LineChart lines={line} h={180} xDomain={[x0, x1]} xTicks={[x0 + (x1 - x0) * 0.06, (x0 + x1) / 2, x1 - (x1 - x0) * 0.06]} xFmt={day} yFmt={(y) => fmtNum(y, 0)}
            label="VIX, last 125 sessions" idle={<>VIX known at each brief, {longDate(v.series[0]?.[0] ?? v.bar_date)} on</>}
            tip={(x, ys) => <>{day(x)} · VIX <b>{fmtNum(ys[0], 2)}</b></>} />
        </div>
      </div>
      <table className="rep-table bf-morning">
        <thead><tr><th scope="col">If the VIX is …</th><th scope="col">Sessions</th><th scope="col">IHSG closed up</th><th scope="col">Average move</th><th scope="col">Average size</th></tr></thead>
        <tbody>
          {rows.map((r) => {
            const now = r.if === v.handle || (r === v.after_spike && v.spike)
            return (
              <tr key={r.if} data-hit={now || undefined} aria-current={now ? 'true' : undefined}>
                <th scope="row">{r.if}{now ? <span className="bf-chip bf-chip-now">Now</span> : null}</th>
                <td className="num">{fmtNum(r.sessions, 0)}</td>
                <td className="num">{rate(r.up_rate)}</td>
                <td className={`num ${dir(r.avg_move_pct)}`}>{pct(r.avg_move_pct)}</td>
                <td className="num">{r.avg_abs_pct === null ? '—' : `${fmtNum(r.avg_abs_pct, 2)}%`}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
      <More label="Reading the table">
        <p>Rows with few sessions are noise. Over 2000–2026 a VIX spike of 15%+ was followed by an IHSG
          down session 70% of the time (212 cases), but that move happens the same day, at the open; the session after it rose
          59% of the time against 54% for all sessions, which is no edge.</p>
      </More>
    </Section>
  )
}
