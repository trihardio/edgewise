// Quant · Positioning: the CFTC's weekly Commitments of Traders for one futures market. Facts only: who is long,
// who is short, how that changed in a week and where each group sits in its own history.
import { useState } from 'react'
import { api, useQuery, type CotDetail, type CotReport, type CotStats, type QuantMeta } from '../api'
import { tone } from '../lib/format'
import { Info, More } from '../components/ui'
import { LineChart, Panel, PanelSkeletons, Pick, RangeBar, Ready } from './charts'
import { fmtDay, fmtInt, fmtMonth, fmtSignedInt, pct, saved } from './format'

const LEAD: Record<string, string> = { legacy: 'noncomm', tff: 'lev_money', disagg: 'm_money' } // the speculative group of each report
const LINE_CLS = ['is-s1', 'is-s2', 'is-s3']
const isStr = (v: unknown): v is string => typeof v === 'string'

const third = (i: number | null) => (i === null ? '—' : i >= 200 / 3 ? 'Upper third' : i <= 100 / 3 ? 'Lower third' : 'Middle third')

/** One group's week in a sentence. States positions and changes; draws no conclusion from them. */
function sentence(g: CotStats & { label: string }, market: string): string {
  const side = g.net >= 0 ? 'long' : 'short'
  const share = g.pct_long === null ? '' : `, with ${pct(g.pct_long, 1)} of their open positions on the long side`
  let week = ''
  if (g.net_chg !== null && g.net_chg !== 0) {
    const before = g.net - g.net_chg
    week = Math.sign(before) !== Math.sign(g.net) && before !== 0
      ? ` Over the week they turned net ${side} from net ${before > 0 ? 'long' : 'short'} ${fmtInt(Math.abs(before))}.`
      : ` Over the week they ${Math.abs(g.net) > Math.abs(before) ? 'added' : 'cut'} ${fmtInt(Math.abs(g.net_chg))} contracts ${Math.abs(g.net) > Math.abs(before) ? 'to' : 'from'} that net ${side}.`
  }
  const idx = g.index_3y === null ? '' : ` Their 3-year COT index reads ${Math.round(g.index_3y)}, in the ${third(g.index_3y).toLowerCase()} of its range.`
  return `${g.label} are net ${side} ${fmtInt(Math.abs(g.net))} ${market} contracts${share}.${week}${idx}`
}

function Groups({ r }: { r: CotReport }) {
  return (
    <table className="table q-groups num">
      <thead>
        <tr>
          <th scope="col">Group</th><th scope="col" className="r">Long</th><th scope="col" className="r">Short</th><th scope="col" className="r">Net</th>
          <th scope="col" className="r">Week</th><th scope="col" className="r">% long</th><th scope="col" className="r">Net, % of OI</th>
          <th scope="col" className="r">Index 6m</th><th scope="col">Index 3y</th><th scope="col">In its 3y range</th>
        </tr>
      </thead>
      <tbody>
        {r.groups.map((g) => (
          <tr key={g.key}>
            <th scope="row"><b>{g.label}</b><span>{g.who}</span></th>
            <td className="r">{fmtInt(g.long)}</td><td className="r">{fmtInt(g.short)}</td>
            <td className={`r ${tone(g.net)}`}>{fmtSignedInt(g.net)}</td><td className={`r ${tone(g.net_chg)}`}>{fmtSignedInt(g.net_chg)}</td>
            <td className="r">{pct(g.pct_long, 1)}</td><td className="r">{pct(g.net_pct_oi, 1)}</td>
            <td className="r">{g.index_6m === null ? '—' : Math.round(g.index_6m)}</td>
            <td><span className="q-idx"><RangeBar pos={g.index_3y === null ? null : g.index_3y / 100} label={`${g.label}: 3-year COT index ${g.index_3y === null ? 'not available' : Math.round(g.index_3y)} of 100`} /><b>{g.index_3y === null ? '' : Math.round(g.index_3y)}</b></span></td>
            <td>{third(g.index_3y)}</td>
          </tr>))}
      </tbody>
    </table>
  )
}

