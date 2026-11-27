// Quant · Countries: growth, inflation, jobs, public finances and external balance for 23 economies, from the
// World Bank's annual data. Published history only: no projections (see src/edgewise/quant/countries.py for why).
import { useState } from 'react'
import { api, useQuery, type QuantCountries } from '../api'
import { fmtNum, fmtSigned, tone } from '../lib/format'
import { Info, More } from '../components/ui'
import { LineChart, Panel, PanelSkeletons, Ready, ticks } from './charts'
import { fmtCompact, fmtInt, pct, saved } from './format'

type Series = [number, number][]
const CHARTS = ['growth', 'inflation', 'unemployment'] as const
const TABLE = ['growth', 'inflation', 'unemployment', 'debt', 'budget', 'current', 'gdp'] as const
const STALE_YEARS = 3 // a figure older than this against the newest growth figure is shown as missing
const isStr = (v: unknown): v is string => typeof v === 'string'

const last = (s: Series | undefined) => (s && s.length ? s[s.length - 1] : null)
const value = (key: string, v: number | null | undefined) =>
  v === null || v === undefined ? '—' : key === 'gdp' ? `$${fmtCompact(v)}` : key === 'gdp_pc' ? `$${fmtInt(v)}` : pct(v, 1)

function Tile({ ind, s, newest }: { ind: QuantCountries['indicators'][number]; s: Series | undefined; newest: number }) {
  const l = last(s), prev = s && s.length > 1 ? s[s.length - 2] : null
  if (!l || newest - l[0] > STALE_YEARS) {
    return <Panel title={ind.label}><p className="figure num mute">—</p><p className="q-tile-sub">{l ? `Last published for ${l[0]}` : 'Not published by the World Bank'}</p></Panel>
  }
  const money = ind.key === 'gdp' || ind.key === 'gdp_pc'
  const delta = prev && prev[0] === l[0] - 1 ? (money ? ((l[1] / prev[1] - 1) * 100) : l[1] - prev[1]) : null
  return (
    <Panel title={`${ind.label} · ${l[0]}`}>
      <p className="figure num">{value(ind.key, l[1])}</p>
      <p className="q-tile-sub num">{delta === null ? ind.unit : <>{fmtSigned(delta, 1)}{money ? '%' : ' pp'} vs {l[0] - 1}{money || ind.unit === '%' ? '' : ` · ${ind.unit}`}</>}</p>
    </Panel>
  )
}

/** Plain statements of the latest figures against the country's own ten-year average. */
function outlook(name: string, d: Record<string, Series>): string {
  const g = last(d.growth), i = last(d.inflation), u = last(d.unemployment), c = last(d.current)
  const parts: string[] = []
  if (g) {
    const past = d.growth.filter(([y]) => y < g[0] && y >= g[0] - 10)
    const avg = past.length ? past.reduce((a, p) => a + p[1], 0) / past.length : null
    parts.push(`${name}'s economy ${g[1] >= 0 ? 'grew' : 'shrank'} ${pct(Math.abs(g[1]), 1)} in ${g[0]}` +
      (avg === null ? '.' : `, ${g[1] >= avg ? 'above' : 'below'} its average of ${pct(avg, 1)} over the ${past.length} years before.`))
  }
  if (i) parts.push(`Consumer prices rose ${pct(i[1], 1)} in ${i[0]}.`)
  if (u) parts.push(`Unemployment was ${pct(u[1], 1)} in ${u[0]}.`)
  if (c) parts.push(`The current account showed a ${c[1] >= 0 ? 'surplus' : 'deficit'} of ${pct(Math.abs(c[1]), 1)} of GDP in ${c[0]}.`)
  return parts.join(' ')
}

