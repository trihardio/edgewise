// Quant → Macro, top (2026-12-05, round 9): the research-report charts Rassam sent, rebuilt from free data. Goldman's
// "percentile of sentiment indicators" (now, 1 and 3 months ago) with US CPI and PPI beside it, and Deutsche Bank's
// realised-vol shock line for the S&P 500 and the IHSG. Tested 2007-2026: none of it called the next 1 to 3 months,
// so every sentence here describes today. Maths: src/edgewise/quant/sentiment.py.
import { Fragment } from 'react'
import { api, useQuery, type QuantSentiment, type SentimentRow, type VolShock } from '../api'
import { Info, More } from '../components/ui'
import { fmtNum } from '../lib/format'
import { LineChart, Panel, PanelSkeletons, Ready, xAxis, type Line } from './charts'
import { fmtDay } from './format'

const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))
const p0 = (v: number | null) => (v === null ? '—' : fmtNum(v, 0))

function value(r: SentimentRow) {
  const v = r.value
  if (v === null) return '—'
  if (r.unit === 'ratio' || r.unit === 'index pts') return fmtNum(v, 2)
  if (r.unit === '% pts' || r.unit === 'pp') return `${r.unit === 'pp' && v > 0 ? '+' : ''}${fmtNum(v, 2)} pp`
  if (r.unit === 'percentile') return fmtNum(v, 0)
  return `${fmtNum(v, 1)}%`
}

function Track({ r }: { r: SentimentRow }) {
  const at = (v: number | null, cls: string) => v !== null && <i className={`q-mark ${cls}`} style={{ left: `${v}%` }} />
  return (
    <span className="q-track" role="img" aria-label={`Percentile now ${p0(r.pct_now)}, a month ago ${p0(r.pct_1m)}, three months ago ${p0(r.pct_3m)}`}>
      {at(r.pct_3m, 'is-s3')}{at(r.pct_1m, 'is-s1')}{at(r.pct_now, 'is-ink')}
    </span>
  )
}

function Gauges({ s }: { s: QuantSentiment }) {
  const avg = s.rows.find((r) => r.key === 'avg')!
  const rows = s.rows.filter((r) => r.key !== 'avg')
  const groups = [...new Set(rows.map((r) => r.group))]
  const counted = rows.filter((r) => r.in_average).length
  return (
    <Panel title="Risk appetite, now" plain="How bold or cautious markets are today compared with their own history. It is not a forecast." cls="is-full"
      info={<Info label="About the gauges">Where each gauge sits in its own history since 2007, using only what was known on each date: 100 = most risk-on. Free stand-ins replace the paid series in research reports (prime-broker exposure, CDS, fund flows). Tested 2007-2026 on month-ends: no gauge and not the average called the next 1 to 3 months.</Info>}>
      <p className="q-lead"><b className="figure num">{p0(avg.pct_now)}</b>
        <span>average of {counted} gauges (a month ago {p0(avg.pct_1m)}, three months ago {p0(avg.pct_3m)}): where sentiment stands today, not where the market goes next</span></p>
      <table className="table q-gauges">
        <thead><tr><th scope="col">Gauge</th><th scope="col"><span className="q-axis-ends"><span>0 risk-off</span><span>100 risk-on</span></span></th><th scope="col" className="r">Value</th><th scope="col" className="r">Now</th></tr></thead>
        <tbody>
          {groups.map((g) => (
            <Fragment key={g}>
              <tr className="q-gauge-group"><th scope="colgroup" colSpan={4}>{g === 'Inflation' ? 'Inflation, outside the average (cooling = risk-on)' : g}</th></tr>
              {rows.filter((r) => r.group === g).map((r) => (
                <tr key={r.key}>
                  <th scope="row">{r.name}{!r.in_average && g !== 'Inflation' && <span className="mute"> · {r.since.slice(0, 4)} on, not averaged</span>}</th>
                  <td><Track r={r} /></td><td className="r num">{value(r)}</td><td className="r num">{p0(r.pct_now)}</td>
                </tr>))}
            </Fragment>))}
          <tr className="q-gauge-avg"><th scope="row">Average</th><td><Track r={avg} /></td><td className="r num" /><td className="r num">{p0(avg.pct_now)}</td></tr>
        </tbody>
      </table>
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-dot is-ink" />Now <i className="q-key is-dot is-s1" />A month ago <i className="q-key is-dot is-ring is-s3" />Three months ago</p>
      <More label="What each gauge stands in for">
        <table className="table">
          <thead><tr><th scope="col">Gauge</th><th scope="col">Stands in for</th><th scope="col">Source</th><th scope="col">Last reading</th></tr></thead>
          <tbody>{s.rows.map((r) => <tr key={r.key}><th scope="row">{r.name}</th><td>{r.stands_in_for}</td><td>{r.source}</td><td className="num">{fmtDay(r.asof)}</td></tr>)}</tbody>
        </table>
        <p className="q-note">CPI and PPI count from the day a trader could see them (52 days after the 1st of the month they describe; 235 of 238 releases came out within that). The October 2025 CPI was never published. Values are today's revised data; for core CPI the first prints sit about 15 percentile points away on average.</p>
      </More>
    </Panel>
  )
}

