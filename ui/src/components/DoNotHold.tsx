// The warning beside a small US company on the do-not-hold list (src/lemma/data/do_not_hold.py). The list has a date and is made
// by hand, so both are said here.
import type { DoNotHold as Listed } from '../api'
import { fmtNum } from '../lib/format'
import { More } from './ui'
import './do-not-hold.css'

const day = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })

export function DoNotHold({ d }: { d: Listed }) {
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
