// Quant · Sectors: how each IDX sector contributes to the market's move. Weights, contribution to the cap-weighted
// return, share of the market's daily variance, beta and breadth, plus the stocks that move the index most.
// Descriptive: sector moves did not predict the next session out of sample (vault: Sector Contribution).
import { api, useQuery, type QuantSectors } from '../api'
import { fmtNum, fmtSigned, tone } from '../lib/format'
import { Info, More } from '../components/ui'
import { Panel, PanelSkeletons, Ready } from './charts'
import { pct } from './format'

const WINDOWS = [['last20', '20 sessions'], ['last60', '60 sessions']] as const
const share = (v: number | undefined) => (v === undefined ? '—' : pct(v * 100, 1))
const points = (v: number | undefined) => (v === undefined ? '—' : Math.abs(v * 100) < 0.05 ? '0.0 pts' : `${fmtSigned(v * 100, 1)} pts`)

function Body({ d }: { d: QuantSectors }) {
  const years = Object.keys(d.weights).sort()
  const now = d.weights[years[years.length - 1]] ?? {}, first = d.weights[years[0]] ?? {}
  const year = years[years.length - 1]
  const sectors = Object.keys(d.variance_share).sort((a, b) => d.variance_share[b] - d.variance_share[a])
  const top5 = d.top_stocks.slice(0, 5).reduce((a, s) => a + s.variance_share, 0)
  const lead = d.top_stocks[0]
  return (
    <>
      <div className="q-tiles">
        <Panel title="Top 5 stocks" info={<Info label="About this tile">Their share of the market's daily variance.</Info>}>
          <p className="figure num">{share(top5)}</p>
          <p className="q-tile-sub">{d.top_stocks.slice(0, 5).map((s) => s.ticker).join(', ')}; the top {d.top_stocks.length} give {share(d.top_stocks_total)}</p>
        </Panel>
        {lead ? (
          <Panel title={`Biggest mover: ${lead.ticker}`}>
            <p className="figure num">{share(lead.variance_share)}</p>
            <p className="q-tile-sub">of the variance at a weight of {share(lead.weight)} ({lead.sector})</p>
          </Panel>) : null}
        <Panel title="Stocks above their 50-day average">
          <p className="figure num">{share(d.breadth.all.share)}</p>
          <p className="q-tile-sub">of {d.breadth.all.stocks} liquid stocks, as of {d.asof}</p>
        </Panel>
        <Panel title="Match with the real IHSG" info={<Info label="About this tile">Daily correlation of the rebuilt index with the IHSG over {d.validation.sessions} sessions.</Info>}>
          <p className="figure num">{fmtNum(d.validation.corr, 3)}</p>
          <p className="q-tile-sub">correlation · tracking error {pct(d.validation.tracking_error_ann_pct, 1)} a year</p>
        </Panel>
      </div>
      <Panel title="Sectors, by how much they move the market" plain="Which industries push the Indonesian index up and down the most." cls="q-scroll-x" info={<Info label="About this table">IDX-IC sectors, with full market cap weights.</Info>}>
        <table className="table q-econ num">
          <thead>
            <tr>
              <th scope="col">Sector</th><th scope="col" className="r">Weight now</th><th scope="col" className="r">Weight {years[0]}</th>
              <th scope="col" className="r">Variance share</th><th scope="col" className="r">Beta</th>
              {WINDOWS.map(([k, l]) => <th key={k} scope="col" className="r">Contribution, {l}</th>)}
              <th scope="col" className="r">Contribution, {year}</th><th scope="col" className="r">Worst 10% of days</th>
              <th scope="col" className="r">Above 50-day average</th>
            </tr>
          </thead>
          <tbody>
            {sectors.map((s) => {
              const b = d.beta_updown[s], br = d.breadth.sectors[s]
              return (
                <tr key={s}>
                  <th scope="row">{s}</th>
                  <td className="r">{share(now[s])}</td><td className="r">{share(first[s])}</td>
                  <td className="r">{share(d.variance_share[s])}</td><td className="r">{b ? fmtNum(b.beta, 2) : '—'}</td>
                  {WINDOWS.map(([k]) => <td key={k} className={`r ${tone(d.contribution[k]?.[s] ?? 0)}`}>{points(d.contribution[k]?.[s])}</td>)}
                  <td className={`r ${tone(d.contribution[year]?.[s] ?? 0)}`}>{points(d.contribution[year]?.[s])}</td>
                  <td className={`r ${b ? tone(b.worst_days_pct) : ''}`}>{b ? pct(b.worst_days_pct, 1) : '—'}</td>
                  <td className="r">{br ? `${share(br.share)} of ${br.stocks}` : '—'}</td>
                </tr>)
            })}
            <tr>
              <th scope="row">Market</th><td className="r">100%</td><td className="r">100%</td><td className="r">100%</td><td className="r">1.00</td>
              {WINDOWS.map(([k]) => <td key={k} className={`r ${tone(d.contribution.market?.[k] ?? 0)}`}>{points(d.contribution.market?.[k])}</td>)}
              <td className={`r ${tone(d.contribution.market?.[year] ?? 0)}`}>{points(d.contribution.market?.[year])}</td><td className="r">—</td>
              <td className="r">{share(d.breadth.all.share)} of {d.breadth.all.stocks}</td>
            </tr>
          </tbody>
        </table>
      </Panel>
      <Panel title="The stocks that move the index" plain="The single companies with the biggest say in the index’s swings." cls="q-scroll-x" info={<Info label="About this table">Share of the market's daily variance.</Info>}>
        <table className="table q-econ num">
          <thead><tr><th scope="col">Stock</th><th scope="col">Sector</th><th scope="col" className="r">Variance share</th><th scope="col" className="r">Weight</th><th scope="col" className="r">Variance ÷ weight</th></tr></thead>
          <tbody>
            {d.top_stocks.map((s) => (
              <tr key={s.ticker}>
                <th scope="row">{s.ticker}</th><td>{s.sector}</td><td className="r">{share(s.variance_share)}</td><td className="r">{share(s.weight)}</td>
                <td className="r">{s.weight ? `${fmtNum(s.variance_share / s.weight, 1)}×` : '—'}</td>
              </tr>))}
          </tbody>
        </table>
      </Panel>
      <div className="q-foot"><More label="Source and method">
              <p>
        Contribution is the sector's weight times its return, added over the window, in points of the cap-weighted market return. Variance share is the
        part of the market's day-to-day movement that the sector accounts for; the shares add to 100%. This describes what moved the market. It does not
        forecast: a sector's move did not predict the next session out of sample. {d.notes.join(' ')} Sources: {d.sources.join('; ')}.
      </p>
      </More></div>
    </>
  )
}

export function Sectors() {
  const q = useQuery('q:sectors', api.quant.sectors)
  return <Ready q={q} h={420} fallback={<><div className="q-tiles"><PanelSkeletons n={4} blocks={[40]} /></div><div className="q-grid is-one"><PanelSkeletons n={2} blocks={[160, 100]} /></div></>}>{(d) => <Body d={d} />}</Ready>
}
