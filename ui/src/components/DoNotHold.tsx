// The warning beside a small US company on the do-not-hold list (src/lemma/data/do_not_hold.py). The list has a date and is made
// by hand, so both are said here. A Jakarta stock with a weak latest quarter (src/lemma/data/weak_quarter.py) gets the same strip, checked daily.
import type { DoNotHold as Listed, WeakQuarter as Weak } from '../api'
import { fmtNum } from '../lib/format'
import { More } from './ui'
import './do-not-hold.css'

const day = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })

function WeakQuarter({ d }: { d: Weak }) {
  const loss = d.yield_pct < 0
  return (
    <div className="dnh" role="note" aria-label="Weak quarter">
      <p className="selectable">
        <b>Weak quarter.</b> The report of {day(d.known)} shows {loss ? 'a loss' : 'a small profit for this price'}; in the test, stocks with this warning did worse than the
        other much-traded Jakarta stocks in seven of eight years.
      </p>
      <More label="What it means, and how long it lasts">
        <p>Four quarters like the {d.report} would {loss ? 'lose' : 'earn only'} {fmtNum(Math.abs(d.yield_pct), 1)}% of what the whole company was worth on the exchange that day.</p>
        <p>The help was small: leaving such stocks out took three strategies from 18.9% to 21.0% a year in the test, and most of that came in 2022. It is one thing to weigh. No pick is removed or moved because of it.</p>
        <p>The warning ends 40 trading days after the report, 60 for the weakest tenth, or when a newer report comes. Last worked out at the close of {day(d.as_of)}.</p>
      </More>
    </div>
  )
}

export function DoNotHold({ d }: { d: Listed | Weak }) {
  if ('yield_pct' in d) return <WeakQuarter d={d} />
  const n = d.reasons.length
  return (
    <div className="dnh" role="note" aria-label="Do-not-hold list">
      <p className="selectable">
        <b>On the do-not-hold list of {day(d.as_of)}.</b>{' '}
        {d.fell !== null && d.middle_pct !== null
          ? <>Of 100 small companies with {n === 1 ? 'a warning sign like this' : 'as many warning signs'}, {d.fell} fell in the next half year, and the middle one of all lost {fmtNum(Math.abs(d.middle_pct), 0)}%.</>
          : <>Of 100 small companies with a warning sign like this, {d.worse} did worse than the small-company fund IWM in the months after.</>}
      </p>
      <More label={n === 1 ? 'The reason, and how old the list is' : `The ${n} reasons, and how old the list is`}>
        <ul>{d.reasons.map((r) => <li key={r}>{r[0].toUpperCase() + r.slice(1)}.</li>)}</ul>
        <p>The newest reason dates from {day(d.known)}. This is not a live check: the list was made on {day(d.as_of)} from company filings, and a newer one is made by hand in a research round.
          A company leaves it 63 trading days after its newest reason, or a year after a share merger or a new listing.</p>
        <p>It is a reason not to own the stock. Betting against such companies lost money in the test.</p>
      </More>
    </div>
  )
}
