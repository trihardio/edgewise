// Brief: the daily end-of-day report for the Indonesian market (GET /api/brief). Built by code from free data with no
// AI at runtime (src/edgewise/brief). Everything in it was known at 16:30 Jakarta on the session date. Picks are a
// ranked watchlist with measured odds: paper only, and nothing on this screen places or simulates an order.
import { useRef, useState } from 'react'
import { api, invalidate, useQuery, type Brief, type BriefCall, type Meta } from '../api'
import { CallSection, CallTiles, callWords } from '../brief/Call'
import { CryptoBriefTab } from '../brief/CryptoBrief'
import { BreadthSection, ForeignSection } from '../brief/Flow'
import { IndexSection, IndexTiles, MorningSection, OutsideSection } from '../brief/Market'
import { OutlookSection } from '../brief/Outlook'
import { PicksSection, RiskMapSection } from '../brief/Picks'
import { ScorecardSection } from '../brief/Scorecard'
import { StockAnalysisTab } from '../brief/StockAnalysis'
import { CoinAnalysisTab } from '../brief/CoinAnalysis'
import { StocksSection } from '../brief/Stocks'
import { StorySection } from '../brief/Story'
import { VixSection } from '../brief/Vix'
import { WorldWeekTab } from '../brief/WorldWeek'
import { Select } from '../components/Select'
import { Notice, PageBar, Skeleton, Stat } from '../components/ui'
import { VerdictChip } from '../desk/ReportVisuals'
import { fmtClock, tzAbbrev } from '../lib/format'
import '../desk/report.css'
import './brief.css'
import { takeHandoff } from '../lib/handoff'

export default function BriefView() {
  const meta = useQuery<Meta>('meta', api.meta)
  const tz = meta.data?.display_timezone ?? 'Asia/Jakarta'
  const [page, setPage] = useState<'brief' | 'stock' | 'coin' | 'crypto' | 'week'>(() => (takeHandoff('brief-page') === 'stock' ? 'stock' : 'brief'))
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

  const live = date === undefined && !!brief // the call is live: it belongs to the newest session only
  const call = useQuery<BriefCall>(live ? 'brief:call' : null, api.briefCall, 15 * 60_000)
  const built = brief ? new Date(brief.built_at) : null
  const options = brief && !dates.current.includes(brief.date) ? [brief.date, ...dates.current] : dates.current
  const [statsSlot, setStatsSlot] = useState<HTMLElement | null>(null) // where the other two tabs put their title-strip numbers
  const [ctlSlot, setCtlSlot] = useState<HTMLElement | null>(null) // ...and their controls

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
        {/* the answer first: the call and what backs it, or (a past date has no live call) the day's index figures */}
        {live ? (call.data ? <CallTiles c={call.data} /> : null) : <IndexTiles brief={brief} />}
        <div className="bf-grid">
          {live ? <CallSection q={call} /> : null}
          {live ? <div className="bf-c5 bf-stackcol"><MorningSection brief={brief} wide /><BreadthSection brief={brief} wide /></div>
            : <><MorningSection brief={brief} wide /><BreadthSection brief={brief} wide /></>}
          <PicksSection brief={brief} />
          <StorySection brief={brief} />
          <IndexSection brief={brief} tiles={live} />
          {brief.outlook ? <div className="bf-c7 bf-stackdv"><OutlookSection brief={brief} wide /><RiskMapSection brief={brief} /></div> : <RiskMapSection brief={brief} />}
          <VixSection brief={brief} />
          <OutsideSection brief={brief} tz={tz} />
          <ForeignSection brief={brief} />
          <ScorecardSection brief={brief} />
          <StocksSection stocks={brief.stocks} />
        </div>
      </>
    )
  }

  return (
    <div className="page bf" aria-busy={rebuilding || undefined}>
      {/* the tabs close the strip at the right edge, so they never move when a tab brings its own controls (they sit to the tabs' left) */}
      <PageBar title="Brief" stats={
        <>
          {page === 'brief' && brief ? <Stat label="Brief">{brief.date}</Stat> : null}
          {page === 'brief' && built ? <Stat label="Built">{fmtClock(tz, built)} {tzAbbrev(tz, built)}</Stat> : null}
          {page === 'brief' && live && call.data ? <Stat label="Call">{callWords(call.data)}</Stat> : null}
          <span ref={setStatsSlot} className="bf-slot" />
        </>
      }>
        <span ref={setCtlSlot} className="bf-slot" />
        {page === 'brief' && options.length > 0 && (
          <Select className="bf-date num" aria-label="Brief date" value={brief?.date ?? ''} disabled={rebuilding} placeholder="Loading"
            options={options.map((d) => ({ value: d, label: d }))} onChange={setDate} />
        )}
        {page === 'brief' && (
          <button type="button" className="btn btn-quiet btn-sm" disabled={rebuilding} onClick={rebuild}
            title="Fetches the newest bars and rebuilds the newest brief. It can take up to a minute.">
            {rebuilding ? 'Rebuilding…' : 'Rebuild with latest data'}
          </button>
        )}
        <nav className="bf-tabs" role="tablist" aria-label="Brief">
          <button type="button" role="tab" aria-selected={page === 'brief'} onClick={() => setPage('brief')}>IDX brief</button>
          <button type="button" role="tab" aria-selected={page === 'stock'} onClick={() => setPage('stock')}>Stock analysis</button>
          <button type="button" role="tab" aria-selected={page === 'coin'} onClick={() => setPage('coin')}>Coin analysis</button>
          <button type="button" role="tab" aria-selected={page === 'crypto'} onClick={() => setPage('crypto')}>Crypto brief</button>
          <button type="button" role="tab" aria-selected={page === 'week'} onClick={() => setPage('week')}>World week</button>
        </nav>
      </PageBar>
      <div className="page-body">
        <div key={page} className="bf-view arrive-fade">
        {page === 'stock' ? <StockAnalysisTab stats={statsSlot} controls={ctlSlot} />
          : page === 'coin' ? <CoinAnalysisTab stats={statsSlot} controls={ctlSlot} />
          : page === 'crypto' ? <CryptoBriefTab tz={tz} stats={statsSlot} controls={ctlSlot} />
          : page === 'week' ? <WorldWeekTab tz={tz} stats={statsSlot} controls={ctlSlot} />
            : <>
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
    </div>
  )
}
