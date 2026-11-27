// Brief: the daily end-of-day report for the Indonesian market (GET /api/brief). Built by code from free data with no
// AI at runtime (src/edgewise/brief). Everything in it was known at 16:30 Jakarta on the session date. Picks are a
// ranked watchlist with measured odds: paper only, and nothing on this screen places or simulates an order.
import { useRef, useState } from 'react'
import { api, invalidate, useQuery, type Brief, type Meta } from '../api'
import { CallSection } from '../brief/Call'
import { BreadthSection, ForeignSection } from '../brief/Flow'
import { longDate } from '../brief/fmt'
import { IndexSection, MorningSection, OutsideSection } from '../brief/Market'
import { OutlookSection } from '../brief/Outlook'
import { PicksSection, RiskMapSection } from '../brief/Picks'
import { ScorecardSection } from '../brief/Scorecard'
import { StockAnalysisTab } from '../brief/StockAnalysis'
import { StocksSection } from '../brief/Stocks'
import { StorySection } from '../brief/Story'
import { VixSection } from '../brief/Vix'
import { Notice, Skeleton } from '../components/ui'
import { VerdictChip } from '../desk/ReportVisuals'
import { fmtClock, tzAbbrev } from '../lib/format'
import '../desk/report.css'
import '../tester/tester.css' // .ts-tabs: the tab strip the Tester uses
import './brief.css'
import { takeHandoff } from '../lib/handoff'

export default function BriefView() {
  const meta = useQuery<Meta>('meta', api.meta)
  const tz = meta.data?.display_timezone ?? 'Asia/Jakarta'
  const [page, setPage] = useState<'brief' | 'stock'>(() => (takeHandoff('brief-page') === 'stock' ? 'stock' : 'brief'))
  const [date, setDate] = useState<string | undefined>() // undefined: the newest saved brief
  const [fresh, setFresh] = useState<Brief | null>(null) // the result of a rebuild, shown in place of the newest brief
  const [rebuilding, setRebuilding] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const q = useQuery<Brief>(`brief:${date ?? 'latest'}`, () => api.brief(date))
  const brief = date === undefined && fresh ? fresh : q.data
  const dates = useRef<string[]>([]) // kept while another date loads, so the picker never disappears
  if (brief?.dates?.length) dates.current = brief.dates

  const rebuild = async () => {
    setRebuilding(true)
    setProblem(null)
    try {
      const b = await api.brief(undefined, true) // fetches the newest bars and rewrites the newest brief: up to a minute
      invalidate('brief:')
      setFresh(b)
      setDate(undefined)
    } catch (e) {
      setProblem(e instanceof Error ? e.message : String(e))
    } finally {
      setRebuilding(false)
    }
  }

  const built = brief ? new Date(brief.built_at) : null
  const options = brief && !dates.current.includes(brief.date) ? [brief.date, ...dates.current] : dates.current

  let body
  if (!brief && (q.loading || rebuilding)) {
    body = (
      <div className="bf-wait">
        <p className="mute">
          {rebuilding
            ? 'Rebuilding the brief from the newest data. This can take up to a minute.'
            : 'Loading the brief. If none is saved yet it is built first, which can take up to a minute.'}
        </p>
        {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <Skeleton key={i} h={i % 4 ? 16 : 28} w={i % 4 ? `${92 - i * 4}%` : '100%'} />)}
      </div>
    )
  } else if (!brief) {
    body = (
      <Notice title="The brief did not load"
        action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
        {q.error?.message}
        {q.error?.status === 404 && !date ? ' You can build one now with “Rebuild with latest data”.' : ''}
      </Notice>
    )
  } else {
    body = (
      <>
        {date === undefined ? <CallSection /> : null /* the call is live: it belongs to the newest session only */}
        <StorySection brief={brief} />
        <OutlookSection brief={brief} />
        <IndexSection brief={brief} />
        <MorningSection brief={brief} />
        <VixSection brief={brief} />
        <OutsideSection brief={brief} tz={tz} />
        <ForeignSection brief={brief} />
        <BreadthSection brief={brief} />
        <PicksSection brief={brief} />
        <RiskMapSection brief={brief} />
        <StocksSection stocks={brief.stocks} />
        <ScorecardSection brief={brief} />
      </>
    )
  }

  return (
    <div className="bf">
      <div className="bf-page" aria-busy={rebuilding || undefined}>
        <nav className="ts-tabs bf-tabs" role="tablist" aria-label="Brief">
          <button type="button" role="tab" aria-selected={page === 'brief'} onClick={() => setPage('brief')}>IDX brief</button>
          <button type="button" role="tab" aria-selected={page === 'stock'} onClick={() => setPage('stock')}>Stock analysis</button>
        </nav>
        {page === 'stock' ? <StockAnalysisTab /> : <>
        <header className="bf-head">
          <h1>
            IDX brief
            {brief ? <span className="bf-when">{longDate(brief.date)}</span> : null}
            {built ? <span className="bf-built num">built {fmtClock(tz, built)} {tzAbbrev(tz, built)}</span> : null}
          </h1>
          <div className="bf-head-ctl">
            {options.length > 0 && (
              <select className="input bf-date num" aria-label="Brief date" value={brief?.date ?? ''} disabled={rebuilding}
                onChange={(e) => setDate(e.target.value)}>
                {brief ? null : <option value="" disabled>Loading</option>}
                {options.map((d) => <option key={d} value={d}>{d}</option>)}
              </select>
            )}
            <button type="button" className="btn btn-quiet btn-sm" disabled={rebuilding} onClick={rebuild}
              title="Fetches the newest bars and rebuilds the newest brief. It can take up to a minute.">
              {rebuilding ? 'Rebuilding…' : 'Rebuild with latest data'}
            </button>
          </div>
        </header>
        {problem ? <p className="bf-problem" role="alert">The brief could not be rebuilt: {problem}</p> : null}
        {brief ? (
          <p className="bf-status" data-tone={brief.status.validated ? undefined : 'warn'} role="note">
            {brief.status.validated
              ? <VerdictChip verdict={brief.status.paper_only ? 'Validated · paper only' : 'Validated'} tone="good" />
              : <VerdictChip verdict="Not validated · paper only" tone="warn" />}
            <span className="bf-status-note selectable" title={brief.status.note}>{brief.status.note}</span>
          </p>
        ) : null}
        {body}
        </>}
      </div>
    </div>
  )
}
