// Price floor (src/lemma/brief/floors.py): the price it closed above about 99 times in 100, a day, a week and a month ahead, always
// with how bad it was when that failed. A span or a name the test does not cover says so and shows no price.
import type { PriceFloor as Floor } from '../api'
import { fmtNum } from '../lib/format'
import { Info } from './ui'
import './price-floor.css'

const day = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })
const year = (iso: string) => `${day(iso)} ${iso.slice(0, 4)}`
const down = (v: number, d: number) => `−${fmtNum(Math.abs(v), d)}%`

/** `price` writes a price the way the panel around it does. */
export function PriceFloor({ f, price }: { f: Floor; price: (v: number) => string }) {
  const worst = f.rows.length ? f.rows.reduce((a, b) => (b.worst_held < a.worst_held ? b : a)) : null
  return (
    <div className="pf" role="group" aria-label="Price floor">
      <p className="pf-head selectable">
        <b>Price floor</b>
        <Info label="About the price floor">
          The floor is today's price less a set number of its recent daily swings, so it moves away when prices get wilder.
          {f.tested_on ? ` It was tested on ${f.tested_on}, each year with a rule set on earlier years only.` : ''}
          {worst ? ` In the worst year of that test (${worst.worst_year}, ${worst.label} ahead) it held ${worst.worst_held} of 100 times.` : ''}
          {' '}It speaks of the close on that date; the price can go lower on the way there. It is far below today's price on purpose and says nothing about direction: use it for how much to buy.
          Table made on {year(f.made)}, due again each January.
        </Info>
        {f.rows.length ? <span>In the test it closed above these prices on that date about 99 times in 100.</span>
          : <span>No reliable floor. {f.why}</span>}
      </p>
      {f.rows.length ? (
        <ul>
          {f.rows.map((r) => (
            <li key={r.label}>
              <span>{r.label}, {day(r.until)}</span>
              <span className="num"><b>{price(r.low)}</b> {down(r.pct, 1)}</span>
              <small>
                Held {fmtNum(r.held, 0)} of 100 times in the test; when not, it ended {fmtNum(Math.abs(r.when_wrong), 0)}% lower on average
                {/* a failure always ends under the floor of its day, so a smaller average comes from days with smaller swings */}
                {r.when_wrong > r.pct ? `, in calmer times than now: today it would be over ${fmtNum(Math.abs(r.pct), 1)}%.` : '.'}
              </small>
            </li>
          ))}
          {f.broke.map((r) => (
            <li key={r.label}>
              <span>{r.label}</span>
              <span>No reliable floor</span>
              <small>It held {fmtNum(r.held, 1)} of 100 times in the test, and 98 is the least we accept.</small>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}
