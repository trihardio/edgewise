// The ranking beside a setup's grade with the test record of that rank, and its reasons in the opened row (lib/pickrank.ts).
import { Info } from '../components/ui'
import { pickRank, SAME_SIDE, type Ranked } from '../lib/pickrank'

/** The column's heading. `note` is the scan's own text about its order. */
export function RankHead({ note, coins }: { note?: string; coins?: boolean }) {
  return (
    <th scope="col">Ranking <Info label="About the ranking">
      {note || 'How often names ranked like this one made money in the test, out of 100, after costs. It is the record of the rank, not a promise for this name or its stop and target.'}
      {coins ? ` ${SAME_SIDE}` : ''}
    </Info></th>
  )
}

export function RankCell({ r }: { r: Ranked }) {
  const k = pickRank(r)
  if (!k?.grade) return <td title={k?.title}>{k?.record ? <span className="scn-sub">{k.record}</span> : <span className="sr-only">Not ranked</span>}</td>
  return <td className="scn-rank" title={`${k.title}.`}><b>{k.grade}</b><span className="scn-sub num">{k.record}</span></td>
}

export function RankWhy({ r }: { r: Ranked }) {
  const k = pickRank(r)
  if (!k) return null
  return <section><h4>Its place in the ranking</h4>{k.why.map((w) => <p key={w}>{w}</p>)}</section>
}
