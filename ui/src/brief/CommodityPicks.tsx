// Commodity picks on the World week tab (GET /api/commodity-picks): a dated list from round 22, best first. Buy and Avoid only where
// nearly all facts agree; the rest shows how far it may move and no direction. After its last day the list says it is over.
import { api, useQuery, type CommodityPicks as Picks } from '../api'
import { More, Notice, Skeleton } from '../components/ui'
import { fmtNum } from '../lib/format'
import { shortDate } from './fmt'
import { Section } from './parts'
import './commodity-picks.css'

const TITLE = 'Commodity picks'
const day = (iso: string) => `${shortDate(iso)} ${iso.slice(0, 4)}`
const MARK = { '1': ['▲', 'says buy'], '-1': ['▼', 'says avoid'], '0': ['·', 'has no say'] } as const
const READ = { buy: 'Buy', avoid: 'Avoid', none: 'No view' } as const
const list = (a: string[]) => (a.length > 1 ? `${a.slice(0, -1).join(', ')} and ${a[a.length - 1]}` : a[0] ?? 'nothing')

function Table({ d, rows }: { d: Picks; rows: Picks['rows'] }) {
  return (
    <div className="ww-scroll">
      <table className="rep-table cp-table">
        <thead><tr><th scope="col">Commodity</th><th scope="col">Read</th><th scope="col">Facts for</th><th scope="col">Against</th>
          {d.facts.map((f) => <th scope="col" key={f}>{f}</th>)}<th scope="col">Usual move, a month</th><th scope="col">A quarter</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.name}>
              <th scope="row">{r.name}</th><td><b>{READ[r.read]}</b></td><td className="num">{r.for}</td><td className="num">{r.against}</td>
              {r.votes.map((v, i) => { const [m, say] = MARK[String(v) as keyof typeof MARK]; return <td key={d.facts[i]} className="cp-vote" data-vote={v} title={`${d.facts[i]} ${say}`}><span aria-hidden="true">{m}</span><span className="sr-only">{say}</span></td> })}
              <td className="num">±{fmtNum(r.month_pct, 0)}%</td><td className="num">±{fmtNum(r.quarter_pct, 0)}%</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function CommodityPicks() {
  const q = useQuery('commodity-picks', api.commodityPicks)
  const d = q.data
  if (!d) return (
    <Section title={TITLE}>
      {q.error ? <Notice title="The commodity picks did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
        : <Skeleton h={180} />}
    </Section>
  )
  const o = d.odds, named = (r: 'buy' | 'avoid') => d.rows.filter((x) => x.read === r).map((x) => x.name.toLowerCase())
  const clear = d.rows.filter((r) => r.read !== 'none'), rest = d.rows.filter((r) => r.read === 'none')
  return (
    <Section title={TITLE} aside={`made ${day(d.as_of)}, good until ${day(d.until)}`} info={(
      <>
        Six kinds of facts vote on each commodity: its price trend against the others, its own trend, whether it is cheap against three years ago, what traders hold (against all others and inside its group), and goods in store.
        Buy or Avoid needs nearly all of them on one side. Avoid means do not buy it: betting on a fall earned nothing.
        In the test a buy was judged {o.days} trading days later, after costs: {o.right} of 100 were right, {o.right_since_2010} of 100 since 2010. The right ones made {fmtNum(o.win_pct, 0)}%, the wrong ones lost {fmtNum(Math.abs(o.loss_pct), 0)}%, all together +{fmtNum(o.avg_pct, 1)}%.
        In real funds since 2012 the whole method made about {d.funds.a_year_pct}% a year over cash, with a worst fall of {d.funds.worst_fall_pct}%.
        The usual move held about 8 times in 10. This list is not live: it is made by hand, because the app does not load the reports on goods in store.
      </>
    )}>
      {d.expired ? <p className="mute">This list ended on {day(d.until)}, {o.days} trading days after it was made; ask for a new one.</p> : (
        <>
          <p className="cp-say selectable">The facts favour {list(named('buy'))}; picks like these were right about {o.right} times in 100 after {o.days} trading days, worth about {d.funds.a_year_pct}% a year over cash in real funds.</p>
          <Table d={d} rows={clear} />
          <More label={`${rest.length} without a clear answer`} wide><Table d={d} rows={rest} /></More>
        </>
      )}
    </Section>
  )
}