function Body({ d }: { d: CotDetail }) {
  const [which, setWhich] = useState(0)
  const r = d.reports[Math.min(which, d.reports.length - 1)]
  const lead = r.groups.find((g) => g.key === LEAD[r.report]) ?? r.groups[0]
  const n = d.history.dates.length
  const xTicks = Array.from({ length: 6 }, (_, i) => Math.round((i * (n - 1)) / 5))
  return (
    <>
      <Panel title={`${d.label} · ${r.name} report`}
        aside={d.reports.length > 1 ? <Pick label="Report" value={which} onChange={setWhich} options={d.reports.map((x, i) => ({ key: i, label: x.name }))} /> : undefined}>
        <p className="q-lead"><b className={`figure num ${tone(lead.net)}`}>{fmtSignedInt(lead.net)}</b>
          <span>{lead.label}' net position, in contracts · counted {fmtDay(r.asof)} · open interest {fmtInt(r.open_interest)}{' '}
          <Info label="In plain words">{sentence(lead, d.label)}</Info></span></p>
      </Panel>
      <Panel title="Positioning by trader group" cls="q-scroll-x"
        info={<Info label="About the index">Index: 0 = most short in the window, 100 = most long.</Info>}>
        <Groups r={r} />
      </Panel>
      <Panel title="Net position, 3 years" info={<Info label="About this chart">Legacy report, in contracts: long minus short.</Info>}>
        <LineChart h={300} xDomain={[0, n - 1]} xTicks={xTicks} xFmt={(i) => fmtMonth(d.history.dates[i])} yFmt={(v) => `${Math.round(v / 1000)}k`}
          lines={d.history.series.map((s, i) => ({ key: s.key, label: s.label, cls: LINE_CLS[i], pts: s.net.map((v, k): [number, number] => [k, v]) }))}
          label={`Net positions of ${d.history.series.map((s) => s.label.toLowerCase()).join(', ')} in ${d.label} futures over ${n} weekly reports.`}
          idle={<>{n} weekly reports to {fmtDay(d.history.dates[n - 1])}</>}
          tip={(x, ys) => <>{fmtDay(d.history.dates[Math.round(x)])}{d.history.series.map((s, i) => <span key={s.key}> · {s.label} <b>{fmtSignedInt(ys[i])}</b></span>)}</>} />
        <p className="q-keyline" aria-hidden="true">{d.history.series.map((s, i) => <span key={s.key}><i className={`q-key ${LINE_CLS[i]}`} />{s.label} </span>)}</p>
      </Panel>
      <div className="q-foot"><More label="Source and method">
              <p>Futures only, from the CFTC's public reporting site. Positions are counted each Tuesday and published the following Friday, so this is always several days old. Net is long minus short; spread positions are left out.</p>
      </More></div>
    </>
  )
}

export function Positioning({ meta, market, onMarket }: { meta: QuantMeta; market: string | null; onMarket: (k: string) => void }) {
  const [init, save] = saved('cot.market', 'NQ', isStr)
  const want = market ?? init
  const key = meta.cot.some((m) => m.key === want) ? want : meta.cot[0].key
  const q = useQuery(`q:cot:${key}`, () => api.quant.cotDetail(key), 60 * 60_000)
  return (
    <>
      <div className="q-tools" role="toolbar" aria-label="Positioning controls">
        <Pick label="Market" value={key} onChange={(k) => { save(k); onMarket(k) }} options={meta.cot.map((m) => ({ key: m.key, label: m.label }))} />
      </div>
      <Ready q={q} h={420} fallback={<div className="q-grid is-one"><PanelSkeletons n={3} blocks={[100, 100]} /></div>}>{(d) => <Body key={d.key} d={d} />}</Ready>
    </>
  )
}
