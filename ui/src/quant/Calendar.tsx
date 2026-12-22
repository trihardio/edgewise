// Quant · Calendar: this week's economic releases with forecast and previous values. The free export has no
// actual prints and no history, so this group plans the week; it does not score past releases.
import { useEffect, useMemo, useState } from 'react'
import { api, useQuery, type CalendarEvent, type QuantCalendar } from '../api'
import { fmtDate, tzAbbrev } from '../lib/format'
import { Info } from '../components/ui'
import { Panel, PanelSkeletons, Pick, Ready } from './charts'
import { saved } from './format'

const LEVELS = ['High', 'High and medium', 'All'] as const
type Level = (typeof LEVELS)[number]
const SHOWN: Record<Level, CalendarEvent['impact'][]> = { High: ['High'], 'High and medium': ['High', 'Medium'], All: ['High', 'Medium', 'Low', 'Holiday'] }
const isLevel = (v: unknown): v is Level => LEVELS.includes(v as Level)
const isStr = (v: unknown): v is string => typeof v === 'string'

function useNow(ms: number) {
  const [now, setNow] = useState(() => Date.now() / 1000)
  useEffect(() => { const id = setInterval(() => setNow(Date.now() / 1000), ms); return () => clearInterval(id) }, [ms])
  return now
}

function until(sec: number): string {
  const m = Math.max(0, Math.round(sec / 60)), d = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60)
  return d ? `${d}d ${h}h` : h ? `${h}h ${m % 60}m` : `${m}m`
}

function Body({ d, tz }: { d: QuantCalendar; tz: string }) {
  const [l0, saveLevel] = saved<Level>('cal.level', 'High and medium', isLevel)
  const [c0, saveCur] = saved('cal.cur', 'USD', isStr)
  const [level, setLevel] = useState(l0)
  const [cur, setCur] = useState<string>(c0 === 'All' || d.currencies.includes(c0) ? c0 : 'All')
  const now = useNow(60_000)
  const rows = useMemo(() => d.events.filter((e) => SHOWN[level].includes(e.impact) && (cur === 'All' || e.currency === cur)), [d, level, cur])
  const next = rows.find((e) => e.time > now && e.impact === 'High') ?? rows.find((e) => e.time > now)
  const days = useMemo(() => {
    const out: { day: string; events: CalendarEvent[] }[] = []
    for (const e of rows) {
      const day = fmtDate(e.time, tz)
      if (out[out.length - 1]?.day === day) out[out.length - 1].events.push(e)
      else out.push({ day, events: [e] })
    }
    return out
  }, [rows, tz])
  const clock = (t: number) => fmtDate(t, tz, true).split(' ').pop()
  return (
    <>
      <div className="q-tools" role="toolbar" aria-label="Calendar controls">
        <Pick label="Currency" value={cur} onChange={(k) => { setCur(k); saveCur(k) }} options={['All', ...d.currencies].map((c) => ({ key: c, label: c === 'All' ? 'Every currency' : c }))} />
        <Pick label="Impact" value={level} onChange={(k) => { setLevel(k); saveLevel(k) }} options={LEVELS.map((x) => ({ key: x, label: x }))} />
      </div>
      <div className="q-grid is-side">
        <Panel title="This week's releases" plain="Official economic figures due this week. Prices can jump when one is published." aside={<span className="q-src">Times in {tzAbbrev(tz)}</span>}
          info={<Info label="About the calendar">Source: {d.source}. Forecast and previous come from the publisher's weekly export. It carries no actual prints and only the current week, so releases are not scored here after they come out.</Info>}>
          {days.length === 0 ? <p className="q-note">No releases match these filters this week.</p> : (
            <table key={`${cur}|${level}`} className="table q-cal">
              <thead><tr><th scope="col">Time</th><th scope="col">Cur</th><th scope="col">Release</th><th scope="col">Impact</th><th scope="col" className="r">Forecast</th><th scope="col" className="r">Previous</th></tr></thead>
              {days.map((g) => (
                <tbody key={g.day}>
                  <tr className="q-cal-day"><th scope="rowgroup" colSpan={6}>{g.day}</th></tr>
                  {g.events.map((e, i) => (
                    <tr key={`${e.time}-${e.currency}-${e.title}-${i}`} data-past={e.time <= now} aria-current={e === next ? 'true' : undefined}>
                      <td className="num">{clock(e.time)}</td><td>{e.currency}</td><th scope="row">{e.title}</th>
                      <td><span className="q-impact" data-level={e.impact}>{e.impact}</span></td>
                      <td className="r num">{e.forecast ?? '—'}</td><td className="r num">{e.previous ?? '—'}</td>
                    </tr>))}
                </tbody>))}
            </table>)}
        </Panel>
        <Panel title="Next release" plain="The time left until the next figure on the list." cls="is-side">
          {next ? (
            <>
              <p className="q-lead is-stack"><b className="figure num">{until(next.time - now)}</b><span>until <b>{next.title}</b> ({next.currency}), {fmtDate(next.time, tz, true)} {tzAbbrev(tz)}</span></p>
              <dl className="q-facts is-two num">
                <div><dt>Forecast</dt><dd>{next.forecast ?? '—'}</dd></div>
                <div><dt>Previous</dt><dd>{next.previous ?? '—'}</dd></div>
                <div><dt>Impact</dt><dd>{next.impact}</dd></div>
              </dl>
            </>) : <p className="q-note">Nothing left this week under these filters.</p>}
        </Panel>
      </div>
    </>
  )
}

export function Calendar({ tz }: { tz: string }) {
  const q = useQuery('q:calendar', api.quant.calendar, 60 * 60_000)
  return <Ready q={q} h={420} fallback={<div className="q-grid is-one"><PanelSkeletons n={1} blocks={[160, 100]} /></div>}>{(d) => <Body d={d} tz={tz} />}</Ready>
}