function Shock({ v, cls }: { v: VolShock; cls: string }) {
  if (v.rv === null || v.line === null) return null
  const lines: Line[] = [
    { key: 'rv', label: 'Realised vol, 21 days', cls: 'is-ink', pts: v.series.map((p) => [p[0], p[1]]) },
    { key: 'ma', label: '1-year mean', cls: 'is-s3', pts: v.series.map((p) => [p[0], p[2]]) },
    { key: 'line', label: 'Shock line', cls: 'is-s1', pts: v.series.map((p) => [p[0], p[3]]) },
  ]
  const since = v.above ? v.episodes[v.episodes.length - 1] : null
  return (
    <Panel title={`${v.name}: volatility shock`} cls={cls}
      info={<Info label="About the shock line">Deutsche Bank's line: 21-day realised volatility against its 1-year mean plus 1.5 sd. On the S&P 500 since 2007, 24 shocks began; the median of the next month was +0.3% against +1.4% on all days, too few to call. A shock marks wide ranges, not a direction.</Info>}>
      <p className="q-lead"><b className={`figure num ${v.above ? 'dn' : ''}`}>{fmtNum(v.rv, 1)}%</b>
        <span>{v.above ? `above the shock line (${fmtNum(v.line, 1)}%)${since ? ` since ${fmtDay(since)}` : ''}: expect wide days` : `under the shock line (${fmtNum(v.line, 1)}%)`} · {v.episodes.length} shocks since 2007</span></p>
      <LineChart lines={lines} h={190} {...xAxis(lines)} xFmt={day} yFmt={(y) => fmtNum(y, 0)} label={`${v.name} 21-day realised volatility with its shock line`}
        idle={<>Two years to {v.asof ? fmtDay(v.asof) : '—'}</>} tip={(x, ys) => <>{day(x)} · vol <b>{fmtNum(ys[0], 1)}%</b> · line {fmtNum(ys[2], 1)}%</>} />
      <p className="q-keyline" aria-hidden="true"><i className="q-key is-ink" />Realised, % a year <i className="q-key is-s3" />1-year mean <i className="q-key is-s1" />Shock line</p>
    </Panel>
  )
}

export function Sentiment() {
  const q = useQuery('q:sentiment', api.quant.sentiment, 60 * 60_000)
  return (
    <div className="q-grid">
      <Ready q={q} h={520} failed="The sentiment gauges did not load" fallback={<><PanelSkeletons n={1} blocks={[40, 380]} cls="is-full" /><PanelSkeletons n={1} blocks={[190]} cls="is-wide" /><PanelSkeletons n={1} blocks={[190]} /></>}>
        {(s) => <><Gauges s={s} /><Shock v={s.shock.ES} cls="is-wide" /><Shock v={s.shock.IHSG} cls="" /></>}
      </Ready>
    </div>
  )
}