function Body({ d }: { d: QuantCountries }) {
  const [init, save] = saved('country', 'USA', isStr)
  const [code, setCode] = useState(d.countries.some((c) => c.code === init) ? init : d.countries[0].code)
  const pick = (c: string) => { setCode(c); save(c) }
  const name = d.countries.find((c) => c.code === code)!.name
  const mine = d.series[code] ?? {}
  const newest = Math.max(...d.countries.map((c) => last(d.series[c.code]?.growth)?.[0] ?? 0))
  const ind = (k: string) => d.indicators.find((x) => x.key === k)!
  return (
    <>
      <div className="q-countries" role="group" aria-label="Economy">
        {d.countries.map((c) => <button key={c.code} type="button" aria-pressed={c.code === code} onClick={() => pick(c.code)}>{c.name}</button>)}
      </div>
      <div className="q-tiles is-eight">
        {d.indicators.map((x) => <Tile key={x.key} ind={x} s={mine[x.key]} newest={newest} />)}
      </div>
      <div className="q-foot"><More label={`${name} in words`}><p className="q-prose">{outlook(name, mine) || 'The World Bank has published no recent figures for this economy.'}</p></More></div>
      <div className="q-grid is-three">
        {CHARTS.map((k) => {
          const s = mine[k] ?? []
          if (s.length < 2) return <Panel key={k} title={ind(k).label}><p className="q-note">Not published for {name}.</p></Panel>
          const x0 = s[0][0], x1 = s[s.length - 1][0]
          return (
            <Panel key={k} title={ind(k).label} aside={<span className="q-src">{ind(k).unit}, annual</span>}>
              <LineChart h={200} xDomain={[x0, x1]} xTicks={ticks(x0, x1, 5).filter(Number.isInteger)} xFmt={String} yFmt={(v) => fmtNum(v, 0)}
                lines={[{ key: k, label: ind(k).label, cls: 'is-s1', pts: s }]} label={`${ind(k).label} of ${name}, ${x0} to ${x1}. Latest ${pct(s[s.length - 1][1], 1)}.`}
                idle={<>{x0} to {x1}</>} tip={(x, [v]) => <>{Math.round(x)} · <b>{pct(v, 1)}</b></>} />
            </Panel>
          )
        })}
      </div>
      <Panel title="All economies" cls="q-scroll-x" info={<Info label="About this table">Latest published year for each figure. Hover a cell for its year.</Info>}>
        <table className="table q-econ num">
          <thead><tr><th scope="col">Economy</th>{TABLE.map((k) => <th key={k} scope="col" className="r">{ind(k).label}</th>)}</tr></thead>
          <tbody>
            {d.countries.map((c) => (
              <tr key={c.code} aria-selected={c.code === code} onClick={() => pick(c.code)}>
                <th scope="row"><button type="button" onClick={() => pick(c.code)}>{c.name}</button></th>
                {TABLE.map((k) => {
                  const l = last(d.series[c.code]?.[k]), ok = l && newest - l[0] <= STALE_YEARS
                  return <td key={k} className={`r ${ok && k !== 'gdp' && k !== 'inflation' && k !== 'unemployment' && k !== 'debt' ? tone(l[1]) : ''}`}
                    title={l ? `${ind(k).label}, ${l[0]}` : undefined}>{ok ? value(k, l[1]) : '—'}</td>
                })}
              </tr>))}
          </tbody>
        </table>
      </Panel>
      <div className="q-foot"><More label="Source and method">
              <p>
        Source: World Bank open data{d.updated ? `, updated ${d.updated}` : ''}. Annual figures, published with a lag of months; a dash means nothing was
        published in the last {STALE_YEARS} years. Debt is central government debt, which is narrower than the general government debt the IMF reports.
        There are no projections here: the IMF's outlook data cannot be fetched without a browser.
      </p>
      </More></div>
    </>
  )
}

export function Countries() {
  const q = useQuery('q:countries', api.quant.countries)
  return <Ready q={q} h={420} fallback={<div className="q-grid"><PanelSkeletons n={3} blocks={[40, 120]} /></div>}>{(d) => <Body d={d} />}</Ready>
}
